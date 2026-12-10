# 14 — Conventions & feuille de route

## Conventions de code

### Général

| Règle                                                                          |
| ------------------------------------------------------------------------------ |
| TypeScript **strict**, modules ESM                                              |
| `import type` pour les imports de types                                         |
| Aucune dépendance ajoutée sans nécessité — la liste actuelle est volontairement courte |
| Le socle reste **neutre** : aucun contenu, logo ni terme propre à un client      |

### Commentaires

Ils expliquent **pourquoi**, jamais quoi.

```ts
// ✗ Inutile : le code le dit déjà
// Boucle sur les modules
for (const f of FEATURES) { … }

// ✓ Utile : justifie un choix non évident
// Le panier est aussi « public » que /api/public : sans ce montage, un visiteur
// non déverrouillé pourrait encore commander (les identifiants produits sont
// des entiers devinables).
app.use(['/api/cart', '/api/checkout'], siteGate);
```

Un commentaire qui paraphrase le code est du bruit ; un commentaire qui explique
une contrainte de sécurité, un ordre imposé ou un compromis assumé est de la
documentation.

### Nommage

| Élément                | Convention            | Exemple                        |
| ---------------------- | --------------------- | ------------------------------ |
| Tables et colonnes     | `snake_case`          | `order_items`, `published_at`  |
| Variables et fonctions | `camelCase`           | `readFeatureFlags`             |
| Types et composants    | `PascalCase`          | `FeatureDef`, `AdminLayout`    |
| Clés de module         | `camelCase` court     | `shop`, `redirects`            |
| Fichiers de routes     | nom du domaine        | `server/routes/redirects.ts`   |
| Montants               | **centiers entiers**  | `price_cents` — jamais de flottant |

### Serveur

```ts
// Lecture unitaire
const page = await one(db.select().from(pages).where(eq(pages.id, id)));
if (!page) throw notFound('Page introuvable');

// Validation avant la base
const data = parseBody(schema, req.body);

// Identifiant de route
const id = parseId(String(req.params.id));

// Horodatage
updated_at: sql`(now() AT TIME ZONE 'utc')::text`
```

Les erreurs passent par `HttpError` (`badRequest`, `notFound`, `conflict`) et
`errorHandler`, qui produit toujours `{ error, fields? }`.

### Client

- Les données serveur passent par **TanStack Query** — pas de `fetch` dispersé ;
- `makeResourceHooks()` pour toute ressource CRUD ;
- `usePermission()` et `<FeatureGuard>` pour masquer, jamais pour protéger ;
- les classes CSS s'appuient sur les variables du thème.

### Tests

`node --test` via `tsx`. On teste la **logique**, pas le câblage :

| Fichier                          | Couvre                                          |
| -------------------------------- | ----------------------------------------------- |
| `shared/capabilities.test.ts`    | intégrité du registre, dépendances, profils, rôles |
| `server/lib/archive.test.ts`     | format tar.gz (aller-retour, tailles limites)    |
| `server/lib/redirects.test.ts`   | normalisation des chemins                        |
| `server/lib/visibility.test.ts`  | états éditoriaux : brouillon, programmé, corbeille |
| `server/lib/cache.test.ts`       | cache et ETag                                    |
| `server/lib/security.test.ts`    | en-têtes et CSP                                  |
| `client/src/lib/page-blocks.test.ts` | rendu des blocs                              |
| `client/src/lib/notes.test.ts`   | extraction des notes                             |

Les tests du registre sont des **garde-fous structurels** : ils échouent si un
module est ajouté avec un groupe inconnu, une dépendance inexistante ou une
description vide.

## Décisions structurantes et leurs raisons

| Décision                              | Pourquoi                                                       |
| ------------------------------------- | -------------------------------------------------------------- |
| Un registre unique de capacités       | sinon la navigation, l'écran des modules et la doc divergent    |
| Modules éteints → **404**, pas 403    | un 403 révélerait que la fonctionnalité existe                  |
| Réglages en mémoire, lecture synchrone | évite plusieurs allers-retours SQL par requête HTTP             |
| Manifeste appliqué **une seule fois**  | sinon chaque déploiement écraserait les réglages de production  |
| Drapeaux entiers, horodatages texte    | contrat client inchangé, aucune ambiguïté de fuseau             |
| Lignes de commande dénormalisées       | l'historique comptable ne doit pas bouger si un produit change  |
| Export en JSON, pas en dump binaire    | relisible, portable entre versions et hébergeurs                |
| Archive tar.gz en Node pur             | l'ancienne version dépendait de PowerShell, donc de Windows     |
| Restauration en une transaction        | une archive corrompue laisse le site intact                     |
| Purge de cache totale                  | une invalidation fine serait une source de bugs subtils         |
| Un rôle inconnu n'accorde rien         | une valeur corrompue doit fermer l'accès, pas l'ouvrir          |
| Publication programmée filtrée à la lecture | pas de cron à surveiller, pas de course, un horaire modifié prend effet aussitôt |
| Suppression = corbeille par défaut     | l'erreur de manipulation la plus coûteuse doit être réversible  |
| Le texte alternatif vit sur le média   | une image réutilisée dix fois n'est décrite qu'une fois         |
| Polices embarquées                     | pas de dépendance CDN, CSP stricte                              |

