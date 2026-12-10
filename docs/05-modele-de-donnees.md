# 05 — Modèle de données

**PostgreSQL ≥ 14**, accédé via **Drizzle ORM**. 32 tables.

## Comment le schéma existe

Deux fichiers, deux rôles :

| Fichier                                            | Rôle                                                        |
| -------------------------------------------------- | ----------------------------------------------------------- |
| [`server/db/schema.ts`](../server/db/schema.ts)     | **décrit** les tables pour le constructeur de requêtes typé  |
| [`server/db/client.ts`](../server/db/client.ts)     | **matérialise** le schéma au démarrage (`initDb()`)          |

`initDb()` est **idempotent** et s'exécute à chaque démarrage :

1. `CREATE TABLE IF NOT EXISTS` pour les 32 tables ;
2. `ALTER TABLE … ADD COLUMN IF NOT EXISTS` pour les colonnes ajoutées après coup ;
3. `CREATE INDEX IF NOT EXISTS` ;
4. extension `pg_trgm` et index trigrammes (best effort — voir plus bas) ;
5. garantie qu'il existe **au moins un propriétaire actif**.

> **Il n'y a donc pas de migration à jouer à la main** pour les évolutions
> courantes. Ajouter une table ou une colonne se fait dans ces deux fichiers, et
> le prochain démarrage l'applique. `drizzle-kit` reste disponible
> (`npm run db:generate`) si un projet veut des migrations versionnées.

### Ajouter une colonne à une table existante

```ts
// server/db/client.ts
const COLUMN_PATCHES: Array<[table: string, column: string, ddl: string]> = [
  // …
  ['pages', 'seo_title', "TEXT NOT NULL DEFAULT ''"],
];
```

…et la déclarer dans `schema.ts`. Les bases déjà en service la reçoivent au
redémarrage, sans perte de données.

## Cycle de vie d'un contenu

Les pages et les articles partagent trois colonnes qui gouvernent leur visibilité :

| Colonne      | Vide / 0 signifie…             | Sinon                                        |
| ------------ | ------------------------------ | -------------------------------------------- |
| `published`  | brouillon                      | `1` = destiné à être public                  |
| `publish_at` | mise en ligne immédiate        | horodatage UTC à partir duquel le contenu sort |
| `deleted_at` | actif                          | horodatage de mise à la corbeille             |

Un contenu n'est public que si **les trois** conditions sont réunies :
`published = 1`, `deleted_at = ''`, et `publish_at` vide ou déjà passé.

Cette règle est écrite **une seule fois**, dans
[`server/lib/visibility.ts`](../server/lib/visibility.ts), et toutes les lectures
publiques y passent : API, `sitemap.xml`, flux RSS, recherche plein texte,
métadonnées de partage et contenu injecté dans le HTML.

> La publication programmée est filtrée **à la lecture**, pas par une tâche
> périodique. Il n'y a donc aucun cron à surveiller, aucune fenêtre de course
> entre l'heure prévue et le passage du planificateur, et modifier l'horaire prend
> effet immédiatement.

Quatre états en découlent, exposés à l'administration : `draft`, `scheduled`,
`published`, `trashed`.

### Référencement par contenu

`seo_title`, `seo_description`, `seo_image` et `seo_noindex` sont portés par chaque
page et chaque article. Ils **priment** sur les valeurs de repli globales de
`/admin/seo` ; laissés vides, le titre et le résumé du contenu servent de source.

`seo_noindex = 1` retire le contenu du `sitemap.xml` et lui ajoute
`<meta name="robots" content="noindex,nofollow">` — sans le rendre inaccessible.

## Deux conventions à connaître

### Les drapeaux sont des entiers, pas des booléens

`published`, `active`, `featured`, `pinned`, `all_day`… valent `0` ou `1`.

C'est un héritage assumé : le contrat partagé avec le client
(`shared/types.ts`) utilise `number`, et les basculer en `boolean` casserait
toutes les interfaces sans rien apporter.

### Les horodatages sont du texte UTC

`created_at`, `updated_at`, `last_activity_at` sont des colonnes **TEXT** au
format `YYYY-MM-DD HH:MM:SS(.ffffff)`, en UTC, remplies par
`(now() AT TIME ZONE 'utc')::text`.

Pourquoi pas `timestamptz` ? Parce que le format texte traverse sans ambiguïté la
base, l'API JSON et le navigateur, quel que soit le fuseau du serveur. Le client
les lit avec `new Date(valeur.replace(' ', 'T') + 'Z')`.

> Pour écrire un horodatage depuis le code, utilisez la constante `NOW_TEXT`
> exportée par `db/client.ts`, jamais `CURRENT_TIMESTAMP` (qui produirait un
> `timestamptz` non castable en `text`).

## Les tables, par domaine

### Noyau — toujours présentes

| Table            | Contenu                                                     |
| ---------------- | ----------------------------------------------------------- |
| `admins`         | comptes d'administration : identifiant, hash bcrypt, `role`, `active`, `last_login_at` |
| `pages`          | pages CMS : `title`, `slug` (unique), `content` HTML, `excerpt`, `builder_json`, `published`, `publish_at`, `deleted_at`, `seo_*` |
| `settings`       | réglages clé/valeur : thème, modules, SEO, accès, marqueur de manifeste |
| `sessions`       | sessions persistées (`sid`, `data`, `expires`)              |
| `media`          | médiathèque : `filename`, `url`, `mime`, `size`, `alt`      |
| `menu_items`     | entrées de navigation : `label`, `url`, `sort_order`        |
| `email_logs`     | journal des envois : destinataire, sujet, statut, erreur    |
| `email_templates`| modèles d'e-mail réutilisables                              |

