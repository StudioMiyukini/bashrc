# 02 — Architecture

## Vue d'ensemble

```
                    ┌──────────────────────────────────────────┐
   Navigateur ──────▶  Express 5  (server/)                    │
                    │                                          │
                    │  1. en-têtes de sécurité (CSP, HSTS…)    │
                    │  2. redirections 301/302                 │  ← cache mémoire
                    │  3. session (cookie → PostgreSQL)        │
                    │  4. verrou de confidentialité            │  ← cache mémoire
                    │  5. cache des réponses publiques         │
                    │  6. journal d'audit                      │
                    │  7. routeurs API                         │
                    │  8. fichiers statiques + repli SPA       │
                    └───────────────┬──────────────────────────┘
                                    │ Drizzle ORM
                                    ▼
                             PostgreSQL ≥ 14
```

Un **seul processus** sert l'API et le front. Pas de service séparé, pas de file
d'attente, pas de cache externe : un site se déploie avec un `node` et une base.

## Arborescence

```
CMS-MASTER/
├── cms-master.config.json   ← manifeste : ce QU'EST le projet
├── docker-compose.yml       ← PostgreSQL de développement
│
├── shared/                  ← contrat commun client ⇄ serveur
│   ├── capabilities.ts      ←── LE REGISTRE (noyau, modules, profils, rôles)
│   ├── capabilities.test.ts
│   └── types.ts             ← types d'API ; ré-exporte le registre
│
├── server/
│   ├── index.ts             ← amorçage + pile de middlewares
│   ├── env.ts               ← configuration (lit .env.local sans dépendance)
│   ├── db/
│   │   ├── schema.ts        ← tables décrites pour Drizzle
│   │   ├── client.ts        ← pool, DDL, migrations idempotentes, initDb()
│   │   └── seed.ts          ← contenu de démarrage neutre
│   ├── lib/                 ← briques transverses
│   │   ├── permissions.ts   ← rôles → permissions (requirePermission)
│   │   ├── revisions.ts     ← historique de contenu
│   │   ├── audit.ts         ← journal des écritures
│   │   ├── redirects.ts     ← table de redirections en mémoire
│   │   ├── seo.ts           ← métadonnées injectées dans le HTML
│   │   ├── cache.ts         ← cache des réponses publiques
│   │   ├── security.ts      ← en-têtes de sécurité
│   │   ├── archive.ts       ← tar.gz en Node pur
│   │   ├── site-archive.ts  ← export/import du site
│   │   ├── manifest.ts      ← lecture et application du manifeste
│   │   └── session-store.ts ← sessions persistées en base
│   └── routes/              ← un fichier par domaine
│
├── client/src/
│   ├── router.tsx           ← routes publiques et d'administration
│   ├── api/                 ← client HTTP + hooks React Query
│   ├── layouts/             ← habillage public / administration
│   ├── components/          ← page builder, palette, garde de module…
│   ├── pages/               ← écrans d'administration
│   └── pages/public/        ← écrans publics
│
├── scripts/                 ← scaffolder + outils en ligne de commande
└── docs/                    ← cette documentation
```

## L'ordre des middlewares (et pourquoi)

Défini dans [`server/index.ts`](../server/index.ts). Cet ordre n'est pas
esthétique, chaque position résout un problème précis :

| # | Middleware              | Placé là parce que…                                                                     |
| - | ----------------------- | --------------------------------------------------------------------------------------- |
| 1 | En-têtes de sécurité    | doivent couvrir **toutes** les réponses, y compris les erreurs et les redirections.       |
| 2 | Redirections            | avant tout routage : une ancienne URL ne doit jamais atteindre l'application.             |
| 3 | Parsers JSON            | limites relevées pour les médias (16 Mo) et les fichiers clients (32 Mo).                 |
| 4 | Session                 | avant les gardes, qui ont besoin de savoir qui appelle.                                   |
| 5 | Purge de cache          | vide le cache public après toute écriture d'administration réussie.                       |
| 6 | Verrou de confidentialité | **avant** le cache : une réponse verrouillée ne doit jamais être mise en cache.         |
| 7 | Cache public            | sert les lectures publiques depuis la mémoire.                                            |
| 8 | Journal d'audit         | monté sur `/api/admin` : couvre toutes les écritures, présentes **et futures**.           |
| 9 | Routeurs                | l'API proprement dite.                                                                    |
| 10| Statique + repli SPA    | en dernier : tout ce qui n'est pas une API est une page.                                   |

