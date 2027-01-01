"""Step sequencer, stems, mixdown and master."""
import functools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import soundfile as sf
from dsp import *
import synths as S

BPM = 130
STEP = 60 / BPM / 4            # one 16th, seconds
BAR = 16 * STEP
STEMS = ("sub", "grit", "clap", "perc", "hats", "lead", "bell", "vox", "pad", "fx")

clap = functools.lru_cache(None)(S.clap)
hat = functools.lru_cache(None)(S.hat)
shaker = functools.lru_cache(None)(S.shaker)
conga = functools.lru_cache(None)(S.conga)
snare = functools.lru_cache(None)(S.snare)
cowbell = functools.lru_cache(None)(S.cowbell)
agogo = functools.lru_cache(None)(S.agogo)
gang = functools.lru_cache(None)(S.gang)
voice = functools.lru_cache(None)(S.voice)
crash = functools.lru_cache(None)(S.crash)
k808 = functools.lru_cache(None)(S.kick808)

A1, Bb1, C2, D2, Eb2, E1, F1, G1 = (midi(m) for m in (33, 34, 36, 38, 39, 28, 29, 31))


class Track:
    def __init__(self, bars, tail=1.5, seed=7):
        self.n = int((bars * BAR + tail) * SR)
        self.s = {k: np.zeros((2, self.n)) for k in STEMS}
        self.kicks = []                                  # (seconds, depth) for the side-chain
        self.r = np.random.default_rng(seed)
        self.events = []                                 # (stem, nominal_s, actual_s) for the timing report

    def add(self, stem, x, bar, step=0.0, gain=1.0, p=0.0, late=0.0, log=None):
        t0 = (bar * 16 + step) * STEP
        t = max(0, t0 + late)
        i = int(round(t * SR))
        if x.ndim == 1:
            x = pan(x, p) if p else stereo(x)
        m = min(x.shape[1], self.n - i)
        if m > 0:
            self.s[stem][:, i:i + m] += x[:, :m] * gain
        if log:
            self.events.append((log, t0, t))

    def k(self, bar, step, f=A1, dur=3.0, f1=None, at=.5, g=1.0, **kw):
        """808 hit, dur in steps. Starts cut off any 808 still ringing (mono voice)."""
        i = int(round((bar * 16 + step) * STEP * SR))
        for st in ("sub", "grit"):
            f_n = 90
            self.s[st][:, i - f_n:i] *= np.linspace(1, 0, f_n) if i >= f_n else 1
            self.s[st][:, i:] = 0
        sub, grit = k808(float(f), dur * STEP, None if f1 is None else float(f1), at, **kw)
        self.add("sub", sub, bar, step, g)
        self.add("grit", grit, bar, step, g, log="kick")
        self.kicks.append(((bar * 16 + step) * STEP, 1.0))

    def phrase(self, stem, bar, notes, bars=1, gain=1.0, **kw):
        """notes = [(step, dur_steps, midi, glide_ms, tail_semitones, vel)], trailing fields optional."""
        ev = []
        for nt in notes:
            s, d, m, gl, tail, v = tuple(nt) + (0, 0, 1.0)[len(nt) - 3:]
            ev.append((s * STEP, d * STEP * .96, m, v, gl / 1000, tail))
        self.add(stem, S.hornet(ev, bars * BAR + .05, **kw), bar, 0, gain)

    def cut(self, bar, step, steps, stems=STEMS):
        """Hard mute with 3 ms edges."""
        i, j = (int((bar * 16 + q) * STEP * SR) for q in (step, step + steps))
        e = 130
        for st in stems:
            x = self.s[st]
            x[:, i:i + e] *= np.linspace(1, 0, e)
            x[:, i + e:j] = 0

    def stutter(self, bar, step, steps, slice_steps, stems):
        i = int(round((bar * 16 + step) * STEP * SR))
        L = int(round(slice_steps * STEP * SR))
        for st in stems:
            sl = fade(self.s[st][:, i:i + L], .001, .003)
            for k in range(int(round(steps / slice_steps))):
                a = int(round((bar * 16 + step + k * slice_steps) * STEP * SR))
                self.s[st][:, a:a + L] = sl[:, :self.n - a]


def duck(tr, depth, rec=.13, times=None):
    g = np.ones(tr.n)
    m = int(rec * 2.2 * SR)
    t = np.arange(m) / SR
    shape = 1 - depth * np.exp(-(t / rec) ** 2 * 2)
    for s in (times or [k[0] for k in tr.kicks]):
        i = int(s * SR)
        k = min(m, tr.n - i)
        g[i:i + k] = np.minimum(g[i:i + k], shape[:k])
        h = min(60, i)
        if h:
            g[i - h:i] = np.minimum(g[i - h:i], np.linspace(1, shape[0], h))
    return g


