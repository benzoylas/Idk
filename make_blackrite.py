"""Render blackrite.mp3: a dark medieval-style ritual dance in 6/8.

Needs: fluidsynth, musescore-general-soundfont, ffmpeg, numpy, scipy, soundfile.
"""
import os
import struct
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(1347)
TMP = tempfile.mkdtemp()
PITCH = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "A": 9, "Bb": 10}


def num(n):
    return 12 * (int(n[-1]) + 1) + PITCH[n[:-1]]


def parse(text):
    """One bar per line: root | note:eighths"""
    bars = []
    for line in text.strip().splitlines():
        root, tune = [s.strip() for s in line.split("|")]
        notes = [(num(n), int(b)) for n, b in (x.split(":") for x in tune.split())]
        assert sum(b for _, b in notes) == 6, line
        bars.append((PITCH[root], notes))
    return bars


# The spell (D Phrygian)
A = parse("""
D  | D5:3 A4:1 Bb4:1 A4:1
F  | G4:2 A4:1 F4:3
Eb | Eb4:2 F4:1 G4:2 Eb4:1
D  | D4:6
D  | D5:3 Eb5:1 D5:1 C5:1
Bb | Bb4:2 C5:1 A4:3
Eb | G4:1 A4:1 Bb4:1 A4:2 Eb4:1
D  | D4:6
""")
# The summoning
B = parse("""
D  | A4:2 D5:1 F5:3
C  | Eb5:2 D5:1 C5:3
Bb | D5:1 C5:1 Bb4:1 C5:2 A4:1
D  | Bb4:3 A4:3
G  | A4:2 D5:1 G5:3
Eb | F5:1 Eb5:1 D5:1 Eb5:2 C5:1
Bb | D5:2 C5:1 Bb4:2 C5:1
D  | D5:6
""")
# The rite itself: the raised third gives it the sorcerer's colour
C = parse("""
D  | D5:1 Eb5:1 F#5:1 Eb5:2 D5:1
D  | C5:1 D5:1 Eb5:1 D5:3
Eb | G5:2 F#5:1 Eb5:2 D5:1
D  | F#5:3 D5:3
C  | C5:1 D5:1 Eb5:1 G5:2 Eb5:1
Eb | Bb4:1 C5:1 D5:1 Eb5:3
Eb | F#5:1 Eb5:1 D5:1 C5:1 Bb4:1 A4:1
D  | D5:6
""")

# name: (program, level dB, pan, hall send)
INSTRUMENTS = {
    "lute": (24, -20, .34, .45), "dulcimer": (15, -25, .70, .6), "recorder": (74, -22, .58, .6),
    "fiddle": (40, -21, .30, .55), "shawm": (69, -23, .66, .55), "drone": (42, -23, .45, .45),
    "deep": (43, -23, .55, .35), "pipes": (109, -31, .50, .6), "monks": (52, -20, .50, .9),
    "bell": (14, -24, .62, 1.0), "timpani": (47, -20, .46, .55), "taiko": (116, -19, .54, .45),
}
notes = {k: [] for k in INSTRUMENTS}
notes["rattle"] = []


def note(inst, t, dur, pitch, vel):
    t = max(0, t + rng.normal(0, .007))
    notes[inst].append((t, t + dur, int(pitch), int(np.clip(vel + rng.integers(-4, 5), 1, 127))))


def phrase(inst, t, e, bars, shift=0, vel=80, legato=1.02, ornament=False):
    for i, (_, melody) in enumerate(bars):
        x = 0
        for p, n in melody:
            at = t + (i * 6 + x) * e
            if ornament and n >= 3 and rng.random() < .6:  # a quick grace note from above
                note(inst, at, e * .22, p + (1 if (p % 12) in (2, 9) else 2), vel - 14)
                note(inst, at + e * .22, n * e * legato - e * .22, p + shift, vel)
            else:
                note(inst, at, n * e * legato, p + shift, vel + (8 if x % 3 == 0 else 0))
            x += n


def lute(t, e, bars, vel):
    for i, (root, _) in enumerate(bars):
        r = 38 + (root - 2) % 12
        for k, p in enumerate([r, r + 7, r + 12, r + 7, r + 13 if root == 2 else r + 12, r + 7]):
            note("lute", t + (i * 6 + k) * e, e * 2.5, p, vel + (12 if k % 3 == 0 else -6))


