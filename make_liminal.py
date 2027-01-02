"""Render liminal.mp3: a 20 minute surreal ambient piece.

Instruments are sampled (MuseScore General SoundFont), ambience is shaped noise.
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
DUR = 1200
N = SR * DUR
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(41)
TMP = tempfile.mkdtemp()

PIANO, HARP, CELLO, STRINGS, CHOIR, HORN, BASS = 0, 46, 42, 49, 52, 60, 43


# ---------------------------------------------------------------- score
def note_num(name):
    names = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6,
             "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
    return 12 * (int(name[-1]) + 1) + names[name[:-1]]


def chord(text):
    return [note_num(x) for x in text.split()]


# Each movement: (start, end, chords, seconds per chord)
MOVEMENTS = [
    (0, 250, ["D2 A2 F#3 C#4 E4", "B1 F#2 D3 A3 E4", "G1 D2 B2 F#3 C#4", "E2 B2 G3 D4 F#4"], 31),
    (225, 490, ["D2 A2 F#3 C#4 E4", "Bb1 F2 D3 A3 E4", "G1 D2 B2 F#3 A3", "F#2 C#3 A3 E4 B4"], 27),
    (465, 730, ["C2 G2 E3 B3 F#4", "A1 E2 C3 G3 B3", "F1 C2 A2 E3 B3", "Ab1 Eb2 C3 G3 D4"], 33),
    (705, 985, ["D2 A2 F#3 C#4 E4", "F2 C3 A3 E4 B4", "Bb1 F2 D3 A3 E4", "G1 D2 B2 F#3 C#4",
                "Eb2 Bb2 G3 D4 A4"], 24),
    (960, 1192, ["D2 A2 F#3 C#4 E4", "G1 D2 B2 F#3 C#4", "B1 F#2 D3 A3 E4", "D2 A2 E3 F#3 A3"], 40),
]

events = {}  # instrument -> list of (start, duration, pitch, velocity)


def play(inst, t, dur, pitch, vel):
    t = max(0.0, t + rng.uniform(-0.04, 0.04))
    if t < DUR - 4:
        events.setdefault(inst, []).append(
            (t, min(dur, DUR - 3 - t), int(pitch), int(np.clip(vel + rng.integers(-4, 5), 1, 127))))


# The recurring half-remembered melody: (beat, chord tone index, octave shift)
MOTIF = [(0, 4, 12), (1.7, 3, 12), (3.1, 2, 12), (6, 4, 12), (7.4, 1, 24), (11, 3, 12)]


def motif(inst, t, ch, beat, vel, drop=0.0):
    for b, i, o in MOTIF:
        if rng.random() >= drop:
            play(inst, t + b * beat, beat * 3.5, ch[i] + o, vel)


for m, (start, end, prog, step) in enumerate(MOVEMENTS):
    chords = [chord(c) for c in prog]
    t, k = float(start), 0
    while t < end - 8:
        ch = chords[k % len(chords)]
        length = min(step, end - t) + 7
        # string bed in every movement, voices entering one by one
        for i, p in enumerate(ch[1:]):
            play(STRINGS, t + i * 1.1, length - i * 1.1, p, [34, 44, 30, 52, 38][m])
        play(BASS, t, length, ch[0] + (12 if ch[0] < 33 else 0), [26, 38, 34, 44, 28][m])

        if m == 0:
            if k % 2 == 1:
                motif(PIANO, t + 6, ch, 1.5, 40)
            else:
                play(PIANO, t + 9, 12, ch[3] + 12, 32)
                play(PIANO, t + 19, 10, ch[4] + 12, 25)
        elif m == 1:
            for p in ch[2:]:
                play(CHOIR, t + 5, length - 7, p, 42)
            play(CELLO, t + 2, step * 0.45, ch[2], 58)
            play(CELLO, t + 2 + step * 0.45, step * 0.45, ch[3] - 12, 52)
            if k % 2 == 0:
                motif(PIANO, t + 8, ch, 1.3, 44, 0.15)
            else:
                play(HORN, t + 11, 9, ch[2], 40)
        elif m == 2:
            for j, i in enumerate([0, 1, 2, 3, 4, 3]):
                play(HARP, t + 4 + j * 2.3 + rng.uniform(0, 0.5), 9, ch[i] + 12, 42 - j * 2)
            play(CELLO, t + 13, 8, ch[3] - 12, 40)
            play(CELLO, t + 22, 9, ch[2], 36)
            if k % 2 == 1:
                motif(PIANO, t + 5, ch, 2.4, 36, 0.2)
        elif m == 3:
            for i, p in enumerate(ch[1:]):
                play(CHOIR, t + 1 + i * 0.8, length - 3, p + (12 if i < 2 else 0), 52)
            play(HORN, t + 3, step * 0.6, ch[2], 54)
            play(HORN, t + 3 + step * 0.35, step * 0.6, ch[3], 46)
            play(CELLO, t, step, ch[1] + 12, 62)
            motif(PIANO, t + 4, ch, 1.1, 46, 0.25)
            for j in range(5):
                play(HARP, t + 14 + j * 0.9, 8, ch[j] + 24, 34)
        else:
            motif(PIANO, t + 8, ch, 2.6, 34 - k * 2, min(0.75, 0.12 * k))
            if k < 3:
                for p in ch[2:4]:
                    play(CHOIR, t + 10, length - 14, p, 32)
        t += step
        k += 1


# ---------------------------------------------------------------- rendering
def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def render(inst):
    """Write one instrument to MIDI and render it with fluidsynth. Ticks are milliseconds."""
    msgs = []
    # A repeated pitch must be released before it is struck again.
    by_pitch = {}
    for t, d, p, v in sorted(events[inst]):
        by_pitch.setdefault(p, []).append([t, t + d, v])
    for p, notes in by_pitch.items():
        for i, (a, b, v) in enumerate(notes):
            if i + 1 < len(notes):
                b = min(b, notes[i + 1][0] - 0.01)
            if b > a:
                msgs.append((int(a * 1000), 1, bytes([0x90, p, v])))
                msgs.append((int(b * 1000), 0, bytes([0x80, p, 0])))
    msgs.sort()
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    track += b"\x00" + bytes([0xC0, inst])
    last = 0
    for tick, _, data in msgs:
        track += vlq(tick - last) + data
        last = tick
    track += vlq(3000) + b"\xff\x2f\x00"
    mid, wav = f"{TMP}/{inst}.mid", f"{TMP}/{inst}.wav"
    with open(mid, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000))
        f.write(b"MTrk" + struct.pack(">I", len(track)) + track)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0",
                    "-r", str(SR), "-O", "float", "-F", wav, SF, mid],
                   check=True, stdout=subprocess.DEVNULL)
    x, _ = sf.read(wav, dtype="float32")
    return fit(x)


def fit(x):
    out = np.zeros((N, 2), np.float32)
    n = min(N, len(x))
    out[:n] = x[:n]
    return out


def filt(x, kind, hz, order=2):
    sos = signal.butter(order, hz, kind, fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


def level(x, db):
    """Scale so the louder parts (95th percentile of 1 s RMS) sit at db."""
    r = np.sqrt(np.mean(x[: N // SR * SR].reshape(-1, SR, 2) ** 2, axis=(1, 2)))
    r = r[r > 1e-5]
    return x * np.float32(10 ** (db / 20) / np.percentile(r, 95))


def half_speed(x, start, end):
    """Tape at half speed: a section replayed an octave down and twice as long."""
    seg = x[int(start * SR): int((start + (end - start) / 2) * SR)]
    slow = signal.resample_poly(seg, 2, 1, axis=0).astype(np.float32)
    fade = 8 * SR
    slow[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)[:, None]
    slow[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)[:, None]
    out = np.zeros((N, 2), np.float32)
    out[int(start * SR): int(start * SR) + len(slow)] = slow
    return out


def impulse(seconds, predelay=0.04):
    """A very large dark hall: decaying noise where highs die first."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for lo, hi, decay in [(60, 400, 1.0), (400, 1600, 0.85), (1600, 4500, 0.55), (4500, 9000, 0.25)]:
        sos = signal.butter(2, [lo, hi], "band", fs=SR, output="sos")
        noise = signal.sosfilt(sos, rng.standard_normal((n, 2)), axis=0)
        ir += noise * np.exp(-6.9 * t / (seconds * decay))[:, None]
    ir *= np.clip(t / 0.12, 0, 1)[:, None]
    ir = np.vstack([np.zeros((int(predelay * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0))).astype(np.float32)


def reverb(x, ir):
    return np.stack([signal.oaconvolve(x[:, c], ir[:, c])[:N] for c in range(2)], 1).astype(np.float32)


def wander(hz, n=N):
    """Smooth random curve in 0..1."""
    pts = rng.random(int(n / SR * hz) + 4)
    return np.interp(np.arange(n) / SR * hz, np.arange(len(pts)), pts).astype(np.float32)


def envelope(points):
    t, v = zip(*points)
    return np.interp(np.arange(N, dtype=np.float32) / SR, t, v).astype(np.float32)[:, None]


# ---------------------------------------------------------------- ambience
def noise():
    return rng.standard_normal((N, 2)).astype(np.float32)


def room_tone():
    brown = filt(noise(), "low", 180)
    return level(filt(brown, "high", 30), -46)


def rain():
    hiss = filt(filt(noise(), "high", 500), "low", 6000)
    hiss *= (0.6 + 0.4 * wander(0.15))[:, None]
    drops = np.zeros((N, 2), np.float32)
    for _ in range(DUR * 14):
        i = rng.integers(0, N - 2000)
        n = int(rng.integers(80, 500))
        d = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 6))
        pan = rng.random()
        drops[i:i + n] += (d * rng.random() ** 4)[:, None] * [1 - pan, pan]
    drops = filt(filt(drops, "high", 700), "low", 5000)
    return level(hiss, -40) + level(drops, -42)


