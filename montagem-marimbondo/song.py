"""MONTAGEM MARIMBONDO -- arrangement. 130 BPM, A phrygian/blues, 48 bars.

 0- 3 intro     hook alone behind a filter, roll, shout, silence
 4-11 drop 1    beat A, hook x2
12-19 drop 1b   lead and sung voice trade bars, busier 808
20-23 break     hook at half speed on a pluck, pad
24-25 build     roll, riser, silence
26-33 drop 2    beat B (four on the floor), rewritten hook
34-37 meio-tempo half-time, lead an octave down
38-45 final     both beats, both hooks, agogô in 3-against-4
46-47 outro     tape stop
"""
from mix import *

BARS = 48
SECTIONS = [("intro", 0, 4), ("drop1", 4, 12), ("drop1b", 12, 20), ("break", 20, 24), ("build", 24, 26),
            ("drop2", 26, 34), ("halftime", 34, 38), ("final", 38, 46), ("outro", 46, 48)]

# ------------------------------------------------------------------- the hook
# (step, length, midi, glide_ms, tail_semitones). Rhythm 0 3 6 8 10 12 = the drum cell itself.
H_A = [(0, 2, 69), (3, 2, 69), (6, 2, 75), (8, 2, 74, 18), (10, 2, 72, 18), (12, 3.2, 69, 22)]
H_B = [(0, 2, 69), (3, 2, 69), (6, 2, 75), (8, 2, 74, 18), (10, 2, 77, 18), (12, 4, 76, 30, -12)]
H_T = [(0, 2.6, 76), (3, 2.6, 75, 15), (6, 2, 74, 15), (8, 2, 72, 15), (10, 2, 70, 15), (12, 3.6, 69, 22)]
HOOK = (H_A, H_B, H_A, H_T)
# second-half rewrite: octave-up stabs, gallop pickups, chromatic second bar
V_A = [(0, 1.6, 81), (3, 1.6, 81), (6, 2, 75), (8, 2, 74, 18), (10, 2, 72, 18), (12, 1.6, 69, 22), (14, 1, 72), (15, 1, 74)]
V_B = [(0, 1.6, 81), (3, 1.6, 81), (6, 2, 77), (8, 2, 76, 18), (10, 2, 75, 18), (12, 4, 74, 25, -17)]
V_T = [(0, 1.5, 76), (2, 1, 76), (3, 1.5, 75), (5, 1, 75), (6, 2, 74, 15), (8, 2, 72, 15), (10, 1, 70), (11, 1, 70), (12, 3.6, 69, 22)]
HOOK2 = (V_A, V_B, V_A, V_T)


def hats(t, b, shake=1.0, opens=(), closed=(), g=1.0):
    for s in range(16):
        if shake:
            t.add("hats", shaker(s % 4), b, s, shake * (.95 if s % 4 == 2 else .48) * t.r.uniform(.9, 1.1), .28, late=.009 if s % 2 else 0)
    for s in closed:
        t.add("hats", hat(False, s % 5), b, s, .8 * g * t.r.uniform(.85, 1.1), -.2, late=.006 if s % 2 else 0)
    for s in opens:
        t.add("hats", hat(True, s % 3), b, s, .8 * g, -.1)


def claps(t, b, steps, g=1.0):
    for s in steps:
        t.add("clap", clap(int(s) % 3), b, s, g * (.82 if s in (3, 11) else 1), log="clap")


def congas(t, b, hits, g=1.0):
    for s, f in hits:
        t.add("perc", conga(f), b, s, g * t.r.uniform(.85, 1.1), -.35 if f < 250 else .3, late=.005)


def beat_a(t, b, turn, busy=False):
    """kick 0 | clap 3 6 | kick 8 10 | clap 12"""
    tail = {0: (C2, A1), 1: (Bb1, A1), 2: (C2, A1), 3: (G1, A1)}[turn]
    t.k(b, 0, A1, 5 if not busy else 4, decay=.30)
    if busy:
        t.k(b, 5, A1, 1.5, Eb2, .3, g=.85, decay=.25)
    t.k(b, 8, A1, 1.5, decay=.22)
    t.k(b, 10, tail[0], 4.6 if not busy else 3.2, tail[1], .36, decay=.30)
    if busy:
        t.k(b, 14, G1 if turn % 2 else A1, 1.5, g=.9, decay=.22)
    claps(t, b, (3, 6, 12))


