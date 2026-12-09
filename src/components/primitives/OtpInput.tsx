'use client';

import { useCallback, useEffect, useId, useRef, useState } from 'react';
import { cn } from '@/lib/utils/cn';
import { toLatinDigits } from '@/lib/format/numerals';

/**
 * OtpInput — BDS §10.2.5
 *
 * "The single most failure-prone screen in Bangladeshi fintech." Every rule
 * below exists because its absence is a documented cause of entry failure:
 *
 *  • Digits stay VISIBLE. Masking an SMS code adds no security (it is already
 *    in the SMS) and guarantees typos.
 *  • Pasting the whole code works and distributes digits across the boxes.
 *  • Backspace moves back AND clears; auto-advance goes forward only.
 *  • Bangla digits are accepted and normalised silently.
 *  • On error the boxes KEEP their digits — never wiped.
 *  • Auto-submit holds 400 ms with the completed code visible, so the citizen
 *    sees what was submitted instead of the screen jumping out from under them.
 *  • The group announces itself as "6-digit code, box 1 of 6" rather than six
 *    anonymous one-character fields.
 *  • Web OTP API is used where available so the code never has to be
 *    memorised across an app switch.
 *  • Every box keeps its position. An empty box inside the code is held as a
 *    space in `value`, so clearing box 3 does not pull boxes 4–6 left, and a
 *    digit typed into box 4 stays in box 4. Trailing empties are trimmed, and a
 *    code is complete only when every box holds a digit — callers should test
 *    completeness with `isCompleteOtp`, not `value.length`.
 */

/** Placeholder for an empty box inside a partially entered code. */
const EMPTY = ' ';

/** True when `value` is exactly `length` digits — no empty boxes. */
export function isCompleteOtp(value: string, length = 6): boolean {
  return value.length === length && /^\d+$/.test(value);
}

export interface OtpInputProps {
  readonly length?: number;
  readonly value: string;
  readonly onChange: (value: string) => void;
  readonly onComplete?: (value: string) => void;
  readonly error?: string;
  readonly disabled?: boolean;
  readonly label: string;
  /** Announced as "box {n} of {total}". */
  readonly boxLabel: (index: number, total: number) => string;
  readonly autoFocus?: boolean;
}

