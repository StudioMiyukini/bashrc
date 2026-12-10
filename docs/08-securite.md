# 08 — Sécurité & contrôle d'accès

Principe directeur : **toute protection est appliquée côté serveur**. Le front ne
fait que masquer ce que le serveur refuserait de toute façon.

## Les quatre couches

```
1. Verrou de confidentialité   le site est-il ouvert au public ?
2. Authentification            qui appelle ?
3. Modules                     cette fonctionnalité existe-t-elle ici ?
4. Permissions                 ce rôle a-t-il le droit ?
```

## 1. Verrou de confidentialité

Deux verrous **cumulables**, réglés dans `/admin/performance`.

### Site privé — mot de passe unique partagé

Le site entier est fermé derrière un mot de passe commun. Utile pour une
préproduction, un site en construction, un intranet léger.

- Appliqué par `siteGate` sur **toutes** les routes publiques, y compris
  `/api/cart` et `/api/checkout`.
  > Sans ce montage, un visiteur non déverrouillé pourrait encore remplir un
  > panier et passer commande : les identifiants de produits sont des entiers
  > devinables.
- Restent accessibles : le thème, la liste des modules (nécessaires à l'affichage
  de l'écran de déverrouillage) et **le forum**, volontairement laissé ouvert.
- Le mot de passe est stocké **haché avec bcrypt**, jamais exposé par l'API.
- Le socle **refuse d'activer** le mode privé si aucun mot de passe n'est défini —
  sinon le site deviendrait inaccessible à tous, y compris à son propriétaire.
- Le déverrouillage régénère la session (anti-fixation) en préservant le panier.
- Débit limité : 10 tentatives par quart d'heure.

### Espace membres

Seul l'accueil reste public ; tout le reste exige un compte client connecté
(module `accounts`).

Les routes strictement nécessaires à l'affichage de l'accueil restent ouvertes :
thème, modules, menus, page d'accueil, événements, plannings.

### Conséquences quand le site est verrouillé

| Effet                                                   |
| ------------------------------------------------------- |
| `/api/public/*` répond `403 { "error": "site_locked" }` ou `members_only` |
| Le HTML servi ne contient **ni menus ni contenu**        |
| Les métadonnées se limitent à la marque — aucun extrait  |
| `<meta name="robots" content="noindex,nofollow">`        |
| `robots.txt` renvoie `Disallow: /`                       |
| `sitemap.xml` et `feed.xml` répondent 404                |
| Les réponses verrouillées **ne sont pas mises en cache** |

## 2. Authentification

### Administration

- Mot de passe **bcrypt** (coût 10).
- Session en cookie `httpOnly`, `sameSite=lax`, `secure` en production, 8 heures.
- Sessions **persistées en base** (`sessions`) : elles survivent aux redéploiements
  et peuvent être partagées entre plusieurs instances.
- L'identifiant de session est **régénéré à la connexion** (anti-fixation).
- Débit limité : 10 tentatives par quart d'heure.
- Un compte **désactivé** reçoit exactement la même réponse qu'un compte
  inexistant, et bcrypt est exécuté dans tous les cas : impossible de deviner
  quels identifiants existent en comparant les messages ou les temps de réponse.

### Clients (module `accounts`)

Session distincte de celle de l'administration ; jamais de mélange de privilèges.

> **Point de sécurité important** : un paiement en tant qu'invité n'ouvre **jamais**
> de session sur un compte existant. Fournir l'adresse e-mail d'autrui ne prouve pas
> l'identité — sinon ce serait une prise de contrôle de compte. Une session n'est
> ouverte que pour un compte invité fraîchement créé, ou si le client était déjà
> authentifié sur ce compte.

## 3. Modules

`requireFeature('shop')` répond **404** si le module est éteint.

Volontairement 404 et non 403 : un 403 révélerait que la fonctionnalité existe
mais est fermée. Un module éteint doit être indiscernable d'un module absent.

## 4. Permissions

`requirePermission('users.manage')` répond **403** si le rôle ne suffit pas
(401 si personne n'est connecté).

Cinq rôles, onze permissions — voir
[03 — Capacités](03-capacites.md#rôles-et-permissions).

### Garde-fous sur les comptes

| Règle                                                              | Refus |
| ------------------------------------------------------------------ | ----- |
| On ne peut pas rétrograder ou désactiver le **dernier propriétaire actif** | 409 |
| On ne peut pas supprimer **son propre** compte                      | 409   |
| Mot de passe : 10 caractères minimum                                | 400   |
| Un rôle **absent ou inconnu n'accorde rien**, pas même la lecture   | 403   |
| `initDb()` garantit qu'il existe toujours au moins un propriétaire  | —     |

Modifier son propre rôle met la session à jour immédiatement, sans attendre une
reconnexion.

## En-têtes HTTP

Posés sur **toutes** les réponses par `securityHeaders`, réglables à chaud depuis
`/admin/performance`.

| En-tête                     | Valeur                                              |
| --------------------------- | --------------------------------------------------- |
| `X-Content-Type-Options`    | `nosniff`                                            |
| `X-Frame-Options`           | `DENY` ou `SAMEORIGIN` (réglable)                    |
| `Referrer-Policy`           | `strict-origin-when-cross-origin`                    |
| `X-DNS-Prefetch-Control`    | `off`                                                |
| `Strict-Transport-Security` | en production, si activé                             |
| `Content-Security-Policy`   | voir ci-dessous                                      |

### Politique de sécurité de contenu

```
default-src 'self'; base-uri 'self'; object-src 'none';
img-src 'self' data: blob: https:;
font-src 'self' data: https://fonts.gstatic.com;
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
script-src 'self'; connect-src 'self';
frame-src 'self' https://www.youtube-nocookie.com;
form-action 'self'
```

`script-src 'self'` sans `unsafe-inline` : **aucun script inline n'est autorisé**.
Le bloc `__boot` est un `<script type="application/json">`, donc une donnée, pas du
code exécutable.

`style-src` autorise `unsafe-inline` parce que le thème s'applique en variables CSS
inline — c'est le compromis assumé du thème modifiable sans redéploiement.

CSP et HSTS sont désactivables depuis l'administration : mal réglés, ils peuvent
rendre un site inutilisable, et il faut pouvoir revenir en arrière sans redéployer.

## Uploads

| Protection                                                                    |
| ----------------------------------------------------------------------------- |
| Servis avec `Content-Security-Policy: default-src 'none'; sandbox`             |
| `X-Content-Type-Options: nosniff`                                              |
| Nom de fichier régénéré côté serveur — jamais celui fourni par le client        |
| Limite de taille : 16 Mo (médias), 24 Mo (fichiers clients)                     |

La CSP « sandbox » neutralise un SVG ou un HTML piégé **même ouvert directement**
dans le navigateur : c'est la défense en profondeur contre le XSS stocké par
fichier téléversé.

Les fichiers privés des comptes clients sont écrits dans `CLOUD_DIR`, **hors** des
dossiers servis statiquement, et transitent par une route authentifiée.

## Injection SQL et traversée de chemin

- Toutes les requêtes passent par **Drizzle** (requêtes paramétrées) ou par
  `pool.query(texte, params)`. Aucune concaténation de valeur utilisateur en SQL.
- Les entrées sont validées par **Zod** avant d'atteindre la base.
- L'import d'archive vérifie que chaque fichier reste **sous** `uploads/` — une
  entrée forgée avec `../..` est ignorée.

## Secrets

| Secret                | Traitement                                                        |
| --------------------- | ----------------------------------------------------------------- |
| `SESSION_SECRET`      | fourni par l'environnement ; sinon **généré aléatoirement** et persisté dans `.session-secret` (mode `600`) |
| `CMS_ADMIN_PASSWORD`  | **obligatoire en production** — le serveur refuse de démarrer sans |
| Mot de passe du site  | haché bcrypt, jamais renvoyé par l'API                             |
| `DATABASE_URL`        | **obligatoire en production** — évite d'écrire dans la base de développement |

Il n'existe **aucun secret constant en dur** dans le code. Un secret faible ou par
défaut déclenche un avertissement au démarrage.

`.env.local`, `.session-secret` et `ecosystem.config.cjs` sont exclus de git.

## Journal d'audit

Le module `audit` enregistre chaque écriture d'administration réussie : qui, quel
verbe, quelle entité, quel statut, depuis quelle adresse.

Monté une seule fois sur `/api/admin`, il couvre les routes **présentes et
futures** : un module ajouté plus tard est tracé sans ligne de code supplémentaire.

L'écriture se fait après l'envoi de la réponse : une panne du journal ne peut pas
transformer une opération réussie en erreur.

## Ce que le socle ne fait pas

À savoir avant une mise en production exigeante :

- pas d'authentification à deux facteurs ;
- pas de journal des connexions échouées (seulement la limitation de débit) ;
- pas de rotation automatique des secrets ;
- le cache public est en mémoire du processus (voir
  [09 — Performance](09-performance.md) pour les implications en multi-instance).
