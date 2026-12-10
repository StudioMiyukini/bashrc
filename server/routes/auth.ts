import { Router } from 'express';
import { verifyPassword } from '../lib/password';
import { z } from 'zod';
import { eq } from 'drizzle-orm';
import { db, one } from '../db/client';
import { admins } from '../db/schema';
import { isAuthed } from '../lib/auth';
import { effectiveRole } from '../lib/permissions';
import { rateLimit } from '../lib/rate-limit';
import { ROLE_PERMISSIONS, type AdminSession } from '../../shared/types';

const router = Router();

const loginLimiter = rateLimit({ windowMs: 15 * 60 * 1000, max: 10, message: 'Trop de tentatives de connexion. Réessaie dans quelques minutes.' });

const loginSchema = z.object({
  username: z.string().min(1),
  password: z.string().min(1),
});

router.post('/api/auth/login', loginLimiter, async (req, res) => {
  const parsed = loginSchema.safeParse(req.body);
  if (!parsed.success) { res.status(400).json({ error: 'Invalid payload' }); return; }
  const { username, password } = parsed.data;
  const admin = await one(db.select().from(admins).where(eq(admins.username, username)));
  // Un compte désactivé est traité comme inexistant : même message, même délai (bcrypt
  // est exécuté dans tous les cas), pour ne pas révéler quels identifiants existent.
  if (!admin || !verifyPassword(password, admin.password_hash) || admin.active !== 1) {
    res.status(401).json({ error: 'Identifiants invalides' });
    return;
  }
  const session: AdminSession = {
    id: admin.id,
    username: admin.username,
    role: (admin.role as AdminSession['role']) || 'owner',
    display_name: admin.display_name || admin.username,
  };
  await db.update(admins).set({ last_login_at: new Date().toISOString() }).where(eq(admins.id, admin.id));
  // Anti-fixation de session : nouvel identifiant de session à l'élévation de privilège.
  req.session.regenerate((err) => {
    if (err) { res.status(500).json({ error: 'Erreur de session' }); return; }
    req.session.admin = session;
    req.session.save(() => res.json(session));
  });
});

router.post('/api/auth/logout', async (req, res) => {
  req.session.destroy(() => res.json({ ok: true }));
});

/** Identité de la session + rôle et permissions effectifs (le front masque ce qui est interdit). */
router.get('/api/auth/me', async (req, res) => {
  if (!isAuthed(req)) { res.status(401).json({ error: 'Not authenticated' }); return; }
  const role = effectiveRole(req);
  res.json({ ...req.session.admin, role, permissions: ROLE_PERMISSIONS[role] ?? [] });
});

export default router;
