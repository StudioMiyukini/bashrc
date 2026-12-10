# 04 — Profils & manifeste

C'est le chapitre qui répond à « comment adapter le socle à *ce* projet ».

## Trois façons de régler les modules

| Moyen                      | Quand                                    | Portée                       |
| -------------------------- | ---------------------------------------- | ---------------------------- |
| **Manifeste** (fichier)    | à la création du projet                  | pose l'état initial          |
| **Profil** (`/admin/features`) | pour repartir d'un preset            | réécrit tous les modules     |
| **Interrupteurs** (`/admin/features`) | au quotidien                  | un module à la fois          |

## Le manifeste — `cms-master.config.json`

Le manifeste déclare **ce qu'est le projet**. C'est le seul fichier à éditer pour
dériver un site du socle.

```json
{
  "identity": {
    "key": "mon-site",
    "name": "Mon Site",
    "tagline": "",
    "locale": "fr-FR"
  },
  "profile": "site",
  "modules": {},
  "branding": {
    "brandName": "Mon Site",
    "accent": "#2271b1",
    "accentDark": "#60a5fa"
  },
  "access": {
    "sitePrivate": false,
    "membersOnly": false
  },
  "runtime": {
    "port": 3461,
    "publicBaseUrl": "http://localhost:3461"
  }
}
```

| Champ                 | Rôle                                                                  |
| --------------------- | --------------------------------------------------------------------- |
| `identity`            | nom technique, nom affiché, accroche, langue                          |
| `profile`             | preset de modules appliqué (voir plus bas)                            |
| `modules`             | **surcharges explicites** du profil : `{ "forum": true }`              |
| `branding`            | nom de marque et couleurs d'accent (clair / sombre)                    |
| `access`              | site privé et/ou espace membres dès le premier démarrage               |
| `runtime`             | port et URL publique — documentaires, `.env.local` fait foi à l'exécution |

### Quand est-il appliqué ?

**Une seule fois**, à la première ouverture de la base. Ensuite, la source de
vérité devient l'administration.

C'est délibéré : un manifeste rejoué à chaque démarrage écraserait, à chaque
redéploiement, les réglages faits en production par les personnes qui utilisent
le site.

Un marqueur `manifest.applied` en base enregistre que l'opération a eu lieu.

### Le rejouer volontairement

```bash
npm run apply:manifest             # sans effet s'il a déjà été appliqué
npm run apply:manifest -- --force  # ÉCRASE les réglages actuels
```

> `--force` remplace les modules, la marque et les réglages d'accès par ceux du
> fichier. Le contenu (pages, articles, commandes…) n'est jamais touché.

### Ordre de résolution

```
profil  →  surcharges "modules"  →  clôture des dépendances
```

Exemple : profil `site` + `{"forum": true, "notes": false}` donne les modules du
profil `site`, plus le forum, moins les notes.

## Les profils

Un profil est un **preset de modules**. La liste à jour, avec le détail de ce que
chacun active, est dans [03 — Capacités](03-capacites.md#profils).

| Profil     | Pour quel projet                                                          |
| ---------- | ------------------------------------------------------------------------- |
| `minimal`  | une page ou quelques pages : le noyau nu                                   |
| `site`     | vitrine classique — pages, formulaires, agenda, référencement soigné       |
| `cms`      | publication régulière à plusieurs — blog, commentaires, newsletter, rôles  |
| `boutique` | vente en ligne — catalogue, panier, commandes, comptes clients, devis      |
| `webapp`   | outil interne ou espace client — accès réservé, aucune indexation          |

### Appliquer un profil sur un site existant

Depuis `/admin/features`, section **Profils**. L'opération **réécrit tous les
modules** : ceux du profil sont allumés, tous les autres éteints.

Aucune donnée n'est perdue — éteindre la boutique ne supprime pas les produits.

## Les interrupteurs

`/admin/features` liste le noyau (non désactivable) et les modules, groupés par
domaine. Chaque module indique ce qu'il ouvre comme routes publiques.

### Dépendances

Certains modules en supposent d'autres — les commentaires n'ont de sens qu'avec un
blog. Le socle applique une **clôture de dépendances** : un module dont une
dépendance est éteinte est éteint de fait, quelle que soit la valeur enregistrée.

- L'interrupteur d'un module dont la dépendance manque est **désactivé** dans
  l'interface, avec la mention « nécessite … ».
- Éteindre un module éteint ceux qui en dépendent, dans le même enregistrement.
- Cette règle est appliquée par `resolveFlags()`, **côté serveur comme côté
  client** : un état incohérent est impossible, même en appelant l'API directement.

### Ce que fait réellement l'extinction d'un module

| Couche                | Effet                                                             |
| --------------------- | ----------------------------------------------------------------- |
| Site public           | la page affiche « … n'est pas disponible » et renvoie à l'accueil  |
| API                   | `requireFeature()` répond **404** — pas 403 : la route n'existe pas |
| Navigation admin      | le groupe ou l'entrée disparaît de la barre latérale               |
| `sitemap.xml`         | les URL du module en sont retirées                                 |
| Base de données       | **rien** — aucune table n'est vidée                                |

Le 404 est volontaire : un 403 révélerait que la fonctionnalité existe mais est
fermée. Un module éteint doit être indiscernable d'un module absent.

## Adapter un projet dérivé — la marche à suivre

1. **Modules** — `/admin/features` : appliquez un profil, puis ajustez.
2. **Marque** — `/admin/theme` : nom, logo, favicon, palettes claire et sombre,
   typographie, arrondis, CSS libre.
3. **Référencement** — `/admin/seo` : description de repli, image de partage,
   suffixe de titre, indexation.
4. **Accès** — `/admin/performance` : site privé (mot de passe partagé) ou espace
   membres, cache, en-têtes de sécurité.
5. **Contenu** — `/admin/pages`, `/admin/menus`, `/admin/media`.
6. **Équipe** — `/admin/users` si le module `users` est actif.

Rien de tout cela ne demande de toucher au code.

## Ce qui reste du code projet

Le socle ne contient **aucun contenu métier**. Deux endroits peuvent malgré tout
demander une intervention dans un projet dérivé :

| Fichier                              | Quand y toucher                                  |
| ------------------------------------ | ------------------------------------------------ |
| `client/src/lib/glossary-data.ts`    | si le module `glossary` est actif : vos termes   |
| `client/src/styles.css`              | si le thème de l'administration ne suffit pas    |

Pour du CSS public, préférez le champ **CSS libre** de `/admin/theme` : il
s'applique sans redéploiement.
