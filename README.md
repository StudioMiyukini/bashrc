# bashrc — bashrc.miyukini.org

Le site du `.bashrc` TSSR, dérivé de **CMS-MASTER** (profil `minimal`).

```bash
curl -fsSL bashrc.miyukini.org | sudo bash && source ~/.bashrc
```

| | |
| --- | --- |
| Process | PM2 `bashrc` (`tsx server/index.ts`) + `bashrc-tunnel` — `ecosystem.config.cjs` (hors git) |
| Port | 3493, exposé par le tunnel dédié `/etc/cloudflared/bashrc-config.yml` |
| DNS | CNAME `bashrc` (zone miyukini.org) → `82801a17-ec06-491d-8e6d-afb91ac0f2a6.cfargotunnel.com`, proxifié |
| Base | PostgreSQL `cms_bashrc`, conteneur `bashrc-db` (`127.0.0.1:5493`, `npm run db:up`) |
| Secrets | `.env.local` (hors git) : `DATABASE_URL`, `SESSION_SECRET`, `CMS_ADMIN_PASSWORD` |
| Admin | https://bashrc.miyukini.org/admin — compte `admin` |

## Ce que ce projet ajoute au socle

Une seule greffe, `server/bashrc/index.ts` :

- sur `/`, `curl` / `wget` reçoivent `installer-bashrc.sh` ; un navigateur, la page d'accueil ;
- `/installer-bashrc.sh`, `/bashrc-couleurs.sh`, `/bandeau.sh`, `/aurevoir.sh`, `/SHA256SUMS`
  viennent de `fichiers/` (hors git), assemblé par `/srv/app/bashrc/construire.sh`,
  où vivent les sources du `.bashrc` et de ses thèmes ;
- `/bashrc-tssr` (ancienne adresse sur le site TSSR) redirige sur `/`.

## Le contenu

La page d'accueil est écrite par `scripts/page_accueil.py` (le texte, les tableaux,
la galerie des thèmes) et publiée par l'API avec ses styles (CSS personnalisé du
thème), le référencement et le menu :

```bash
npm run accueil -w @miyu/bashrc                                   # sur localhost:3493
BASE=https://bashrc.miyukini.org npm run accueil -w @miyu/bashrc
```

Une page par thème (`/theme-<nom>`, onze pages) et celle du jeu (`/plateforme`) sont écrites par `scripts/pages_themes.py` :
fiche, ce qui distingue le thème, réglages, et pour les personnages des répliques
**lues dans les sources** (`/srv/app/bashrc/<perso>/bandeau-<perso>.sh`) — après avoir
changé des répliques, relancer `npm run accueil` suffit. Un nouveau thème : une entrée
dans `THEMES`, une capture `client/public/captures/theme-<nom>.png`, et une ligne dans
la galerie et le tableau de `page_accueil.py`.

Le script est idempotent : on édite `page_accueil.py` ou `pages_themes.py`, on relance. Captures des
thèmes : `client/public/captures/` (après en avoir changé une, `npm run build`).

## Mettre à jour

| Ce qui change | Commande |
| --- | --- |
| un script du `.bashrc` (`/srv/app/bashrc`) | `bash /srv/app/bashrc/construire.sh` |
| le texte de la page | `npm run accueil -w @miyu/bashrc` |
| le code (`server/`, `client/`) | `npm run build -w @miyu/bashrc && pm2 restart bashrc` |