def beat_b(t, b, turn, gallop=False):
    """four on the floor | clap 3 6 11 14"""
    roots = ((A1, A1, A1, A1), (A1, Bb1, A1, D2), (A1, A1, A1, C2), (A1, C2, Bb1, A1))[turn]
    for i, f in enumerate(roots):
        t.k(b, 4 * i, f, 2.7, decay=.24)
    if gallop:
        for s in (13, 14, 15):
            t.k(b, s, A1, .9, decay=.12, g=.9)
    claps(t, b, (3, 6, 11, 14))


def beat_c(t, b, turn):
    """climax: the 808 plays the hook in unison with the lead, claps go to a plain backbeat"""
    riff = ((A1, A1, Eb2, D2, C2, A1), (A1, A1, Eb2, D2, midi(41), midi(40)), (A1, A1, Eb2, D2, C2, A1), (midi(40), Eb2, D2, C2, Bb1, A1))[turn]
    for s, f, d in zip((0, 3, 6, 8, 10, 12), riff, (2.5, 2.5, 1.6, 1.6, 1.6, 3.4)):
        t.k(b, s, f, d, E1 if (turn == 1 and s == 12) else None, .4, decay=.26, g=.88)
    claps(t, b, (4, 12))
    claps(t, b, (7, 15), .45)


def sung(t, b, notes, g=.46, seed=0):
    for s, syl, m, st in notes:
        for det, p, gg in ((1, 0, 1), (1.007, -.7, .6), (.993, .7, .6)):
            t.add("vox", voice(syl, midi(m) * det, sing=True, stretch=st, seed=s + int(p * 10) + 20 + seed), b, s, g * gg, p)


ANSWER = ([(0, "e", 57, .55), (3, "e", 57, .55), (6, "o", 60, .55), (8, "e", 57, .55), (10, "o", 55, .55), (12, "a", 57, 1.1)],
          [(0, "e", 57, .55), (3, "e", 57, .55), (6, "o", 60, .55), (8, "e", 62, .55), (10, "o", 58, .55), (12, "a", 57, 1.1)])


