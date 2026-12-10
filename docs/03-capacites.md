# 03 — Capacités

> **Document généré** par `npm run docs:gen` depuis [`shared/capabilities.ts`](../shared/capabilities.ts).
> Ne le modifiez pas à la main : éditez le registre, puis régénérez.

Le socle distingue deux niveaux :

- le **noyau**, toujours actif, jamais désactivable ;
- les **modules**, que chaque projet allume ou éteint depuis `/admin/features`.

Au total : **10 capacités de noyau** et **17 modules**, 
répartis en 6 groupes fonctionnels.

## Synthèse

| Module | Clé | Groupe | Par défaut | Dépend de |
| --- | --- | --- | --- | --- |
| 📰 Blog / Actualités | `blog` | Contenu | éteint | — |
| 🗒️ Notes internes | `notes` | Contenu | activé | — |
| 📖 Glossaire | `glossary` | Contenu | éteint | — |
| 🕘 Historique de contenu | `revisions` | Contenu | activé | — |
| 🔍 SEO & découvrabilité | `seo` | Diffusion | activé | — |
| ↪️ Redirections | `redirects` | Diffusion | activé | — |
| 📣 Newsletter | `newsletter` | Diffusion | activé | — |
| 🛍️ Boutique en ligne | `shop` | Commerce | éteint | — |
| 📝 Devis | `quotes` | Commerce | éteint | — |
| 👤 Comptes clients | `accounts` | Relation | éteint | — |
| 🧾 Formulaires | `forms` | Relation | éteint | — |
| 📅 Agenda | `events` | Communauté | éteint | — |
| 🗓️ Planning | `planning` | Communauté | éteint | — |
| 💬 Forum | `forum` | Communauté | éteint | — |
| 🗨️ Commentaires | `comments` | Communauté | activé | `blog` |
| 👥 Équipe & rôles | `users` | Exploitation | éteint | — |
| 📋 Journal d’audit | `audit` | Exploitation | éteint | — |

## Le noyau

Présent dans **tout** projet dérivé, sans condition ni réglage.

### Contenu

#### 📄 Pages & page builder

Pages éditées au choix en texte riche ou en blocs (hero, colonnes, galerie, CTA, accordéon…), servies à la racine (/ma-page) avec rendu initial injecté dans le HTML. Chaque page porte son référencement propre, sa date de mise en ligne et passe par la corbeille avant suppression définitive.

| | |
| --- | --- |
| Administration | `/admin/pages` · `/admin/pages/new` · `/admin/pages/$id/edit` |
| API | `/api/admin/pages` · `/api/public/pages` |
| Tables | `pages` |

#### 🧭 Menus de navigation

Entrées de navigation ordonnables, pointant vers des pages CMS ou des URL externes.

| | |
| --- | --- |
| Administration | `/admin/menus` · `/admin/menus/new` · `/admin/menus/$id/edit` |
| API | `/api/admin/menus` · `/api/public/menus` |
| Tables | `menu_items` |

#### 🖼️ Médiathèque

Dépôt de fichiers (upload base64, 16 Mo max), sélecteur réutilisable dans tous les éditeurs, texte alternatif porté par le média lui-même. Servis avec CSP « sandbox » pour neutraliser SVG/HTML piégés.

| | |
| --- | --- |
| Administration | `/admin/media` |
| API | `/api/admin/media` |
| Tables | `media` |

#### ⌕ Recherche & palette

Recherche plein texte sur tout le contenu publié, exposée côté public (/recherche) et côté admin par la palette Ctrl+K.

| | |
| --- | --- |
| Administration | — |
| API | `/api/public/search` |
| Tables | — |

#### 🎨 Thème & marque

Palettes claire et sombre, typographie, arrondis, logo, favicon, CSS libre. Appliqué en variables CSS, modifiable sans redéploiement.

| | |
| --- | --- |
| Administration | `/admin/theme` |
| API | `/api/admin/theme` · `/api/public/theme` |
| Tables | `settings` |

### Diffusion

#### ✉️ E-mails transactionnels

Envoi SMTP, modèles réutilisables, journal des envois. Sans SMTP configuré, les messages sont journalisés sans être expédiés.

| | |
| --- | --- |
| Administration | `/admin/email` · `/admin/email-templates` |
| API | `/api/admin/email` |
| Tables | `email_logs` · `email_templates` |

### Exploitation

#### 🏠 Tableau de bord

Chiffres clés et activité récente, filtrés selon les modules actifs.

| | |
| --- | --- |
| Administration | `/admin` |
| API | `/api/admin/dashboard` |
| Tables | — |