def wind():
    out = np.zeros((N, 2), np.float32)
    for lo, hi in [(120, 260), (260, 520), (520, 900)]:
        band = filt(noise(), "band", [lo, hi])
        gain = np.stack([wander(0.09), wander(0.09)], 1) ** 2
        out += band * gain
    return level(out, -36)


# ---------------------------------------------------------------- mix
print("rendering instruments", flush=True)
gains = {PIANO: -21, HARP: -27, CELLO: -25, STRINGS: -23, CHOIR: -25,
         HORN: -28, BASS: -28}
stems = {i: level(render(i), gains[i]) for i in gains}
stems[PIANO] = filt(stems[PIANO], "low", 3200)  # felted, behind a wall
stems[STRINGS] = filt(stems[STRINGS], "low", 5000)
stems[CHOIR] = filt(stems[CHOIR], "low", 6000)

print("building hall", flush=True)
hall, abyss = impulse(6), impulse(13, 0.09)
dry = np.zeros((N, 2), np.float32)
send = np.zeros((N, 2), np.float32)
far = np.zeros((N, 2), np.float32)
wet = {PIANO: 0.9, HARP: 0.9, CELLO: 0.6, STRINGS: 0.6, CHOIR: 0.9, HORN: 1.1, BASS: 0.25}
for i, x in stems.items():
    dry += x * np.float32(0.6 if i in (PIANO, HARP) else 0.75)
    send += x * np.float32(wet[i])

