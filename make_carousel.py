"""Render carousel.mp3: a ten minute fast waltz that keeps going round.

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
DUR = 600
N = SR * DUR
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(1919)
TMP = tempfile.mkdtemp()

PITCH = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6,
         "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 10)}


def parse(text):
    bars = []
    for item in text.strip().split("\n"):
        chord, tune = [s.strip() for s in item.split("|")]
        root = chord[:2] if chord[1:2] in ("b", "#") else chord[:1]
        notes = []
        for x in tune.split():
            n, b = x.split(":")
            notes.append((None if n == "r" else 12 * (int(n[-1]) + 1) + PITCH[n[:-1]], float(b)))
        assert sum(b for _, b in notes) == 3, item
        bars.append((PITCH[root], QUALITY[chord[len(root):]], notes))
    return bars


# three strains, sixteen bars each
A = parse("""
Dm | A4:.5 D5:.5 F5:.5 E5:.5 D5:.5 C#5:.5
Dm | D5:1 A4:1 F4:1
Gm | Bb4:.5 D5:.5 G5:.5 F#5:.5 G5:.5 Bb5:.5
Dm | A5:2 F5:1
A7 | E5:.5 G5:.5 E5:.5 C#5:.5 A4:.5 C#5:.5
Dm | D5:.5 F5:.5 A5:.5 F5:.5 D5:1
E7 | B4:.5 D5:.5 F5:.5 E5:.5 D5:.5 B4:.5
A7 | C#5:2 r:1
Dm | A4:.5 D5:.5 F5:.5 E5:.5 D5:.5 C#5:.5
D7 | D5:.5 F#5:.5 A5:.5 C6:.5 A5:.5 F#5:.5
Gm | G5:1.5 A5:.5 Bb5:1
Gm | Bb5:.5 A5:.5 G5:.5 F5:.5 E5:.5 D5:.5
Dm | F5:1 A4:1 D5:1
E7 | E5:.5 F5:.5 E5:.5 D5:.5 B4:.5 G#4:.5
A7 | A4:.5 B4:.5 C#5:.5 E5:.5 G5:.5 E5:.5
Dm | D5:3
""")
B = parse("""
F   | C5:2 A5:1
F   | A5:1 G5:1 F5:1
C7  | E5:2 G5:1
C7  | Bb4:3
C7  | C5:2 Bb5:1
C7  | Bb5:1 A5:1 G5:1
F   | F5:1 A5:1 C6:1
F   | A5:3
F   | C5:2 A5:1
F7  | Eb5:2 C5:1
Bb  | D5:1 F5:1 Bb5:1
Bbm | Db6:2 Bb5:1
F   | C6:1 A5:1 F5:1
D7  | F#5:1 A5:1 C6:1
C7  | Bb5:1 E5:1 G5:1
F   | F5:3
""")
C = parse("""
Bb  | D5:.5 C#5:.5 D5:.5 F5:.5 Bb5:1
Bb  | A5:.5 G#5:.5 A5:.5 F5:.5 D5:1
Bbm | Db5:.5 C5:.5 Db5:.5 F5:.5 Bb5:1
Bbm | Ab5:3
F#  | Bb4:1 C#5:1 F#5:1
F   | F5:2 C5:1
C7  | E5:1 G5:1 Bb5:1
F   | A5:2 r:1
Bb  | D5:.5 C#5:.5 D5:.5 F5:.5 Bb5:1
Bb  | F5:.5 E5:.5 F5:.5 D5:.5 Bb4:1
Eb  | G5:.5 F#5:.5 G5:.5 Bb5:.5 Eb6:1
Ebm | F#5:3
Bb  | F5:2 D5:1
C7  | E5:.5 G5:.5 C6:.5 Bb5:.5 G5:.5 E5:.5
A7  | C#5:.5 E5:.5 G5:.5 Bb5:.5 A5:.5 G5:.5
A7  | A5:2 r:1
""")
STRAINS = {"A": A, "B": B, "C": C}

# name: (program, level dB, pan, hall send)
INSTRUMENTS = {
    "piano": (0, -22, .40, .4), "bass": (32, -25, .52, .15), "clarinet": (71, -21, .60, .45),
    "violin": (40, -21, .34, .5), "trumpet": (59, -23, .64, .5), "accordion": (21, -25, .56, .4),
    "cello": (42, -22, .66, .5), "strings": (48, -29, .50, .7), "voices": (53, -25, .50, 1.0),
}
notes = {k: [] for k in INSTRUMENTS}


def note(inst, t, dur, pitch, vel):
    t = max(0, t + rng.normal(0, .006))
    notes[inst].append((t, t + dur, int(pitch), int(np.clip(vel + rng.integers(-4, 5), 1, 127))))


# (strain, who plays the tune, key shift, beats per minute, distance 0 near .. 1 far)
PROGRAMME = [
    # it begins in another room
    ("A", "piano", 0, 184, .9), ("A", "piano", 0, 192, .55),
    # the dance
    ("A", "clarinet", 0, 198, .2), ("A", "violin", 0, 200, .15), ("B", "violin", 0, 200, .15),
    ("B", "violin+clarinet", 0, 202, .1), ("A", "clarinet", 0, 202, .15), ("C", "trumpet", 0, 198, .2),
    ("C", "violin", 0, 200, .2), ("A", "violin+clarinet", 0, 204, .1),
    # again, a step lower, as if remembered
    ("A", "accordion", -2, 204, .35), ("B", "accordion", -2, 200, .4), ("B", "clarinet", -2, 198, .45),
    ("C", "accordion+cello", -2, 204, .35), ("A", "violin", -2, 208, .25), ("A", "trumpet+cello", -2, 210, .2),
    # the room empties
    ("B", "voices", -2, 190, .85), ("B", "piano", -2, 186, .9), ("C", "voices", -2, 192, .85),
    # it comes back too fast
    ("A", "violin", 1, 214, .15), ("A", "violin+clarinet", 1, 218, .1), ("C", "trumpet+violin", 1, 220, .1),
    ("B", "violin+cello", 1, 218, .15), ("A", "clarinet+trumpet", 1, 224, .1), ("C", "violin+clarinet", 2, 228, .15),
    ("A", "violin+trumpet", 2, 232, .1),
    # it slips into the bright tune, higher and higher
    ("B", "clarinet+trumpet", 2, 226, .2), ("B", "violin+accordion", 3, 230, .15), ("A", "clarinet+cello", 0, 222, .3),
    # a music room after closing: one player at a time
    ("C", "cello", -4, 188, .55), ("A", "cello", -4, 192, .45), ("A", "clarinet", -3, 198, .4),
    # the whole band returns for a last round
    ("A", "violin+cello", 0, 216, .1), ("C", "violin+clarinet", 0, 220, .1), ("B", "trumpet+violin", 0, 222, .1),
    ("A", "violin+trumpet+clarinet", 0, 228, .05), ("A", "accordion+violin", 0, 236, .15),
    # and cannot stop
    ("A", "accordion+voices", -1, 220, .5), ("C", "clarinet+voices", -3, 210, .65),
]
FILL = [("B", "piano", -3, 200, .75), ("A", "piano", -3, 196, .85), ("A", "voices+piano", -4, 190, .95)]

t, distance_marks, k = 1.2, [], 0
final_bar = 0
while t < DUR - 20:
    strain, who, key, bpm, far = PROGRAMME[k] if k < len(PROGRAMME) else FILL[(k - len(PROGRAMME)) % len(FILL)]
    beat = 60 / bpm
    distance_marks.append((t + 1.5, far))
    players = who.split("+")
    for i, (root, qual, melody) in enumerate(STRAINS[strain]):
        if t > DUR - 20:
            break
        r = (root + key) % 12
        low = 36 + r if r < 8 else 24 + r
        chord = sorted(53 + (r + q - 53) % 12 for q in qual)
        accent = 6 if i % 4 == 0 else 0
        bass = low + (7 if i % 2 and low + 7 <= 47 else 0)
        note("piano", t, beat * .8, bass, 60 + accent)
        if not (k == 0 and i < 4):
            note("bass", t, beat * .8, bass, 70 + accent)
        # the lilt: the second beat comes a little early
        for at in (.94, 2.0):
            for p in chord:
                note("piano", t + at * beat, beat * .38, p, 42 if at < 1 else 38)
        if k >= 4 and far < .6:
            for p in chord:
                note("strings", t, beat * 2.9, p, 40 + (14 if k >= 19 else 0))
        if who != "piano" and "voices" not in who and k >= 7 and i % 2 == 0:
            third = 48 + (r + qual[1]) % 12
            note("cello", t, beat * 5.8, third, 50)
        x = 0.0
        for p, b in melody:
            if p is not None:
                at = t + x * beat
                for j, inst in enumerate(players):
                    shift = key - (12 if inst == "cello" else 0) - (12 if inst == "voices" else 0)
                    length = b * beat * (.9 if b < 1 else 1.0)
                    if inst == "piano":
                        length = b * beat * 1.1
                    note(inst, at, length, p + shift, 76 + int(8 * np.sin(np.pi * (i % 8 + .5) / 8)) - j * 10)
            x += b
        final_bar = t
        t += 3 * beat
    k += 1
song_end, last_len = t, t - final_bar
print(f"{k} strains, ends {song_end:.1f}s")


def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def render(name):
    by_pitch, msgs = {}, []
    for a, b, p, v in sorted(notes[name]):
        by_pitch.setdefault(p, []).append((a, b, v))
    for p, played in by_pitch.items():
        for i, (a, b, v) in enumerate(played):
            if i + 1 < len(played):
                b = min(b, played[i + 1][0] - .004)
            if b > a:
                msgs.append((int(a * 1000), 1, bytes([0x90, p, v])))
                msgs.append((int(b * 1000), 0, bytes([0x80, p, 0])))
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    track += b"\x00" + bytes([0xC0, INSTRUMENTS[name][0]])
    last = 0
    for tick, _, data in sorted(msgs):
        track += vlq(tick - last) + data
        last = tick
    track += vlq(3000) + b"\xff\x2f\x00"
    mid, wav = f"{TMP}/{name}.mid", f"{TMP}/{name}.wav"
    with open(mid, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(track)) + track)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0", "-r", str(SR),
                    "-O", "float", "-F", wav, SF, mid], check=True, stdout=subprocess.DEVNULL)
    x = sf.read(wav, dtype="float32")[0].mean(axis=1)
    os.remove(wav)
    out = np.zeros(N, np.float32)
    out[:min(N, len(x))] = x[:N]
    return out


def filt(x, kind, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, kind, fs=SR, output="sos"), x, axis=0).astype(np.float32)


dry, send = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
for name, (_, db, pan, wet) in INSTRUMENTS.items():
    x = render(name)
    r = np.sqrt(np.mean(x.reshape(-1, SR) ** 2, axis=1))
    x *= np.float32(10 ** (db / 20) / np.percentile(r[r > 1e-4], 80))
    st = np.stack([x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)], 1).astype(np.float32) * 1.41
    dry += st
    send += st * np.float32(wet)

# the needle sticks on the last bar
start, length = int(song_end * SR), int(last_len * SR)
for buf in (dry, send):
    loop = buf[start - length:start].copy()
    xf = int(.02 * SR)
    loop[:xf] *= np.linspace(0, 1, xf)[:, None]
    loop[-xf:] *= np.linspace(1, 0, xf)[:, None]
    buf[start:] = 0
    at, gain = start, .95
    while at + length < N:
        buf[at:at + length] += loop * np.float32(gain)
        at += length
        gain *= .9


def curve(points):
    at, v = zip(*points)
    return np.interp(np.arange(N, dtype=np.float32) / SR, at, v).astype(np.float32)


points = [(0, distance_marks[0][1])]
for at, far in distance_marks:
    points += [(at - 3, points[-1][1]), (at + 1, far)]
distance = curve(points + [(song_end, points[-1][1]), (DUR, 1.0)])[:, None]

music = filt(filt(dry, "high", 110), "low", 5800) * (1 - distance) + filt(filt(dry, "high", 280), "low", 1700, 3) * distance
del dry

n = int(5 * SR)
tt = np.arange(n) / SR
ir = np.zeros((n, 2))
for lo, hi, decay in [(120, 600, 1.0), (600, 2000, .75), (2000, 5500, .4)]:
    ir += filt(rng.standard_normal((n, 2)), "band", [lo, hi]) * np.exp(-6.9 * tt / (5 * decay))[:, None]
ir *= np.clip(tt / .05, 0, 1)[:, None]
ir = np.vstack([np.zeros((int(.04 * SR), 2)), ir])
ir = (ir / np.sqrt((ir ** 2).sum(axis=0))).astype(np.float32)
send *= .55 + distance
for c in range(2):
    music[:, c] = music[:, c] * (1 - .4 * distance[:, 0]) + signal.oaconvolve(send[:, c], ir[:, c])[:N] * .5
del send, distance

# old gramophone
music *= np.float32(.2 / np.percentile(np.abs(music[::7]), 99))
music = np.tanh(music * 1.7) / np.float32(1.7)
music += filt(music, "band", [600, 1600]) * np.float32(.25)
idx = np.arange(N, dtype=np.float64)
sec = idx / SR
worn = np.interp(sec, [0, 200, 400, DUR], [.6, 1.0, 1.4, 1.9])
offset = worn * (.00025 * np.sin(2 * np.pi * 1.3 * sec) + .002 * np.sin(2 * np.pi * .19 * sec)
                 + .004 * np.sin(2 * np.pi * .037 * sec))
for c in range(2):
    music[:, c] = np.interp(idx + SR * offset, idx, music[:, c])
del idx, sec, worn, offset

noise = filt(rng.standard_normal(N), "band", [1200, 6000]) * np.float32(.0028)
ticks = np.zeros(N, np.float32)
for i in rng.integers(0, N - 100, DUR * 6):
    ticks[i:i + 30] += rng.standard_normal(30) * np.exp(-np.arange(30) / 5) * rng.random() ** 5 * .09
period = int(SR * 60 / 78)
scratch = rng.standard_normal(500) * np.exp(-np.arange(500) / 90) * .007
for i in range(2000, N - 500, period):
    ticks[i:i + 500] += scratch
noise += filt(ticks, "band", [500, 6000]) + filt(rng.standard_normal(N), "low", 90) * np.float32(.012)
music += noise[:, None]

music = filt(music, "high", 45) * curve([(0, 0), (.4, 1), (DUR - 8, 1), (DUR - .2, 0), (DUR, 0)])[:, None]
music *= np.float32(.82 / np.abs(music).max())

master = f"{TMP}/master.wav"
sf.write(master, music, SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "carousel.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=Carousel", out], check=True)
os.remove(master)
print("wrote", out)
