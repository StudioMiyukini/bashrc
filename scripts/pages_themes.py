# -*- coding: utf-8 -*-
"""
Une page par thème du bandeau (/theme-<nom>) : capture, fiche (où il s'affiche, jauge,
carnet, couleurs, root, déconnexion), ce qui le distingue, réglages propres et, pour
les personnages, des répliques lues dans les sources du .bashrc (/srv/app/bashrc) :
la page suit le code. Imprime la liste des pages en JSON ; publier-accueil.ts les
écrit dans le CMS (npm run accueil).
"""
import json
import os
import re
from pathlib import Path

from page_accueil import TSSR, cmd, note, tab

SOURCES = Path(os.environ.get('BASHRC_SRC') or Path(__file__).resolve().parents[3] / 'bashrc')

PORTRAIT = 'Portrait en bas'
HAUT = 'Bandeau du haut'

# Ordre du catalogue de la commande « theme » (tssr/bandeau-debut.sh, _band_themes).
THEMES = [
    {
        'nom': 'maomao', 'titre': 'Mao Mao', 'origine': 'Les Carnets de l’apothicaire',
        'accroche': 'L’apothicaire du Pavillon de Jade, thème par défaut : un portrait pixel art sur un fond '
                    'qui suit son humeur, et des répliques façon visual novel.',
        'alias': 'mao', 'type': PORTRAIT, 'fichier': 'maomao/bandeau-maomao.sh', 'prefixe': '_mm_', 'suffixe': '_maomao',
        'fiche': [
            ('Bandeau', '« ✿ PAVILLON DE JADE · ÉTAT DU SYSTÈME ✿ »'),
            ('Jauge', '<strong>Tolérance</strong> : baisse à chaque erreur, remonte avec les réussites'),
            ('Carnet', '« CARNET » : les dernières commandes, à côté du portrait'),
            ('Portrait', '28 × 28 par défaut, 40 × 40 avec <code>portrait 40</code> ; 40 expressions'),
            ('Couleurs', 'lavande (le ruban), jade (les cheveux), ivoire ; emblème ✿'),
            ('En root', 'cadre cramoisi, titres rose vif'),
        ],
        'texte': [
            'Mao Mao réagit à <strong>chaque commande</strong> : une réplique adaptée au résultat (réussite, '
            'commande introuvable, permission refusée, autre échec), qui s’écrit lettre par lettre pendant que '
            'sa bouche bouge. Puis elle passe au <strong>repos animé</strong>, selon son humeur du moment : '
            'normale, contente, agacée ou en colère.',
            'Le <strong>fond du portrait</strong> change de couleur avec la famille de l’émotion : on sait d’un '
            'coup d’œil si la dernière commande s’est bien passée. Après cinq erreurs d’affilée, elle '
            'abandonne ; quand la tolérance tombe à zéro, ou après 3 minutes sans commande, elle s’endort.',
        ],
    },
    {
        'nom': 'sakura', 'titre': 'Sakura Kinomoto', 'origine': 'Card Captor Sakura',
        'accroche': 'La chasseuse de cartes : portrait animé qui cligne des yeux au repos, 50 expressions sur '
                    'fond coloré et la décoration rouge et or du sceau de Clow.',
        'alias': 'cardcaptor sk', 'type': PORTRAIT, 'fichier': 'sakura/bandeau-sakura.sh', 'prefixe': '_sk_',
        'fiche': [
            ('Bandeau', '« ✦ SCEAU DE CLOW · ÉTAT DU SYSTÈME ✦ »'),
            ('Jauge', '<strong>Magie</strong> : à zéro, elle s’endort'),
            ('Carnet', '« CARNET DE CLOW »'),
            ('Portrait', '28 × 28 ou 40 × 40 ; 50 expressions'),
            ('Couleurs', 'rouge ruban et or du sceau ; emblème ✦'),
            ('En root', 'décor rouge'),
        ],
        'texte': [
            'Sakura a son propre <strong>animateur</strong> : un petit processus par terminal, qui ne dessine '
            'qu’au prompt et seulement les lignes qui changent. Quand elle parle, sa bouche bouge et la '
            'réplique s’écrit ; au repos, elle <strong>cligne des yeux</strong>.',
            'Avec <code>BANDEAU_REACTION</code> (en millisecondes), l’expression de la réaction reste affichée '
            'ce temps-là avant le repos. Elle s’endort à 0 de magie, ou après 160 secondes sans commande.',
        ],
    },
    {
        'nom': 'tanya', 'titre': 'Tanya Degurechaff', 'origine': 'Saga of Tanya the Evil',
        'accroche': 'Le major du 203e bataillon de mages : son repos suit tes résultats, et chaque erreur '
                    'appelle un rappel au règlement.',
        'alias': 'youjo degurechaff', 'type': PORTRAIT, 'fichier': 'tanya/bandeau-tanya.sh', 'prefixe': '_ty_',
        'fiche': [
            ('Bandeau', '« ✪ 203e BATAILLON DE MAGES · ÉTAT DU SYSTÈME ✪ »'),
            ('Jauge', '<strong>Patience</strong>'),
            ('Carnet', '« RAPPORT DE MISSION »'),
            ('Portrait', '28 × 28 seulement ; 45 expressions'),
            ('Couleurs', 'vert-de-gris et or ; emblème ✪'),
            ('En root', 'décor rouge'),
        ],
        'texte': [
            'Après avoir parlé, Tanya choisit son <strong>repos selon le résultat</strong> de la dernière '
            'commande : neutre (avec clignements et micro-mouvements en alternance), contente, agacée ou en '
            'colère. Le ton est militaire : rapports d’incident, chaîne de commandement, mutation sur le Rhin '
            'au bout de cinq échecs.',
        ],
    },
    {
        'nom': 'revy', 'titre': 'Revy', 'origine': 'Black Lagoon',
        'accroche': '« Two Hands », de la Lagoon Company : elle passe son temps à te charrier ou à t’insulter. '
                    'À éviter en démonstration devant un jury.',
        'alias': 'levy black-lagoon two-hands', 'type': PORTRAIT, 'fichier': 'revy/bandeau-revy.sh', 'prefixe': '_rv_',
        'fiche': [
            ('Bandeau', '« ♠ LAGOON COMPANY · ÉTAT DU SYSTÈME ♠ »'),
            ('Jauge', '<strong>Munitions</strong>'),
            ('Carnet', '« LIVRE DE BORD »'),
            ('Portrait', '28 × 28 ou 40 × 40'),
            ('Couleurs', 'rouge sombre et ambre du rhum ; emblème ♠'),
            ('En root', 'décor rouge'),
        ],
        'texte': [
            'Revy parle et se repose selon son humeur : <strong>blasée</strong>, <strong>hilare</strong>, '
            '<strong>moqueuse</strong> ou <strong>furax</strong>. Même une réussite lui arrache au mieux un '
            'compliment de travers. Le langage est fleuri : c’est le thème le moins sage du catalogue.',
        ],
    },
    {
        'nom': 'levi', 'titre': 'Livaï', 'origine': 'L’Attaque des Titans',
        'accroche': 'Le caporal-chef du Bataillon d’exploration : froid, laconique, et obsédé par la propreté '
                    '— de ton terminal aussi.',
        'alias': 'livai ackerman snk aot', 'type': PORTRAIT, 'fichier': 'levi/bandeau-levi.sh', 'prefixe': '_lv_',
        'fiche': [
            ('Bandeau', '« ❖ BATAILLON D’EXPLORATION · ÉTAT DU SYSTÈME ❖ »'),
            ('Jauge', '<strong>Propreté</strong>'),
            ('Carnet', '« RAPPORT D’EXPÉDITION »'),
            ('Portrait', '28 × 28 ou 40 × 40'),
            ('Couleurs', 'vert et bleu clair du Bataillon ; emblème ❖'),
            ('En root', 'décor rouge'),
        ],
        'texte': [
            'Livaï ne félicite pas : une réussite vaut un « Fait. Au suivant. ». Une erreur, c’est du désordre '
            'à nettoyer. Parole et repos suivent son humeur : impassible, satisfait, agacé, irrité.',
        ],
    },
    {
        'nom': 'goku', 'titre': 'Sangoku', 'origine': 'Dragon Ball',
        'accroche': 'Le seul personnage qui <strong>évolue</strong> : enfant au départ, il se transforme à '
                    'force de commandes réussies, jusqu’au Super Saïyen 3.',
        'alias': 'sangoku dbz dragonball kakarot', 'type': PORTRAIT, 'fichier': 'goku/bandeau-goku.sh', 'prefixe': '_gk_',
        'fiche': [
            ('Bandeau', '« ☯ KAME HOUSE · ÉTAT DU SYSTÈME ☯ »'),
            ('Jauge', '<strong>Ki</strong> : la progression vers la forme suivante (vide en arrivant dans une '
                      'forme, pleine à la transformation, « MAX » en SSJ3) ; bleue, puis dorée en Super Saïyen'),
            ('Carnet', '« CARNET D’ENTRAÎNEMENT »'),
            ('Portrait', '28 × 28 ou 40 × 40, une planche par forme'),
            ('Couleurs', 'orange et bleu ; emblème ☯'),
            ('En root', 'décor rouge'),
            ('Déconnexion', 'il salue de la main (<code>exit</code>, Ctrl-D) ; <code>BANDEAU_ADIEU=0</code> pour ne pas'),
        ],
        'texte': [
            '<strong>Quatre formes</strong> : Goku enfant, puis Sangoku adulte après <strong>3</strong> commandes '
            'réussies, <strong>Super Saïyen</strong> après 10, <strong>Super Saïyen 3</strong> après 20. '
            '<strong>Deux erreurs de suite</strong> le font redescendre d’une forme.',
            'Chaque changement de forme joue une <strong>animation plein écran</strong> (78 images, sur l’écran '
            'alternatif : ton terminal revient intact ensuite). L’avancement est <strong>partagé entre tes '
            'terminaux</strong> (<code>~/.cache/bandeau-goku</code>) : un SSJ gagné dans un onglet se retrouve '
            'dans les autres.',
        ],
        'reglages': [('<code>BANDEAU_ADIEU=0</code>', 'pas d’animation d’au revoir à la fermeture du terminal')],
    },
    {
        'nom': 'tssr', 'titre': 'TSSR', 'origine': 'administration système',
        'accroche': 'Le thème sans personnage, tourné vers l’IT : un tableau de bord du poste en haut, et un '
                    'conseil concret après chaque erreur.',
        'alias': 'it admin', 'type': HAUT,
        'fiche': [
            ('À gauche', 'la fiche du poste : hôte, OS, noyau, uptime, session, accès (SSH ou local), charge, '
                         'réussites / échecs de la session, dernière erreur'),
            ('Au milieu', 'ton nom en grand, le journal des 5 dernières commandes et les alias'),
            ('À droite', 'les 8 processus qui consomment le plus de CPU, relevés à chaque prompt'),
            ('Bord bas', 'un conseil selon le code de retour ; au repos, une des 20 astuces d’administration'),
            ('Couleurs', 'bleu et cyan ; emblème ◆'),
            ('En root', 'décor rouge'),
        ],
        'texte': [
            'Le bandeau du haut d’Imperium, sans avatar ni jeu : tout l’espace sert à l’état de la machine. '
            'C’est le thème à mettre sur une VM de TP ou devant un jury.',
        ],
        'extra': lambda: '<h3>Le conseil selon le code de retour</h3>' + tab(
            ['Code', 'Ce que dit le bandeau'],
            [
                ['<code>127</code>', 'commande introuvable — orthographe ? <code>type …</code>, <code>apt search …</code>'],
                ['<code>126</code>', 'permission refusée — <code>ls -l</code> sur la cible, <code>chmod +x</code>, ou sudo'],
                ['<code>2</code>', 'mauvaise utilisation (option, argument) — <code>--help</code>, <code>man</code>'],
                ['<code>1</code>', 'échec général — relis le message ; services : <code>journalctl -xe</code>'],
                ['<code>124</code>', 'délai dépassé (timeout) — le service répond-il ?'],
                ['<code>137</code>', 'processus tué (SIGKILL) — manque de mémoire ? <code>dmesg | tail</code>'],
                ['<code>139</code>', 'erreur de segmentation (SIGSEGV)'],
            ]) + '<p>Et au repos, par exemple : « <code>systemctl --failed</code> montre les services en échec », '
                 '« <code>ss -tulpn</code> liste les ports en écoute et les processus associés ».</p>',
    },
    {
        'nom': 'mechanicus', 'titre': 'Adeptus Mechanicus', 'origine': 'Warhammer 40k',
        'accroche': 'Imperium aux couleurs du Culte de la Machine : un Tech-Prêtre encaisse tes erreurs, un '
                    'autre bâtit un objet impérial à chaque commande réussie.',
        'alias': 'mech admech omnimessie', 'type': HAUT,
        'fiche': [
            ('À gauche', 'un Tech-Prêtre (capuche rouge, optiques vertes, grille respiratoire en laiton) perd des PV '
                         'à chaque erreur ; l’huile remplace le sang, ses optiques virent au rouge, s’éteignent à 0'),
            ('Au milieu', 'le « REGISTRE DES RITES » (journal des commandes) et les alias'),
            ('À droite', 'le « CHANTIER SACRÉ » : un objet impérial construit pièce par pièce'),
            ('Couleurs', 'laiton, rouge du Mechanicus, parchemin ; emblème ⚙'),
            ('En root', 'un Archmagos aux optiques rouges, cadres plus sombres'),
        ],
        'texte': [
            'Le chantier tire au hasard un objet parmi six — <strong>aquila impériale, bolter, servo-crâne, '
            'Rhino, fusil à plasma, chapelle</strong>. Chaque commande réussie en pose une partie, du bas vers le '
            'haut ; l’objet fini est <strong>« OBJET CONSACRÉ »</strong> et un nouveau chantier commence.',
            'Les erreurs déclenchent des annonces d’hérésie, le pendant de celles d’Imperium : PREMIÈRE HÉRÉSIE, '
            'PURGE EN COURS, EXCOMMUNICATION, INQUISITION, TECHNO-HÉRÉSIE, EXTERMINATUS… '
            'Réplique au repos : « Ave Omnissiah. La chair est faible, la machine est éternelle. »',
        ],
    },
    {
        'nom': 'renard', 'titre': 'Renard des neiges', 'origine': '.bashrc à part',
        'accroche': 'Un .bashrc complet, avec son propre moteur : un renard des glaces qui cligne des yeux, '
                    's’endort, et attaque quand une commande échoue.',
        'alias': 'fox renard-des-neiges', 'type': '.bashrc à part',
        'fiche': [
            ('En haut', 'machine, système, uptime'),
            ('En bas', 'son propre panneau d’état : réseau, services, ressources, conteneurs, images, ligne SYSTÈME'),
            ('Invite', 'sur deux lignes'),
            ('Couleurs', 'violet, bleu et blanc'),
            ('En root', 'un <strong>cyber-renard</strong> rouge, orange et jaune'),
            ('Réglages', '<code>~/.config/renard.conf</code>, par la commande <code>renard</code>'),
        ],
        'texte': [
            'Le renard ne partage rien avec les autres thèmes : il apporte ses propres alias '
            '(<code>ll</code>, <code>update</code>, <code>ports</code>, <code>sst</code>, <code>failed</code>, '
            '<code>jerr</code>, <code>topcpu</code>, <code>topmem</code>…) et des fonctions d’administration : '
            '<code>mkcd</code> (créer un dossier et y entrer), <code>extract</code> (décompresser n’importe '
            'quelle archive), <code>bak</code> (copie de sauvegarde datée), <code>up</code> (remonter de N dossiers).',
            'Les variables <code>BANDEAU_*</code> des autres thèmes ne s’appliquent pas ici ; ses réglages passent '
            'par la commande <code>renard</code>.',
        ],
        'reglages': [
            ('<code>renard taille M</code> / <code>L</code>', 'taille du renard'),
            ('<code>renard theme auto|user|root</code>', 'renard des glaces, cyber-renard, ou selon le compte'),
        ],
    },
    {
        'nom': 'fighter', 'titre': 'Bashrc Fighter', 'origine': 'beat them all',
        'accroche': 'Le bandeau du bas devient une scène de beat them all : chaque erreur fait entrer une Ombre '
                    'qui frappe Sakura, chaque réussite en abat une ; et <code>combat</code> lance la partie au clavier.',
        'alias': 'versus beat bashrc-fighter', 'type': 'Grand bandeau du bas',
        'fiche': [
            ('En bas', 'une scène de nuit (12 à 18 lignes selon le terminal) entre la ligne d’état et la ligne '
                       'SYSTÈME ; elle remplace les colonnes réseau, services, ressources et conteneurs'),
            ('Personnages', 'Sakura Kinomoto, et les <strong>Ombres</strong> : la carte de l’Ombre, Sakura '
                            'en violet nuit aux yeux rouges ; 48 images (marche, coup, rayon, garde, saut)'),
            ('Ligne de jeu', 'la jauge de Sakura, le nombre d’Ombres vaincues et présentes, la dernière réplique'),
            ('Couleurs', 'rose et or du sceau ; emblème ✿'),
            ('En root', 'cadre cramoisi'),
        ],
        'texte': [
            'Au prompt, la partie suit tes commandes. Une commande en échec fait <strong>entrer une Ombre</strong> '
            'par la droite, son code d’erreur au-dessus de la tête (127, 126, 1…), et l’Ombre de tête frappe '
            'Sakura : 12 à 24 de dégâts pour une commande introuvable, 8 à 14 pour une permission refusée, 3 à 10 '
            'sinon. Quatre Ombres au plus attendent leur tour.',
            'Une commande réussie <strong>abat l’Ombre de tête</strong> d’un coup de sceptre (les autres avancent) '
            'et rend 2 points ; une commande lancée avec <code>sudo</code> tire le <strong>rayon du sceau</strong>, '
            'qui les abat toutes. À 0 : K.O., et une commande réussie la relève. Ctrl+C : elle se met en garde.',
        ],
        'extra': lambda: '<h3>La partie au clavier : <code>combat</code></h3>'
            '<p>La commande <code>combat</code> (ou <code>fight</code>) prend la scène : des vagues d’Ombres '
            'arrivent de la droite, puis des deux côtés. Elles se mettent dans ta voie, approchent et frappent ; '
            'à partir de la vague 2, elles tirent aussi le rayon de loin. Chaque coup porté monte le '
            '<strong>combo</strong> (×2, ×3…) qui multiplie les points ; une vague finie rend 25 points de vie. '
            'Le record est gardé dans <code>~/.cache/bandeau-fighter</code>.</p>'
            + tab(['Touche', 'Action'], [
                ['<code>q</code> / <code>d</code>', 'gauche / droite (aussi ← →, et <code>a</code> en QWERTY)'],
                ['<code>z</code> / <code>s</code>', 'en profondeur : vers le fond / vers l’avant (trois voies ; '
                                                    'on ne touche que dans sa voie)'],
                ['<code>i</code>', 'sauter (on évite les coups)'],
                ['<code>j</code>', 'coup de sceptre : rapide, de près'],
                ['<code>k</code>', 'rayon du sceau : lent, loin devant'],
                ['<code>l</code>', 'garde (maintenir) : les coups ne font presque rien'],
                ['<code>p</code>', 'pause'],
                ['<code>Échap</code>', 'quitter (Entrée pour rejouer après un K.O.)'],
            ]),
        'reglages': [('<code>BANDEAU_SCENE=0</code>', 'pas de scène (le bandeau garde la ligne de jeu)')],
        'commun': 'La ligne d’état, la ligne SYSTÈME, la saisie en dégradé, les alias et l’invite verte / '
                  'rouge : voir <a href="/">la page d’accueil</a>. Il faut au moins 27 lignes et 80 colonnes '
                  'pour la scène.',
    },
    {
        'nom': 'imperium', 'titre': 'Imperium', 'origine': 'DOOM × Warhammer 40k',
        'accroche': 'Le thème d’origine : le Doomguy encaisse tes erreurs, Unreal Tournament les annonce, et un '
                    'garde impérial tient la barricade contre les orks.',
        'alias': '40k doom', 'type': HAUT,
        'fiche': [
            ('À gauche', 'le visage du Doomguy (Doom 1) et ses <strong>PV</strong> : 100 au départ'),
            ('Au milieu', 'ton nom en grand, le journal des commandes et les alias'),
            ('À droite', 'un <strong>tower defense</strong> en temps réel'),
            ('Bord bas', 'la réplique du Doomslayer : remerciements, insultes impériales quand tu ne fais rien'),
            ('En root', 'un <strong>Blood Angel</strong> à la place du garde'),
            ('Déconnexion', 'un commissaire impérial fait le salut, un capitaine Terminator Blood Angel en root, '
                            'puis un front de flammes efface l’écran ; <code>BANDEAU_LOGOUT=0</code> pour ne pas'),
        ],
        'texte': [
            'Chaque commande ratée inflige des <strong>dégâts</strong> au Doomguy, en chiffres qui montent façon '
            'Ragnarok Online : coup critique de 12 à 24 pour une commande introuvable, 8 à 14 pour une permission '
            'refusée, 3 à 10 sinon. Chaque réussite le soigne de 1. À 0 : « TU ES MORT », et une commande réussie '
            'le relève.',
            'Les annonces suivent les séries : FIRST BLOOD à la première erreur, KILLING SPREE, RAMPAGE, '
            'DOMINATING, UNSTOPPABLE, GODLIKE toutes les cinq ; DOUBLE KILL, MULTI KILL, ULTRA KILL, '
            'M-M-M-MONSTER KILL pour des erreurs rapprochées ; HEAD SHOT, ROADKILL (sous sudo).',
            'Le <strong>tower defense</strong> tourne tout seul : un garde derrière sa barricade (300 PV), des orks '
            '(3 PV) qui arrivent de la droite. Le garde tire toutes les 3 secondes, et une fois de plus à chaque '
            'commande entrée. Barricade à 0 : la ligne tombe, et tout repart 5 secondes plus tard. Le jeu ne '
            'dessine qu’au prompt, jamais par-dessus vim, top ou less.',
        ],
        'reglages': [('<code>BANDEAU_LOGOUT=0</code>', 'pas d’animation à la déconnexion')],
    },
]