### Contenu

| Table          | Module      | Contenu                                                      |
| -------------- | ----------- | ------------------------------------------------------------ |
| `posts`        | `blog`      | articles : mêmes champs que `pages` + `category`, `author`, `cover_url`, `featured`, `published_at` |
| `comments`     | `comments`  | commentaires : `post_id`, `parent_id` (fil), `author`, `body`, `status` (`pending`/`approved`) |
| `notes`        | `notes`     | notes internes : `folder_id`, `content` HTML, `color`, `pinned`, `archived` |
| `note_folders` | `notes`     | dossiers de notes                                            |
| `revisions`    | `revisions` | historique : `entity_type` (`page`/`post`), `entity_id`, `payload_json`, `author`, `size` |

### Diffusion

| Table        | Module      | Contenu                                                        |
| ------------ | ----------- | -------------------------------------------------------------- |
| `redirects`  | `redirects` | `source` (unique, normalisé), `target`, `status` (301/302/307/308), `enabled`, `hits` |
| `campaigns`  | `newsletter`| campagnes envoyées : `subject`, `audience`, compteurs           |

### Commerce

| Table              | Module   | Contenu                                                       |
| ------------------ | -------- | ------------------------------------------------------------- |
| `products`         | `shop`   | catalogue : prix en **centimes**, `stock`, `variants_json`, `manage_stock` |
| `orders`           | `shop`   | commandes : totaux en centimes, `status`, `payment_status`, références Stripe, `invoice_number` |
| `order_items`      | `shop`   | lignes de commande — **valeurs figées** (nom, prix, SKU) à la commande |
| `coupons`          | `shop`   | codes promo : `discount_type` (`percent`/`fixed`), `min_subtotal_cents` |
| `shipping_methods` | `shop`   | frais de port, `free_from_cents`                              |
| `quote_forms`      | `quotes` | modèles de demande de devis : `fields_json`, `blocks_json`     |
| `quote_submissions`| `quotes` | demandes reçues : `payload_json`, `status`, `computed_total_cents` |

> Les lignes de commande **dupliquent** le nom et le prix du produit au moment de
> l'achat. Modifier ou supprimer un produit plus tard ne réécrit pas l'historique
> des commandes — c'est une exigence comptable, pas un oubli de normalisation.

### Relation

| Table              | Module     | Contenu                                                    |
| ------------------ | ---------- | ---------------------------------------------------------- |
| `customers`        | `accounts` | comptes clients : `email` (unique), hash bcrypt, coordonnées |
| `user_files`       | `accounts` | fichiers privés : `stored_name` sur disque, **hors** des dossiers servis statiquement |
| `forms`            | `forms`    | formulaires : `fields_json`, `success_message`              |
| `form_submissions` | `forms`    | réponses : `payload_json`                                   |

### Communauté

| Table              | Module     | Contenu                                                   |
| ------------------ | ---------- | --------------------------------------------------------- |
| `events`           | `events`   | événements : `start_at`, `end_at`, `all_day`, `location`   |
| `plannings`        | `planning` | grilles : `columns`, `legend_json`, `rows_json`            |
| `forum_categories` | `forum`    | catégories                                                 |
| `forum_topics`     | `forum`    | sujets : `pinned`, `locked`, `reply_count`, `last_activity_at` |
| `forum_replies`    | `forum`    | réponses                                                   |

### Exploitation

| Table       | Module  | Contenu                                                        |
| ----------- | ------- | -------------------------------------------------------------- |
| `audit_log` | `audit` | écritures d'administration : `actor`, `role`, `action`, `entity`, `entity_id`, `status`, `ip` |

## Index

Posés par `initDb()` sur les colonnes filtrées ou jointes fréquemment :
clés étrangères (`order_items.order_id`, `comments.post_id`, `forum_replies.topic_id`…),
colonnes de tri (`menu_items.sort_order`, `posts.published_at`) et de filtre
(`products.published`, `notes.archived`).

### Index de recherche

La recherche plein texte utilise `to_tsvector` / `ts_rank` (voir
[09 — Performance](09-performance.md)). Le socle tente de créer l'extension
`pg_trgm` et des index GIN sur les titres et contenus.

Cette création demande des droits élevés. **Si elle échoue, ce n'est pas une
erreur** : un avertissement est journalisé et la recherche fonctionne, simplement
sans index dédié. Sur une base volumineuse, demandez à votre hébergeur d'activer
`pg_trgm`.

## Écrire des requêtes

Le socle utilise le constructeur typé de Drizzle. PostgreSQL étant asynchrone,
**toute requête s'attend** :

```ts
import { db, one } from '../db/client';

// Plusieurs lignes
const rows = await db.select().from(pages).where(eq(pages.published, 1));

// Une seule ligne (ou undefined)
const page = await one(db.select().from(pages).where(eq(pages.id, id)));

// Écriture avec retour
const created = await one(db.insert(pages).values({ … }).returning());
if (!created) throw new Error('Création impossible');

// Transaction
await db.transaction(async (tx) => {
  await tx.insert(orders).values({ … });
  await tx.update(products).set({ … }).where(…);
});
```

`one()` remplace le `.get()` de l'ancienne implémentation SQLite. Pensez à borner
la requête avec `.limit(1)` quand la clause n'est pas unique.

## Sauvegarde

L'export produit un **vidage logique JSON** (pas une copie de fichier), donc
relisible et réimportable dans une autre version de PostgreSQL ou chez un autre
hébergeur. La table `sessions` en est exclue. Voir
[11 — Exploitation](11-exploitation.md).
