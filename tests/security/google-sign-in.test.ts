import { createLocalJWKSet, exportJWK, generateKeyPair, SignJWT, type KeyLike } from 'jose';
import { describe, expect, it, beforeAll } from 'vitest';
import { verifyGoogleIdToken } from '@/modules/auth/google-token';
import { googleIdentity, publicPhone } from '@/modules/auth/identity';
import { maskPhone } from '@/modules/admin/user-admin';
import { normalisePhone } from '@/lib/format/numerals';

const CLIENT_ID = 'test-client.apps.googleusercontent.com';

let signingKey: KeyLike;
let keys: ReturnType<typeof createLocalJWKSet>;

beforeAll(async () => {
  const pair = await generateKeyPair('RS256');
  signingKey = pair.privateKey;
  keys = createLocalJWKSet({ keys: [{ ...(await exportJWK(pair.publicKey)), alg: 'RS256', kid: 'k1' }] });
});

function token(
  claims: Record<string, unknown> = {},
  options: { audience?: string; issuer?: string; expires?: string; key?: KeyLike } = {},
) {
  return new SignJWT({ email: 'rahima@example.com', email_verified: true, name: 'Rahima Begum', ...claims })
    .setProtectedHeader({ alg: 'RS256', kid: 'k1' })
    .setSubject('1234567890')
    .setIssuer(options.issuer ?? 'https://accounts.google.com')
    .setAudience(options.audience ?? CLIENT_ID)
    .setExpirationTime(options.expires ?? '5m')
    .sign(options.key ?? signingKey);
}

describe('Google ID token', () => {
  it('accepts a token issued for this app', async () => {
    expect(await verifyGoogleIdToken(await token(), CLIENT_ID, keys)).toEqual({
      subject: '1234567890',
      name: 'Rahima Begum',
      email: 'rahima@example.com',
    });
  });

  it('refuses a token for another app, from another issuer, or expired', async () => {
    for (const options of [{ audience: 'someone-else' }, { issuer: 'https://evil.example' }, { expires: '-1m' }]) {
      expect(await verifyGoogleIdToken(await token({}, options), CLIENT_ID, keys)).toBeNull();
    }
  });

  it('refuses a token signed with another key, and junk', async () => {
    const other = await generateKeyPair('RS256');
    expect(await verifyGoogleIdToken(await token({}, { key: other.privateKey }), CLIENT_ID, keys)).toBeNull();
    expect(await verifyGoogleIdToken('not-a-token', CLIENT_ID, keys)).toBeNull();
  });

  it('drops an unverified email and still finds a name', async () => {
    const profile = await verifyGoogleIdToken(await token({ email_verified: false, name: '' }), CLIENT_ID, keys);
    expect(profile).toMatchObject({ email: null, name: 'Citizen' });
  });
});

describe('Google account identity', () => {
  const identity = googleIdentity('1234567890');

  it('can never be entered as a phone number', () => {
    expect(normalisePhone(identity)).toBeFalsy();
  });

  it('is never shown to anyone', () => {
    expect(publicPhone(identity)).toBe('');
    expect(publicPhone('01712345678')).toBe('01712345678');
    expect(maskPhone(identity)).toBe('Google');
  });
});