SITUATIONS = [('ok', 'Commande réussie'), ('nf', 'Commande introuvable'), ('perm', 'Permission refusée'),
              ('ko', 'Autre échec'), ('low', 'Jauge presque vide'), ('spree', 'Cinq erreurs d’affilée'),
              ('idle', 'Rien depuis un moment')]


def repliques(t):
    """Deux répliques par situation, lues dans le tableau du personnage (« image|humeur|texte »)."""
    s = (SOURCES / t['fichier']).read_text(encoding='utf-8')
    corps = ''
    for cle, libelle in SITUATIONS:
        nom = f"{t['prefixe']}{cle}{t.get('suffixe', '')}"
        m = re.search(r'^\s*' + re.escape(nom) + r'=\((.*?)^\s*\)', s, re.S | re.M)
        if not m:
            continue
        cellules = []
        for brut in re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))[:2]:
            morceaux = brut.split('|')
            texte = morceaux[-1].replace('%s', 'pign' if cle == 'nf' else '1')
            humeur = f' <em>({morceaux[1]})</em>' if len(morceaux) >= 3 else ''
            cellules.append(texte.replace('&', '&amp;').replace('<', '&lt;') + humeur)
        corps += (f'<tr><td rowspan="{len(cellules)}">{libelle}</td><td>{cellules[0]}</td></tr>'
                  + ''.join(f'<tr><td>{c}</td></tr>' for c in cellules[1:]))
    return f'<table class="lx-tab"><tr><th>Situation</th><th>Réplique</th></tr>{corps}</table>'


