# 09 — Performance

## Ce qui rend le site rapide

| Mécanisme                       | Gain                                                     |
| ------------------------------- | -------------------------------------------------------- |
| Réglages en mémoire             | zéro requête SQL pour les middlewares transverses         |
| Cache des réponses publiques    | les lectures répétées ne touchent pas la base             |
| Rendu initial injecté           | la première page ne fait aucun appel API                  |
| Chargement paresseux des écrans | le visiteur ne télécharge pas le back-office              |
| Index PostgreSQL                | pas de parcours complet sur les colonnes filtrées         |
| Polices embarquées              | aucun aller-retour vers un CDN                            |

## Les réglages en mémoire

Détaillé dans [02 — Architecture](02-architecture.md#le-choix-structurant--caches-amorcés-lecture-synchrone).

En résumé : les tables `settings` et `redirects` sont chargées **une fois** au
démarrage, puis relues de façon synchrone par les middlewares qui s'exécutent sur
chaque requête. L'écriture met la base **et** le cache à jour dans la même
opération.

> Corollaire : une modification faite directement en SQL n'est pas vue tant que le
> serveur n'a pas redémarré.

## Le cache des réponses publiques

Réglé dans `/admin/performance`.

| Aspect         | Comportement                                                        |
| -------------- | ------------------------------------------------------------------- |
| Portée         | requêtes `GET` sur `/api/public/*` uniquement                        |
| Durée de vie   | réglable, 5 à 3600 s (défaut : 60 s)                                 |
| Validation     | ETag (FNV-1a) → `304 Not Modified` si le client a déjà la version    |
| Purge          | **automatique et totale** après toute écriture d'administration réussie |
| Confidentialité| monté **après** le verrou : une réponse verrouillée n'est jamais mise en cache |

La purge est volontairement totale plutôt que sélective : le contenu d'un site
change rarement, et une invalidation fine serait une source de bugs subtils
(« j'ai publié mais la page ne change pas ») pour un gain négligeable.

`/admin/performance` affiche entrées, taux de succès et taille approximative, avec
un bouton de purge manuelle.

### En multi-instance

Le cache vit **dans la mémoire du processus**. Avec plusieurs instances derrière
un répartiteur de charge, une écriture sur l'instance A ne vide pas le cache de
l'instance B : une page modifiée peut rester périmée jusqu'à l'expiration du TTL.

Trois options :

1. TTL court (10-30 s) — le plus simple, largement suffisant pour un site éditorial ;
2. une seule instance — le cas le plus courant ;
3. mettre le cache en commun (Redis) — non fourni, à ajouter si le besoin apparaît.

Les **sessions**, elles, sont en base : elles se partagent correctement entre
instances.

## La base de données

### Pool de connexions

`PG_POOL_MAX` (défaut : 10) borne les connexions par instance. À aligner sur ce
qu'autorise l'hébergeur : *instances × PG_POOL_MAX* ne doit pas dépasser
`max_connections`.

`statement_timeout` est fixé à 20 secondes : une requête plus longue est un bug,
pas une attente légitime, et libérer la connexion vaut mieux que vider le pool.

### Index

Posés automatiquement sur les colonnes filtrées, jointes et triées — voir
[05 — Modèle de données](05-modele-de-donnees.md#index).

### Recherche plein texte

Implémentée avec les outils natifs de PostgreSQL :

- `to_tsvector` avec pondération — titre `A`, extrait `B`, corps `D` ;
- `ts_rank` pour le classement ;
- `ts_headline` pour l'extrait surligné ;
- dernier mot traité comme **préfixe** (« comptab » trouve « comptabilité »),
  ce qui rend la recherche utilisable pendant la frappe ;
- configuration linguistique réglable par `PG_TEXT_SEARCH_CONFIG` (défaut :
  `french`, qui apporte racinisation et mots vides).

> **Différence notable avec l'ancienne implémentation SQLite** : il n'y a plus
> d'index de recherche à reconstruire. La requête interroge directement le contenu
> publié, donc les résultats ne peuvent jamais être périmés.

La requête est bornée à 60 résultats et 8 termes : une recherche pathologique ne
peut pas monopoliser la base.

## Le front

| Optimisation                | Détail                                                    |
| --------------------------- | --------------------------------------------------------- |
| Découpage par écran         | chaque page d'administration est un fragment séparé        |
| Assets hachés               | `Cache-Control: immutable`, 30 jours                       |
| HTML jamais mis en cache    | `no-cache` : un déploiement est visible immédiatement      |
| Préchargement à l'intention | `defaultPreload: 'intent'` — au survol d'un lien           |
| Polices locales             | `woff2`, sous-ensembles latin et latin étendu              |
| Uploads                     | `Cache-Control: 7 jours`                                   |

## Mesurer

`/admin/performance` donne l'état du cache et des protections.

Pour le reste, les outils habituels :

```bash
# Requêtes lentes (nécessite pg_stat_statements)
psql -c "SELECT mean_exec_time, calls, query FROM pg_stat_statements
         ORDER BY mean_exec_time DESC LIMIT 10;"

# Plan d'exécution d'une requête suspecte
psql -c "EXPLAIN ANALYZE SELECT …;"

# Taille des tables
psql -c "SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
         FROM pg_catalog.pg_statio_user_tables ORDER BY pg_total_relation_size(relid) DESC;"
```

## Ordres de grandeur

Sur une instance modeste (1 vCPU, 1 Go) avec PostgreSQL local :

| Situation                              | Attendu                          |
| -------------------------------------- | -------------------------------- |
| Page publique, cache chaud             | quelques millisecondes           |
| Page publique, cache froid             | une à deux requêtes SQL          |
| Écran d'administration                 | 1 à 3 requêtes SQL               |
| Recherche plein texte                  | dépend du volume ; les index trigrammes deviennent utiles au-delà de quelques milliers de pages |

Ce sont des ordres de grandeur, pas des garanties : mesurez sur votre contenu réel.

## Si le site ralentit

| Symptôme                          | Piste                                                          |
| --------------------------------- | -------------------------------------------------------------- |
| Toutes les pages sont lentes      | cache désactivé ? TTL à 5 s ? base distante et latente ?        |
| Seule la recherche est lente      | `pg_trgm` absent (voir l'avertissement au démarrage)            |
| Lenteur après une écriture        | normal : le cache a été purgé, il se remplit à nouveau          |
| Erreurs de connexion en charge    | `PG_POOL_MAX` × instances > `max_connections`                   |
| Mémoire qui croît                 | cache public volumineux (le voir dans `/admin/performance`)     |
