import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import type { ReactNode } from 'react';
import { NextIntlClientProvider } from 'next-intl';
import { catalog, project, LOCALE_INDEX } from '@/messages/catalog';
import { ApiError } from '@/lib/api/client';
import { AuthFlow } from '@/components/auth/AuthFlow';

/**
 * Registration code step, from the bug report on /register: "Verify and
 * continue" used to move on without checking the code, so a typo surfaced only
 * after the citizen had filled in name, PIN and consent — and the boxes were
 * then wiped. The code is now checked (without being consumed) at this step.
 */

const post = vi.fn();

vi.mock('@/i18n/navigation', () => ({
  useRouter: () => ({ push: vi.fn(), back: vi.fn(), replace: vi.fn(), prefetch: vi.fn() }),
  Link: ({ children }: { readonly children: ReactNode }) => children,
}));
vi.mock('@/lib/api/client', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/lib/api/client')>()),
  api: { post: (...args: unknown[]) => post(...args), get: vi.fn() },
}));
// The microphone affordance is irrelevant here and needs voice providers.
vi.mock('@/components/voice/DictateDigits', () => ({ DictateDigits: () => null }));

const messages = project(catalog, LOCALE_INDEX.en) as unknown as { auth: Record<string, string> };

function renderRegister() {
  render(
    <NextIntlClientProvider locale="en" messages={messages as never} timeZone="Asia/Dhaka">
      <AuthFlow mode="register" />
    </NextIntlClientProvider>,
  );
}

const WRONG = 'That code does not match. Check it and try again.';
const boxes = () => screen.getAllByRole('textbox').filter((b) => b.getAttribute('aria-label')?.match(/\d/)) as HTMLInputElement[];
const hold = () => act(async () => { await new Promise((r) => setTimeout(r, 450)); });
const checkCalls = () => post.mock.calls.filter(([path]) => path === '/auth/otp/check');

async function toCodeStep() {
  renderRegister();
  fireEvent.change(screen.getByLabelText(messages.auth.phoneLabel!, { exact: false }), { target: { value: '01712345670' } });
  await act(async () => {
    fireEvent.click(screen.getByRole('button', { name: messages.auth.sendCode }));
  });
}

beforeEach(() => {
  post.mockReset();
  post.mockImplementation(async (path: string, body: { code?: string }) => {
    if (path === '/auth/otp') return { sent: true, expiresAt: new Date(Date.now() + 300_000).toISOString(), resendAfterMs: 30_000, devCode: '482915' };
    if (path === '/auth/otp/check') {
      if (body.code === '482915') return { valid: true };
      throw new ApiError('OTP_INVALID', WRONG, 400, { code: WRONG });
    }
    throw new Error(`unexpected ${path}`);
  });
});

describe('registration code step', () => {
  it('checks the code before the details step, and keeps a mistyped code on screen', async () => {
    await toCodeStep();
    const code = boxes();
    expect(code).toHaveLength(6);

    fireEvent.paste(code[0]!, { clipboardData: { getData: () => '482914' } });
    await hold();

    expect(checkCalls()).toHaveLength(1);
    // Shown under the boxes (plus its screen-reader live-region copy), not as a banner.
    expect(screen.getAllByText(WRONG).some((el) => el.tagName === 'P')).toBe(true);
    expect(boxes().map((b) => b.value).join('')).toBe('482914'); // not wiped
    expect(screen.queryByLabelText(messages.auth.nameLabel!, { exact: false })).toBeNull(); // still on the code step

    // Fix the one wrong digit: the error clears and the right code moves on.
    fireEvent.change(boxes()[5]!, { target: { value: '5' } });
    expect(screen.queryAllByText(WRONG)).toHaveLength(0);
    await hold();
    expect(checkCalls()).toHaveLength(2);
    expect(screen.getByLabelText(messages.auth.nameLabel!, { exact: false })).toBeInTheDocument();
  });

  it('checks once when the sixth digit and the button both fire', async () => {
    await toCodeStep();
    fireEvent.paste(boxes()[0]!, { clipboardData: { getData: () => '482915' } });
    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: messages.auth.verifyAndContinue }));
    });
    await hold();
    expect(checkCalls()).toHaveLength(1);
  });

  it('keeps the verify button disabled while a box is empty', async () => {
    await toCodeStep();
    fireEvent.paste(boxes()[0]!, { clipboardData: { getData: () => '482915' } });
    fireEvent.change(boxes()[2]!, { target: { value: '' } });
    expect(screen.getByRole('button', { name: messages.auth.verifyAndContinue })).toBeDisabled();
  });
});
