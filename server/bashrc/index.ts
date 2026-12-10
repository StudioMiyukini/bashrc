// Greffe du site bashrc.miyukini.org : le seul ajout de ce projet au noyau du socle.
//
//   curl / wget sur « / »   → installer-bashrc.sh, d'où :
//                               curl -fsSL bashrc.miyukini.org | sudo bash && source ~/.bashrc
//   navigateur sur « / »    → la page d'accueil du CMS (contenu : scripts/publier-accueil.ts)
//   /installer-bashrc.sh, /bashrc-couleurs.sh, /bandeau.sh, /aurevoir.sh, /SHA256SUMS
//                           → les fichiers assemblés par /srv/app/bashrc/construire.sh
//   /bashrc-tssr            → « / » (ancienne adresse sur le site TSSR)
//
// Les fichiers sont relus à chaque requête : une nouvelle version publiée par
// construire.sh est servie sans redémarrer le serveur.
import { Router, type Request, type Response } from 'express';
import fs from 'node:fs';
import path from 'node:path';
import { ROOT_DIR } from '../env';

export const FICHIERS_DIR = path.resolve(process.env.BASHRC_FICHIERS || path.join(ROOT_DIR, 'fichiers'));

const FICHIERS: Record<string, string> = {
  'installer-bashrc.sh': 'text/x-shellscript; charset=utf-8',
  'bashrc-couleurs.sh': 'text/x-shellscript; charset=utf-8',
  'bandeau.sh': 'text/x-shellscript; charset=utf-8',
  'aurevoir.sh': 'text/x-shellscript; charset=utf-8',
  SHA256SUMS: 'text/plain; charset=utf-8',
};

// Les outils en ligne de commande reçoivent le script, pas la page.
const OUTIL = /^(curl|wget|fetch|libfetch|powershell)/i;

function envoyer(res: Response, nom: string) {
  const fichier = path.join(FICHIERS_DIR, nom);
  fs.stat(fichier, (err, st) => {
    if (err || !st.isFile()) {
      res.status(503).type('text/plain').send(`echo "${nom} indisponible (site en cours de publication)" >&2; exit 1\n`);
      return;
    }
    res.set({
      'content-type': FICHIERS[nom],
      'content-length': String(st.size),
      // Les scripts changent à chaque version : jamais servis d'un cache.
      'cache-control': 'no-cache',
    });
    if (res.req.method === 'HEAD') { res.end(); return; }
    fs.createReadStream(fichier).pipe(res);
  });
}

const router = Router();

router.get('/', (req: Request, res: Response, next) => {
  if (OUTIL.test(req.get('user-agent') || '')) return envoyer(res, 'installer-bashrc.sh');
  next();
});

router.get('/:nom', (req: Request, res: Response, next) => {
  const nom = String(req.params.nom);
  if (nom === 'bashrc-tssr') return res.redirect(301, '/');
  if (!Object.hasOwn(FICHIERS, nom)) return next();
  envoyer(res, nom);
});

export default router;
