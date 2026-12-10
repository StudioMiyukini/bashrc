# -*- coding: utf-8 -*-
"""
Page d'accueil de bashrc.miyukini.org : le .bashrc TSSR (invite colorée + bandeau
d'état, ses onze thèmes) et ce dont il a besoin. Imprime en JSON le contenu de la
page et ses styles ; publier-accueil.ts les écrit dans le CMS (npm run accueil).

Captures : client/public/captures/theme-<thème>.png (une par thème, terminal 170 × 30).
"""
TITRE = 'Le .bashrc TSSR : bandeau d’état, thèmes et dépendances'
COURT = 'bashrc.miyukini.org'   # curl / wget → installer-bashrc.sh, navigateur → cette page
URL = f'https://{COURT}/installer-bashrc.sh'
TSSR = 'https://tssr.miyukini.com'

BLEU, VERT, AMBRE, VIOLET, ROUGE = '#3b82f6', '#16a34a', '#d97706', '#7c3aed', '#dc2626'


def cmd(t):
    return f'<div class="proc-cmd">{t}</div>'


def note(couleur, titre, *paras):
    return (f'<aside class="pb-note pb-note-{couleur}"><p class="pb-note-title">{titre}</p>'
            + ''.join(f'<p>{p}</p>' for p in paras) + '</aside>')


def etape(num, couleur, titre, sous, corps):
    return (f'<div class="step-banner" style="border-left-color:{couleur}">'
            f'<span class="step-num" style="background:{couleur}">{num}</span>'
            f'<span class="step-tt"><h3>{titre}</h3><span class="step-sub">{sous}</span></span></div>'
            f'<div class="step-rail" style="border-left-color:{couleur}">{corps}</div>')


def tab(entetes, lignes):
    h = ''.join(f'<th>{e}</th>' for e in entetes)
    corps = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in l) + '</tr>' for l in lignes)
    return f'<table class="lx-tab"><tr>{h}</tr>{corps}</table>'


DEPENDANCES = tab(
    ['Paquet (Debian)', 'Pourquoi le bandeau en a besoin'],
    [
        ['<code>bash</code> ≥ 5', 'le bandeau utilise <code>${PS1@P}</code>, <code>EPOCHREALTIME</code>, les tableaux associatifs'],
        ['<code>iproute2</code>', '<code>ip</code> : adresse IP, carte, passerelle, interfaces VPN'],
        ['<code>procps</code>', '<code>ps</code> : savoir si une commande occupe le terminal (pour ne jamais dessiner par-dessus)'],
        ['<code>iputils-ping</code>', '<code>ping</code> : tester 8.8.8.8 et google.fr (accès Internet, DNS)'],
        ['<code>curl</code>, <code>ca-certificates</code>', 'télécharger le bandeau et ses mises à jour en HTTPS'],
        ['<code>openssl</code>', 'jours restants avant l’expiration des certificats TLS (Let’s Encrypt, PKI de labo)'],
        ['<code>locales</code>', 'une locale <strong>UTF-8</strong> : sans elle, les cadres et symboles (═ ▀ ✠ ⚙ ◆ ✿ ✦ ✪) s’affichent en « ? »'],
        ['<code>tree</code>', 'pas pour le bandeau : l’arborescence des dossiers, pratique en TP'],
        ['<code>docker</code> <em>(facultatif)</em>', 'colonnes CONTENEURS et IMAGES ; le compte est ajouté au groupe <code>docker</code>'],
    ])

ALIAS = tab(
    ['Alias', 'Commande lancée'],
    [
        ['<code>l</code>', '<code>ls -al</code>'],
        ['<code>reseau</code>', '<code>sudo nano /etc/network/interfaces</code>'],
        ['<code>dns</code>', '<code>sudo nano /etc/resolv.conf</code>'],
        ['<code>hosts</code>', '<code>sudo nano /etc/hosts</code>'],
        ['<code>rnet</code>', '<code>sudo systemctl restart networking</code>'],
        ['<code>ipa</code>', '<code>ip -c a</code>'],
        ['<code>ports</code>', '<code>sudo ss -tulpn</code>'],
        ['<code>maj</code>', '<code>sudo apt update &amp;&amp; sudo apt upgrade</code>'],
        ['<code>majfull</code>', '<code>sudo apt update &amp;&amp; sudo apt full-upgrade</code>'],
        ['<code>logs</code>', '<code>sudo journalctl -f</code>'],
    ])