def drones(t, e, bars, vel):
    for i in range(0, len(bars), 2):
        note("drone", t + i * 6 * e, 12.5 * e, 38, vel)
        note("drone", t + i * 6 * e, 12.5 * e, 45, vel - 10)
        note("deep", t + i * 6 * e, 12.5 * e, 26, vel)


def chant(t, e, bars, vel, organum=True):
    """Low voices in slow parallel fifths and octaves."""
    for i, (root, melody) in enumerate(bars):
        p = melody[0][0] - 24
        for q in ([p, p + 7, p + 12] if organum else [p, p + 12]):
            note("monks", t + i * 6 * e, 6.3 * e, q, vel)


def drums(t, e, bars, vel, busy=False):
    for i in range(len(bars)):
        at = t + i * 6 * e
        note("taiko", at, e * 2, 40, vel)
        note("taiko", at + 3 * e, e * 2, 45, vel - 18)
        note("timpani", at, e * 3, 38, vel - 12)
        if busy:
            note("taiko", at + 2 * e, e, 47, vel - 34)
            note("taiko", at + 5 * e, e, 47, vel - 26)
            for k in range(6):
                note("rattle", at + k * e, .15, 54, vel - 42 + (16 if k % 3 == 0 else 0))
        if i % 8 == 7:  # a roll into the next line
            for k in range(8):
                note("timpani", at + (3 + k * .375) * e, e, 38, vel - 40 + k * 5)


def toll(t, e, count, every, vel=70):
    for i in range(count):
        note("bell", t + i * every * e, 14 * e, 50, vel)


EIGHTH = .245
t = 1.0
marks = []


def section(name, bars, e=EIGHTH):
    global t
    start = t
    marks.append((name, int(t)))
    t += len(bars) * 6 * e
    return start, e, bars


s = section("the bell", A)
drones(*s, 46); toll(s[0], s[1], 4, 12, 82)
chant(s[0] + 24 * s[1], s[1], A[4:], 44, False)

s = section("chant", A)
drones(*s, 50); chant(*s, 66); toll(s[0], s[1], 2, 24)

s = section("lute and recorder", A + A)
drones(*s, 42); lute(*s, 70); phrase("recorder", *s, vel=74, ornament=True)

s = section("the summoning", B + B)
drones(*s, 48); lute(*s, 74); drums(*s, 56)
phrase("fiddle", *s, vel=80, ornament=True)
phrase("recorder", s[0] + 48 * s[1], s[1], B, vel=58)

s = section("the dance", A + A, EIGHTH * .95)
drones(*s, 54); lute(*s, 80); drums(*s, 76, True)
phrase("shawm", *s, vel=82, ornament=True); phrase("fiddle", *s, shift=-12, vel=68)
phrase("dulcimer", s[0] + 48 * s[1], s[1], A, shift=12, vel=56, legato=1.6)

s = section("the rite", C + C, EIGHTH * .92)
drones(*s, 62); lute(*s, 84); drums(*s, 88, True)
phrase("fiddle", *s, vel=90, ornament=True); phrase("dulcimer", *s, vel=64, legato=1.6)
phrase("shawm", s[0] + 48 * s[1], s[1], C, shift=-12, vel=84)
chant(s[0] + 48 * s[1], s[1], C, 76)
for k, p in enumerate(range(0, 96, 2)):
    note("pipes", s[0] + p * s[1], 2.4 * s[1], 50 + (k % 2) * 7, 40)

s = section("the spirit answers", B, EIGHTH * 1.18)
chant(*s, 60); drones(*s, 40); toll(s[0], s[1], 4, 12, 60)
phrase("recorder", *s, vel=60, ornament=True)

s = section("unleashed", C + A + A, EIGHTH * .9)
drones(*s, 66); lute(*s, 88); drums(*s, 98, True); chant(*s, 82)
phrase("fiddle", *s, vel=94, ornament=True); phrase("shawm", *s, vel=86)
phrase("recorder", s[0] + 96 * s[1], s[1], A, shift=12, vel=70)
toll(s[0], s[1], 12, 12, 76)

