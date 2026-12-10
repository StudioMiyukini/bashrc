# 06 — API HTTP

## Conventions

| Aspect          | Règle                                                                      |
| --------------- | -------------------------------------------------------------------------- |
| Format          | JSON en entrée et en sortie (`Content-Type: application/json`)              |
| Authentification| **cookie de session** `httpOnly`, `sameSite=lax` — pas de jeton à porter    |
| Validation      | Zod ; une entrée invalide donne `400 { error, fields }`                     |
| Erreurs         | toujours `{ "error": "message lisible" }`, éventuellement `fields`          |
| Identifiants    | entiers positifs ; toute autre valeur donne `400`                           |

### Les quatre espaces de noms

| Préfixe          | Qui peut appeler                       | Cache      |
| ---------------- | -------------------------------------- | ---------- |
| `/api/public/*`  | tout le monde (sous réserve du verrou) | oui        |
| `/api/auth/*`    | tout le monde                          | non        |
| `/api/customer/*`| client connecté (module `accounts`)    | non        |
| `/api/admin/*`   | administrateur connecté                | non, audité |

### Codes de statut

| Code | Signification                                                                 |
| ---- | ----------------------------------------------------------------------------- |
| 400  | données invalides                                                              |
| 401  | non authentifié                                                                |
| 403  | authentifié mais **rôle insuffisant**, ou site verrouillé (`site_locked`, `members_only`) |
| 404  | ressource introuvable **ou module éteint** — volontairement indiscernables      |
| 409  | conflit métier (slug pris, dernier propriétaire, boucle de redirection)         |
| 429  | limitation de débit (connexion, commentaires, déverrouillage)                   |

> Un module éteint répond **404**, jamais 403 : un 403 révélerait que la
> fonctionnalité existe mais est fermée.

## Authentification

```http
POST /api/auth/login      { "username": "...", "password": "..." }
POST /api/auth/logout
GET  /api/auth/me
```

`login` régénère l'identifiant de session (anti-fixation) et renvoie
`{ id, username, role, display_name }`.

`me` renvoie en plus les **permissions effectives** du rôle :

```json
{
  "id": 1, "username": "admin", "role": "owner", "display_name": "admin",
  "permissions": ["content.read", "content.write", "…", "system.manage"]
}
```

Le front s'en sert pour masquer ce que le serveur refuserait ; ce n'est **pas** la
protection, seulement du confort.

## Espace public

### Toujours disponible

| Route                              | Renvoie                                        |
| ---------------------------------- | ---------------------------------------------- |
| `GET /api/public/theme`            | palettes, typographie, marque, CSS libre        |
| `GET /api/public/features`         | modules actifs (`{ "shop": false, … }`)         |
| `GET /api/public/menus`            | entrées de navigation                           |
| `GET /api/public/pages/:slug`      | page publiée                                    |
| `GET /api/public/collections/:prefix` | pages d'une collection (préfixe de slug)     |
| `GET /api/public/search?q=&page=`  | recherche plein texte                           |
| `GET /api/site-access`             | état du verrou de confidentialité               |
| `POST /api/site-access`            | déverrouille (mot de passe partagé) — limité en débit |

### Selon le module actif

| Module     | Routes                                                                     |
| ---------- | -------------------------------------------------------------------------- |
| `blog`     | `/api/public/posts`, `/posts/:slug`, `/posts/categories`, `/posts/:slug/related` |
| `comments` | `/api/public/posts/:slug/comments` (GET, POST limité en débit) — le POST accepte `parent_id` pour répondre |
| `shop`     | `/api/public/products`, `/products/:slug`, `/api/cart`, `/api/checkout`     |
| `events`   | `/api/public/events`, `/events/:slug`                                       |
| `planning` | `/api/public/plannings`, `/plannings/:slug`                                 |
| `forms`    | `/api/public/forms/:slug` (GET, POST)                                       |
| `quotes`   | `/api/public/quote-forms/:slug` (GET, POST)                                 |
| `forum`    | `/api/public/forum`, `/forum/:catSlug`, `/forum/topics/:slug`               |
| `notes`    | `/api/public/notes/:id` — **uniquement** si la note est intégrée dans une page publiée |
| `seo`      | `/sitemap.xml`, `/robots.txt`, `/feed.xml` (hors `/api`)                     |

## Espace d'administration

Ressources CRUD classiques — `GET` liste, `GET /:id`, `POST`, `PUT /:id`,
`DELETE /:id` :

`pages` · `posts` · `products` · `orders` · `coupons` · `shipping-methods` ·
`menus` · `media` · `forms` · `events` · `plannings` · `notes` · `note-folders` ·
`quote-forms` · `quote-submissions` · `email-templates` · `forum/categories` ·
`forum/topics` · `redirects` · `users`

### Corbeille — pages et articles

