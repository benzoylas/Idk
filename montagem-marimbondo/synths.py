"""Instruments. Every sound is generated from oscillators and noise."""
import numpy as np
from numba import njit
from scipy import signal
from dsp import *


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _rng(seed):
    return np.random.default_rng(seed)


def _xf(t, t0, tau):
    """0->1 exponential approach starting at t0."""
    return np.where(t < t0, 0, 1 - np.exp(-np.maximum(t - t0, 0) / tau))


# ------------------------------------------------------------------ low end
def kick808(f0, dur, f1=None, slide_at=0.5, decay=0.42, drive=5.0, tone=2600, punch=1.0, seed=0):
    """Tuned kick-bass. Returns (clean sub, grit). Both come from ONE phase, so their
    fundamentals add instead of cancelling. f1 = pitch to slide to, slide_at = fraction of dur."""
    t = _t(dur + 0.012)
    f = np.full(len(t), float(f0))
    if f1 is not None:
        f = f0 * (f1 / f0) ** _xf(t, dur * slide_at, 0.028)
    f = f * (1 + punch * (2.6 * np.exp(-t / 0.011) + 0.75 * np.exp(-t / 0.038)))
    ph = TAU * np.cumsum(f) / SR
    env = np.exp(-t / decay) * np.minimum(1, t / 0.0012)
    gate = np.clip((dur + 0.010 - t) / 0.012, 0, 1)
    sub = np.sin(ph) * env * gate
    # grit: push a slightly asymmetric wave into a hard rail, then a closing low-pass ("bwow")
    raw = np.sin(ph) + 0.22 * np.sin(2 * ph + 0.6)
    g = hard_sat(raw * (0.35 + 0.65 * np.exp(-t / (decay * 1.3))) + 0.10, drive, knee=0.55)
    g = vlp(g - g.mean(), tone * (0.30 + 0.70 * np.exp(-t / 0.10)) + 1500 * np.exp(-t / 0.012), 0.9)
    g = g * np.minimum(1, t / 0.0008) * np.exp(-t / (decay * 1.15)) * gate
    n = _rng(seed).standard_normal(len(t))
    click = bp(n, 2200, 9000) * np.exp(-t / 0.0045) * 0.95 + np.sin(TAU * 1350 * t) * np.exp(-t / 0.004) * 0.35
    return sub, g + click * punch * 0.55


# -------------------------------------------------------------------- drums
def clap(seed=0, bright=1.0, tail=0.085):
    """'Tcha': flammed noise + snare body + conga-like slap."""
    r = _rng(seed)
    t = _t(0.34)
    n = len(t)
    env = np.zeros(n)
    for k, (d, a) in enumerate(((0, .75), (.0085, .85), (.0175, 1.0))):
        i = int(d * SR)
        env[i:] = np.maximum(env[i:], a * np.exp(-t[:n - i] / (0.0055 if k < 2 else tail * .45)))
    mid = r.standard_normal(n)
    out = np.zeros((2, n))
    body = (np.sin(TAU * np.cumsum(196 * (1 + .55 * np.exp(-t / .012))) / SR) * np.exp(-t / .050) * .75
            + np.sin(TAU * np.cumsum(405 * (1 + .30 * np.exp(-t / .009))) / SR) * np.exp(-t / .026) * .50)
    for c in range(2):
        nz = mid * .8 + r.standard_normal(n) * .6
        crack = peak(bp(nz, 1100, 11000 * bright), 3300, 6, .9)
        out[c] = crack * env * .55 + hp(nz, 5500) * np.exp(-t / (tail * 1.1)) * .22
    return fade(tanh_sat(out + body, 2.2), .0003, .04)


def snare(seed=0):
    r = _rng(seed)
    t = _t(.2)
    b = np.sin(TAU * np.cumsum(215 * (1 + .7 * np.exp(-t / .01))) / SR) * np.exp(-t / .05)
    return stereo(fade(tanh_sat(b * .8 + bp(r.standard_normal(len(t)), 1200, 9000) * np.exp(-t / .045) * .5, 2.0), .0003, .03))


def conga(f=220, slap=.4, decay=.11, seed=0):
    t = _t(.36)
    fr = f * (1 + .16 * np.exp(-t / .018))
    ph = TAU * np.cumsum(fr) / SR
    x = sum(a * np.sin(ph * m) * np.exp(-t / (decay * d)) for m, a, d in
            ((1, 1, 1), (1.593, .45, .55), (2.136, .28, .38), (2.653, .18, .28), (3.16, .12, .2)))
    x += bp(_rng(seed).standard_normal(len(t)), 1500, 6500) * np.exp(-t / .006) * slap
    return fade(tanh_sat(x * .7, 1.8), .0004, .05)