# slowed-down memories of earlier material
far += half_speed(stems[PIANO], 465, 730) * 0.8
far += half_speed(stems[CHOIR] + stems[STRINGS], 490, 720) * 0.5
far += half_speed(stems[PIANO], 990, 1190) * 0.5

# reversed piano swells that arrive before their own notes
rev = reverb(stems[PIANO][::-1], hall)[::-1]
far += rev * envelope([(0, 0), (200, 0), (260, .5), (450, .2), (720, .7), (940, .5), (1000, .15), (1200, 0)])
del stems, rev

mix = dry + reverb(send, hall) * 0.75 + reverb(far + send * 0.25, abyss) * 0.7 + far * 0.25
del dry, send, far

print("ambience", flush=True)
amb = room_tone()
amb += rain() * envelope([(0, 1), (180, .8), (290, 0), (930, 0), (1040, .7), (1200, 1)])
amb += wind() * envelope([(0, 0), (380, 0), (500, 1), (700, .8), (800, .25), (940, .6), (1060, 0), (1200, 0)])
mix += amb + reverb(amb, hall) * 0.3
del amb

print("tape and master", flush=True)
# gentle wow: the whole recording drifts slightly in pitch, like old tape
idx = np.arange(N, dtype=np.float64)
sec = idx / SR
idx += SR * (0.0011 * np.sin(2 * np.pi * 0.31 * sec) + 0.0045 * np.sin(2 * np.pi * 0.047 * sec))
for c in range(2):
    mix[:, c] = np.interp(idx, np.arange(N), mix[:, c])
del idx, sec

mix = filt(filt(mix, "high", 28), "low", 13000)
mix *= envelope([(0, 0), (12, 1), (1150, 1), (1199, 0), (1200, 0)])
mix *= np.float32(0.89 / np.abs(mix).max())

master = f"{TMP}/master.wav"
sf.write(master, mix, SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "liminal.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=Liminal", out], check=True)
os.remove(master)
print("wrote", out)
