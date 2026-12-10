# 07 — Front & thème

## Pile

| Brique                | Rôle                                                      |
| --------------------- | --------------------------------------------------------- |
| React 18              | interface                                                 |
| TanStack Router       | routage typé, chargement paresseux par écran               |
| TanStack Query        | cache des données serveur, invalidation après écriture     |
| Vite 5                | développement et build                                     |

Une seule application sert **le site public et le back-office**. Les écrans sont
chargés à la demande (`lazyNamed`) : un visiteur ne télécharge jamais le code
d'administration.

## Organisation

```
client/src/
├── router.tsx        routes publiques + administration
├── main.tsx          amorçage, lecture du bloc __boot
├── api/
│   ├── client.ts     fetch + gestion d'erreurs (émet « cms:unauthorized » sur 401)
│   ├── hooks.ts      hooks d'administration
│   └── public.ts     hooks publics
├── layouts/
│   ├── PublicLayout  en-tête, menu, pied de page, verrou de confidentialité
│   └── AdminLayout   barre supérieure, navigation, palette, raccourcis
├── components/       page builder, sélecteur de médias, gardes…
├── pages/            écrans d'administration
└── pages/public/     écrans publics
```

## Rendu initial sans aller-retour

Le serveur injecte un bloc `__boot` dans le HTML : thème, modules actifs, état
d'accès, menus et — pour une page CMS — **son contenu**. Le premier affichage ne
déclenche donc aucun appel API.

Quand le site est verrouillé, `__boot` ne contient ni menus ni contenu : rien ne
fuit par le HTML, même en lisant la source.

## Le page builder

`/admin/pages/…/edit` propose deux modes d'édition :

- **texte riche** — pour du contenu simple ;
- **blocs** — composition visuelle, stockée dans `builder_json` et rendue en HTML
  dans `content`.

### Blocs disponibles

| Famille       | Blocs                                                                  |
| ------------- | ---------------------------------------------------------------------- |
| Structure     | en-tête (hero), titre, colonnes, espaceur, séparateur                  |
| Texte         | texte, liste à puces, citation, accordéon / FAQ, onglets               |
| Média         | image, galerie, carrousel, liseuse BD, vidéo YouTube                   |
| Action        | bouton, liens, réseaux sociaux, bandeau CTA                            |
| Données       | cartes, statistiques                                                    |
| Modules       | articles récents, agenda, planning, glossaire, note                     |
| Échappatoire  | HTML brut                                                               |

Les blocs liés à un module (agenda, planning, articles, glossaire, note) ne
rendent rien si le module est éteint : une page reste valide après extinction.

## Le panneau « Publication & référencement »

Partagé par l'éditeur de pages et celui d'articles
([`components/PublishPanel.tsx`](../client/src/components/PublishPanel.tsx)), il
regroupe ce qui gouverne la mise en ligne :

| Champ                  | Effet                                                           |
| ---------------------- | --------------------------------------------------------------- |
| Statut                 | publié ou brouillon                                              |
| Mise en ligne          | vide = immédiate ; une date future garde le contenu invisible     |
| Titre pour les moteurs | prime sur le titre de la page dans `<title>` et les partages      |
| Description            | prime sur le résumé ; compteur de caractères indicatif            |
| Image de partage       | choisie dans la médiathèque ; à défaut, l'image de repli du site  |
| Ne pas indexer         | retire du `sitemap.xml` et ajoute `noindex,nofollow`              |

Une pastille d'état (En ligne / Programmé / Brouillon) reflète la saisie en temps
réel, avant même l'enregistrement.

Le mutualiser garantit que pages et articles restent identiques quand un champ est
ajouté — l'écart entre les deux éditeurs est le défaut classique de ce type de CMS.

## Le thème

`/admin/theme` pilote l'apparence **sans redéploiement**. Les valeurs sont
appliquées en variables CSS sur `:root`.

