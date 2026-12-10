/**
 * Publie le contenu du site bashrc.miyukini.org dans le CMS, par l'API (les caches
 * du serveur sont donc vidés comme pour une édition depuis /admin) :
 *   - la page d'accueil : un bloc HTML produit par scripts/page_accueil.py ;
 *   - une page par thème du bandeau (/theme-<nom>), produites par scripts/pages_themes.py ;
 *   - ses styles dans le CSS personnalisé du thème, plus la marque et les couleurs ;
 *   - le référencement par défaut, et le menu ;
 *   - les pages de démarrage du seed (À propos, Contact) partent à la corbeille.
 *
 *   npm run accueil                         sur http://localhost:3493
 *   BASE=https://bashrc.miyukini.org npm run accueil
 *
 * Mot de passe : ADMIN_PW, sinon CMS_ADMIN_PASSWORD (.env.local). IDEMPOTENT.
 */
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import '../server/env';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const BASE = (process.env.BASE || 'http://localhost:3493').replace(/\/$/, '');
const USER = process.env.CMS_ADMIN_USER || 'admin';
const PW = process.env.ADMIN_PW || process.env.CMS_ADMIN_PASSWORD || '';

type Page = { id: number; slug: string; title: string; deleted_at?: string };
type Menu = { id: number; label: string; url: string };

const python = (script: string) => JSON.parse(execFileSync('python3', [path.join(ICI, script)], { encoding: 'utf8' }));
const page = python('page_accueil.py') as { titre: string; description: string; html: string; css: string };
const themes = python('pages_themes.py') as {
  pages: Array<{ slug: string; titre: string; description: string; image: string; html: string }>; css: string;
};

// Bornes du CSS de la page dans le CSS personnalisé : le reste (réglé dans /admin) est conservé.
const DEBUT = '/* >>> page bashrc (scripts/publier-accueil.ts) >>> */';
const FIN = '/* <<< page bashrc <<< */';

let cookie = '';
async function api<T = unknown>(methode: string, url: string, corps?: unknown): Promise<T> {
  const res = await fetch(BASE + url, {
    method: methode,
    // En local, le serveur de production pose un cookie Secure : on se présente comme passé
    // par le tunnel (trust proxy), sinon la session n'est jamais ouverte.
    headers: { 'content-type': 'application/json', 'x-forwarded-proto': 'https', ...(cookie ? { cookie } : {}) },
    body: corps === undefined ? undefined : JSON.stringify(corps),
  });
  const pose = res.headers.get('set-cookie');
  if (pose) cookie = pose.split(';')[0];
  if (!res.ok) throw new Error(`${methode} ${url} : ${res.status} ${await res.text()}`);
  return (res.headers.get('content-type') || '').includes('json') ? res.json() as Promise<T> : undefined as T;
}

async function main(): Promise<void> {
  if (!PW) throw new Error('mot de passe admin manquant (ADMIN_PW ou CMS_ADMIN_PASSWORD)');
  await api('POST', '/api/auth/login', { username: USER, password: PW });

  // 1. Les pages : un seul bloc HTML chacune, pour que le page builder l'ouvre tel quel.
  const liste = await api<Page[] | { items: Page[] }>('GET', '/api/admin/pages');
  const toutes = Array.isArray(liste) ? liste : liste.items;
  const ecrire = async (slug: string, titre: string, description: string, image: string, html: string, seoTitre = titre) => {
    const corps = {
      title: titre, slug, excerpt: description, content: html,
      builder_json: JSON.stringify({ version: 1, blocks: [{ id: `bashrc-${slug}`, type: 'html', html }] }), published: 1,
      seo_title: seoTitre, seo_description: description.slice(0, 400), seo_image: image,
    };
    const existante = toutes.find(p => p.slug === slug);
    if (existante) await api('PUT', `/api/admin/pages/${existante.id}`, corps);
    else await api('POST', '/api/admin/pages', corps);
    console.log(`${slug} : ${existante ? 'mise à jour' : 'créée'} (${html.length} car.)`);
  };
  await ecrire('accueil', page.titre, page.description, '/captures/apercu.png', page.html);
  for (const t of themes.pages) await ecrire(t.slug, t.titre, t.description, t.image, t.html);

  for (const p of toutes.filter(p => ['a-propos', 'contact'].includes(p.slug) && !p.deleted_at)) {
    await api('DELETE', `/api/admin/pages/${p.id}`);
    console.log(`${p.slug} : à la corbeille`);
  }

  // 2. Thème : marque, couleurs de terminal, CSS de la page.
  const theme = await api<Record<string, any>>('GET', '/api/admin/theme');
  const autre = String(theme.customCss || '').replace(new RegExp(`\\n?${esc(DEBUT)}[\\s\\S]*?${esc(FIN)}\\n?`), '').trim();
  await api('PUT', '/api/admin/theme', {
    ...theme,
    brandName: '~/.bashrc',
    light: { ...theme.light, accent: '#15803d', accentHover: '#166534' },
    dark: {
      ...theme.dark,
      bg: '#0b0f14', surface: '#111821', surface2: '#151e29', surface3: '#1b2633',
      border: '#253244', borderStrong: '#33445a', text: '#d8e1ea', textSoft: '#b8c4d1', textMuted: '#8a9bb0',
      accent: '#22c55e', accentHover: '#4ade80',
    },
    customCss: [autre, `${DEBUT}\n${page.css}\n${themes.css}\n${FIN}`].filter(Boolean).join('\n\n'),
  });
  console.log('thème : à jour');

  // 3. Référencement par défaut.
  const seo = await api<Record<string, any>>('GET', '/api/admin/seo');
  await api('PUT', '/api/admin/seo', {
    ...seo, defaultDescription: page.description.slice(0, 400), defaultImage: '/captures/apercu.png',
    titleSuffix: '',
  });
  console.log('référencement : à jour');

  // 4. Menu.
  const voulu = [
    { label: 'Accueil', url: '/' },
    { label: 'Thèmes', url: '/#themes' },
    { label: 'Jeu', url: '/plateforme' },
    { label: 'Le script', url: '/installer-bashrc.sh' },
    { label: 'Cours TSSR', url: 'https://tssr.miyukini.com' },
  ];
  const menus = await api<Menu[]>('GET', '/api/admin/menus');
  for (const m of menus) if (!voulu.some(v => v.url === m.url && v.label === m.label)) await api('DELETE', `/api/admin/menus/${m.id}`);
  for (const [i, v] of voulu.entries()) {
    const m = menus.find(x => x.url === v.url && x.label === v.label);
    if (m) await api('PUT', `/api/admin/menus/${m.id}`, { ...v, sort_order: i + 1 });
    else await api('POST', '/api/admin/menus', { ...v, sort_order: i + 1 });
  }
  console.log(`menu : ${voulu.length} entrées`);
}

function esc(s: string): string { return s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&'); }

main().catch((e) => { console.error(String(e?.message || e)); process.exit(1); });