def hat(open_=False, seed=0):
    t = _t(.28 if open_ else .07)
    f = np.ones(len(t))
    m = sum(pulse(f * q * 1.41, f * .5, SR, i * .13) for i, q in enumerate((205.3, 304.4, 369.6, 522.7, 540, 800)))
    x = hp(m * .10 + _rng(seed).standard_normal(len(t)) * .5, 7200, 4)
    return fade(x * np.exp(-t / (.085 if open_ else .016)), .0004, .01)


def shaker(seed=0, a=.012):
    t = _t(.085)
    return fade(bp(_rng(seed).standard_normal(len(t)), 4800, 11000) * np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / .018) * .6)


def crash(sec=2.2, seed=0):
    r = _rng(seed)
    t = _t(sec)
    f = np.ones(len(t))
    m = sum(pulse(f * q, f * .5, SR, i * .17) for i, q in enumerate((613, 887, 1219, 1733, 2411, 3307)))
    return fade(np.stack([hp(r.standard_normal(len(t)) * .5 + m * .07, 3200, 2) for _ in range(2)])
                * (np.exp(-t / (sec * .22)) * .8 + .2 * np.exp(-t / .03)), .0005, .2)


# ----------------------------------------------------------------- melodic
def hornet(notes, total, bright=1.0, buzz=1.0, drive=3.0, seed=0, octave=0):
    """Monophonic lead. notes = [(start_s, dur_s, midi, vel, glide_s, tail_semitones)].
    tail_semitones bends the end of the note (the hornet 'dive')."""
    K = 2
    sr = SR * K
    n = int(total * sr)
    f = np.full(n, 440.0)
    amp = np.zeros(n)
    flt = np.zeros(n)
    sus = np.zeros(n)
    prev = None
    for s, d, m, v, gl, tail in notes:
        i, j = int(s * sr), min(int((s + d) * sr), n)
        if j <= i:
            continue
        t = np.arange(j - i) / sr
        target = midi(m + 12 * octave)
        start = prev if (gl > 0 and prev) else target * 2 ** (-.9 / 12)   # short scoop up into the note
        tau = gl if gl > 0 else .006
        ff = target * (start / target) ** np.exp(-t / tau)
        if tail:
            x = np.clip((t - d * .35) / (d * .65), 0, 1)
            ff = ff * 2 ** (tail * x ** 1.6 / 12)
        f[i:j] = ff
        f[j:] = ff[-1]
        a = np.minimum(1, t / .0025) * (.72 + .28 * np.exp(-t / .05)) * np.clip((d - t) / .010, 0, 1)
        amp[i:j] = np.maximum(amp[i:j], a * v)
        flt[i:j] = np.exp(-t / .075)
        sus[i:j] = np.clip((t - .09) / .10, 0, 1)
        prev = target
    T = np.arange(n) / sr
    # wing flutter: fast shallow vibrato that only appears on held notes
    f = f * 2 ** ((.22 * sus * np.sin(TAU * 31 * T) + .10 * sus * np.sin(TAU * 5.6 * T)) / 12 * buzz)
    r = _rng(seed)
    out = []
    for side in range(2):
        dt = 1 if side else -1
        o = (saw(f * 2 ** (dt * 7 / 1200), sr, r.random()) * .55
             + saw(f * 2 ** (-dt * 3 / 1200), sr, .3) * .55
             + pulse(f, .28 + .12 * np.sin(TAU * 1.7 * T), sr, .6) * .5
             + pulse(f * .5, np.full(n, .5), sr, .1) * .22)
        o *= 1 - .30 * buzz * (.35 + .65 * sus) * (.5 + .5 * np.sin(TAU * 69.3 * T + side))  # buzzing AM
        o = vlp(o, (1900 + 5200 * flt) * bright, 1.3, sr) * amp
        o = np.tanh(o * drive + .15) - np.tanh(.15)
        o = peak(o, 1150, 5, 1.4, sr)             # nasal formant, gives it a "throat"
        o = peak(o, 2900, 4, 1.8, sr)
        o = np.tanh(o * 1.1)
        out.append(signal.resample_poly(o, 1, K))
    o = hp(np.stack(out), 260, 2)
    return o * np.clip(np.interp(np.arange(o.shape[1]) / SR, T[::64], signal.lfilter([.05], [1, -.95], amp[::64]) * 3), 0, 1) * .8


def cowbell(m, dur=.25, seed=0):
    f = midi(m)
    t = _t(dur + .15)
    o = np.ones(len(t))
    x = pulse(o * f, o * .5, SR) + pulse(o * f * 1.504, o * .5, SR, .3) * .75
    x = vbp(x, min(f * 2.6, 6000), .9) + x * .25
    return fade(tanh_sat(x * (.55 * np.exp(-t / .018) + .45 * np.exp(-t / (dur * .55))), 2.4), .0005, .05)