THEMES = tab(
    ['Thème', 'Où', 'Ce qui le distingue', 'Commande'],
    [
        ['<a href="/theme-maomao"><strong>Mao Mao</strong></a> <em>(par défaut)</em>', 'portrait en bas',
         'fond coloré selon l’humeur (normale, contente, agacée, en colère) ; jauge de <em>tolérance</em> ; carnet des dernières commandes',
         '<code>theme maomao</code>'],
        ['<a href="/theme-sakura"><strong>Sakura</strong></a>', 'portrait en bas',
         '50 expressions sur fond coloré ; clignement au repos ; décor rouge et or du sceau',
         '<code>theme sakura</code>'],
        ['<a href="/theme-tanya"><strong>Tanya</strong></a>', 'portrait en bas',
         'repos qui suit tes résultats ; répliques militaires ; décor vert-de-gris',
         '<code>theme tanya</code>'],
        ['<a href="/theme-revy"><strong>Revy</strong></a> <em>(Black Lagoon)</em>', 'portrait en bas',
         'te charrie ou t’insulte à chaque commande ; jauge de <em>munitions</em> ; livre de bord',
         '<code>theme revy</code>'],
        ['<a href="/theme-levi"><strong>Livaï</strong></a> <em>(L’Attaque des Titans)</em>', 'portrait en bas',
         'froid et laconique ; jauge de <em>propreté</em> ; rapport d’expédition',
         '<code>theme levi</code>'],
        ['<a href="/theme-goku"><strong>Sangoku</strong></a> <em>(Dragon Ball)</em>', 'portrait en bas',
         '<strong>évolue</strong> : enfant → adulte (3 réussites) → Super Saïyen (10) → SSJ3 (20) ; la jauge de <em>ki</em> montre la progression ; 2 erreurs de suite = forme précédente ; transformation <strong>plein écran</strong> ; salut de la main à la fermeture',
         '<code>theme sangoku</code>'],
        ['<a href="/theme-tssr"><strong>TSSR</strong></a>', 'bandeau en haut',
         'fiche du poste, journal, alias, processus gourmands ; un <strong>conseil</strong> selon le code d’erreur ; astuces d’administration',
         '<code>theme tssr</code>'],
        ['<a href="/theme-fighter"><strong>Bashrc Fighter</strong></a> <em>(beat them all)</em>', 'grand bandeau en bas',
         'chaque erreur fait entrer une <strong>Ombre</strong> qui frappe Sakura, chaque réussite en abat une (sudo : toutes) ; <code>combat</code> : la partie au clavier, par vagues',
         '<code>theme fighter</code>'],
        ['<a href="/theme-imperium"><strong>Imperium</strong></a>', 'bandeau en haut',
         'le Doomguy perd des PV à chaque erreur ; annonces <em>Unreal Tournament</em> ; <strong>tower defense</strong> contre les orks',
         '<code>theme imperium</code>'],
        ['<a href="/theme-mechanicus"><strong>Mechanicus</strong></a>', 'bandeau en haut',
         'un Tech-Prêtre encaisse les erreurs (annonces d’hérésie) et <strong>construit un objet impérial</strong>, une pièce par commande réussie',
         '<code>theme mechanicus</code>'],
        ['<a href="/theme-renard"><strong>Renard des neiges</strong></a>', '.bashrc à part',
         'son propre moteur : renard qui cligne, dort et attaque sur une erreur ; invite sur deux lignes ; fonctions <code>mkcd</code>, <code>extract</code>, <code>bak</code>, <code>up</code> ; réglages : <code>renard</code>',
         '<code>theme renard</code>'],
    ])

GALERIE = ('<div class="bt-gal" id="themes">' + ''.join(
    f'<a href="/theme-{t}"><figure><img src="/captures/theme-{t}.png" alt="Terminal avec le thème {n} du bandeau TSSR" loading="lazy">'
    f'<figcaption>{n} →</figcaption></figure></a>'
    for t, n in (('maomao', 'Mao Mao (par défaut)'), ('sakura', 'Sakura'), ('tanya', 'Tanya'),
                 ('revy', 'Revy (Black Lagoon)'), ('levi', 'Livaï (L’Attaque des Titans)'),
                 ('goku', 'Sangoku (Dragon Ball)'), ('tssr', 'TSSR'), ('imperium', 'Imperium'), ('mechanicus', 'Mechanicus'),
                 ('renard', 'Renard des neiges'), ('fighter', 'Bashrc Fighter (beat them all)'))) + '</div>')