| Réglage                | Détail                                                          |
| ---------------------- | --------------------------------------------------------------- |
| Palettes claire/sombre | 11 couleurs chacune : fonds, surfaces, bordures, textes, accents |
| Couleurs sémantiques   | succès, avertissement, danger, violet — partagées                |
| Typographie            | police de texte, police de titres, taille de base, graisse       |
| Forme                  | rayon d'arrondi global (0 à 28 px)                               |
| Marque                 | nom, logo, favicon                                               |
| Avancé                 | **CSS libre** (20 000 caractères), injecté en dernier            |

Huit presets d'accent sont fournis (Océan, Sakura, Émeraude, Violet, Ambre,
Rubis, Ardoise, Cyber) : ils règlent les accents clair et sombre d'un clic.

> Pour personnaliser le site public, utilisez le **CSS libre** plutôt que
> `styles.css` : il s'applique immédiatement, survit aux mises à jour du socle et
> se sauvegarde avec le reste du site.

### Polices

Les polices Inter, Syne et Space Mono sont **embarquées** (`client/public/fonts`)
et déclarées dans `fonts.css`. Aucun appel à un CDN externe : pas de dépendance
tierce, et la politique de sécurité de contenu reste stricte.

## Le back-office

| Élément                | Détail                                                       |
| ---------------------- | ------------------------------------------------------------ |
| Navigation             | groupée par domaine, **filtrée par les modules actifs**       |
| Palette de commandes   | `Ctrl/⌘ + K` — recherche et navigation                        |
| Raccourcis             | `?` liste · `t` thème clair/sombre · `[` plier la navigation · `g` puis une lettre pour naviguer |
| Fil d'Ariane           | reconstruit depuis la route courante                          |
| Notifications          | `useToast()`                                                  |
| Mobile                 | navigation en tiroir sous 900 px                              |

La navigation ne montre que ce qui existe : un module éteint retire son entrée, et
un groupe vidé de toutes ses entrées disparaît.

## Écrire un écran d'administration

```tsx
import { Pages } from '@/api/hooks';
import { useToast } from '@/lib/toast';

export function MonEcran() {
  const list = Pages.useList();
  const update = Pages.useUpdate();
  const { push } = useToast();

  if (list.isLoading) return <div className="loading">Chargement…</div>;

  return (
    <>
      <div className="topbar-row">
        <div><h1>Mon écran</h1><p>Ce qu'il fait.</p></div>
      </div>
      <div className="card">…</div>
    </>
  );
}
```

`makeResourceHooks()` (dans `api/hooks.ts`) fabrique les cinq hooks d'une
ressource CRUD et gère l'invalidation du cache après écriture.

### Masquer selon les droits

```tsx
const canManage = usePermission('settings.manage');
{canManage && <button className="btn" onClick={save}>Enregistrer</button>}
```

C'est du **confort d'interface**. La protection réelle est `requirePermission()`
côté serveur — ne comptez jamais sur le masquage.

### Masquer selon le module

```tsx
<FeatureGuard feature="shop"><Boutique /></FeatureGuard>
```

Là encore, la fermeture réelle est `requireFeature()` côté serveur (404).

## Classes utilitaires

Le socle fournit une petite feuille de style maison — pas de framework CSS.

| Classe                          | Usage                                  |
| ------------------------------- | -------------------------------------- |
| `.card`                         | bloc de contenu                        |
| `.topbar-row`                   | en-tête d'écran (titre + actions)      |
| `.btn`, `.btn-ghost`, `.secondary` | boutons                             |
| `.table`                        | tableau de données                     |
| `.form-row`, `.field`, `.row`   | formulaires                            |
| `.switch` + `.switch-slider`    | interrupteur                           |
| `.status-badge.active/.inactif` | pastille d'état                        |
| `.meta`, `.hint`                | texte secondaire                       |
| `.empty`, `.loading`            | états vides et chargement              |

Toutes s'appuient sur les variables CSS du thème : elles suivent automatiquement
les couleurs choisies dans `/admin/theme`.