def agogo(m, decay=.16):
    f = midi(m)
    t = _t(.6)
    x = sum(a * np.sin(TAU * f * r * t) * np.exp(-t / (decay * d)) for r, a, d in
            ((1, 1, 1), (2.03, .45, .7), (2.71, .5, .5), (4.15, .30, .3), (5.43, .18, .18)))
    return fade(tanh_sat(x * .6, 1.7), .0006, .05)


def pluck(m, dur=.5, bright=1.0):
    f = midi(m)
    t = _t(dur)
    o = np.ones(len(t)) * f
    x = saw(o * 1.003, SR) + saw(o * .997, SR, .4) + np.sin(TAU * 2 * f * t) * .5
    return fade(vlp(x, 350 + 3800 * bright * np.exp(-t / .07), 1.2) * np.exp(-t / (dur * .35)) * .4, .001, .03)


def pad(ms, dur, cut0=500, cut1=1400, seed=0):
    r = _rng(seed)
    n = int(dur * SR)
    out = np.zeros((2, n))
    for m in ms:
        for c in range(2):
            for _ in range(3):
                drift = 2 ** ((r.uniform(-9, 9) + 4 * np.sin(TAU * r.uniform(.1, .3) * np.arange(n) / SR + r.random() * 6)) / 1200)
                out[c] += saw(midi(m) * drift, SR, r.random())
    cut = np.geomspace(cut0, cut1, n)
    return np.stack([vlp(o, cut, .9) for o in out]) * .09 / np.sqrt(len(ms) / 3)


# -------------------------------------------------------------------- voice
@njit(cache=True)
def _voice_core(f0, voic, asp, fm, bw, tilt, sr, noise):
    """Glottal flow-derivative pulses through five cascaded, time-varying resonators."""
    n = len(f0)
    out = np.empty(n)
    nf = fm.shape[0]
    y1 = np.zeros(nf)
    y2 = np.zeros(nf)
    p = 0.0
    lpz = 0.0
    oq = 0.56
    for i in range(n):
        p += f0[i] / sr
        if p >= 1:
            p -= 1
        src = 0.0
        if p < oq:
            u = p / oq
            src = 2 * u - 3 * u * u
        x = src * voic[i] + noise[i] * asp[i] * (1.0 if p < oq else .35)
        lpz += (x - lpz) * tilt
        x = lpz
        for k in range(nf):
            r = np.exp(-np.pi * bw[k, i] / sr)
            b = 2 * r * np.cos(2 * np.pi * fm[k, i] / sr)
            c = -r * r
            y = (1 - b - c) * x + b * y1[k] + c * y2[k]
            y2[k] = y1[k]
            y1[k] = y
            x = y
        out[i] = x
    return out


V = dict(a=(790, 1290, 2550, 3500, 4500), e=(430, 2050, 2650, 3550, 4500), E=(590, 1850, 2600, 3500, 4500),
         o=(460, 860, 2500, 3400, 4400), i=(310, 2250, 2950, 3600, 4500), u=(330, 760, 2350, 3300, 4400),
         m=(260, 1050, 2200, 3100, 4300), v=(300, 1150, 2350, 3300, 4400))

# (seconds, vowel target, voicing, aspiration, frication) -- durations scale with `stretch`
SYL = {
    "e":    [(0, "E", 0, .1, 0), (.02, "E", 1, .05, 0), (.07, "e", 1, .03, 0), (.24, "e", .9, .03, 0), (.30, "e", 0, .05, 0)],
    "o":    [(0, "o", 0, .1, 0), (.02, "o", 1, .05, 0), (.24, "o", .9, .03, 0), (.30, "u", 0, .04, 0)],
    "a":    [(0, "a", 0, .15, 0), (.02, "a", 1, .06, 0), (.24, "a", .9, .05, 0), (.32, "a", 0, .08, 0)],
    "vai":  [(0, "v", .0, .0, .25), (.02, "v", .30, .03, .35), (.065, "v", .35, .03, .30), (.085, "a", 1, .05, 0),
             (.20, "a", 1, .05, 0), (.29, "i", .85, .04, 0), (.37, "i", .6, .04, 0), (.42, "i", 0, .04, 0)],
    "toma": [(0, "o", 0, 0, 0), (.004, "o", 0, .1, 1.6), (.014, "o", 0, .35, .25), (.030, "o", 1, .06, 0), (.120, "o", 1, .03, 0),
             (.135, "m", .55, 0, 0), (.190, "m", .55, 0, 0), (.205, "a", 1, .05, 0), (.34, "a", .9, .05, 0), (.42, "a", 0, .08, 0)],
}


