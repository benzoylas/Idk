"""Render lastdance_dark.mp3: a scary cover of the Last Dance waltz.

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
DUR = 300
N = SR * DUR
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(666)
TMP = tempfile.mkdtemp()

# ================================================================ the song
# chord | melody as note:beats, one bar per line, 3/4 time.
VERSE = """
    F   | A4:1 F5:1.5 E5:.5
    F   | E5:2 C5:1
    D7  | D5:1 C5:1 A4:1
    Gm  | Bb4:3
    Gm  | G4:1 E5:1.5 D5:.5
    C7  | D5:2 Bb4:1
    C7  | C5:1 Bb4:1 G4:1
    F   | A4:3
    F   | A4:1 F5:1.5 E5:.5
    A7  | G5:2 E5:1
    Dm  | F5:1 E5:1 D5:1
    F7  | Eb5:2 C5:1
    Bb  | D5:1 F5:1 A5:1
    Bbm | G5:1 F5:1 Db5:1
    C7  | C5:1.5 D5:.5 E5:1
    F   | F5:3
"""
BRIDGE = """
    Db  | F5:2 Eb5:1
    Db  | Db5:1 Ab4:2
    Ab  | C5:2 Db5:1
    Ab  | Eb5:3
    Db  | F5:2 Ab5:1
    Bbm | Ab5:1 F5:1 Db5:1
    Eb7 | Eb5:2 G5:1
    Ab  | Ab5:3
    Dm  | A5:2 F5:1
    Dm  | D5:1 E5:1 F5:1
    Am  | E5:2 C5:1
    Am  | A4:3
    Bb  | D5:1 F5:1 Bb5:1
    Bbm | Bb5:1.5 F5:.5 Db5:1
    Gm  | D5:1 Bb4:1 G4:1
    C7  | Bb4:1 C5:1 E5:1
"""
CODA = """
    Bb  | D5:1 F5:1 A5:1
    Bbm | G5:1 F5:1 Db5:1
    F   | C5:2 A4:1
    D7  | D5:3
    Gm  | G4:1 E5:1.5 D5:.5
    C7  | C5:2 E5:1
    F   | F5:3
    F   | A4:1 F5:2
