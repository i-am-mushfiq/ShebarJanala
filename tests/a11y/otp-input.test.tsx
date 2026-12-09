import { describe, it, expect, vi, afterEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import { useState } from 'react';
import { OtpInput } from '@/components/primitives/OtpInput';

/**
 * Regressions from the registration-screen bug report: six boxes must behave
 * as six boxes. The value used to be stored as a joined string with no
 * placeholder for an empty box, so clearing box 3 shifted boxes 4–6 left, and
 * typing into box 4 of an empty code put the digit in box 1.
 */

function Harness({ onComplete, onValue }: { readonly onComplete?: (v: string) => void; readonly onValue?: (v: string) => void }) {
  const [value, setValue] = useState('');
  return (
    <OtpInput
      label="code"
      value={value}
      onChange={(v) => {
        setValue(v);
        onValue?.(v);
      }}
      {...(onComplete ? { onComplete } : {})}
      boxLabel={(n, total) => `box ${n} of ${total}`}
      autoFocus={false}
    />
  );
}

const boxValues = () => (screen.getAllByRole('textbox') as HTMLInputElement[]).map((b) => b.value);

afterEach(() => {
  vi.useRealTimers();
  delete (window as unknown as { OTPCredential?: unknown }).OTPCredential;
});

describe('OtpInput — every box keeps its own position', () => {
  it('clearing a middle box leaves the other digits where they were', () => {
    render(<Harness />);
    fireEvent.paste(screen.getAllByRole('textbox')[0]!, { clipboardData: { getData: () => '123456' } });
    fireEvent.change(screen.getAllByRole('textbox')[2]!, { target: { value: '' } });
    expect(boxValues()).toEqual(['1', '2', '', '4', '5', '6']);
  });

  it('backspace on a filled middle box clears only that box', () => {
    render(<Harness />);
    fireEvent.paste(screen.getAllByRole('textbox')[0]!, { clipboardData: { getData: () => '123456' } });
    fireEvent.keyDown(screen.getAllByRole('textbox')[3]!, { key: 'Backspace' });
    expect(boxValues()).toEqual(['1', '2', '3', '', '5', '6']);
  });

  it('a digit typed into box 4 of an empty code stays in box 4', () => {
    render(<Harness />);
    fireEvent.change(screen.getAllByRole('textbox')[3]!, { target: { value: '7' } });
    expect(boxValues()).toEqual(['', '', '', '7', '', '']);
  });

  it('typing over a filled box without a selection replaces that digit', () => {
    render(<Harness />);
    fireEvent.paste(screen.getAllByRole('textbox')[0]!, { clipboardData: { getData: () => '123456' } });
    // The box already shows "3"; the keyboard appends "8" instead of replacing.
    fireEvent.change(screen.getAllByRole('textbox')[2]!, { target: { value: '38' } });
    expect(boxValues()).toEqual(['1', '2', '8', '4', '5', '6']);
  });

  it('filling the gap completes the code, and only then', () => {
    vi.useFakeTimers();
    const onComplete = vi.fn();
    const seen: string[] = [];
    render(<Harness onComplete={onComplete} onValue={(v) => seen.push(v)} />);
    fireEvent.paste(screen.getAllByRole('textbox')[0]!, { clipboardData: { getData: () => '123456' } });
    act(() => { vi.advanceTimersByTime(500); });
    expect(onComplete).toHaveBeenCalledTimes(1);
    expect(onComplete).toHaveBeenLastCalledWith('123456');

    fireEvent.change(screen.getAllByRole('textbox')[2]!, { target: { value: '' } });
    act(() => { vi.advanceTimersByTime(500); });
    expect(onComplete).toHaveBeenCalledTimes(1); // a code with a gap is not complete

    fireEvent.change(screen.getAllByRole('textbox')[2]!, { target: { value: '9' } });
    act(() => { vi.advanceTimersByTime(500); });
    expect(onComplete).toHaveBeenCalledTimes(2);
    expect(onComplete).toHaveBeenLastCalledWith('129456');
    expect(seen.at(-1)).toBe('129456');
  });

  it('subscribes to the Web OTP API once, not on every parent re-render', () => {
    const get = vi.fn(() => new Promise<null>(() => {}));
    (window as unknown as { OTPCredential: unknown }).OTPCredential = function OTPCredential() {};
    Object.defineProperty(navigator, 'credentials', { configurable: true, value: { get } });
    function Parent({ tick }: { readonly tick: number }) {
      const [value, setValue] = useState('');
      // A new onChange each render — exactly what the auth screen passes while
      // its resend countdown re-renders it every second.
      return <OtpInput label={`code ${tick}`} value={value} onChange={(v) => setValue(v)} boxLabel={(n, t) => `${n}/${t}`} autoFocus={false} />;
    }
    const { rerender } = render(<Parent tick={0} />);
    rerender(<Parent tick={1} />);
    rerender(<Parent tick={2} />);
    expect(get).toHaveBeenCalledTimes(1);
  });
});
