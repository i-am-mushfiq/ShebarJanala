import { createRemoteJWKSet, errors, jwtVerify, type JWTVerifyGetKey } from 'jose';

/**
 * Verifies a Google ID token: signature against Google's published keys,
 * issuer, expiry, and that it was minted for THIS app (audience).
 */

const ISSUERS = ['https://accounts.google.com', 'accounts.google.com'];

const googleKeys = createRemoteJWKSet(new URL('https://www.googleapis.com/oauth2/v3/certs'));

export interface GoogleProfile {
  readonly subject: string;
  readonly name: string;
  /** Only an address Google has verified. */
  readonly email: string | null;
}

/** Returns null for a token that must not be trusted. A failure to reach Google throws. */
export async function verifyGoogleIdToken(
  idToken: string,
  clientId: string,
  keys: JWTVerifyGetKey = googleKeys,
): Promise<GoogleProfile | null> {
  try {
    const { payload } = await jwtVerify(idToken, keys, {
      issuer: ISSUERS,
      audience: clientId,
      algorithms: ['RS256'],
      requiredClaims: ['sub', 'exp'],
    });
    if (!payload.sub) return null;
    const email = payload.email_verified === true && typeof payload.email === 'string' ? payload.email : null;
    const name = typeof payload.name === 'string' ? payload.name.trim() : '';
    return {
      subject: payload.sub,
      name: (name || email?.split('@')[0] || 'Citizen').slice(0, 120),
      email,
    };
  } catch (error) {
    if (error instanceof errors.JWKSTimeout) throw error;
    if (error instanceof errors.JOSEError) return null;
    throw error;
  }
}
