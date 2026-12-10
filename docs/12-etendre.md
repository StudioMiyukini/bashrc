# 12 — Étendre le socle

Ce chapitre s'adresse à qui fait évoluer **CMS-MASTER lui-même**, pas un projet
dérivé.

## Où faire quoi

| Besoin                                   | Où                                                   |
| ---------------------------------------- | ---------------------------------------------------- |
| Contenu, réglages, apparence d'un site   | dans l'administration du projet — pas dans le code    |
| Personnalisation visuelle d'un projet    | CSS libre de `/admin/theme`                           |
| Fonctionnalité utile à **un seul** projet | dans le projet dérivé                                 |
| Fonctionnalité utile à **tous**          | ici, dans le socle                                    |

> Une règle simple : si la fonctionnalité intéresserait un futur projet, elle a sa
> place dans le socle **en tant que module désactivable**. Sinon, elle reste dans
> le projet.

## Ajouter un module — les 7 étapes

Exemple : un module « témoignages ».

### 1. Le déclarer dans le registre

`shared/capabilities.ts` — c'est **la** source de vérité :

```ts
{
  key: 'testimonials',
  label: 'Témoignages',
  icon: '💬',
  group: 'contenu',
  default: false,
  description: 'Témoignages clients affichés sur le site, modérés depuis l’administration.',
  publicRoutes: ['/temoignages'],
  adminRoutes: ['/admin/testimonials'],
  api: ['/api/admin/testimonials', '/api/public/testimonials'],
  tables: ['testimonials'],
},
```

Puis ajoutez la clé au type `FeatureKey`.

Si le module en suppose un autre, déclarez `requires: ['blog']` : la clôture des
dépendances s'applique automatiquement, partout.

### 2. Les tables

`server/db/schema.ts` — description pour Drizzle :

```ts
export const testimonials = pgTable('testimonials', {
  id: serial('id').primaryKey(),
  author: text('author').notNull(),
  body: text('body').notNull().default(''),
  published: integer('published').notNull().default(1),
  created_at: text('created_at').default(sql`(now() AT TIME ZONE 'utc')::text`),
});
```

`server/db/client.ts` — création effective, dans la constante `DDL` :

```sql
CREATE TABLE IF NOT EXISTS testimonials (
  id SERIAL PRIMARY KEY,
  author TEXT NOT NULL,
  body TEXT NOT NULL DEFAULT '',
  published INTEGER NOT NULL DEFAULT 1,
  created_at TEXT DEFAULT ${NOW_TEXT}
);
```

