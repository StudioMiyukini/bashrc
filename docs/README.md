# Documentation CMS-MASTER

Socle unifié **site / CMS / application web** de la plateforme Miyukini.
Tout nouveau projet web part de ce template.

## Par où commencer

| Vous voulez…                                   | Lisez                                        |
| ---------------------------------------------- | -------------------------------------------- |
| démarrer un nouveau site en 5 minutes          | [01 — Démarrage](01-demarrage.md)            |
| comprendre comment c'est construit             | [02 — Architecture](02-architecture.md)      |
| savoir ce que le socle sait faire              | [03 — Capacités](03-capacites.md)            |
| choisir ce que votre projet active             | [04 — Profils & manifeste](04-profils-et-manifeste.md) |
| connaître les tables et les champs             | [05 — Modèle de données](05-modele-de-donnees.md) |
| appeler l'API                                  | [06 — API HTTP](06-api.md)                   |
| toucher au front, au thème, au page builder    | [07 — Front & thème](07-front-et-theme.md)   |
| comprendre les protections en place            | [08 — Sécurité & accès](08-securite.md)      |
| garder le site rapide                          | [09 — Performance](09-performance.md)        |
| mettre en production                           | [10 — Déploiement](10-deploiement.md)        |
| sauvegarder, restaurer, dupliquer              | [11 — Exploitation](11-exploitation.md)      |
| ajouter un module au socle                     | [12 — Étendre le socle](12-etendre.md)       |
| reprendre un site existant                     | [13 — Migration](13-migration.md)            |
| connaître les conventions et la suite          | [14 — Conventions & feuille de route](14-conventions.md) |

## En une page

CMS-MASTER fournit **ce qu'apporte WordPress** — pages, médias, menus, thème,
référencement, commentaires, rôles, sauvegarde — sur une base technique moderne :

```
React 18 + TanStack Router/Query   →  interface publique et back-office
Express 5 + TypeScript             →  API
Drizzle ORM + PostgreSQL           →  données
```

et il y ajoute ce qu'un site WordPress obtient d'habitude en empilant des
extensions : **boutique, devis, formulaires, agenda, plannings, forum, comptes
clients, newsletter, notes internes** — chacun étant un module que l'on **allume
ou éteint** selon le projet.

### Trois principes

1. **Le noyau est toujours là.** Pages, menus, médias, recherche, thème, e-mail,
   sauvegarde, contrôle d'accès : jamais de configuration à faire pour en disposer.

2. **Le reste est un interrupteur.** Un module éteint disparaît du site public,
   de l'API (404) et de la navigation d'administration — sans qu'une seule donnée
   ne soit supprimée. Le rallumer restitue tout.

3. **Un projet se déclare, il ne se bricole pas.** Le fichier
   `cms-master.config.json` dit ce qu'est le projet ; le scaffolder en dérive une
   application autonome. Voir [04 — Profils & manifeste](04-profils-et-manifeste.md).

### Le registre, source de vérité unique

Le fichier [`shared/capabilities.ts`](../shared/capabilities.ts) décrit **tout** ce
que le socle sait faire : noyau, modules, dépendances, profils, rôles et
permissions. La navigation d'administration, l'écran `/admin/features`, les gardes
serveur et cette documentation en découlent tous.

> Ajouter un module = ajouter une entrée dans ce registre, puis brancher ses routes.
> Aucune liste n'est dupliquée ailleurs. Voir [12 — Étendre le socle](12-etendre.md).