## Ce que le socle ne fait pas

À connaître avant de s'engager sur un besoin :

| Absent                            | Contournement                                            |
| --------------------------------- | -------------------------------------------------------- |
| Multilingue                       | un site par langue, ou des pages préfixées                |
| Authentification à deux facteurs  | —                                                         |
| Vignettes / images responsives    | les images sont servies telles qu'importées — redimensionnez avant l'import |
| Hiérarchie de pages               | slugs préfixés (`services-audit`) et collections           |
| Cache partagé multi-instance      | TTL court, ou une seule instance                           |
| Import WordPress automatique      | reprise par l'API — [13 — Migration](13-migration.md)     |
| Éditeur collaboratif temps réel   | l'historique de contenu limite les pertes                 |
| Taxonomies libres                 | `category` en texte libre sur les articles                |

## Feuille de route

Aucune date : ce sont des directions, classées par intérêt décroissant pour la
plupart des projets.

### Envisagé

| Sujet                        | Intérêt                                                     |
| ---------------------------- | ----------------------------------------------------------- |
| Vignettes d'images           | servir une photo de 4 Mo au mobile est le principal reste de dette ; demande une dépendance de traitement d'image |
| Hiérarchie de pages          | pages parent/enfant, URL imbriquées, fil d'Ariane structurel |
| Taxonomies (étiquettes)      | classement plus riche que la catégorie unique               |
| Webhooks sortants            | notifier un système tiers à la publication ou à la commande |
| Clés d'API                   | accès en lecture sans session, pour un front découplé        |
| Cache partagé (Redis)        | lever la limite multi-instance                              |
| Multilingue                  | le chantier le plus lourd — à ne lancer que sur besoin réel |

### Écarté volontairement

| Sujet                         | Raison                                                        |
| ----------------------------- | ------------------------------------------------------------- |
| Système d'extensions tierces  | la surface de sécurité et de maintenance dépasserait le gain ; un module dans le socle est plus simple et plus sûr |
| Éditeur de thème visuel       | le CSS libre et les variables couvrent l'essentiel des besoins |
| Rendu côté serveur complet    | l'injection du contenu initial suffit au référencement          |
| Support MySQL                 | maintenir deux dialectes doublerait le coût de chaque évolution |

## Versionner le socle

CMS-MASTER suit un versionnement sémantique **du point de vue des projets
dérivés** :

| Niveau  | Signification                                                        |
| ------- | -------------------------------------------------------------------- |
| Majeur  | un projet dérivé doit intervenir pour se mettre à jour                |
| Mineur  | nouveau module ou nouvelle capacité, rétrocompatible                  |
| Correctif | correction sans changement de contrat                               |

Règles d'or :

- **jamais** de suppression ni de renommage de colonne — des sites tournent dessus ;
- **jamais** de module imposé : toute nouveauté est désactivable ;
- une clé de module supprimée du registre est ignorée dans les manifestes anciens
  plutôt que de faire échouer le démarrage.

## Où trouver quoi

| Question                                   | Fichier                                |
| ------------------------------------------ | -------------------------------------- |
| Que sait faire le socle ?                  | `shared/capabilities.ts`               |
| Comment ce projet est-il configuré ?       | `cms-master.config.json`               |
| Quelles tables existent ?                  | `server/db/client.ts` (DDL)            |
| Dans quel ordre les middlewares tournent ? | `server/index.ts`                      |
| Comment les rôles sont-ils appliqués ?     | `server/lib/permissions.ts`            |
| Comment les réglages sont-ils mis en cache ? | `server/routes/settings.ts`          |
| Comment fonctionne la sauvegarde ?         | `server/lib/site-archive.ts`           |
| Qu'est-ce qui est public ?                 | `server/lib/visibility.ts`             |
| Quelles routes existent ?                  | `server/routes/` (un fichier par domaine) |
