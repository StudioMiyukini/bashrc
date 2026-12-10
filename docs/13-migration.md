# 13 — Migration

## Reprendre un site existant

### 1. Choisir le profil

| Site actuel                          | Profil de départ |
| ------------------------------------ | ---------------- |
| Vitrine, quelques pages              | `site`           |
| Blog, publication régulière          | `cms`            |
| Boutique en ligne                    | `boutique`       |
| Espace client, outil interne         | `webapp`         |

```bash
node scripts/create-project.mjs mon-site --profile cms --name "Mon Site"
```

### 2. Reprendre le contenu

Il n'y a pas d'import WordPress automatique. Trois voies, selon le volume :

| Volume            | Méthode                                                          |
| ----------------- | ---------------------------------------------------------------- |
| < 30 pages        | recopie manuelle depuis `/admin/pages` — souvent le plus rapide   |
| 30 à 500          | script d'insertion via l'API d'administration                     |
| > 500             | insertion SQL directe, puis `VACUUM ANALYZE`                      |

Exemple d'import par l'API :

```bash
BASE=http://localhost:3461; JAR=/tmp/j.txt
curl -s -c $JAR -X POST $BASE/api/auth/login \
  -H 'Content-Type: application/json' -d '{"username":"admin","password":"…"}'

# pages.json = [{ "title": "...", "slug": "...", "content": "<p>…</p>" }, …]
node -e '
const pages = require("./pages.json");
(async () => {
  for (const p of pages) {
    const r = await fetch(process.env.BASE + "/api/admin/pages", {
      method: "POST",
      headers: { "Content-Type": "application/json", Cookie: process.env.COOKIE },
      body: JSON.stringify({ ...p, published: 1 }),
    });
    console.log(p.slug, r.status);
  }
})();
'
```

### 3. Préserver le référencement — l'étape à ne pas sauter

Les URL du site repris ne correspondront pas toutes aux nouvelles. Sans
redirections, le référencement acquis est perdu.

1. Récupérez la liste des URL indexées (Search Console, ancien `sitemap.xml`, logs
   du serveur) ;
2. déclarez-les dans `/admin/redirects` en **301** ;
3. vérifiez :

```bash
curl -s -o /dev/null -w '%{http_code} → %{redirect_url}\n' https://exemple.fr/ancienne-url
```

Le compteur de passages de `/admin/redirects` montre ensuite quelles règles servent
réellement.

### 4. Vérifier avant ouverture

- [ ] `PUBLIC_BASE_URL` sur le domaine réel
- [ ] indexation activée dans `/admin/seo`
- [ ] `sitemap.xml` contient les bonnes URL (`/admin/seo` en donne l'aperçu)
- [ ] redirections en place et testées
- [ ] modules inutiles éteints

## Depuis l'ancien template `site-cms` (SQLite)

`templates/site-cms` est la génération précédente du socle. CMS-MASTER en reprend
tout le code et y ajoute la couche de capacités, cinq modules, et **PostgreSQL à
la place de SQLite**.

### Ce qui change

| Sujet                | site-cms (SQLite)                  | CMS-MASTER (PostgreSQL)                       |
| -------------------- | ---------------------------------- | --------------------------------------------- |
| Base                 | fichier `cms.sqlite`               | serveur PostgreSQL ≥ 14                       |
| Accès aux données    | synchrone (`.get()`, `.all()`)     | asynchrone (`await`, `one()`)                 |
| Sessions             | table SQLite locale                | table PostgreSQL — partageable entre instances |
| Recherche            | index FTS5 à reconstruire          | `tsvector` natif, jamais périmé               |
| Sauvegarde           | copie du fichier `.sqlite` + zip PowerShell | vidage JSON + `tar.gz` en Node pur   |
| Portabilité          | zip dépendant de Windows           | fonctionne partout                            |
| Modules              | 8                                  | 17, avec dépendances et profils               |
| Rôles                | un seul administrateur             | 5 rôles, 11 permissions                       |

### Reprendre les données d'un site `site-cms`

Les deux socles n'ont pas le même moteur : il n'y a pas d'import direct. Le chemin
le plus sûr passe par un export intermédiaire.

1. **Extraire** depuis SQLite, table par table, en JSON :

```bash
# depuis l'ancien projet, avec sqlite3 installé
for t in pages menu_items posts media settings products orders; do
  sqlite3 -json cms.sqlite "SELECT * FROM $t;" > "/tmp/$t.json"
done
```

2. **Injecter** dans le nouveau site via l'API d'administration (voir plus haut),
   ou en SQL direct pour les gros volumes.

3. **Copier les médias** : `uploads/` se transpose tel quel.

4. **Recréer les comptes** : les hachages bcrypt sont compatibles, mais le plus
   simple reste `npm run admin:create`.

Points d'attention :

- les drapeaux 0/1 et les horodatages texte gardent **exactement** le même format :
  les valeurs se transposent sans conversion ;
- les identifiants peuvent être conservés ; pensez alors à recaler les séquences :

```sql
SELECT setval(pg_get_serial_sequence('pages','id'), COALESCE((SELECT MAX(id) FROM pages), 1));
```

  (`npm run import` le fait automatiquement pour ses propres archives.)

### Faut-il migrer un site existant ?

Pas nécessairement. `templates/site-cms` reste en place et fonctionne.

Migrez si vous voulez : plusieurs comptes d'administration, un journal d'audit, un
historique de contenu, un `sitemap.xml`/`robots.txt` générés, des redirections, ou
la capacité à faire tourner plusieurs instances du site.

**Les nouveaux projets, eux, partent de CMS-MASTER.**

## Changer de serveur PostgreSQL

L'archive du socle est le moyen le plus simple :

```bash
# ancienne machine
npm run export -- /tmp/site.tar.gz

# nouvelle machine (DATABASE_URL pointe sur la nouvelle base)
npm run import -- /tmp/site.tar.gz
```

L'archive étant un vidage logique, la version de PostgreSQL de départ et d'arrivée
peuvent différer.

Alternative classique si les deux serveurs sont de version compatible :

```bash
pg_dump  --no-owner --no-acl "$SOURCE_URL" > site.sql
psql "$CIBLE_URL" < site.sql
```

## Mettre à jour le socle sur un projet dérivé

Un projet dérivé est une **copie**, pas un lien : il ne reçoit pas
automatiquement les évolutions de CMS-MASTER.

Pour reporter une amélioration, copiez les fichiers concernés — typiquement
`shared/capabilities.ts`, un fichier de `server/lib/`, un routeur — puis :

```bash
npm run typecheck
npm test
```

Ne recopiez **jamais** `cms-master.config.json`, `.env.local` ni `package.json` :
ils sont propres au projet.

> Le socle ne supprime ni ne renomme jamais une colonne existante (voir
> [12 — Étendre le socle](12-etendre.md)) : une mise à jour partielle ne casse pas
> les données d'un projet dérivé.