def voice(syl, f0=220, contour=(1.0, 1.14, 1.05, .86), stretch=1.0, tract=1.0, seed=0, rough=1.0, sing=False):
    """One shouted or sung syllable. tract > 1 = smaller mouth (formants move up)."""
    K = 2
    sr = SR * K
    keys = SYL[syl]
    T = np.array([k[0] for k in keys]) * stretch
    n = int((T[-1] + .03) * sr)
    t = np.arange(n) / sr
    r = _rng(seed)
    smooth = lambda y, c=40: lp(y, c, 1, sr) if n > 50 else y
    fm = np.stack([np.interp(t, T, [V[k[1]][j] for k in keys]) * tract for j in range(5)])
    fm[0] = np.maximum(fm[0], 1.02 * f0 * max(contour))             # shouting pulls F1 up with pitch
    bw = np.stack([np.full(n, float(b)) for b in (95, 110, 150, 220, 320)])
    nas = np.interp(t, T, [1.0 if k[1] == "m" else 0.0 for k in keys])
    bw[0] += 60 * nas
    bw[1] += 400 * nas
    voic = smooth(np.interp(t, T, [k[2] for k in keys]), 90)
    asp = np.interp(t, T, [k[3] for k in keys])
    fric = np.interp(t, T, [k[4] for k in keys])
    c = np.interp(t, np.linspace(0, T[-1], len(contour)), contour)
    jit = lp(r.standard_normal(n), 35, 1, sr)
    jit /= jit.std()
    if sing:
        c = 1 - .06 * np.exp(-t / .018) + .006 * np.sin(TAU * 5.5 * t) * np.clip((t - .12) / .1, 0, 1)
    ff = f0 * c * (1 + .011 * rough * jit)
    nz = r.standard_normal(n)
    x = _voice_core(ff, voic, asp * .5, fm, bw, .55, sr, nz)
    x = x + bp(nz, 3800, 9000, 2, sr) * fric * .05
    x = np.diff(x, prepend=0) * 6 + x * .5                          # lip radiation
    x = signal.resample_poly(x, 1, K)
    x = x / (np.abs(x).max() + 1e-9)
    return fade(tanh_sat(x, 1.0 + 1.6 * rough), .001, .012)


def gang(syl, f0=210, n=5, seed=0, stretch=1.0, **kw):
    """Several different 'people' shouting the same syllable."""
    r = _rng(100 + seed)
    out = np.zeros((2, int(1.2 * stretch * SR) + SR // 4))
    for k in range(n):
        v = voice(syl, f0 * (1 if k == 0 else r.uniform(.86, 1.22)), tract=1.02 if k == 0 else r.uniform(.93, 1.14),
                  stretch=stretch * r.uniform(.94, 1.08), seed=seed * 31 + k, **kw)
        d = 0 if k == 0 else int(r.uniform(.002, .018) * SR)
        out[:, d:d + len(v)] += pan(v, 0 if k == 0 else r.uniform(-.8, .8)) * (1 if k == 0 else .5)
    return out / 1.9


# ---------------------------------------------------------------------- fx
def riser(dur, seed=0, f0=350, f1=9000, gate_hz=None, pitch=None):
    r = _rng(seed)
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    out = np.stack([vbp(r.standard_normal(n), f0 * (f1 / f0) ** x, 1.3) for _ in range(2)]) * .5
    if pitch:
        out += saw(midi(pitch) * 2 ** (2 * x ** 1.5), SR) * .07
    out = out * (x ** 2.2)
    if gate_hz:
        out *= .35 + .65 * (signal.sawtooth(TAU * gate_hz * np.arange(n) / SR, 0) * .5 + .5)
    return fade(out, .01, .004)


def impact(seed=0):
    t = _t(1.6)
    b = np.sin(TAU * np.cumsum(38 + 70 * np.exp(-t / .07)) / SR) * np.exp(-t / .38)
    nz = lp(_rng(seed).standard_normal((2, len(t))), 2200) * np.exp(-t / .16) * .8
    return fade(tanh_sat(b * .9 + nz, 2), .0005, .2)


def siren(dur, lo=620, hi=1180, rate=1.0):
    t = _t(dur)
    f = np.exp(lp(np.log(lo) + np.log(hi / lo) * (.5 + .5 * signal.sawtooth(TAU * rate * t - np.pi / 2, .5)), 30, 1))
    f[:200] = f[200]
    return fade(tanh_sat(pulse(f, np.full(len(t), .5), SR) * .3 + np.sin(TAU * np.cumsum(f) / SR) * .6, 1.6), .01, .05)


def tape_stop(x, start, dur):
    """Slow the signal to a halt from sample `start` over `dur` seconds, then silence."""
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    pos = start + np.cumsum((1 - u) ** 1.3)
    out = x.copy()
    idx = np.arange(x.shape[1])
    for c in range(x.shape[0]):
        out[c, start:start + n] = np.interp(pos, idx, x[c]) * (1 - u ** 4)
    out[:, start + n:] = 0
    return out