REGLAGES_PORTRAIT = [
    ('<code>portrait 40</code> / <code>28</code> / <code>0</code>', 'taille du portrait (retenue pour les nouveaux terminaux)'),
    ('<code>BANDEAU_REACTION=3000</code>', 'garder l’expression de la réaction ce temps (ms) avant le repos'),
]
REGLAGES_HAUT = [('<code>BANDEAU_HAUT=0</code>', 'pas de bandeau du haut')]


def page(i, t):
    precedent, suivant = THEMES[i - 1], THEMES[(i + 1) % len(THEMES)]
    alias = ' '.join(f'<code>theme {a}</code>' for a in t['alias'].split())
    corps = [
        # Titre et accroche : affichés par le CMS en tête de page (titre, extrait).
        f'<p class="bx-tete"><span class="pill">Thème {i + 1} / {len(THEMES)}</span> '
        f'<span class="pill">{t["origine"]}</span> <span class="pill">{t["type"]}</span></p>',
        cmd(f'theme {t["nom"]}') + f'<p class="bx-alias">ou : {alias}</p>',
        f'<img class="bx-shot" src="/captures/theme-{t["nom"]}.png" alt="Terminal avec le thème {t["titre"]}">'
        '<p class="bt-leg">Terminal de 170 × 30 caractères.</p>',
        '<h2>La fiche</h2>' + tab(['', ''], [[f'<strong>{a}</strong>', b] for a, b in t['fiche']]).replace(
            '<tr><th></th><th></th></tr>', ''),
        '<h2>Ce qui le distingue</h2>' + ''.join(f'<p>{p}</p>' for p in t['texte']),
    ]
    if 'extra' in t:
        corps.append(t['extra']())
    if t['type'] == PORTRAIT:
        corps.append('<h2>Ce qu’il te dit</h2>' if t['nom'] in ('levi', 'goku') else '<h2>Ce qu’elle te dit</h2>')
        corps.append(repliques(t) + '<p class="bt-leg">Extraits ; chaque situation a plusieurs répliques, '
                     'tirées au hasard.</p>')
    reglages = t.get('reglages', []) + (REGLAGES_PORTRAIT if t['type'] == PORTRAIT else [])
    if t['type'] == HAUT:
        reglages = REGLAGES_HAUT + reglages
    if reglages:
        corps.append('<h2>Réglages</h2>' + tab(['Réglage', 'Effet'], [list(r) for r in reglages]))
    if t['nom'] != 'renard':
        corps.append(note('gray', 'Commun à tous les thèmes', t.get('commun',
                          'Le bandeau du bas (réseau, services, ressources, conteneurs, ligne SYSTÈME), la '
                          'saisie en dégradé, les alias et l’invite verte / rouge : voir '
                          '<a href="/">la page d’accueil</a>.')))
    corps.append(f'<nav class="bx-nav"><a href="/theme-{precedent["nom"]}">← {precedent["titre"]}</a>'
                 '<a href="/#themes">Tous les thèmes</a>'
                 f'<a href="/theme-{suivant["nom"]}">{suivant["titre"]} →</a></nav>')
    titre = f'Thème {t["titre"]}'
    description = re.sub('<[^>]+>', '', t['accroche'])
    return {'slug': f'theme-{t["nom"]}', 'titre': titre, 'description': description,
            'image': f'/captures/theme-{t["nom"]}.png', 'html': '<div class="bx">' + '\n'.join(corps) + '</div>'}


