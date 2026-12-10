/*
 * @id     cmsmaster.lib_password
 * @do     hacher_verifier_mot_de_passe
 * @role   securite
 * @layer  outil
 * @human  Hachage des mots de passe : bcrypt (sel unique par mot de passe) plus un poivre global optionnel appliqué avant bcrypt, avec vérification rétrocompatible.
 */
import bcrypt from 'bcryptjs';
import { createHmac } from 'node:crypto';
import { PASSWORD_PEPPER } from '../env';

const ROUNDS = 10;

/**
 * Poivre (pepper) : secret GLOBAL, hors base, appliqué avant bcrypt.
 * bcrypt sale déjà chaque mot de passe (sel unique intégré au hash) ; le poivre
 * ajoute une défense en profondeur — un vol de la seule base ne suffit plus à
 * casser les mots de passe hors ligne. On passe par HMAC-SHA256 pour obtenir une
 * entrée de longueur fixe (ce qui règle aussi la limite de 72 octets de bcrypt).
 * Opt-in : sans PASSWORD_PEPPER défini, le comportement est identique à avant.
 */
function prepare(plain: string): string {
  if (!PASSWORD_PEPPER) return plain;
  return createHmac('sha256', PASSWORD_PEPPER).update(plain, 'utf8').digest('base64');
}

/** Hache un secret (mot de passe, code) avec sel bcrypt + poivre éventuel. */
export function hashPassword(plain: string): string {
  return bcrypt.hashSync(prepare(plain), ROUNDS);
}

/**
 * Vérifie un secret. Rétrocompatible : tente d'abord la forme poivrée, puis —
 * si un poivre est actif — la forme héritée (hash créé avant l'ajout du poivre),
 * pour ne verrouiller aucun compte existant. La migration se fait naturellement
 * au prochain changement de mot de passe.
 */
export function verifyPassword(plain: string, hash: string): boolean {
  if (!hash) return false;
  if (bcrypt.compareSync(prepare(plain), hash)) return true;
  if (PASSWORD_PEPPER && bcrypt.compareSync(plain, hash)) return true;
  return false;
}