def build():
    t = Track(BARS)
    mutes = []

    # ---------------------------------------------------------------- intro
    for b in range(3):
        t.phrase("lead", b, (H_A, H_B, H_A)[b], gain=.8, bright=(.26, .42, .75)[b], seed=b)
        t.add("pad", S.pad((45, 52, 57, 60) if b != 1 else (46, 53, 57, 62), BAR, 350, 900, b), b, 0, .8)
    t.add("fx", S.impact(), 0, 0, .9)
    t.add("vox", gang("e", 220, seed=1), 0, 14, .5)
    congas(t, 1, ((3, 220), (6, 260), (12, 220)), .7)
    congas(t, 2, ((0, 180), (3, 220), (6, 260), (8, 180), (10, 180), (12, 260), (14, 330)), .9)
    for s in (0, 2, 4, 5, 6, 7):
        t.add("perc", snare(s % 3), 3, s, .6 + .06 * s)
    for s in np.arange(4, 8, .5):
        t.add("perc", conga(200 + 25 * s), 3, s, .6)
    t.add("fx", S.riser(1.5 * BAR, 1, pitch=45, gate_hz=1 / (2 * STEP)), 2, 0, .9)
    t.add("vox", gang("toma", 200, seed=3), 3, 9, 1.2)
    mutes.append(((3 * 16 + 13) * STEP, 4 * BAR - .001))

    # --------------------------------------------------------------- drop 1
    for b in range(4, 12):
        q = b % 4
        beat_a(t, b, q)
        t.phrase("lead", b, HOOK[q], seed=b)
        hats(t, b, 1, closed=(2, 10) if b < 8 else (2, 4, 10, 14), opens=(14,) if b % 2 else ())
        congas(t, b, ((5, 260), (7, 330), (14, 220), (15, 260)), .8)
        if b >= 8:
            t.add("vox", gang("e", 225, seed=b), b, 4, .55)
    t.add("fx", crash(2.4), 4, 0, .8)
    t.add("fx", S.impact(1), 4, 0, .5)
    t.stutter(7, 12, 4, 1, ("lead",))
    t.add("vox", gang("toma", 200, seed=3), 7, 12, .9)
    # fill out of bar 11
    t.cut(11, 12, 4, ("sub", "grit", "hats"))
    for s, f in ((12, 330), (13, 290), (14, 240), (14.5, 220), (15, 190), (15.5, 170)):
        t.add("perc", conga(f), 11, s, 1.1)

    # -------------------------------------------------------------- drop 1b
    for b in range(12, 20):
        q = b % 4
        beat_a(t, b, q, busy=True)
        if b % 2 == 0:
            t.phrase("lead", b, H_A, seed=b)
        elif b == 19:
            t.phrase("lead", b, H_T, seed=b)
        else:
            sung(t, b, ANSWER[(b // 2) % 2], seed=b)
        hats(t, b, 1, closed=(0, 2, 4, 7, 8, 10, 13), opens=(6, 14))
        congas(t, b, ((1, 220), (7, 330), (9, 260), (15, 330)), .8)
    t.add("fx", crash(2.4, 1), 12, 0, .8)
    # one-beat hole at the half-way point: low end out, conga roll, shout
    t.cut(15, 12, 4, ("sub", "grit", "hats", "clap"))
    for s, f in ((13, 330), (13.5, 290), (14, 260), (14.5, 240), (15, 220), (15.5, 180)):
        t.add("perc", conga(f), 15, s, 1.0)
    t.add("vox", gang("toma", 200, seed=9), 15, 12, .9)

    # ---------------------------------------------------------------- break
    slow = lambda h: [(n[0] * 2 % 16, n[1] * 2, *n[2:]) for n in h]
    for b in range(20, 24):
        src = H_A if b < 22 else H_B
        half = [n for n in src if (n[0] >= 8) == bool(b % 2)]
        for s, d, m, *_ in slow(half):
            t.add("bell", S.pluck(m, .9), b, s, 1.5)
            if b >= 22:
                t.add("bell", S.pluck(m + 12, .7, .7), b, s, .7)
        t.add("pad", S.pad(((45, 52, 57, 60), (45, 52, 57, 60), (46, 53, 58, 62), (43, 50, 55, 58))[b - 20], BAR, 500, 1500, b), b, 0, 1.1)
    t.add("fx", S.impact(2), 20, 0, .9)
    t.add("vox", voice("a", midi(57), sing=True, stretch=3, tract=1.05), 21, 8, .4, -.3)
    congas(t, 22, ((0, 180), (6, 220), (10, 180)), .7)
    congas(t, 23, ((0, 180), (3, 220), (6, 260), (8, 180), (10, 180), (12, 260)), .9)

    # ---------------------------------------------------------------- build
    t.add("fx", S.riser(2.5 * BAR, 4, pitch=45, gate_hz=1 / (2 * STEP)), 23, 0, 1.1)
    for s in range(0, 16, 2):
        t.add("perc", snare(s % 3), 24, s, .45 + .02 * s)
    for s in np.arange(0, 8, .5):
        t.add("perc", snare(int(s * 2) % 3), 25, s, .55 + .05 * s)
    for i, s in enumerate(range(0, 16, 4)):
        t.phrase("lead", 24, [(s, 1.4, 75 + i), (s + 2, 1.4, 74 + i)], gain=.6, bright=.5 + .1 * i, seed=i)
    for i in range(8):
        t.phrase("lead", 25, [(i, .8, 79 + i // 2)], gain=.6, bright=.9, seed=i)
    t.add("vox", gang("toma", 200, seed=9), 25, 9, 1.2)
    mutes.append(((25 * 16 + 13) * STEP, 26 * BAR - .001))

    # --------------------------------------------------------------- drop 2
    for b in range(26, 34):
        q = (b - 26) % 4
        beat_b(t, b, q, gallop=b == 29)
        t.phrase("lead", b, HOOK2[q], seed=b, bright=1.1)
        for s in (0, 3, 6, 8, 10, 12):
            if b >= 30:
                t.add("bell", cowbell({n[0]: n[2] for n in HOOK2[q]}.get(s, 69)), b, s, .8)
        hats(t, b, .7, closed=(0, 1, 4, 5, 8, 9, 12, 13), opens=(2, 6, 10, 14))
        congas(t, b, ((5, 260), (7, 330), (13, 220), (15, 260)), .8)
        if q == 1:
            t.add("vox", gang("e", 230, seed=b), b, 14, .7)
    t.add("fx", crash(2.4, 2), 26, 0, .9)
    t.add("fx", S.impact(3), 26, 0, .6)
    t.stutter(33, 12, 4, .5, ("lead", "bell"))

    # ----------------------------------------------------------- half-time
    low = [[(n[0] * 2 % 16, n[1] * 1.9, *n[2:]) for n in h if (n[0] >= 8) == hi] for h in (H_A, H_B) for hi in (False, True)]
    for i, b in enumerate(range(34, 38)):
        t.k(b, 0, A1, 7, E1 if i % 2 else None, .5)
        t.k(b, 7, A1, 1)
        t.k(b, 10, (C2, G1, Eb2, Bb1)[i], 6, A1, .5)
        claps(t, b, (8,), 1.15)
        t.phrase("lead", b, low[i], octave=-1, bright=.8, drive=4.5, seed=b)
        hats(t, b, .6, closed=(0, 4, 8, 12))
        t.add("vox", gang("e", 200, seed=b), b, 4, .6)
    t.add("fx", crash(2.4, 3), 34, 0, .8)
    t.add("fx", S.siren(2 * BAR), 36, 0, .16)
    for s in np.arange(8, 14, .5):
        t.add("perc", snare(int(s * 2) % 3), 37, s, .4 + .06 * (s - 8))
    t.cut(37, 14, 2)
    mutes.append(((37 * 16 + 14.2) * STEP, 38 * BAR - .001))

    # ---------------------------------------------------------------- final
    cell = (81, 84, 82)
    for b in range(38, 46):
        q = (b - 38) % 4
        (beat_a if b < 42 else beat_c)(t, b, q, **({"busy": True} if b < 42 else {}))
        t.phrase("lead", b, HOOK[q], gain=1.12, seed=b, bright=1.15)
        if b >= 42:
            t.phrase("lead", b, HOOK[q], gain=.42, octave=1, seed=b + 50)
        for s in range(16):
            i = ((b - 38) % 2) * 16 + s
            t.add("bell", agogo(cell[i % 3]), b, s, .55 if i % 3 == 0 else .32, (-.5, .5, 0)[i % 3])
        hats(t, b, .9, closed=(0, 1, 4, 5, 8, 9, 12, 13), opens=(2, 6, 10, 14))
        congas(t, b, ((5, 260), (7, 330), (13, 220), (15, 260)), .9)
        if q in (1, 3):
            t.add("vox", (gang("toma", 200, seed=3) if q == 3 else gang("e", 235, seed=b)), b, 12.5, .7)
    t.add("fx", crash(2.4, 4), 38, 0, .9)
    t.add("fx", crash(2.4, 5), 42, 0, .7)
    t.stutter(41, 12, 4, 1, ("lead",))

    # ---------------------------------------------------------------- outro
    beat_a(t, 46, 0)
    t.phrase("lead", 46, H_A, seed=3)
    t.phrase("lead", 47, H_B, seed=4)
    hats(t, 46, 1)
    t.k(47, 0, A1, 14, E1, .4)
    t.add("fx", crash(2.4, 6), 47, 0, .6)
    t.add("vox", gang("e", 220, seed=77), 47, 3, .7)
    return t, mutes


STOP = (47, 6, 10)            # tape stop: bar, step, length in steps


# (bar, dB) ride on the whole mix before the master, so the drops have something to jump from
RIDE = [(0, -5), (2.9, -4.5), (3.99, -3.5), (4, 0), (19.99, 0), (20, -3.5), (24, -3.5), (25.9, -2), (26, 0), (34, 0), (48, 0)]


def ride(x):
    return x * db(np.interp(np.arange(x.shape[1]) / SR / BAR, *zip(*RIDE)))


def premaster(M=MIX):
    t, mutes = build()
    o = process(t, M, mutes)
    b, s, d = STOP
    o = {k: ride(tape_stop_(v, b, s, d)) for k, v in o.items()}
    return t, o, mutes


def tape_stop_(x, b, s, d):
    return S.tape_stop(x, int((b * 16 + s) * STEP * SR), d * STEP)