REGLAGES = tab(
    ['Variable (dans ~/.bashrc, avant le bloc TSSR)', 'Effet'],
    [
        ['<code>BANDEAU_THEME=tssr</code>', 'thème imposé (prioritaire sur la commande <code>theme</code>) : maomao, sakura, tanya, revy, levi, goku, tssr, imperium, mechanicus, renard, fighter'],
        ['<code>BANDEAU_PORTRAIT=40</code>', 'taille maximale du portrait (thèmes à personnage) : 28 par défaut, 40, ou 0 pour le masquer'],
        ['<code>BANDEAU_REACTION=3000</code>', 'garder l’expression de la réaction ce temps (ms) avant l’animation de repos'],
        ['<code>BANDEAU_ADIEU=0</code>', 'Sangoku : pas d’animation d’au revoir à la fermeture du terminal'],
        ['<code>BANDEAU_COULEURS=256</code>', 'forcer 256 couleurs (ou <code>24</code> : couleurs 24 bits)'],
        ['<code>BANDEAU_HAUT=0</code>', 'pas de bandeau du haut (thèmes TSSR, Imperium, Mechanicus)'],
        ['<code>BANDEAU_SCENE=0</code>', 'Bashrc Fighter : pas de scène dans le bandeau du bas'],
        ['<code>BANDEAU_ALIAS=0</code>', 'ne définit pas les alias ci-dessus'],
        ['<code>BANDEAU_SAISIE=0</code>', 'pas de dégradé de couleur sur les commandes tapées'],
        ['<code>BANDEAU_LIVE=0</code>', 'pas de rafraîchissement en direct (ni animations, ni orks qui avancent)'],
        ['<code>BANDEAU_LIVE_S=8</code>', 'période du rafraîchissement du bandeau du bas, en secondes'],
        ['<code>BANDEAU_SAISIE_COULEURS="0,215,255 255,95,175"</code>', 'les deux couleurs (R,G,B) du dégradé de la saisie'],
        ['<code>BANDEAU_CERTS="/chemin/cert.pem"</code>', 'certificats TLS supplémentaires à surveiller'],
        ['<code>BANDEAU_LOGOUT=0</code>', 'Imperium : pas d’animation à la déconnexion (commissaire / Terminator)'],
    ])