"""
PITCH = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "G": 7, "Ab": 8, "A": 9, "Bb": 10}
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 10)}


def parse(text):
    bars = []
    for line in text.strip().splitlines():
        chord, tune = [s.strip() for s in line.split("|")]
        root = chord[:2] if chord[1:2] == "b" else chord[:1]
        notes = [(12 * (int(n[-1]) + 1) + PITCH[n[:-1]], float(b)) for n, b in (x.split(":") for x in tune.split())]
        assert sum(b for _, b in notes) == 3, line
        bars.append((PITCH[root], QUALITY[chord[len(root):]], notes))
    return bars


verse, bridge, coda = parse(VERSE), parse(BRIDGE), parse(CODA)
SECTIONS = [("intro", verse[:8]), ("verse1", verse), ("verse2", verse), ("bridge", bridge),
            ("verse3", verse), ("memory", verse), ("coda", coda)]

# ================================================================ the cover
# Same tune, moved into F minor: A and D are flattened, E too except over C7.
NEW_CHORDS = {  # (old root, old quality) -> (new root, intervals)
    (5, "F"): (5, (0, 3, 7)), (2, "7"): (1, (0, 4, 7)), (7, "m"): (7, (0, 3, 6)),
    (0, "7"): (0, (0, 4, 10)), (9, "7"): (0, (0, 3, 7)), (2, "m"): (1, (0, 4, 7)),
    (5, "7"): (8, (0, 4, 7)), (10, ""): (10, (0, 3, 7)), (10, "m"): (10, (0, 3, 7)),
}


def darken(bar, in_bridge):
    root, qual, melody = bar
    if in_bridge:
        if root == 8:  # Ab major turns minor
            return root, (0, 3, 7), [(p - 1 if p % 12 == 0 else p, b) for p, b in melody]
        return bar
    kind = "F" if (root, qual) == (5, (0, 4, 7)) else {(0, 4, 10): "7", (0, 3, 7): "m", (0, 4, 7): ""}[qual]
    new_root, new_qual = NEW_CHORDS[(root, kind)]
    flats = {9, 2} if new_root == 0 and new_qual[1] == 4 else {9, 2, 4}
    return new_root, new_qual, [(p - 1 if p % 12 in flats else p, b) for p, b in melody]


INSTRUMENTS = {  # program, level dB, pan, hall send
    "piano":    (0, -22, .40, .45),
    "ghost":    (0, -27, .66, .9),    # a second piano, a third of a semitone sharp
    "bass":     (43, -24, .50, .2),
    "clarinet": (71, -21, .58, .6),
    "violin":   (40, -21, .34, .6),
    "cello":    (42, -19, .62, .5),
    "tremolo":  (44, -27, .50, .8),
    "organ":    (20, -28, .46, .7),
    "voices":   (52, -23, .50, 1.0),
}
events = {k: [] for k in INSTRUMENTS}
notes = {k: {} for k in INSTRUMENTS}


def midi_event(inst, t, status, a, b, order=1):
    events[inst].append((int(max(0, t) * 1000), order, bytes([status, int(a), int(np.clip(b, 0, 127))])))


def note(inst, t, dur, pitch, vel, jitter=.018):
    t += rng.normal(0, jitter)
    notes[inst].setdefault(int(pitch), []).append([max(0, t), t + dur, vel + int(rng.integers(-3, 4))])


def sing(inst, t, dur, pitch, vel, slide=False):
    """Swelling note with a slow, wide vibrato."""
    note(inst, t, dur * 1.03, pitch, vel, .012)
    for k in range(13):
        a = k / 12
        midi_event(inst, t + a * dur, 0xB0, 11, min(120, vel + 30) * (.55 + .45 * np.sin(np.pi * min(1, a * .9 + .04))))
        midi_event(inst, t + a * dur, 0xB0, 1, 0 if a * dur < .5 else min(70, (a * dur - .5) * 55))


def bend(inst, t, semitones):
    v = int(8192 + semitones / 2 * 8191)
    midi_event(inst, t, 0xE0, v & 0x7F, v >> 7, 1)


def pedal(inst, t, dur):
    midi_event(inst, t + .04, 0xB0, 64, 127, 3)
    midi_event(inst, t + dur - .04, 0xB0, 64, 0, 0)


bend("ghost", 0, .34)
t = 2.0
marks = {}
total = 0
for name, bars in SECTIONS:
    marks[name] = t
    for i, original in enumerate(bars):
        root, qual, melody = darken(original, name == "bridge")
        phrase = i % 8
        beat = 60 / 63
        if phrase == 7:
            beat *= 1.09
        if name == "memory":
            beat *= 1.05
        if name == "coda":
            beat *= 1.05 + i * .06
        bar = 3 * beat
        arc = int(8 * np.sin(np.pi * (phrase + .5) / 8))
        low = 24 + root if root >= 5 else 36 + root
        chord = [48 + (root + q) % 12 for q in qual]
        tritone = low + 6

        # left hand: a heavy one, then two hollow, late chords
        if not (name == "coda" and i >= 6):
            note("piano", t, beat * 2, low, 58 + arc)
            note("piano", t, beat * 2, low + 12, 46 + arc)
            for b in (1, 2):
                if name == "intro" and b == 2:
                    continue
                for j, p in enumerate(chord):
                    note("piano", t + b * beat + .05 + j * .03, beat * .5, p, 30 + arc)
            pedal("piano", t, bar)
        if name not in ("intro", "coda"):
            sing("bass", t, bar, low if low >= 28 else low + 12, 46 + arc)
        if name in ("verse1", "verse2") and i % 2 == 0:
            for p in chord:
                sing("organ", t, bar * 2, p, 34 + (8 if name == "verse2" else 0))
        if name in ("bridge", "verse3"):
            for j, p in enumerate(chord):
                sing("tremolo", t, bar, p + 12, 30 + i * 2 + (18 if name == "verse3" else 0))
        if name in ("verse3", "memory") and i % 4 == 2:
            sing("tremolo", t, bar * 2, 77 + (root + 1) % 12, 30)  # a semitone that should not be there

        x = 0.0
        for n, (p, beats) in enumerate(melody):
            at, d = t + x * beat, beats * beat
            v = 62 + arc
            if name == "intro":
                note("ghost", at, d * 1.4, p + 12, 34)
                if i >= 4:
                    note("piano", at + .16, d, p, 40, .03)
            elif name == "verse1":
                sing("clarinet", at, d, p - 12, v)
                note("ghost", at + beat * .5, d, p, 30)
            elif name == "verse2":
                sing("violin", at, d, p, v)
                if i >= 8:  # something answering, one beat behind, a tritone off
                    sing("clarinet", at + beat, d, p - 6, v - 22)
            elif name == "bridge":
                sing("cello", at, d, p - 24 if i < 8 else p - 12, v + 14)
                if i >= 8:
                    sing("violin", at, d, p + 1, 34 + i)
            elif name == "verse3":
                sing("violin", at, d, p, v + 14)
                sing("cello", at, d, p - 24, v + 12)
                sing("voices", at, d, p - 11 if i >= 8 else p - 12, v)
                note("ghost", at + .09, d, p + 12, 48)
            elif name == "memory":
                sing("voices", at + rng.uniform(0, .2), d, p - 12, 54)
                if rng.random() < .7:
                    note("ghost", at + rng.uniform(.1, .5), d * 1.5, p + (1 if rng.random() < .18 else 0), 36)
            else:
                note("piano", at + .1, d * 1.2, p - (12 if i >= 4 else 0), 44 - i * 2, .05)
            x += beats

        if name == "verse2":
            sing("cello", t, bar, tritone + 24 if i % 4 == 3 else chord[0], 40 + arc)
        t += bar
    if name == "coda":  # it does not resolve
        for j, p in enumerate((29, 35, 41, 52, 66)):
            note("piano", t + j * .22, 12, p, 50 - j * 3)
        pedal("piano", t, 12)
        sing("bass", t, 10, 29, 44)
        sing("tremolo", t, 10, 78, 28)
song_end = t + 8
print(f"ends at {song_end:.1f}s", {k: round(v) for k, v in marks.items()})


# ================================================================ rendering
def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def render(name):
    program = INSTRUMENTS[name][0]
    for pitch, played in notes[name].items():
        played.sort()
        for i, (a, b, vel) in enumerate(played):
            if i + 1 < len(played):  # release before the same pitch is struck again
                b = min(b, played[i + 1][0] - .004)
            if b > a:
                midi_event(name, a, 0x90, pitch, vel, 2)
                midi_event(name, b, 0x80, pitch, 0, 0)
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    track += b"\x00" + bytes([0xC0, program])
    last = 0
    for tick, _, data in sorted(events[name]):
        track += vlq(tick - last) + data
        last = tick
    track += vlq(3000) + b"\xff\x2f\x00"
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


def level(x, db):
    r = np.sqrt(np.mean(x.reshape(-1, SR) ** 2, axis=1))
    r = r[r > 1e-4]
    return x * (10 ** (db / 20) / np.percentile(r, 80))


dry = np.zeros((N, 2))
send = np.zeros((N, 2))
for name, (_, db, pan, wet) in INSTRUMENTS.items():
    x = level(render(name), db)
    st = np.stack([x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)], 1) * 1.41
    dry += st
    send += st * wet


def curve(points):
    at, v = zip(*points)
    return np.interp(np.arange(N) / SR, at, v)


def hall_ir(seconds):
    n = int(seconds * SR)
    tt = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for lo, hi, decay in [(80, 500, 1.0), (500, 1800, .75), (1800, 5000, .4)]:
        ir += filt(rng.standard_normal((n, 2)), "band", [lo, hi]) * np.exp(-6.9 * tt / (seconds * decay))[:, None]
    ir *= np.clip(tt / .06, 0, 1)[:, None]
    ir = np.vstack([np.zeros((int(.05 * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0))


def convolve(x, ir):
    return np.stack([signal.oaconvolve(x[:, k], ir[:, k])[:N] for k in range(2)], 1)


ir = hall_ir(7.5)
hall = convolve(send, ir)
# reversed echoes: each phrase is heard faintly before it is played
before = convolve(send[::-1], ir)[::-1]
m, v3 = marks["memory"], marks["verse3"]
before *= curve([(0, .35), (marks["verse1"], .1), (marks["bridge"], .25), (v3, .15), (m, .6), (DUR, .35)])[:, None]
music = filt(filt(dry, "high", 70), "low", 4200) * .75 + filt(hall, "low", 3800) * .65 + filt(before, "low", 2200) * .35
del hall, before, send, dry

music *= .2 / np.percentile(np.abs(music[::7]), 99)
music = np.tanh(music * 1.9) / 1.9
music += .2 * filt(music, "band", [500, 1400])

# a dying turntable: uneven speed, sagging now and then, winding down at the end
idx = np.arange(N, dtype=np.float64)
sec = idx / SR
speed = 1 + .0026 * np.sin(2 * np.pi * 1.3 * sec) + .006 * np.sin(2 * np.pi * .17 * sec)
for at in (marks["verse1"] + 30, marks["bridge"] + 22, v3 + 33, m + 20):
    speed -= .045 * np.exp(-((sec - at) / 1.1) ** 2)
speed *= curve([(0, 1), (song_end - 12, 1), (song_end, .55), (DUR, .4)])
position = np.concatenate([[0], np.cumsum(speed[:-1])])
for k in range(2):
    music[:, k] = np.interp(position, idx, music[:, k])

hiss = filt(rng.standard_normal(N), "band", [900, 5000]) * .0035
ticks = np.zeros(N)
for i in rng.integers(0, N - 100, DUR * 6):
    ticks[i:i + 30] += rng.standard_normal(30) * np.exp(-np.arange(30) / 5) * rng.random() ** 5 * .09
noise = hiss + filt(ticks, "band", [500, 6000]) + filt(rng.standard_normal(N), "low", 80) * .016
music += noise[:, None]

music = filt(music, "high", 35) * curve([(0, 0), (.4, 1), (DUR - 5, 1), (DUR - .2, 0), (DUR, 0)])[:, None]
music *= .82 / np.abs(music).max()

master = f"{TMP}/master.wav"
sf.write(master, music.astype(np.float32), SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastdance_dark.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=Last Dance (dark cover)", out], check=True)
os.remove(master)
print("wrote", out)