## Le choix structurant : caches amorcés, lecture synchrone

PostgreSQL est asynchrone. Or plusieurs middlewares s'exécutent sur **chaque
requête** et ont besoin de réglages : en-têtes de sécurité, verrou de
confidentialité, drapeaux de modules, redirections, métadonnées SEO.

Les faire interroger la base coûterait plusieurs allers-retours SQL par requête HTTP.

Le socle charge donc ces données **une fois en mémoire**, puis les relit de façon
synchrone :

```ts
await initDb();          // 1. le schéma existe
await primeSettings();   // 2. toute la table `settings` en mémoire
await primeRedirects();  // 3. les redirections actives en mémoire
// … seulement ensuite le serveur accepte du trafic
```

- **Lecture** : `readFeatureFlags()`, `readThemeSettings()`, `readSiteSettings()`,
  `readSeoSettings()`, `readSetting()` — synchrones, sans accès base.
- **Écriture** : `writeSetting()` écrit en base **et** met le cache à jour, dans
  la même opération. Le cache ne peut pas diverger.

> **Conséquence à connaître** : si vous modifiez la table `settings` directement en
> SQL, redémarrez le serveur — le cache ne le verra pas. Toute modification passant
> par l'API est prise en compte immédiatement.

Ces tables sont minuscules (quelques dizaines de lignes) et ne changent que depuis
l'administration : le compromis est très favorable.

## Le registre de capacités

[`shared/capabilities.ts`](../shared/capabilities.ts) est **la** source de vérité.
Il décrit :

- `CORE_CAPABILITIES` — le noyau, toujours actif ;
- `FEATURES` — les modules activables, avec groupe, dépendances, routes ouvertes
  et tables possédées ;
- `PROFILES` — des presets de modules par type de projet ;
- `ROLES` / `ROLE_PERMISSIONS` — qui a le droit de faire quoi.

En découlent, **sans duplication** : la navigation d'administration, l'écran
`/admin/features`, les gardes serveur `requireFeature()`, le manifeste, et la
documentation de référence.

## Les trois garde-fous

Chaque protection est appliquée **côté serveur**. Le front ne fait que masquer ce
que le serveur refuserait de toute façon.

| Garde                            | Refus  | Rôle                                            |
| -------------------------------- | ------ | ----------------------------------------------- |
| `requireFeature('shop')`         | 404    | le module est éteint → la route n'existe pas    |
| `requireAuth`                    | 401    | il faut être connecté                            |
| `requirePermission('users.manage')` | 403 | connecté, mais rôle insuffisant                 |

Auxquels s'ajoute le verrou de confidentialité (`siteGate`), qui ferme **tout** le
contenu public quand le site est privé ou réservé aux membres. Voir
[08 — Sécurité & accès](08-securite.md).

## Rendu initial sans aller-retour

Le repli SPA n'envoie pas une coquille vide. Il injecte dans le HTML :

- les **métadonnées** (titre, description, OpenGraph, canonique) résolues depuis
  le contenu réel — les robots et les réseaux sociaux voient la bonne page ;
- un bloc `__boot` contenant thème, modules actifs, état d'accès, menus et, s'il
  s'agit d'une page CMS, **son contenu**.

Le premier rendu ne déclenche donc aucun appel API. Si le site est verrouillé,
`__boot` ne contient ni menus ni contenu : rien ne fuit par le HTML.

## Conventions de code

- **TypeScript strict**, ESM, `import type` pour les types.
- Les commentaires expliquent **pourquoi**, pas quoi : ils justifient un choix
  non évident (ordre d'un middleware, garde de sécurité, compromis de performance).
- Les erreurs remontent via `HttpError` → `errorHandler`, qui produit toujours
  `{ error, fields? }`.
- Les entrées sont validées par **Zod** (`parseBody`) avant d'atteindre la base.
- Les identifiants de route passent par `parseId()` (rejet des valeurs non entières).
- Une lecture unitaire s'écrit `await one(db.select()…)` — voir
  [`server/db/client.ts`](../server/db/client.ts).
