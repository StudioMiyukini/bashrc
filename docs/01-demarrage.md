# 01 — Démarrage

## Prérequis

| Outil       | Version | Pourquoi                                              |
| ----------- | ------- | ----------------------------------------------------- |
| Node.js     | ≥ 22    | ESM natif, `node --test`, `tsx`                       |
| PostgreSQL  | ≥ 14    | base de données (16 recommandé)                       |
| Docker      | facultatif | fournit PostgreSQL en local sans rien installer     |

## Créer un nouveau projet — la voie normale

**On ne travaille pas dans `templates/CMS-MASTER`.** On en dérive un projet :

```bash
cd templates/CMS-MASTER
node scripts/create-project.mjs mon-site --profile site --name "Mon Site" --port 3461
```

Le scaffolder crée `apps/mon-site` avec :

- son `package.json` (`@miyu/mon-site`) ;
- son manifeste `cms-master.config.json` (identité, profil, marque, port) ;
- son `.env.local` — **secret de session et mot de passe administrateur générés
  aléatoirement**, jamais une valeur par défaut ;
- son `docker-compose.yml` pointant sur sa propre base.

Puis :

```bash
cd ../..                          # racine du monorepo
npm install                       # lie le nouveau workspace
npm run db:up   -w @miyu/mon-site # PostgreSQL local (docker)
npm run seed    -w @miyu/mon-site # schéma + contenu de démarrage
npm run dev     -w @miyu/mon-site # serveur + front en watch
```

Administration : `http://localhost:3461/admin`
Identifiants : `admin` / la valeur de `CMS_ADMIN_PASSWORD` dans `apps/mon-site/.env.local`.

### Options du scaffolder

| Option              | Défaut          | Effet                                           |
| ------------------- | --------------- | ----------------------------------------------- |
| `--profile <clef>`  | `site`          | `minimal`, `site`, `cms`, `boutique`, `webapp`  |
| `--name "Libellé"`  | dérivé du nom   | nom affiché et marque initiale                  |
| `--port <numéro>`   | `3461`          | port d'écoute                                   |
| `--db <nom>`        | `cms_<nom>`     | base PostgreSQL                                 |

Le scaffolder refuse d'écraser un dossier existant.

## Travailler sur le socle lui-même

Pour faire évoluer le template (voir [12 — Étendre le socle](12-etendre.md)) :

```bash
cd templates/CMS-MASTER
cp .env.example .env.local     # puis adaptez DATABASE_URL
npm run db:up                  # PostgreSQL local sur le port 5432
npm run seed
npm run dev
```

## Base de données

### Avec Docker (recommandé en local)

```bash
npm run db:up      # démarre PostgreSQL 16, données dans un volume nommé
npm run db:down    # arrête (les données restent)
docker compose down -v   # arrête ET efface les données
```

### Avec un PostgreSQL existant

Renseignez `DATABASE_URL` dans `.env.local` :

```
DATABASE_URL=postgresql://utilisateur:motdepasse@hote:5432/ma_base
```

La base doit exister ; **le schéma, lui, est créé automatiquement** au premier
démarrage (`CREATE TABLE IF NOT EXISTS`, voir
[05 — Modèle de données](05-modele-de-donnees.md)).

Si votre utilisateur PostgreSQL n'est pas superutilisateur, l'extension `pg_trgm`
ne pourra pas être créée : la recherche fonctionnera quand même, simplement sans
index dédié. Un avertissement est journalisé, ce n'est pas une erreur.

## Les deux modes d'exécution

| Mode                | Commande            | Ce qui se passe                                                   |
| ------------------- | ------------------- | ----------------------------------------------------------------- |
| Développement       | `npm run dev`       | Vite sert le front sur `5173` et proxie `/api` vers Express        |
| Tout-en-un          | `npm run start:local` | Express sert le front buildé **et** l'API sur un seul port       |
| Production          | `npm start`         | idem, avec `NODE_ENV=production` (cookies `Secure`, HSTS)          |

En mode tout-en-un, pensez à `npm run build` d'abord : Express sert `dist/client`.

## Vérifier que tout va bien

```bash
npm run typecheck   # tsc --noEmit, zéro erreur attendu
npm test            # tests unitaires (registre, archive, redirections, blocs, cache, sécurité)
npm run build       # build de production du front
```

## Commandes disponibles

| Commande                       | Effet                                                       |
| ------------------------------ | ----------------------------------------------------------- |
| `npm run dev`                  | serveur + client en watch                                    |
| `npm run build`                | build de production du front                                 |
| `npm start`                    | serveur de production                                        |
| `npm run start:local`          | serveur + front buildé sur un seul port                      |
| `npm run db:up` / `db:down`    | PostgreSQL local via Docker                                  |
| `npm run seed`                 | schéma, manifeste et contenu de démarrage (idempotent)       |
| `npm run apply:manifest`       | rejoue `cms-master.config.json` (`-- --force` pour écraser)  |
| `npm run admin:create`         | crée ou répare un compte d'administration                    |
| `npm run export`               | sauvegarde complète en `.tar.gz`                             |
| `npm run import`               | restaure une sauvegarde                                      |
| `npm run typecheck` / `test`   | vérifications                                                |
| `npm run db:studio`            | interface Drizzle sur la base                                |

## En cas de blocage

| Symptôme                                        | Cause probable et remède                                                     |
| ----------------------------------------------- | ----------------------------------------------------------------------------- |
| `ECONNREFUSED` au démarrage                     | PostgreSQL n'est pas lancé → `npm run db:up`                                  |
| `database "cms_x" does not exist`               | créez la base, ou lancez `npm run db:up`                                       |
| La connexion admin échoue en HTTP local         | `COOKIE_SECURE=0` dans `.env.local` (sinon le cookie n'est jamais posé)        |
| Mot de passe administrateur perdu               | `npm run admin:create -- admin nouveau-mot-de-passe`                           |
| Une page publique renvoie 404                   | le module correspondant est éteint → `/admin/features`                        |
| `dist/client manquant`                          | `npm run build` avant `npm run start:local`                                    |