Respectez les conventions : drapeaux en `INTEGER` 0/1, horodatages en `TEXT` UTC
(voir [05 — Modèle de données](05-modele-de-donnees.md#deux-conventions-à-connaître)).

### 3. Les routes

`server/routes/testimonials.ts` :

```ts
import { Router } from 'express';
import { z } from 'zod';
import { eq, desc } from 'drizzle-orm';
import { db, one } from '../db/client';
import { testimonials } from '../db/schema';
import { requireAuth } from '../lib/auth';
import { requirePermission } from '../lib/permissions';
import { requireFeature } from './settings';
import { parseBody, parseId, notFound } from '../lib/http';

const router = Router();
const guard = [requireAuth, requireFeature('testimonials')] as const;

const input = z.object({
  author: z.string().min(1).max(120),
  body: z.string().min(1).max(4000),
  published: z.coerce.number().min(0).max(1).default(1),
});

router.get('/api/admin/testimonials', ...guard, async (_req, res) => {
  res.json(await db.select().from(testimonials).orderBy(desc(testimonials.id)));
});

router.post('/api/admin/testimonials', ...guard, requirePermission('content.write'), async (req, res) => {
  const data = parseBody(input, req.body);
  const row = await one(db.insert(testimonials).values(data).returning());
  if (!row) throw new Error('Création impossible');
  res.status(201).json(row);
});

// Public : la garde de module ferme la route (404) si le module est éteint.
router.get('/api/public/testimonials', requireFeature('testimonials'), async (_req, res) => {
  res.json(await db.select().from(testimonials).where(eq(testimonials.published, 1)));
});

export default router;
```

Points à ne pas manquer :

- `requireFeature()` sur **toutes** les routes du module, publiques comprises ;
- `requirePermission()` sur les écritures ;
- validation Zod avant la base ;
- `await` sur chaque requête — PostgreSQL est asynchrone.

### 4. Le brancher

`server/index.ts` :

```ts
import testimonialsRouter from './routes/testimonials';
// …
app.use(testimonialsRouter);
```

Le journal d'audit est monté sur `/api/admin` : **le nouveau module est tracé sans
rien ajouter**.

### 5. Les hooks client

`client/src/api/hooks.ts` :

```ts
export interface Testimonial { id: number; author: string; body: string; published: number; }
export interface TestimonialInput { author: string; body: string; published: number; }
export const Testimonials = makeResourceHooks<Testimonial, Testimonial, TestimonialInput>(
  'testimonials', '/api/admin/testimonials',
);
```

### 6. L'écran d'administration

`client/src/pages/Testimonials.tsx`, puis dans `client/src/router.tsx` :

```ts
const TestimonialsPage = lazyNamed(() => import('./pages/Testimonials'), 'TestimonialsPage');
const testimonialsRoute = createRoute({
  getParentRoute: () => adminRoute, path: '/admin/testimonials', component: TestimonialsPage,
});
// … puis l'ajouter à adminRoute.addChildren([...])
```

Et dans `client/src/components/Sidebar.tsx` :

```ts
{
  title: 'Témoignages',
  feature: 'testimonials',      // l'entrée disparaît si le module est éteint
  items: [{ to: '/admin/testimonials', label: 'Témoignages', icon: '💬' }],
},
```

### 7. Documenter et vérifier

```bash
npm run docs:gen    # régénère docs/03-capacites.md depuis le registre
npm run typecheck
npm test
```

`npm test` vérifie automatiquement que le nouveau module a un groupe valide, des
dépendances existantes et une description non vide.

## Ajouter un profil

Dans `PROFILES` (`shared/capabilities.ts`) :

```ts
{
  key: 'association',
  label: 'Association',
  description: 'Site associatif : agenda, forum, adhérents.',
  modules: ['seo', 'redirects', 'revisions', 'events', 'forum', 'accounts', 'forms'],
},
```

Ajoutez la clé au type `ProfileKey`, et à l'énumération Zod de
`/api/admin/features/profile` dans `server/routes/settings.ts`.

Les tests vérifient que le profil n'active que des modules connus **et** que ses
dépendances sont satisfaites.

## Ajouter une permission

1. étendre le type `Permission` ;
2. l'attribuer aux rôles voulus dans `ROLE_PERMISSIONS` ;
3. l'exiger avec `requirePermission('ma.permission')`.

Le tableau de correspondance de [03 — Capacités](03-capacites.md) est régénéré
automatiquement.

## Ajouter un bloc au page builder

1. `client/src/lib/page-blocks.ts` — type, entrée de palette, valeurs par défaut,
   rendu HTML ;
2. `client/src/components/BlockEditor.tsx` — formulaire d'édition ;
3. un test dans `page-blocks.test.ts`.

Si le bloc dépend d'un module, il ne doit **rien rendre** quand celui-ci est
éteint : une page reste valide après extinction.

## Modifier le schéma d'une table existante

Ajoutez la colonne dans `schema.ts`, puis un correctif idempotent dans
`client.ts` :

```ts
const COLUMN_PATCHES: Array<[table: string, column: string, ddl: string]> = [
  // …
  ['pages', 'seo_title', "TEXT NOT NULL DEFAULT ''"],
];
```

Les bases en service la reçoivent au redémarrage suivant, sans perte de données.

> Ne **jamais** supprimer ni renommer une colonne dans le socle : des sites
> dérivés tournent dessus. Ajoutez, dépréciez, mais ne cassez pas.

## Règles de contribution

| Règle                                                                       |
| ---------------------------------------------------------------------------- |
| Tout module est **désactivable** — pas de fonctionnalité imposée              |
| Toute route de module porte `requireFeature()`, y compris publique            |
| Toute écriture d'administration porte `requirePermission()`                   |
| Toute entrée est validée par Zod                                              |
| Aucune liste dupliquée : le registre est la seule source                      |
| Les commentaires expliquent **pourquoi**, pas quoi                            |
| `npm run typecheck` et `npm test` passent avant tout commit                   |
| Le socle reste **neutre** : aucun contenu, logo ou terme propre à un client   |

## Se tester en conditions réelles

```bash
npm run db:up
npm run seed
npm run dev
```

Puis vérifiez le comportement **module éteint** autant que module allumé : c'est
le cas le plus souvent oublié.

```bash
# La route publique doit répondre 404 quand le module est éteint
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3460/api/public/testimonials
```
