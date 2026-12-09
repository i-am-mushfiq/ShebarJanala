"""Procedural, subtle launch-film music: soft pad + gentle pulse + sub, with reverb.

Usage: python make_music.py
Writes ../public/music-app.wav (30.0 s) and ../public/music-ussd.wav (28.8 s).
Both use the same palette and key so the USSD film plays as a continuation.
Cue times (seconds) line up with the scene cuts in src/Composition.tsx and src/Ussd.tsx.
"""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'public')
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env_adsr(n, a, r):
    """Linear-in-dB-ish attack and release over n samples (a, r in samples)."""
    e = np.ones(n)
    a = max(1, min(a, n // 2)); r = max(1, min(r, n - a))
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def pad_voice(f, n, bright=0.25):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for det in (-0.07, 0.0, 0.06):            # cents-ish detune for width
        ff = f * 2 ** (det / 12)
        ph = rng.uniform(0, 2 * np.pi)
        out += np.sin(2 * np.pi * ff * t + ph)
        out += bright * 0.5 * np.sin(2 * np.pi * 2 * ff * t + ph)
        out += bright * 0.2 * np.sin(2 * np.pi * 3 * ff * t + ph)
    lfo = 1 + 0.12 * np.sin(2 * np.pi * 0.18 * t + rng.uniform(0, 6))
    return out * lfo / 3


def pluck(f, n):
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) + 0.08 * np.sin(2 * np.pi * 3 * f * t)
    e = np.exp(-t * 7.0) * (1 - np.exp(-t * 900))
    return tone * e


def lowpass(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)


def highpass(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def reverb(x, secs=3.2, mix=0.35):
    n = int(secs * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 2.4)
        ir = lowpass(ir, 5000)
        ir[: int(0.012 * SR)] = 0                    # pre-delay
        ir /= np.sqrt(np.sum(ir ** 2))
        out.append(fftconvolve(x[:, ch], ir)[: len(x)])
    wet = np.stack(out, 1)
    return (1 - mix) * x + mix * wet


# D major palette. Chords as MIDI notes (pad voicing), roots for the sub.
CH = {
    'Dmaj9': ([50, 57, 61, 64, 66], 38),
    'Bm9':   ([47, 54, 57, 61, 62], 35),
    'Gmaj9': ([43, 50, 54, 57, 62], 31),
    'A6sus': ([45, 52, 54, 57, 62], 33),
    'Em9':   ([52, 55, 59, 62, 66], 40),
}


def render(total, chords, pulse_from, pulse_to, sub_from, swells, end_resolve, bpm=100):
    n = int(total * SR)
    mix = np.zeros((n, 2))
    # --- pad: chord blocks with long cross-fades
    for (start, dur, name) in chords:
        notes, _ = CH[name]
        a = int(start * SR); m = int((dur + 1.2) * SR)
        m = min(m, n - a)
        if m <= 0:
            continue
        e = env_adsr(m, int(1.4 * SR), int(1.6 * SR))
        for k, note in enumerate(notes):
            v = pad_voice(hz(note), m) * e * 0.055
            pan = 0.5 + 0.35 * np.sin(k * 1.7)
            mix[a:a + m, 0] += v * (1 - pan)
            mix[a:a + m, 1] += v * pan
    # --- pulse: soft 8th-note plucks on chord tones
    step = 60 / bpm / 2
    t = pulse_from
    i = 0
    while t < pulse_to:
        name = next(nm for (s, d, nm) in chords if s <= t < s + d) if any(s <= t < s + d for (s, d, _) in chords) else chords[-1][2]
        notes, _ = CH[name]
        pattern = [notes[2] + 12, notes[3] + 12, notes[4] + 12, notes[3] + 12]
        f = hz(pattern[i % 4])
        a = int(t * SR); m = min(int(0.9 * SR), n - a)
        vel = 0.030 * (0.75 + 0.25 * ((i % 2) == 0))
        # gentle fade in of the pulse over its first 2 s and out over its last 1.5 s
        vel *= min(1, (t - pulse_from) / 2.0) * min(1, (pulse_to - t) / 1.5)
        p = pluck(f, m) * vel
        pan = 0.35 if i % 2 else 0.65
        mix[a:a + m, 0] += p * (1 - pan)
        mix[a:a + m, 1] += p * pan
        t += step; i += 1
    # --- sub: sine on chord roots from sub_from
    for (start, dur, name) in chords:
        if start + dur <= sub_from:
            continue
        _, root = CH[name]
        s0 = max(start, sub_from)
        a = int(s0 * SR); m = min(int((start + dur - s0 + 0.4) * SR), n - a)
        tt = np.arange(m) / SR
        v = np.sin(2 * np.pi * hz(root) * tt) * env_adsr(m, int(0.6 * SR), int(0.5 * SR)) * 0.07
        mix[a:a + m, 0] += v; mix[a:a + m, 1] += v
    # --- airy swells (filtered noise) leading into cuts
    for (at, length) in swells:
        m = int(length * SR); a = int((at - length) * SR)
        if a < 0:
            continue
        noise = highpass(lowpass(rng.standard_normal((m, 2)), 7000), 1200)
        e = np.linspace(0, 1, m) ** 2.2
        mix[a:a + m] += noise * e[:, None] * 0.010
    # --- end resolve: a soft high bell chord at the end card
    if end_resolve is not None:
        a = int(end_resolve * SR); m = n - a
        tt = np.arange(m) / SR
        for note in (74, 78, 81, 85):
            b = np.sin(2 * np.pi * hz(note) * tt) * np.exp(-tt * 0.9) * (1 - np.exp(-tt * 60)) * 0.018
            mix[a:, 0] += b; mix[a:, 1] += b
    mix = reverb(mix, mix=0.38)
    mix = lowpass(mix.T, 9000).T
    # master fades
    fi = int(1.2 * SR); fo = int(2.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None] ** 2
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    mix *= 0.56 / np.max(np.abs(mix))       # master about -6 dBFS peak; the films dip it under the voice
    return mix


def save(name, x):
    wavfile.write(os.path.join(OUT, name), SR, (x * 32767).astype(np.int16))
    print('wrote', name, round(len(x) / SR, 2), 's')


# App film: cuts at 3.6 / 7.8 / 14.0 / 20.0 / 23.8 / 26.4, total 30.0
app = render(
    30.0,
    chords=[(0, 3.6, 'Bm9'), (3.6, 4.2, 'Dmaj9'), (7.8, 6.2, 'Gmaj9'), (14.0, 6.0, 'Bm9'),
            (20.0, 3.8, 'Gmaj9'), (23.8, 2.6, 'A6sus'), (26.4, 3.6, 'Dmaj9')],
    pulse_from=3.6, pulse_to=26.4, sub_from=3.6,
    swells=[(3.6, 1.6), (14.0, 1.2), (26.4, 1.4)], end_resolve=26.4)
save('music-app.wav', app)

# USSD film (continuation): same key, opens where the app film resolved.
# cuts: 2.6 "They use these" / 5.2 "Remember these?" / 7.4 "We didn't forget" / 9.6 dial / 14.4 menu / 18.0 NID / 21.6 result / 25.2 end
ussd = render(
    28.8,
    chords=[(0, 2.6, 'Dmaj9'), (2.6, 2.6, 'Bm9'), (5.2, 2.2, 'Em9'), (7.4, 2.2, 'A6sus'), (9.6, 4.8, 'Dmaj9'),
            (14.4, 3.6, 'Gmaj9'), (18.0, 3.6, 'Bm9'), (21.6, 3.6, 'Gmaj9'), (25.2, 3.6, 'Dmaj9')],
    pulse_from=9.6, pulse_to=25.2, sub_from=7.4,
    swells=[(7.4, 1.4), (9.6, 1.0), (25.2, 1.4)], end_resolve=25.2)
save('music-ussd.wav', ussd)
