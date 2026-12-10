# 10 — Déploiement

## Ce qu'il faut

| Élément      | Détail                                                    |
| ------------ | --------------------------------------------------------- |
| Node.js      | ≥ 22                                                      |
| PostgreSQL   | ≥ 14, accessible depuis le serveur applicatif             |
| HTTPS        | indispensable : les cookies de session sont `Secure` en production |
| Persistance  | le dossier `uploads/` (et `cloud/` si le module `accounts` est actif) |

## Variables obligatoires en production

Le serveur **refuse de démarrer** s'il en manque une :

| Variable              | Pourquoi c'est bloquant                                            |
| --------------------- | ------------------------------------------------------------------ |
| `DATABASE_URL`        | sans elle, l'application écrirait dans la base de développement     |
| `CMS_ADMIN_PASSWORD`  | sans elle, le premier compte serait créé avec un mot de passe deviné |

Fortement recommandées :

| Variable            | Effet                                                       |
| ------------------- | ----------------------------------------------------------- |
| `SESSION_SECRET`    | sinon généré et persisté dans `.session-secret` — à fournir explicitement pour survivre à une reconstruction du serveur |
| `PUBLIC_BASE_URL`   | liens absolus, `sitemap.xml`, flux RSS, métadonnées de partage |
| `NODE_ENV=production` | active cookies `Secure` et HSTS                            |

## Mise en production

```bash
npm ci                  # dépendances reproductibles
npm run build           # front de production → dist/client
npm run seed            # UNIQUEMENT au premier déploiement
npm start               # NODE_ENV=production
```

Le schéma est créé ou mis à niveau automatiquement au démarrage (`initDb()`) : il
n'y a pas de migration à jouer à la main.

### Avec PM2

```bash
cp ecosystem.config.cjs.example ecosystem.config.cjs
# renseignez DATABASE_URL, SESSION_SECRET, CMS_ADMIN_PASSWORD
pm2 start ecosystem.config.cjs
pm2 save
pm2 startup            # redémarrage automatique de la machine
```

> `ecosystem.config.cjs` contient des secrets et est exclu de git. Ne le commitez
> jamais.

### Mise à jour

```bash
git pull
npm ci
npm run build
pm2 restart cms-master
```

Le redémarrage applique les évolutions de schéma. Les sessions étant en base, les
utilisateurs **ne sont pas déconnectés**.

## Derrière un reverse proxy

`app.set('trust proxy', 1)` est déjà configuré : `req.ip` et les cookies `Secure`
fonctionnent derrière un proxy qui envoie `X-Forwarded-*`.

### nginx

```nginx
server {
  listen 443 ssl http2;
  server_name exemple.fr;

  ssl_certificate     /etc/letsencrypt/live/exemple.fr/fullchain.pem;
  ssl_certificate_key /etc/letsencrypt/live/exemple.fr/privkey.pem;

  # Import de sauvegarde : autoriser des corps volumineux.
  client_max_body_size 256M;

  location / {
    proxy_pass http://127.0.0.1:3460;
    proxy_http_version 1.1;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

### Caddy

```
exemple.fr {
  reverse_proxy 127.0.0.1:3460
  request_body { max_size 256MB }
}
```

### Cloudflare Tunnel

Fonctionne sans configuration supplémentaire. Vérifiez que le mode SSL est
**Full (strict)** pour que les cookies `Secure` soient acceptés.

### IIS (Windows)

Un `deploy/iis/web.config` est fourni. Node reste le serveur applicatif ; IIS ne
fait que relayer.

## PostgreSQL en production

### Base dédiée par site

```sql
CREATE DATABASE ma_base;
CREATE USER mon_user WITH ENCRYPTED PASSWORD '…';
GRANT ALL PRIVILEGES ON DATABASE ma_base TO mon_user;
\c ma_base
GRANT ALL ON SCHEMA public TO mon_user;
```

L'utilisateur doit pouvoir créer tables et index. Il n'a **pas besoin** d'être
superutilisateur : sans droits suffisants, seule l'extension `pg_trgm` est
ignorée (avertissement au démarrage, la recherche continue de fonctionner).

### Base managée (Neon, Supabase, RDS…)

Renseignez l'URL fournie. Si TLS est exigé :

```
DATABASE_URL=postgresql://user:pass@hote:5432/base?sslmode=require
```

Attention au nombre de connexions : *instances × `PG_POOL_MAX`* ne doit pas
dépasser la limite du plan. Les offres serverless imposent souvent un pool très
petit (`PG_POOL_MAX=3`) ou un pooler côté fournisseur.

## Plusieurs sites sur une machine

Chaque projet dérivé a **son port, sa base et son dossier**. Rien n'est partagé.

```bash
node scripts/create-project.mjs site-a --port 3461 --db cms_site_a
node scripts/create-project.mjs site-b --port 3462 --db cms_site_b
```

Un `ecosystem.config.cjs` par projet, ou un fichier PM2 commun listant plusieurs
applications.

## Liste de contrôle avant ouverture

- [ ] `DATABASE_URL` pointe sur la base de **production**
- [ ] `SESSION_SECRET` fourni explicitement, aléatoire, privé
- [ ] `CMS_ADMIN_PASSWORD` changé, mot de passe fort
- [ ] `PUBLIC_BASE_URL` sur le domaine réel (et non `localhost`)
- [ ] `NODE_ENV=production`
- [ ] HTTPS actif, redirection HTTP → HTTPS
- [ ] `npm run build` exécuté (sinon `dist/client manquant` au démarrage)
- [ ] Sauvegarde automatisée en place — [11 — Exploitation](11-exploitation.md)
- [ ] `uploads/` inclus dans la sauvegarde système
- [ ] Indexation vérifiée dans `/admin/seo` (activée en production, **désactivée**
      en préproduction)
- [ ] Modules inutiles éteints dans `/admin/features`
- [ ] Comptes de test supprimés dans `/admin/users`
- [ ] `robots.txt` et `sitemap.xml` vérifiés dans un navigateur

## Vérifier après déploiement

```bash
curl -sI https://exemple.fr | head -20            # en-têtes de sécurité
curl -s  https://exemple.fr/robots.txt
curl -s  https://exemple.fr/sitemap.xml | head
curl -s  https://exemple.fr/api/public/features   # modules actifs
```

Puis connectez-vous à `/admin` et vérifiez `/admin/performance` : HTTPS, CSP, HSTS
doivent être au vert.

## En cas de problème

| Symptôme                                   | Cause probable                                            |
| ------------------------------------------ | --------------------------------------------------------- |
| `CMS_ADMIN_PASSWORD manquant`              | variable absente en production — c'est volontaire          |
| `DATABASE_URL manquant`                    | idem                                                       |
| Connexion admin impossible en HTTPS        | le proxy ne transmet pas `X-Forwarded-Proto`               |
| `dist/client manquant`                     | `npm run build` non exécuté                                |
| Déconnexions à chaque redéploiement        | `SESSION_SECRET` régénéré — fournissez-le explicitement    |
| `too many connections`                     | `PG_POOL_MAX` × instances trop élevé                       |
| Import de sauvegarde en erreur 413         | limite de corps du reverse proxy trop basse                |
