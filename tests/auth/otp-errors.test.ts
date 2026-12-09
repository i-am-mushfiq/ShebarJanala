import { describe, expect, it } from 'vitest';
import { AuthError, validateNewPin } from '@/modules/auth/auth.service';
import { authErrorResponse } from '@/lib/http/auth-errors';

/**
 * Registration bug report: a too-easy 6-digit PIN (123456, 111111) was checked
 * only AFTER the SMS code had been consumed, so fixing the PIN then failed with
 * "That code has expired", and the message appeared as a banner rather than
 * under the PIN field. The routes now call `validateNewPin` before `verifyOtp`
 * (verified end to end against a local database); these tests pin the pieces.
 */

describe('validateNewPin — checked before any code is consumed', () => {
  it.each(['123456', '111111', '654321', '1234', '12', '1234567', '12a4'])('rejects %s, naming the pin field', (pin) => {
    let caught: unknown;
    try {
      validateNewPin(pin);
    } catch (error) {
      caught = error;
    }
    expect(caught).toBeInstanceOf(AuthError);
    expect((caught as AuthError).code).toBe('VALIDATION_FAILED');
    expect((caught as AuthError).meta).toMatchObject({ field: 'pin' });
  });

  it.each(['4829', '48291', '482915'])('accepts %s', (pin) => {
    expect(() => validateNewPin(pin)).not.toThrow();
  });
});

describe('auth errors that name a field render under that field', () => {
  it('returns a PIN rejection as fields.pin, not a bare banner message', async () => {
    const res = authErrorResponse(new AuthError('VALIDATION_FAILED', 'That PIN is too easy to guess. Choose another one.', { field: 'pin' }))!;
    const body = (await res.json()) as { error: { fields?: Record<string, string>; details?: unknown } };
    expect(res.status).toBe(422);
    expect(body.error.fields).toEqual({ pin: 'That PIN is too easy to guess. Choose another one.' });
    expect(body.error.details).toBeUndefined();
  });

  it('returns a wrong code as fields.code and keeps the attempts left in details', async () => {
    const res = authErrorResponse(new AuthError('OTP_INVALID', 'That code does not match.', { attemptsRemaining: 3, field: 'code' }))!;
    const body = (await res.json()) as { error: { fields?: Record<string, string>; details?: Record<string, unknown> } };
    expect(res.status).toBe(400);
    expect(body.error.fields).toEqual({ code: 'That code does not match.' });
    expect(body.error.details).toEqual({ attemptsRemaining: 3 });
  });

  it('leaves errors without a field as they were', async () => {
    const res = authErrorResponse(new AuthError('OTP_EXPIRED', 'That code has expired. Request a new one.'))!;
    const body = (await res.json()) as { error: { fields?: unknown; details?: unknown } };
    expect(res.status).toBe(410);
    expect(body.error.fields).toBeUndefined();
    expect(body.error.details).toBeUndefined();
  });
});
