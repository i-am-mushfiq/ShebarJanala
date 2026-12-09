import { afterEach, describe, expect, it, vi } from 'vitest';
import { AuthError, isBenignRefreshRace } from '@/modules/auth/auth.service';
import { api } from '@/lib/api/client';

/**
 * "Signing in kicks me out" (dev log, 2026-09-30): fifteen minutes after
 * sign-in the access token expired, a background API call and a page
 * navigation both renewed at once, and the one that lost the race CLEARED the
 * auth cookies — including the fresh ones the winner had just set. Verified
 * end to end against the dev server; these tests pin the two decisions.
 */

describe('isBenignRefreshRace', () => {
  it('recognises the race refresh() reports', () => {
    expect(isBenignRefreshRace(new AuthError('UNAUTHENTICATED', 'Please try that again.', { benignRace: true, rotatedAgo: 120 }))).toBe(true);
  });

  it.each([
    ['an expired session', new AuthError('UNAUTHENTICATED', 'Your session has expired.')],
    ['reuse outside the window', new AuthError('UNAUTHENTICATED', 'For your security we signed you out everywhere.')],
    ['a non-auth error', new Error('boom')],
  ])('does not excuse %s', (_label, error) => {
    expect(isBenignRefreshRace(error)).toBe(false);
  });
});

describe('API client after losing a refresh race', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });

  it('retries the original request instead of failing', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(json(401, { success: false, error: { code: 'UNAUTHENTICATED', message: 'expired' } }))
      .mockResolvedValueOnce(json(401, { success: false, error: { code: 'UNAUTHENTICATED', message: 'Please try that again.', details: { benignRace: true } } }))
      .mockResolvedValueOnce(json(200, { success: true, data: { ok: 1 } }));
    vi.stubGlobal('fetch', fetchMock);

    await expect(api.get<{ ok: number }>('/saved')).resolves.toEqual({ ok: 1 });
    expect(fetchMock.mock.calls.map(([url, init]) => `${(init as RequestInit | undefined)?.method ?? 'GET'} ${String(url)}`)).toEqual([
      'GET /api/v1/saved',
      'PUT /api/v1/auth/session',
      'GET /api/v1/saved',
    ]);
  });

  it('still fails when the refresh token is genuinely dead', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(json(401, { success: false, error: { code: 'UNAUTHENTICATED', message: 'expired' } }))
      .mockResolvedValueOnce(json(401, { success: false, error: { code: 'UNAUTHENTICATED', message: 'Your session has expired.' } }));
    vi.stubGlobal('fetch', fetchMock);

    await expect(api.get('/saved')).rejects.toMatchObject({ code: 'UNAUTHENTICATED' });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});
