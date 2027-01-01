"""Three different 8-bar ideas through the same kit, so the writing is what differs."""
import os
import subprocess
import sys
from mix import *

# ---- beat A = the "tchu tcha tcha tchu tchu tcha" cell: kick 0, clap 3 6, kick 8 10, clap 12
def beat_a(t, b, turn, perc=True):
    f10 = {0: (C2, A1), 1: (Bb1, A1), 2: (C2, A1), 3: (G1, A1)}[turn]
    t.k(b, 0, A1, 6)
    t.k(b, 8, A1, 1.8)
    t.k(b, 10, f10[0], 5.5, f10[1], .36)
    for s, g in ((3, .8), (6, .9), (12, 1)):
        t.add("clap", clap(s % 3), b, s, g, log="clap")
    for s in range(16):
        t.add("hats", shaker(s % 4), b, s, (.9 if s % 4 == 2 else .45), .25, late=.010 if s % 2 else 0)
    if perc:
        for s, f, g in ((5, 260, .5), (7, 330, .6), (14, 220, .8), (15, 260, .7)):
            t.add("perc", conga(f), b, s, g, -.3)


def idea1():
    """FERRÃO: the hook IS the drum rhythm. Hornet lead, tritone jump, dive-bomb ending."""
    t = Track(8)
    Ab = [(0, 2, 69), (3, 2, 69), (6, 2, 75), (8, 2, 74, 18), (10, 2, 72, 18), (12, 3.2, 69, 22)]
    B = [(0, 2, 69), (3, 2, 69), (6, 2, 75), (8, 2, 74, 18), (10, 2, 77, 18), (12, 4, 76, 30, -12)]
    T = [(0, 2.6, 76), (3, 2.6, 75, 15), (6, 2, 74, 15), (8, 2, 72, 15), (10, 2, 70, 15), (12, 3.6, 69, 22)]
    for b in range(8):
        beat_a(t, b, b % 4)
        t.phrase("lead", b, (Ab, B, Ab, T)[b % 4], seed=b)
    return t


def idea2():
    """CHAMADA: sung 'ê-ô' call for one bar, sliding 808 answers alone in the next."""
    t = Track(8)
    for b in range(8):
        if b % 2 == 0:
            beat_a(t, b, 0, False)
            for s, syl, m in ((0, "e", 64), (3, "o", 62), (6, "e", 64), (10, "o", 67 if b % 4 == 0 else 60)):
                for det, p in ((1, 0), (1.006, -.6), (.994, .6)):
                    t.add("vox", voice(syl, midi(m - 12) * det, sing=True, seed=s + int(p * 10) + 20), b, s, .6, p)
        else:
            for s, f, d, f1 in ((0, A1, 3, None), (3, A1, 3, C2), (6, D2, 2, None), (8, C2, 2, A1), (10, G1, 2, None), (12, A1, 4, E1)):
                t.k(b, s, f, d, f1)
            for s in (4, 12):
                t.add("clap", clap(s % 3), b, s, 1)
            t.add("vox", gang("e", 230, seed=b), b, 14, .7)
    return t


def idea3():
    """TRÊS CONTRA QUATRO: agogô cell three 16ths long rolling over a four-on-the-floor kick."""
    t = Track(8)
    cell = (81, 84, 82)
    for b in range(8):
        for s in (0, 4, 8, 12):
            t.k(b, s, (A1, A1, A1, G1)[s // 4] if b % 4 != 3 else (A1, Bb1, C2, Bb1)[s // 4], 3.4)
        for s in (3, 6, 11, 14):
            t.add("clap", clap(s % 3), b, s, .9)
        for s in range(16):
            i = (b % 2) * 16 + s
            m = cell[i % 3] + (3 if b % 4 == 3 and s >= 8 else 0)
            t.add("bell", agogo(m), b, s, 1.5 if i % 3 == 0 else .9, (-.35, .35, 0)[i % 3])
            t.add("hats", shaker(s % 4), b, s, .6, late=.010 if s % 2 else 0)
    return t


if __name__ == "__main__":
    os.makedirs("ideas", exist_ok=True)
    for name, fn in (("1_ferrao", idea1), ("2_chamada", idea2), ("3_tres_contra_quatro", idea3)):
        t = fn()
        y, _ = master(sum(process(t).values()))
        save(f"/tmp/{name}.wav", y)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/{name}.wav", "-b:a", "192k", f"ideas/{name}.mp3"], check=True)
        os.remove(f"/tmp/{name}.wav")
        print(name, y.shape[1] / SR)