CSS = '''
.bx .bx-tete{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 4px}
.bx .bx-tete .pill{display:inline-block;font-size:12px;font-weight:600;color:var(--accent);border:1px solid var(--border);background:var(--surface-2);border-radius:999px;padding:2px 12px}
.bx .bx-alias{font-size:12.5px;color:var(--text-muted);margin:0 0 6px}
.bx .bx-shot{display:block;width:100%;height:auto;border:1px solid var(--border);border-radius:10px;margin:18px 0 4px}
.bx h2{margin:28px 0 10px}
.bx .bx-nav{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:34px 0 0;padding-top:16px;
border-top:1px solid var(--border)}
.bx .bt-gal a{color:inherit;text-decoration:none}.bx .bt-gal a:hover img{border-color:var(--accent)}
'''

def page_plateforme():
    """Le jeu de plateformes (commande plateforme, bashrc/plateforme/)."""
    niveaux = [('1-1 · La plaine', 'herbe, tuyaux, briques et blocs « ? », des trous à sauter ; un bloc '
                '« * » cache une étoile.'),
               ('1-2 · Les souterrains', 'sous un plafond de briques : salles de pièces, escaliers, tuyaux '
                'plus hauts et davantage d’Ombres.'),
               ('1-3 · Le château de lave', 'des mares de lave à franchir de pierre en pierre, des ponts '
                'gardés par les Ombres, un dernier escalier avant le mât.')]
    corps = [
        '<p class="bx-tete"><span class="pill">Jeu</span> <span class="pill">3 niveaux</span> '
        '<span class="pill">tous les thèmes sauf le Renard</span></p>',
        cmd('plateforme'),
        '<p>Le jeu prend les 20 dernières lignes du terminal, par-dessus le bandeau du bas, et rend la '
        'main au prompt quand on quitte. Il faut au moins 26 lignes et 60 colonnes.</p>',
        '<h2>Les touches</h2>' + tab(['Touche', 'Action'], [
            ['<code>q</code> / <code>d</code> (ou ← →)', 'courir à gauche / à droite'],
            ['<code>z</code>, <code>i</code>, <code>espace</code> (ou ↑)', 'sauter'],
            ['<code>p</code>', 'pause'],
            ['<code>Échap</code>', 'quitter (Entrée pour rejouer après un game over)'],
        ]) + '<p class="bt-leg">Un terminal ne dit pas quand une touche est relâchée : Sakura court tant '
             'que la touche se répète, et s’arrête juste après. Pour atterrir court, lâche la direction '
             'en plein saut.</p>',
        '<h2>Les règles</h2>'
        '<p>Trois vies et 300 unités de temps par niveau. On écrase les <strong>Ombres</strong> en leur '
        'tombant dessus ; les toucher autrement, tomber dans un trou ou dans la lave coûte une vie. '
        'Frappés par-dessous, les blocs <strong>?</strong> donnent une pièce (100 pièces = une vie), les '
        'blocs <strong>*</strong> une étoile qui rend invincible 9 secondes, et les briques se cassent. Au '
        'bout du niveau, le <strong>mât</strong> rapporte des points selon la hauteur où on l’attrape, '
        'puis le temps restant est compté. Le record est gardé dans <code>~/.cache/bandeau-plateforme</code>.</p>',
        '<h2>Les trois niveaux</h2>',
    ]
    for i, (nom, texte) in enumerate(niveaux, 1):
        corps.append(f'<h3>{nom}</h3><p>{texte}</p><img class="bx-shot" src="/captures/plateforme-{i}.png" '
                     f'alt="Super Sakura, niveau {nom}">')
    corps.append('<nav class="bx-nav"><a href="/#themes">Tous les thèmes</a></nav>')
    return {'slug': 'plateforme', 'titre': 'Super Sakura, le jeu de plateformes',
            'description': 'Un jeu de plateformes façon Mario Bros dans le terminal : la commande plateforme, '
                           'trois niveaux, des Ombres à écraser, des blocs à frapper et de la lave.',
            'image': '/captures/plateforme-1.png', 'html': '<div class="bx">' + '\n'.join(corps) + '</div>'}


if __name__ == '__main__':
    print(json.dumps({'pages': [page(i, t) for i, t in enumerate(THEMES)] + [page_plateforme()], 'css': CSS.strip()},
                     ensure_ascii=False))
