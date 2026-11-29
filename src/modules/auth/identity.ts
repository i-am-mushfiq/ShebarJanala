/**
 * `users.phone` is the unique identity column. An account created with Google
 * has no phone number, so it stores `google:<subject id>` there instead. That
 * value can never collide with a real number (`normalisePhone` only produces
 * digits) and needs no database migration.
 *
 * It is an internal key: pass it through `publicPhone` before showing it.
 */
const GOOGLE_PREFIX = 'google:';

export function googleIdentity(subject: string): string {
  return `${GOOGLE_PREFIX}${subject}`;
}

export function isGoogleIdentity(phone: string): boolean {
  return phone.startsWith(GOOGLE_PREFIX);
}

/** The phone number to send to a client: empty for an account without one. */
export function publicPhone(phone: string): string {
  return isGoogleIdentity(phone) ? '' : phone;
}