#### 🔒 Contrôle d’accès du site

Deux verrous cumulables : site privé (mot de passe unique partagé) et espace membres (seul l’accueil reste public). Appliqués côté serveur avant toute lecture de contenu.

| | |
| --- | --- |
| Administration | `/admin/performance` |
| API | `/api/site-access` · `/api/admin/site` |
| Tables | `settings` |

#### 🛡️ Performance & sécurité

Cache mémoire des réponses publiques (TTL réglable, purge auto à l’écriture), en-têtes CSP/HSTS/X-Frame-Options, limitation de débit, sessions persistées en base.

| | |
| --- | --- |
| Administration | `/admin/performance` |
| API | `/api/admin/cache` · `/api/admin/security` |
| Tables | `sessions` |

#### 💾 Sauvegarde & export

Export ZIP complet (base + médias) et réimport dans une autre instance. Permet de dupliquer un site entier en deux commandes.

| | |
| --- | --- |
| Administration | `/admin/backup` |
| API | `/api/admin/backup` |
| Tables | — |

## Les modules

Chaque module s'active depuis `/admin/features`. **Éteint, il disparaît** du site
public, de l'API (réponse 404) et de la navigation d'administration — sans qu'aucune
donnée ne soit supprimée.

### Contenu

*Ce que l’on publie : pages, articles, médias, notes.*

#### 📰 Blog / Actualités — `blog`

Articles publics rédigés au page builder, classés par catégorie, avec article mis en avant, publication programmée, corbeille et flux RSS.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/blog` · `/blog/$slug` · `/blog/categorie/$cat` |
| Administration | `/admin/posts` · `/admin/posts/new` · `/admin/posts/$id/edit` |
| API | `/api/admin/posts` · `/api/public/posts` |
| Tables | `posts` |
| Profils l'activant | CMS éditorial, Boutique |

#### 🗒️ Notes internes — `notes`

Bloc-notes de l’équipe organisé en dossiers, avec épinglage, couleurs et archivage. Une note peut être insérée dans une page publique.

| | |
| --- | --- |
| État par défaut | **activé** |
| Routes publiques | — |
| Administration | `/admin/notes` |
| API | `/api/admin/notes` |
| Tables | `notes` · `note_folders` |
| Profils l'activant | Site vitrine, CMS éditorial, Application web privée |

#### 📖 Glossaire — `glossary`

Définitions infobulles injectées automatiquement dans le contenu publié. Alimenté par client/src/lib/glossary-data.ts.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | — |
| Administration | — |
| API | — |
| Tables | — |
| Profils l'activant | CMS éditorial |

#### 🕘 Historique de contenu — `revisions`

Instantané automatique à chaque enregistrement d’une page ou d’un article, avec comparaison et restauration en un clic. Rétention réglable.

| | |
| --- | --- |
| État par défaut | **activé** |
| Routes publiques | — |
| Administration | `/admin/revisions/$type/$id` |
| API | `/api/admin/revisions` |
| Tables | `revisions` |
| Profils l'activant | Minimal, Site vitrine, CMS éditorial, Boutique, Application web privée |

### Diffusion

*Comment le contenu sort du site : SEO, flux, e-mail, redirections.*

#### 🔍 SEO & découvrabilité — `seo`

sitemap.xml et robots.txt générés depuis le contenu publié, flux RSS, balises OpenGraph/Twitter. Titre, description, image de partage et « ne pas indexer » se règlent globalement puis, si besoin, page par page.

| | |
| --- | --- |
| État par défaut | **activé** |
| Routes publiques | `/sitemap.xml` · `/robots.txt` · `/feed.xml` |
| Administration | `/admin/seo` |
| API | `/api/admin/seo` |
| Tables | `settings` |
| Profils l'activant | Minimal, Site vitrine, CMS éditorial, Boutique |

#### ↪️ Redirections — `redirects`

Table de redirections 301/302 appliquée avant tout routage, avec compteur de passages. Indispensable pour migrer un site existant sans perdre son référencement.

| | |
| --- | --- |
| État par défaut | **activé** |
| Routes publiques | — |
| Administration | `/admin/redirects` |
| API | `/api/admin/redirects` |
| Tables | `redirects` |
| Profils l'activant | Minimal, Site vitrine, CMS éditorial, Boutique |

#### 📣 Newsletter — `newsletter`

Campagnes e-mail vers les contacts collectés (clients, comptes, répondants), avec historique d’envoi et compteurs.

| | |
| --- | --- |
| État par défaut | **activé** |
| Routes publiques | — |
| Administration | `/admin/newsletter` |
| API | `/api/admin/newsletter` |
| Tables | `campaigns` |
| Profils l'activant | CMS éditorial, Boutique |

### Commerce

*Vendre : catalogue, panier, commandes, devis.*

#### 🛍️ Boutique en ligne — `shop`

Catalogue avec variantes et stock, panier de session, coupons, frais de port, commandes, paiement Stripe ou hors-ligne, factures PDF.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/shop` · `/products/$slug` · `/cart` · `/checkout` · `/checkout/success` |
| Administration | `/admin/products` · `/admin/orders` · `/admin/coupons` · `/admin/shipping` |
| API | `/api/admin/products` · `/api/admin/orders` · `/api/cart` · `/api/checkout` · `/api/stripe` |
| Tables | `products` · `orders` · `order_items` · `coupons` · `shipping_methods` |
| Profils l'activant | Boutique |