| Route                                   | Effet                                          |
| --------------------------------------- | ---------------------------------------------- |
| `GET /api/admin/pages?trash=1`          | liste ce qui est à la corbeille (au lieu des actifs) |
| `DELETE /api/admin/pages/:id`           | met **à la corbeille** (réversible)             |
| `DELETE /api/admin/pages/:id?purge=1`   | supprime **définitivement**, avec l'historique  |
| `POST /api/admin/pages/:id/restore`     | sort de la corbeille                            |

Idem pour `/api/admin/posts`. Purger un article supprime aussi ses commentaires.

### Médias

`PUT /api/admin/media/:id` met à jour le **texte alternatif** (`{ "alt": "…" }`).
Il vit sur le média, pas sur chaque insertion : une image réutilisée dix fois n'est
décrite qu'une fois.

### Réglages et pilotage

| Route                                | Effet                                                     |
| ------------------------------------ | --------------------------------------------------------- |
| `GET /api/admin/capabilities`        | catalogue complet : groupes, noyau, modules, profils       |
| `GET/PUT /api/admin/features`        | état des modules                                           |
| `POST /api/admin/features/profile`   | applique un profil (réécrit tous les modules)              |
| `GET/PUT /api/admin/theme`           | thème et marque                                            |
| `GET/PUT /api/admin/seo`             | référencement                                              |
| `GET /api/admin/seo/preview`         | URL qui seront exposées dans `sitemap.xml`                 |
| `GET/PUT /api/admin/site`            | cache, en-têtes, site privé, espace membres, rétentions    |
| `GET/PUT /api/admin/email`           | configuration SMTP et notifications                        |
| `GET /api/admin/security`            | état effectif des protections                              |
| `GET/POST /api/admin/cache[/clear]`  | statistiques et purge du cache public                      |
| `GET /api/admin/dashboard/stats`     | chiffres clés                                              |
| `GET /api/admin/dashboard/activity`  | activité récente                                           |

### Modules d'exploitation

| Route                                        | Module      | Effet                                    |
| -------------------------------------------- | ----------- | ---------------------------------------- |
| `GET /api/admin/revisions/:type/:id`         | `revisions` | historique d'une page (`page`) ou d'un article (`post`) |
| `GET /api/admin/revisions/:id`               | `revisions` | contenu complet d'une révision            |
| `POST /api/admin/revisions/:id/restore`      | `revisions` | restaure (en archivant l'état courant)    |
| `DELETE /api/admin/revisions/:type/:id`      | `revisions` | vide l'historique d'un contenu            |
| `GET /api/admin/users`, `POST`, `PUT`, `DELETE` | `users`  | comptes d'administration                  |
| `GET /api/admin/roles`                       | `users`     | catalogue des rôles                       |
| `POST /api/admin/account/password`           | —           | changer **son propre** mot de passe       |
| `GET /api/admin/audit?q=&limit=&offset=`     | `audit`     | journal des écritures                     |
| `DELETE /api/admin/audit`                    | `audit`     | purge du journal                          |
| `GET /api/admin/export`                      | —           | archive `.tar.gz` du site                 |
| `POST /api/admin/import`                     | —           | restaure une archive (corps binaire)      |

## Permissions requises

Les écritures d'administration exigent une permission, appliquée par
`requirePermission()`. Correspondance rôle → permission dans
[03 — Capacités](03-capacites.md#rôles-et-permissions).

| Domaine                                  | Permission          |
| ---------------------------------------- | ------------------- |
| créer / modifier du contenu              | `content.write`     |
| supprimer du contenu                     | `content.delete`    |
| médias                                   | `media.manage`      |
| produits, commandes, coupons, devis      | `commerce.manage`   |
| commentaires, forum                      | `community.moderate`|
| thème, modules, SEO, redirections, e-mail| `settings.manage`   |
| comptes et rôles                         | `users.manage`      |
| sauvegarde, purge de cache, audit        | `system.manage`     |

## Limitation de débit

| Route                              | Fenêtre | Maximum |
| ---------------------------------- | ------- | ------- |
| `POST /api/auth/login`             | 15 min  | 10      |
| `POST /api/site-access`            | 15 min  | 10      |
| `POST /api/public/posts/:slug/comments` | 10 min | 5   |
| `POST /api/public/forum/…`         | 10 min  | 10      |

## Exemple complet

```bash
BASE=http://localhost:3461
JAR=/tmp/cookies.txt

# 1. connexion
curl -s -c $JAR -X POST $BASE/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"…"}'

# 2. créer une page
curl -s -b $JAR -X POST $BASE/api/admin/pages \
  -H 'Content-Type: application/json' \
  -d '{"title":"Nos services","slug":"nos-services","content":"<p>…</p>","published":1}'

# 3. la lire côté public
curl -s $BASE/api/public/pages/nos-services

# 4. sauvegarder le site
curl -s -b $JAR -o sauvegarde.tar.gz $BASE/api/admin/export
```
