import type { NextRequest } from 'next/server';
import { z } from 'zod';
import { ok, readJson, handle } from '@/lib/http/response';
import { guardRateLimit } from '@/lib/http/rate-limit';
import { rethrowUnlessAuth } from '@/lib/http/auth-errors';
import { otpSchema, phoneSchema } from '@/lib/validation/schemas';
import { checkOtp } from '@/modules/auth/auth.service';

const checkOtpSchema = z.object({
  phone: phoneSchema,
  code: otpSchema,
  // Only the multi-step flows need an early check; sign-in consumes the code
  // in the same request that checks it.
  purpose: z.enum(['register', 'reset_pin']),
});

/**
 * POST /api/v1/auth/otp/check — is this the right code? Does NOT consume it.
 *
 * Lets registration and PIN reset say "that code does not match" at the code
 * step, with the digits still on screen, instead of after the citizen has
 * filled in their name and PIN. A wrong code spends one of the challenge's
 * attempts, exactly as the consuming check does.
 */
export async function POST(request: NextRequest) {
  return handle(async () => {
    const limited = await guardRateLimit(request, 'auth');
    if (!limited.ok) return limited.response;

    const body = checkOtpSchema.parse(await readJson(request));
    try {
      await checkOtp(body.phone, body.code, body.purpose);
      return ok({ valid: true });
    } catch (error) {
      return rethrowUnlessAuth(error);
    }
  }, 'auth/otp/check');
}

export const dynamic = 'force-dynamic';