export function OtpInput({
  length = 6,
  value,
  onChange,
  onComplete,
  error,
  disabled = false,
  label,
  boxLabel,
  autoFocus = true,
}: OtpInputProps) {
  const groupId = useId();
  const inputsRef = useRef<(HTMLInputElement | null)[]>([]);
  /** The completed code waiting out the 400 ms hold, or null. */
  const [pendingComplete, setPendingComplete] = useState<string | null>(null);

  // Callers pass fresh closures on every render (the auth screen re-renders
  // each second for its resend countdown). Held in refs so a re-render never
  // restarts the Web OTP request or the auto-submit hold.
  const onChangeRef = useRef(onChange);
  const onCompleteRef = useRef(onComplete);
  onChangeRef.current = onChange;
  onCompleteRef.current = onComplete;

  const slots = () => Array.from({ length }, (_, i) => (value[i] && value[i] !== EMPTY ? value[i]! : EMPTY));
  const digits = slots().map((c) => (c === EMPTY ? '' : c));

  useEffect(() => {
    if (autoFocus && !disabled) inputsRef.current[0]?.focus();
  }, [autoFocus, disabled]);

  /* Web OTP API — fills the code without an app switch, on supporting browsers.
     `OTPCredential` is not in TypeScript's DOM lib, so the call is made through
     a narrowly-typed local shape rather than disabling checking wholesale. */
  useEffect(() => {
    if (typeof window === 'undefined' || !('OTPCredential' in window)) return;
    const controller = new AbortController();

    const credentials = navigator.credentials as unknown as {
      get(options: { otp: { transport: string[] }; signal: AbortSignal }): Promise<{ code?: string } | null>;
    };

    credentials
      .get({ otp: { transport: ['sms'] }, signal: controller.signal })
      .then((credential) => {
        const code = credential?.code ? toLatinDigits(credential.code).replace(/\D/g, '') : '';
        if (code) onChangeRef.current(code.slice(0, length));
      })
      .catch(() => {
        /* Dismissed, unsupported, or no SMS arrived — manual entry stands. */
      });

    return () => controller.abort();
  }, [length]);

  const commit = useCallback(
    (next: string) => {
      onChangeRef.current(next);
      // Any edit cancels a pending auto-submit; a complete code starts a new one.
      setPendingComplete(isCompleteOtp(next, length) ? next : null);
    },
    [length],
  );

  // Hold briefly so the completed code is legible before the screen advances.
  useEffect(() => {
    if (pendingComplete === null) return;
    const timer = setTimeout(() => {
      onCompleteRef.current?.(pendingComplete);
      setPendingComplete(null);
    }, 400);
    return () => clearTimeout(timer);
  }, [pendingComplete]);

  const setDigit = (index: number, digit: string) => {
    const chars = slots();
    chars[index] = digit || EMPTY;
    commit(chars.join('').trimEnd());
  };

  const handleChange = (index: number, raw: string) => {
    const cleaned = toLatinDigits(raw).replace(/\D/g, '');
    if (!cleaned) {
      setDigit(index, '');
      return;
    }
    // Typing over a filled box whose text was not selected (some Android
    // keyboards ignore the select-on-focus) yields the old digit plus the new
    // one. Keep the new one in this box rather than pushing the old one on.
    const old = digits[index];
    if (cleaned.length === 2 && old && (cleaned.startsWith(old) || cleaned.endsWith(old))) {
      const typed = cleaned.startsWith(old) ? cleaned[1]! : cleaned[0]!;
      setDigit(index, typed);
      if (index < length - 1) inputsRef.current[index + 1]?.focus();
      return;
    }
    // More than one digit means a paste (or a fast typist) — distribute.
    if (cleaned.length > 1) {
      const chars = slots();
      for (let i = 0; i < cleaned.length && index + i < length; i += 1) {
        chars[index + i] = cleaned[i]!;
      }
      commit(chars.join('').trimEnd());
      const focusTarget = Math.min(index + cleaned.length, length - 1);
      inputsRef.current[focusTarget]?.focus();
      return;
    }
    setDigit(index, cleaned);
    if (index < length - 1) inputsRef.current[index + 1]?.focus();
  };

  const handleKeyDown = (index: number, event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'Backspace') {
      event.preventDefault();
      if (digits[index]) {
        setDigit(index, '');
        return;
      }
      // Empty box: step back and clear the previous one.
      if (index > 0) {
        setDigit(index - 1, '');
        inputsRef.current[index - 1]?.focus();
      }
      return;
    }
    if (event.key === 'ArrowLeft' && index > 0) {
      event.preventDefault();
      inputsRef.current[index - 1]?.focus();
    }
    if (event.key === 'ArrowRight' && index < length - 1) {
      event.preventDefault();
      inputsRef.current[index + 1]?.focus();
    }
  };

  const handlePaste = (event: React.ClipboardEvent<HTMLInputElement>) => {
    event.preventDefault();
    const pasted = toLatinDigits(event.clipboardData.getData('text')).replace(/\D/g, '');
    if (pasted) commit(pasted.slice(0, length));
  };

  return (
    <div role="group" aria-labelledby={`${groupId}-label`} aria-describedby={error ? `${groupId}-error` : undefined}>
      <span id={`${groupId}-label`} className="type-label-lg mb-3 block text-text-primary">
        {label}
      </span>

      <div className="flex gap-2" dir="ltr">
        {digits.map((digit, index) => (
          <input
            key={index}
            ref={(node) => {
              inputsRef.current[index] = node;
            }}
            // `text` + numeric inputMode: `type=number` would allow `e`/`-`
            // and show the banned spinner arrows.
            type="text"
            inputMode="numeric"
            autoComplete={index === 0 ? 'one-time-code' : 'off'}
            // Deliberately NOT a password field: the code is already in the SMS.
            value={digit}
            disabled={disabled}
            maxLength={length}
            aria-label={boxLabel(index + 1, length)}
            aria-invalid={error ? true : undefined}
            onChange={(e) => handleChange(index, e.target.value)}
            onKeyDown={(e) => handleKeyDown(index, e)}
            onPaste={handlePaste}
            onFocus={(e) => e.target.select()}
            className={cn(
              'type-mono-md h-16 w-12 rounded-md text-center tabular',
              'border-[length:var(--bds-border-width-functional)] bg-surface text-text-primary',
              'transition-colors duration-fast ease-standard',
              'focus:border-2 focus:border-stroke-focus focus:outline-none',
              'focus-visible:outline-3 focus-visible:outline-stroke-focus focus-visible:outline-offset-2',
              error ? 'border-stroke-error' : 'border-stroke',
              disabled && 'cursor-not-allowed bg-surface-disabled text-text-disabled',
            )}
            style={{ fontSize: 'calc(1.5rem * var(--bds-text-scale))' }}
          />
        ))}
      </div>

      <div className="min-h-6 pt-2">
        {error ? (
          <p id={`${groupId}-error`} className="type-body-md font-semibold text-text-error">
            {error}
          </p>
        ) : null}
      </div>

      <span aria-live="polite" className="sr-only">
        {error ?? ''}
      </span>
    </div>
  );
}