CORPS = '\n'.join([
    '<section class="hero"><span class="pill">Procédure · Linux · Terminal</span>'
    f'<h1>{TITRE}</h1>'
    '<p>Notre <code>.bashrc</code> personnalisé, et rien d’autre : une invite colorée '
    '(<strong style="color:#16a34a">verte</strong> pour l’utilisateur, '
    '<strong style="color:#dc2626">rouge</strong> pour root) et un <strong>bandeau d’état</strong> '
    'fixe en bas du terminal (réseau, services, ressources, conteneurs), habillé par un '
    '<strong>thème</strong> au choix : un personnage animé qui réagit à tes commandes (Mao Mao, '
    'Sakura, Tanya, Revy, Livaï, Sangoku), un tableau de bord tourné vers l’IT (TSSR), ou un bandeau du haut façon '
    '<em>Warhammer 40k</em> (Imperium, Mechanicus), sans oublier le Renard des neiges et le beat them all de Bashrc Fighter. Une seule '
    'commande installe le tout avec ses '
    'dépendances ; <code>theme</code> change de thème à la volée.</p>'
    '</section>',

    GALERIE
    + '<p class="bt-leg">Le même terminal (170 × 30 caractères) avec chacun des onze thèmes : '
    'les commandes au milieu, l’état du système en bas, le personnage ou le bandeau du haut.</p>',

    note('gray', 'Et un jeu : Super Sakura',
         'La commande <code>plateforme</code> lance un jeu de plateformes façon Mario Bros dans le bas du '
         'terminal : trois niveaux (la plaine, les souterrains, le château de lave), des Ombres à écraser, '
         'des blocs « ? » à frapper. <a href="/plateforme">Les règles et les touches →</a>'
         '<a href="/plateforme"><img src="/captures/plateforme-1.png" alt="Super Sakura, le jeu de plateformes, '
         'niveau 1-1" loading="lazy" style="display:block;width:100%;height:auto;border-radius:8px;margin-top:10px"></a>'),

    etape(1, VERT, 'Installer en une ligne',
          'Sur la machine Debian / Ubuntu, avec un compte qui a sudo',
          cmd(f'curl -fsSL {COURT} | sudo bash && source ~/.bashrc')
          + '<p>Ou, si <code>curl</code> n’est pas encore installé :</p>'
          + cmd(f'wget -qO- {COURT} | sudo bash && source ~/.bashrc')
          + f'<p><code>{COURT}</code> est l’adresse courte : en ligne de commande elle donne le script '
          f'd’installation, dans un navigateur elle mène à cette page. L’adresse complète du script '
          f'reste <code>{URL}</code>.</p>'
          + '<p>Le <code>&amp;&amp; source ~/.bashrc</code> final recharge le terminal ouvert : '
          'rien d’autre à taper, l’invite et les bandeaux apparaissent tout de suite. (Le script, '
          'lancé par <code>| sudo bash</code>, est un processus à part : il ne peut pas recharger '
          'lui-même le terminal qui l’a lancé.)</p>'
          + note('gray', '🔎 Ce que fait le script, dans l’ordre',
                 '1. Vérifie que <code>bash</code> est en version 5 ou plus. '
                 '2. Ajoute le <strong>dépôt TSSR</strong> (signé) aux sources APT : clé dans '
                 '<code>/etc/apt/keyrings/miyukini.asc</code>, source dans '
                 '<code>/etc/apt/sources.list.d/miyukini.sources</code> (ou '
                 '<code>/etc/yum.repos.d/miyukini.repo</code> sous Fedora / Rocky). '
                 '3. Installe le paquet <strong><code>miyukini-bashrc</code></strong>, qui tire toutes '
                 'ses dépendances (tableau ci-dessous). '
                 '4. Active une locale <strong>UTF-8</strong> (<code>fr_FR.UTF-8</code>) si aucune ne l’est. '
                 '5. Ajoute le bloc TSSR à la fin des <code>.bashrc</code> de <strong>root</strong>, de '
                 '<strong>l’utilisateur</strong> qui a lancé <code>sudo</code> et de <code>/etc/skel</code> '
                 '(futurs comptes), et met cet utilisateur dans les groupes <code>systemd-journal</code> '
                 '(échecs SSH) et <code>docker</code> (s’il existe).',
                 'Il est <strong>idempotent</strong> : le relancer ne crée aucun doublon.')
          + note('green', '🔄 Mises à jour : par apt, comme n’importe quel paquet',
                 'Une fois installé, le bandeau se met à jour avec le reste du système :',
                 '<code>sudo apt update &amp;&amp; sudo apt upgrade</code> — ou l’alias '
                 '<code>maj</code>. Sous Fedora / Rocky : <code>sudo dnf upgrade</code>. '
                 'Les terminaux déjà ouverts rechargent la nouvelle version tout seuls au prompt suivant.')),

    etape(2, BLEU, 'Les dépendances',
          'Ce que le script installe, et pourquoi',
          DEPENDANCES
          + note('amber', '💻 Côté poste (MobaXterm, Windows Terminal, PuTTY…)',
                 'Prendre une <strong>police</strong> qui contient les symboles ▀ ▄ ✠ ⚙ ◆ ✿ ✦ ✪ '
                 '(DejaVu Sans Mono, Cascadia Mono, Consolas). Le <strong>portrait</strong> des thèmes à '
                 'personnage demande au moins <strong>24 lignes × 100 colonnes</strong> ; le '
                 '<strong>bandeau du haut</strong> (TSSR, Imperium, Mechanicus) au moins '
                 '<strong>29 lignes</strong> et environ 65 colonnes, sa colonne de droite environ 100. '
                 'En dessous, ils se masquent tout seuls. Le bandeau utilise les <strong>couleurs '
                 '24 bits</strong> (MobaXterm, Windows Terminal, PuTTY les gèrent, même en SSH) ; la '
                 'console Linux et quelques vieux terminaux passent automatiquement en 256 couleurs.')
          + note('gray', '⚙️ Options du script',
                 '<code>curl -fsSL … | sudo SANS_DEPOT=1 bash</code> : ne pas toucher aux sources APT/DNF '
                 '(bandeau téléchargé directement, vérifié par SHA-256 ; pas de mise à jour par apt). '
                 '<code>… | sudo LOCALE=en_US.UTF-8 bash</code> : autre locale UTF-8 à activer.')),

    etape(3, VIOLET, 'Les thèmes',
          'Un habillage au choix, changé à la volée',
          THEMES
          + '<p>Chaque thème a sa page, avec sa fiche, ses réglages et ses répliques : clique sur son nom '
          'ou sur sa capture.</p>'
          + '<p>Taper <code>theme</code> seul affiche le <strong>catalogue</strong> et demande un '
          'numéro ou un nom ; <code>theme tssr</code> (ou un alias : <code>it</code>, <code>40k</code>, '
          '<code>mech</code>, <code>mao</code>…) change directement. Le changement est immédiat (écran '
          'effacé, bandeau rechargé) et <strong>retenu</strong> pour les nouveaux terminaux.</p>'
          + cmd('theme              # catalogue et choix\ntheme tssr         # thème TSSR\n'
                'portrait 40        # portrait plus grand (thèmes à personnage)\nportrait 0         # sans portrait')
          + note('gray', '🎭 Commun aux thèmes à personnage (Mao Mao, Sakura, Tanya, Revy, Livaï, Sangoku)',
                 'Réplique adaptée à chaque commande (introuvable, permission refusée, série d’erreurs…), '
                 'bouche qui bouge pendant que le texte s’écrit, puis <strong>repos animé</strong> selon '
                 'l’humeur. Le personnage s’endort après 3 min sans commande (ou jauge à 0).',
                 'Taille : <code>portrait 28</code> (par défaut, bandeau de 16 lignes) ou '
                 '<code>portrait 40</code> (22 lignes, terminal de 40 lignes au moins).')),

    etape(4, VIOLET, 'Ce que tu vois',
          'Bandeau du bas, bandeau du haut, saisie',
          '<p><strong>En bas, avec tous les thèmes</strong> : dossier courant et résultat de la '
          'dernière commande ; IP, carte, passerelle, DNS, domaine ; état des services (DNS, DHCP, '
          'SSH, pare-feu, web) ; charge, mémoire, disque, accès Internet ; conteneurs Docker (les 4 '
          'plus gourmands) et images ; ligne SYSTÈME (mises à jour, redémarrage requis, échecs SSH, '
          'sauvegarde, NTP, certificats, VPN).</p>'
          '<p><strong>Thème TSSR, en haut</strong> : à gauche la fiche du poste (hôte, OS, noyau, '
          'uptime, session, accès SSH ou local, charge, réussites / échecs de la session, dernière '
          'erreur) ; au milieu ton nom en grand, le <strong>journal</strong> des 5 dernières '
          'commandes et les <strong>alias</strong> ; à droite les processus qui consomment le plus. '
          'Sur la bordure, un conseil après chaque erreur — par exemple, pour une commande '
          'introuvable : <code>type</code>, <code>apt search</code>.</p>'
          '<p><strong>Thèmes Imperium et Mechanicus, en haut</strong> : à gauche un avatar qui perd '
          'des PV à chaque commande ratée (Doomguy, ou Tech-Prêtre) avec des annonces (First Blood, '
          'Killing Spree… ou Première hérésie, Exterminatus…) ; au milieu le journal et les alias ; '
          'à droite, un garde impérial défend sa barricade contre les orks (Imperium), ou un '
          'Tech-Prêtre construit un objet impérial pièce par pièce (Mechanicus).</p>'
          '<p><strong>La saisie</strong> : chaque commande tapée est redessinée en dégradé '
          'cyan → rose, pour la distinguer d’un coup d’œil de ce qu’elle affiche.</p>'
          '<p><strong>En root</strong>, chaque thème a sa variante : décor rouge pour les personnages '
          'et TSSR, casque de Blood Angel et défense plus rapide en Imperium, Archmagos aux optiques '
          'rouges en Mechanicus, cyber-renard pour le Renard des neiges.</p>'
          '<p><strong>À la déconnexion</strong>, seuls deux thèmes ont une animation : <strong>Imperium</strong> '
          '(<code>exit</code> d’une session SSH, de <code>sudo -i</code> ou <code>su -</code>) — un commissaire '
          'impérial salue, un capitaine Terminator Blood Angel en root, puis l’écran brûle '
          '(<code>BANDEAU_LOGOUT=0</code> la coupe) ; <strong>Sangoku</strong> — il te salue de la main à '
          'chaque fermeture de terminal (<code>BANDEAU_ADIEU=0</code> la coupe).</p>'),

    etape(5, AMBRE, 'Les alias',
          'Raccourcis définis par le bloc TSSR',
          ALIAS
          + '<p>Dans le bandeau, <code>#</code> signale une commande lancée avec <code>sudo</code> '
          '(comme l’invite de root), <code>$</code> une commande d’utilisateur simple.</p>'),

    etape(6, BLEU, 'Régler ou couper une partie',
          'Variables d’environnement',
          REGLAGES
          + cmd('nano ~/.bashrc      # ajouter par ex. BANDEAU_THEME=tssr juste AVANT « # >>> TSSR prompt couleurs >>> »')
          + '<p>Les commandes <code>theme</code> et <code>portrait</code> retiennent leur choix dans '
          '<code>~/.config/bandeau/</code> ; une variable posée dans le <code>.bashrc</code> reste prioritaire.</p>'),

    etape(7, ROUGE, 'Désinstaller',
          'Revenir au .bashrc d’origine',
          '<p>Supprimer le paquet <strong>et</strong> les blocs TSSR des <code>.bashrc</code> et '
          '<code>.bash_logout</code> (root, <code>/etc/skel</code> et les comptes de '
          '<code>/home</code>) :</p>'
          + cmd('sudo apt purge miyukini-bashrc')
          + '<p>Avec <code>apt remove</code> (sans purge), le bloc reste dans les <code>.bashrc</code> '
          'mais ne charge plus rien. Pour ne plus recevoir de mises à jour du dépôt TSSR :</p>'
          + cmd('sudo rm /etc/apt/sources.list.d/miyukini.sources /etc/apt/keyrings/miyukini.asc')
          + '<p>Ouvrir un nouveau terminal : invite et bandeaux ont disparu. Les dépendances '
          '(curl, tree…) restent, elles sont utiles ailleurs (<code>sudo apt autoremove</code> '
          'pour les retirer).</p>'),

    note('green', '🏁 À retenir',
         'Le <code>.bashrc</code> est lu à chaque ouverture d’un terminal bash : c’est là qu’on pose '
         'l’invite (<code>PS1</code>), les alias, et ici le bandeau et son thème. <strong>Une commande</strong> '
         'installe le tout et ajoute le dépôt TSSR : '
         f'<code>curl -fsSL {COURT} | sudo bash &amp;&amp; source ~/.bashrc</code>. '
         'Ensuite, <code>apt upgrade</code> le garde à jour.'),

    note('gray', '🔗 À rapprocher',
         f'Sur le site TSSR : <a href="{TSSR}/pages/procedure-bashrc-couleurs">Prompt coloré + tree (version simple)</a> · '
         f'<a href="{TSSR}/outil-boite-debian">La boîte à outils Debian (miyukini-toolbox)</a> · '
         f'<a href="{TSSR}/linux-commandes-base">Les commandes Linux de base</a> · <a href="{TSSR}/linux-bash">Scripts Bash</a>.'),
])