#### 📝 Devis — `quotes`

Modèles de demande de devis publics avec champs chiffrés et total calculé, suivi du cycle de vie (nouveau → gagné/perdu).

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/devis/$slug` · `/devis/$slug/merci` |
| Administration | `/admin/quote-forms` · `/admin/quote-submissions` |
| API | `/api/admin/quote-forms` · `/api/public/quote-forms` |
| Tables | `quote_forms` · `quote_submissions` |
| Profils l'activant | Boutique |

### Relation

*Collecter et gérer les personnes : comptes, formulaires.*

#### 👤 Comptes clients — `accounts`

Inscription, connexion, espace personnel avec historique de commandes et coffre de fichiers privé (stocké hors des dossiers servis statiquement).

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/account` · `/account/login` · `/account/register` · `/account/cloud` |
| Administration | — |
| API | `/api/customer` |
| Tables | `customers` · `user_files` |
| Profils l'activant | Boutique, Application web privée |

#### 🧾 Formulaires — `forms`

Constructeur de formulaires (10 types de champs), page publique dédiée, réponses consultables et métriques agrégées par champ.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/f/$slug` |
| Administration | `/admin/forms` · `/admin/forms/new` · `/admin/forms/$id/edit` · `/admin/forms/$id/results` |
| API | `/api/admin/forms` · `/api/public/forms` |
| Tables | `forms` · `form_submissions` |
| Profils l'activant | Site vitrine, CMS éditorial, Boutique, Application web privée |

### Communauté

*Animer : forum, agenda, plannings, commentaires.*

#### 📅 Agenda — `events`

Événements datés avec lieu, visuel et page de détail, listés sur /agenda et insérables en bloc de page.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/agenda` · `/agenda/$slug` |
| Administration | `/admin/events` · `/admin/events/new` · `/admin/events/$id/edit` |
| API | `/api/admin/events` · `/api/public/events` |
| Tables | `events` |
| Profils l'activant | Site vitrine, CMS éditorial |

#### 🗓️ Planning — `planning`