end = t
for inst, p, v in [("timpani", 38, 120), ("taiko", 38, 127), ("bell", 50, 96), ("deep", 26, 80)]:
    note(inst, end, 7, p, v)
for p in (38, 45, 50, 51):  # the last chord keeps its curse: D with Eb against it
    note("monks", end, 7, p, 72)

s = (end + 8, EIGHTH * 1.25, A[4:])
marks.append(("embers", int(s[0])))
drones(*s, 34); phrase("lute", *s, vel=52, legato=2); toll(s[0], s[1], 2, 12, 46)
DUR = int(s[0] + 24 * s[1] + 9)
N = DUR * SR
print(DUR, marks)


def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def render(name):
    ch = 9 if name == "rattle" else 0
    program = 0 if name == "rattle" else INSTRUMENTS[name][0]
    by_pitch, msgs = {}, []
    for a, b, p, v in sorted(notes[name]):
        by_pitch.setdefault(p, []).append((a, b, v))
    for p, played in by_pitch.items():
        for i, (a, b, v) in enumerate(played):
            if i + 1 < len(played):
                b = min(b, played[i + 1][0] - .004)
            if b > a:
                msgs.append((int(a * 1000), 1, bytes([0x90 | ch, p, v])))
                msgs.append((int(b * 1000), 0, bytes([0x80 | ch, p, 0])))
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    track += b"\x00" + bytes([0xC0 | ch, program])
    last = 0
    for tick, _, data in sorted(msgs):
        track += vlq(tick - last) + data
        last = tick
    track += vlq(4000) + b"\xff\x2f\x00"
    mid, wav = f"{TMP}/{name}.mid", f"{TMP}/{name}.wav"
    with open(mid, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(track)) + track)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0", "-r", str(SR),
                    "-O", "float", "-F", wav, SF, mid], check=True, stdout=subprocess.DEVNULL)
    x = sf.read(wav, dtype="float32")[0].mean(axis=1)
    out = np.zeros(N)
    out[:min(N, len(x))] = x[:N]
    return out


def filt(x, kind, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, kind, fs=SR, output="sos"), x, axis=0)


dry, send = np.zeros((N, 2)), np.zeros((N, 2))
INSTRUMENTS["rattle"] = (0, -30, .68, .5)
for name, (_, db, pan, wet) in INSTRUMENTS.items():
    x = render(name)
    r = np.sqrt(np.mean(x.reshape(-1, SR) ** 2, axis=1))
    # drums and bell are sparse, so balance those by their peaks
    if name in ("taiko", "timpani", "bell", "rattle"):
        x *= 10 ** ((db + 14) / 20) / np.abs(x).max()
    else:
        x *= 10 ** (db / 20) / np.percentile(r[r > 1e-4], 80)
    st = np.stack([x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)], 1) * 1.41
    dry += st
    send += st * wet

# a stone vault
n = int(4.2 * SR)
tt = np.arange(n) / SR
ir = np.zeros((n, 2))
for lo, hi, decay in [(80, 500, 1.0), (500, 2000, .8), (2000, 7000, .45)]:
    ir += filt(rng.standard_normal((n, 2)), "band", [lo, hi]) * np.exp(-6.9 * tt / (4.2 * decay))[:, None]
early = np.zeros((int(.09 * SR), 2))
for _ in range(24):
    early[rng.integers(300, len(early)), rng.integers(2)] += rng.uniform(2, 9)
ir = np.vstack([early, ir])
ir /= np.sqrt((ir ** 2).sum(axis=0))
hall = np.stack([signal.oaconvolve(send[:, k], ir[:, k])[:N] for k in range(2)], 1)
music = filt(filt(dry + hall * .6, "high", 32), "low", 12000)
music[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None]
music *= .5 / np.percentile(np.abs(music[::5]), 99.8)
over = np.abs(music) > .6
music[over] = np.sign(music[over]) * (.6 + .29 * np.tanh((np.abs(music[over]) - .6) / .29))

master = f"{TMP}/master.wav"
sf.write(master, music.astype(np.float32), SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blackrite.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=The Black Rite", out], check=True)
os.remove(master)
print("wrote", out)