DESCRIPTION = ('Notre .bashrc personnalisé et ses dépendances, en une commande : invite verte / rouge, '
               'bandeau d’état en bas du terminal (réseau, services, ressources, Docker) et onze thèmes '
               'au choix — personnages animés (Mao Mao, Sakura, Tanya, Revy, Livaï, Sangoku), tableau de bord IT (TSSR), '
               'Warhammer 40k (Imperium, Mechanicus), Renard des neiges, beat them all (Bashrc Fighter). Mis à jour ensuite par apt.')

# Styles des composants de la page, posés dans le CSS personnalisé du thème du CMS
# (variables --border, --surface-2… du thème : la page suit le mode clair / sombre).
CSS = '''
.bx code{font-family:ui-monospace,'Cascadia Mono','DejaVu Sans Mono',Consolas,monospace;font-size:.88em;
background:var(--surface-3);border:1px solid var(--border);border-radius:5px;padding:1px 5px}
.bx .hero{padding:34px 0 10px}
.bx .hero .pill{display:inline-block;font-size:12px;font-weight:600;color:var(--accent);border:1px solid var(--border);
background:var(--surface-2);border-radius:999px;padding:2px 12px}
.bx .hero h1{font-size:clamp(26px,4.4vw,40px);line-height:1.15;margin:14px 0 12px}
.bx .hero p{color:var(--text);max-width:820px}
.bx .une-ligne,.bx .proc-cmd{font-family:ui-monospace,'Cascadia Mono',Consolas,monospace;background:#05080c;color:#d8e1ea;
border:1px solid var(--border);overflow-x:auto}
.bx .une-ligne{margin:18px 0 6px;font-size:15px;border-radius:10px;padding:14px 16px;white-space:nowrap}
.bx .une-ligne .p{color:#16a34a;user-select:none}
.bx .proc-cmd{border-radius:8px;padding:10px 12px;margin:8px 0;white-space:pre-wrap;font-size:12.5px;line-height:1.55}
.bx .proc-cmd code,.bx .une-ligne code{background:none;border:0;color:inherit}
.bx .step-banner{display:flex;align-items:center;gap:14px;margin:32px 0 12px;padding:13px 16px;border:1px solid var(--border);
border-left-width:6px;border-radius:12px;background:var(--surface-2)}
.bx .step-num{flex:0 0 auto;width:36px;height:36px;border-radius:10px;display:grid;place-items:center;
font-weight:700;color:#fff;font-size:16px;line-height:1}
.bx .step-tt{display:flex;flex-direction:column;gap:2px;min-width:0}
.bx .step-banner h3{margin:0;font-size:17px;line-height:1.25}
.bx .step-sub{font-size:12.5px;color:var(--text-muted);font-weight:400}
.bx .step-rail{border-left:4px solid var(--border);padding:2px 0 2px 16px;margin:0 0 10px 4px}
.bx .step-rail>*:first-child{margin-top:6px}
.bx .pb-note p{margin:6px 0}
.bx .pb-note-green{border-left-color:#16a34a}.bx .pb-note-amber{border-left-color:#d97706}
.bx .pb-note-red{border-left-color:#dc2626}.bx .pb-note-gray{border-left-color:#64748b}
.bx .lx-tab{border-collapse:collapse;width:100%;margin:10px 0}
.bx .lx-tab td,.bx .lx-tab th{padding:6px 9px;border:1px solid var(--border);text-align:left;font-size:12.5px;vertical-align:top}
.bx .lx-tab th{color:var(--text-muted);background:var(--surface-2)}
.bx .bt-leg,.bx .bx-fichiers{font-size:12px;color:var(--text-muted);margin:0 0 14px}
.bx .bt-gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:12px 0}
.bx .bt-gal figure{margin:0}.bx .bt-gal img{display:block;width:100%;height:auto;border:1px solid var(--border);border-radius:8px}
.bx .bt-gal figcaption{font-size:12px;color:var(--text-muted);margin-top:4px}
@media (max-width:760px){.bx .bt-gal{grid-template-columns:1fr}}
@media (max-width:640px){.bx .lx-tab{display:block;overflow-x:auto}}
'''