Emplois du temps en grille jours × créneaux, cellules colorées et légende, publiables sur /planning ou intégrables dans une page.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/planning` |
| Administration | `/admin/plannings` · `/admin/plannings/new` · `/admin/plannings/$id/edit` |
| API | `/api/admin/plannings` · `/api/public/plannings` |
| Tables | `plannings` |
| Profils l'activant | Application web privée |

#### 💬 Forum — `forum`

Catégories, sujets et réponses, épinglage et verrouillage, modération depuis l’admin. Reste accessible même quand le site est en mode privé.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | `/forum` · `/forum/c/$cat` · `/forum/sujet/$slug` |
| Administration | `/admin/forum` |
| API | `/api/admin/forum` · `/api/public/forum` |
| Tables | `forum_categories` · `forum_topics` · `forum_replies` |
| Profils l'activant | aucun |

#### 🗨️ Commentaires — `comments`

Commentaires sous les articles, en fil de discussion (3 niveaux), en attente de modération par défaut. Éteint automatiquement si le blog est éteint.

| | |
| --- | --- |
| État par défaut | **activé** |
| Dépend de | `blog` — éteint automatiquement si absent |
| Routes publiques | — |
| Administration | `/admin/comments` |
| API | `/api/admin/comments` · `/api/public/comments` |
| Tables | `comments` |
| Profils l'activant | CMS éditorial, Boutique |

### Exploitation

*Tenir le site dans la durée : équipe, traçabilité, sauvegardes.*

#### 👥 Équipe & rôles — `users`

Plusieurs comptes d’administration avec rôles (propriétaire, administrateur, éditeur, auteur, lecteur) et permissions appliquées côté serveur.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | — |
| Administration | `/admin/users` |
| API | `/api/admin/users` |
| Tables | `admins` |
| Profils l'activant | CMS éditorial, Boutique, Application web privée |

#### 📋 Journal d’audit — `audit`

Enregistrement horodaté de toute écriture d’administration : qui, quoi, quand, depuis quelle adresse. Purge automatique au-delà de la rétention.

| | |
| --- | --- |
| État par défaut | éteint |
| Routes publiques | — |
| Administration | `/admin/audit` |
| API | `/api/admin/audit` |
| Tables | `audit_log` |
| Profils l'activant | CMS éditorial, Boutique, Application web privée |

## Dépendances entre modules

Un module dont une dépendance est éteinte est **éteint de fait**, quelle que soit
la valeur enregistrée. Cette clôture est appliquée par `resolveFlags()`, côté serveur
comme côté client : impossible d'obtenir un état incohérent.

- `comments` nécessite `blog`

## Profils

Un profil est un **preset de modules** : le point de départ d'un projet. Il se
déclare dans le manifeste, s'applique au scaffolding, et peut être rejoué depuis
`/admin/features`. Voir [04 — Profils & manifeste](04-profils-et-manifeste.md).

### Minimal — `minimal`

Le noyau nu : pages, menus, médias, thème, recherche. Pour une page unique ou un site de quelques pages.

**3 module(s)** : `revisions` · `seo` · `redirects`

### Site vitrine — `site`

Vitrine classique : pages, formulaires de contact, agenda, référencement soigné. Le défaut si vous hésitez.

**6 module(s)** : `notes` · `revisions` · `seo` · `redirects` · `forms` · `events`

### CMS éditorial — `cms`

Publication régulière à plusieurs : blog, commentaires modérés, newsletter, rôles d’équipe et traçabilité.

**12 module(s)** : `blog` · `notes` · `glossary` · `revisions` · `seo` · `redirects` · `newsletter` · `forms` · `events` · `comments` · `users` · `audit`

### Boutique — `boutique`

Vente en ligne : catalogue, panier, commandes, comptes clients, devis, plus le blog pour le contenu de marque.

**12 module(s)** : `blog` · `revisions` · `seo` · `redirects` · `newsletter` · `shop` · `quotes` · `accounts` · `forms` · `comments` · `users` · `audit`

### Application web privée — `webapp`

Outil interne ou espace client : accès réservé aux comptes, formulaires, plannings, aucune indexation.

**7 module(s)** : `notes` · `revisions` · `accounts` · `forms` · `planning` · `users` · `audit`

> Ce profil active l'**espace membres** : seul l'accueil reste public.

## Rôles et permissions

Les rôles sont appliqués **côté serveur** par `requirePermission()`. Le front se
contente de masquer ce que le serveur refuserait de toute façon.

| Rôle | Description |
| --- | --- |
| **Propriétaire** (`owner`) | Tous les droits, y compris la gestion des comptes et la restauration. Ne peut pas être rétrogradé s’il est le dernier propriétaire. |
| **Administrateur** (`admin`) | Tous les droits sauf la suppression du dernier propriétaire. |
| **Éditeur** (`editor`) | Contenu, médias, modération et contacts. Pas de réglages, ni de comptes, ni de système. |
| **Auteur** (`author`) | Rédige et modifie du contenu, sans le publier ni le supprimer. |
| **Lecteur** (`viewer`) | Consultation seule du back-office. Aucune écriture. |

| Permission | Propriétaire | Administrateur | Éditeur | Auteur | Lecteur |
| --- | --- | --- | --- | --- | --- |
| `content.read` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `content.write` | ✅ | ✅ | ✅ | ✅ | — |
| `content.publish` | ✅ | ✅ | ✅ | — | — |
| `content.delete` | ✅ | ✅ | ✅ | — | — |
| `media.manage` | ✅ | ✅ | ✅ | ✅ | — |
| `commerce.manage` | ✅ | ✅ | — | — | — |
| `community.moderate` | ✅ | ✅ | ✅ | — | — |
| `contacts.manage` | ✅ | ✅ | ✅ | — | — |
| `settings.manage` | ✅ | ✅ | — | — | — |
| `users.manage` | ✅ | ✅ | — | — | — |
| `system.manage` | ✅ | ✅ | — | — | — |

> Le module `users` doit être actif pour que les rôles s'appliquent. Éteint, le
> site est mono-compte et ce compte dispose de tous les droits — un projet à un seul
> administrateur n'a pas à subir un rôle hérité d'une configuration passée.

Un rôle **absent ou inconnu n'accorde rien**, pas même la lecture : une valeur
corrompue en base ferme l'accès au lieu de retomber sur un rôle par défaut.