# mix settings live in one dict so each revision is a readable diff
MIX = dict(sub=.80, grit=.52, clap=.56, perc=.34, hats=.50, lead=.35, bell=.30, vox=.46, pad=.50, fx=.42,
           duck_lead=.50, duck_pad=.75, duck_vox=.25, duck_clap=.45,
           lead_rev=.10, lead_dly=.16, vox_rev=.16, vox_dly=.14, clap_rev=.16, bell_rev=.18, pad_rev=.5,
           master_drive=4.5, bass_drive=4.0, bass_level=.82, ceiling=-1.3, air=2.5)

IR_ROOM = make_ir(.38, 350, 8000, .004, 3)
IR_HALL = make_ir(1.9, 320, 6500, .022, 4)


def process(tr, M=MIX, mutes=()):
    """Per-stem processing. mutes = [(start_s, end_s)] where even reverb tails must be silent."""
    s = tr.s
    claps = [e[1] for e in tr.events if e[0] == "clap"] or [0]
    d = duck(tr, M["duck_lead"]) * duck(tr, M["duck_clap"], .045, claps)

    def clap_():
        c = s["clap"] * M["clap"]
        return c + conv(hp(c, 400), IR_ROOM) * M["clap_rev"]

    def perc():
        c = hp(s["perc"], 130) * M["perc"]
        return c + conv(c, IR_ROOM) * .15

    def lead():
        c = s["lead"] * M["lead"]
        return (c + pingpong(c, 3 * STEP, .42, 5) * M["lead_dly"] + conv(hp(c, 500), IR_HALL) * M["lead_rev"]) * d

    def bell():
        c = s["bell"] * M["bell"]
        return (c + pingpong(c, 3 * STEP, .4, 4) * .2 + conv(hp(c, 500), IR_HALL) * M["bell_rev"]) * d

    def vox():
        c = peak(hp(s["vox"], 190) * M["vox"], 2600, 2.5, .9)
        return (c + pingpong(c, 3 * STEP, .4, 5, 3500, 600) * M["vox_dly"]
                + conv(hp(c, 500), IR_HALL) * M["vox_rev"]) * duck(tr, M["duck_vox"])

    def pad_():
        c = hp(s["pad"], 160) * M["pad"]
        return (c + conv(c, IR_HALL) * M["pad_rev"]) * duck(tr, M["duck_pad"])

    chains = dict(sub=lambda: lp(s["sub"], 150, 2) * M["sub"], grit=lambda: peak(s["grit"], 330, -3.5, 1.0) * M["grit"],
                  clap=clap_, perc=perc, hats=lambda: s["hats"] * M["hats"], lead=lead, bell=bell, vox=vox, pad=pad_,
                  fx=lambda: s["fx"] * M["fx"] + conv(hp(s["fx"], 400), IR_HALL) * M["fx"] * .12)
    g = np.ones(tr.n)
    for a, b in mutes:
        i, j = int(a * SR), int(b * SR)
        g[i:j] = 0
        g[i:i + 220] = np.linspace(1, 0, 220)
    with ThreadPoolExecutor(4) as ex:
        return {k: f.result() * g for k, f in {k: ex.submit(c) for k, c in chains.items()}.items()}


def mono_low(x, fc=120):
    m, sd = x.mean(0), (x[0] - x[1]) / 2
    sd = hp(sd, fc, 2)
    return np.stack([m + sd, m - sd])


def master(x, M=MIX):
    x = mono_low(hp(x, 27, 2))
    x = compress(x, thr=-14, ratio=1.8, att_ms=18, rel_ms=120, hpf=110)
    x = shelf(x, 7500, M["air"])
    # Two stages of clipping. The bass is clipped against itself first; otherwise every 55 Hz swing
    # shoves the hook into the rail and the whole thing turns to mush.
    # Causal Linkwitz-Riley split: a linear-phase one would pre-echo into the silence before each drop.
    low, high = lp(lp(x, 140), 140), hp(hp(x, 140), 140)
    low = lp(hard_sat(low, db(M["bass_drive"]), knee=.45), 400, 1) * M["bass_level"]
    x = hard_sat(high * db(M["master_drive"]) + low, 1.0, knee=.62) * db(M["ceiling"] - .3)
    x = hp(x, 5, 1)                                       # DC only: a higher corner would tilt the flat tops back up
    return limiter(x, M["ceiling"])


def save(path, x, seed=0):
    r = np.random.default_rng(seed)
    d = (r.random(x.shape) - r.random(x.shape)) / 32768      # TPDF dither
    sf.write(path, (x + d).clip(-1, 1).T, SR, subtype="PCM_16")