UNE_LIGNE = (f'<div class="une-ligne"><span class="p">$ </span>curl -fsSL {COURT} | sudo bash '
             '&amp;&amp; source ~/.bashrc</div>')

FICHIERS = ('<p class="bx-fichiers">Fichiers servis par ce site : '
            '<a href="/installer-bashrc.sh">installer-bashrc.sh</a> · <a href="/bashrc-couleurs.sh">bashrc-couleurs.sh</a> · '
            '<a href="/bandeau.sh">bandeau.sh</a> · <a href="/aurevoir.sh">aurevoir.sh</a> · '
            f'<a href="/SHA256SUMS">SHA256SUMS</a>. Paquet <code>miyukini-bashrc</code> (.deb / .rpm) dans le '
            f'dépôt de <a href="{TSSR}">tssr.miyukini.com</a>.</p>')

CONTENU = ('<div class="bx">' + CORPS.replace('</section>', UNE_LIGNE + '</section>', 1)
           + FICHIERS + '</div>')

if __name__ == '__main__':
    # Lu par publier-accueil.ts, qui écrit la page et le CSS dans la base du CMS.
    import json
    print(json.dumps({'titre': TITRE, 'description': DESCRIPTION, 'html': CONTENU, 'css': CSS.strip()},
                     ensure_ascii=False))
