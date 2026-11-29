import type { NextRequest } from 'next/server';
import { ok, readJson, handle, fail, ERROR_CODES } from '@/lib/http/response';
import { guardRateLimit, clientIp } from '@/lib/http/rate-limit';
import { rethrowUnlessAuth } from '@/lib/http/auth-errors';
import { isMobileClient, mobileTokens } from '@/lib/http/mobile';
import { googleLoginSchema } from '@/lib/validation/schemas';
import { env } from '@/lib/config/env';
import { loginWithGoogle } from '@/modules/auth/auth.service';
import { verifyGoogleIdToken } from '@/modules/auth/google-token';

/**
 * POST /api/v1/auth/google — `{ idToken, language }`
 *
 * Sign in or register with Google. Native app only: setting browser cookies from
 * a posted token would need CSRF protection that this route does not have.
 */
export async function POST(request: NextRequest) {
  return handle(async () => {
    const limited = await guardRateLimit(request, 'auth');
    if (!limited.ok) return limited.response;

    if (!isMobileClient(request) || !env.GOOGLE_CLIENT_ID) {
      return fail(ERROR_CODES.FORBIDDEN, 'Google sign-in is not available.', { status: 403 });
    }

    const body = googleLoginSchema.parse(await readJson(request));
    const profile = await verifyGoogleIdToken(body.idToken, env.GOOGLE_CLIENT_ID);
    if (!profile) {
      return fail(ERROR_CODES.UNAUTHENTICATED, 'Google sign-in failed. Please try again.', { status: 401 });
    }

    try {
      const result = await loginWithGoogle({
        profile,
        language: body.language,
        userAgent: request.headers.get('user-agent') ?? undefined,
        ip: clientIp(request),
      });
      return ok(
        { user: result.user, method: 'google', ...mobileTokens(request, result) },
        { status: result.created ? 201 : 200 },
      );
    } catch (error) {
      return rethrowUnlessAuth(error);
    }
  }, 'auth/google');
}

export const dynamic = 'force-dynamic';
