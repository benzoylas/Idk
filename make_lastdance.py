"""Render lastdance.mp3: one five-minute slow waltz, heard as an old record.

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
rng = np.random.default_rng(1931)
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

# ================================================================ performance
INSTRUMENTS = {  # program, level dB, pan, hall send
    "piano":    (0, -22, .42, .35),
    "bass":     (32, -25, .52, .12),
    "clarinet": (71, -19, .56, .45),
    "violin":   (40, -20, .36, .5),
    "cello":    (42, -20, .64, .5),
    "strings":  (49, -28, .50, .7),
    "voices":   (53, -24, .50, 1.0),
}
events = {k: [] for k in INSTRUMENTS}
notes = {k: {} for k in INSTRUMENTS}  # instrument -> pitch -> [start, end, velocity]


def midi_event(inst, t, status, a, b, order=1):
    events[inst].append((int(max(0, t) * 1000), order, bytes([status, int(a), int(np.clip(b, 0, 127))])))


def note(inst, t, dur, pitch, vel, jitter=.012):
    t += rng.normal(0, jitter)
    notes[inst].setdefault(int(pitch), []).append([max(0, t), t + dur, vel + int(rng.integers(-3, 4))])


def sing(inst, t, dur, pitch, vel):
    """A bowed or blown note: swells, then lets vibrato in."""
    note(inst, t, dur * 1.03, pitch, vel, .008)
    peak = min(120, vel + 30)
    for k in range(13):
        a = k / 12
        shape = .68 + .32 * np.sin(np.pi * min(1, a * .85 + .06))
        midi_event(inst, t + a * dur, 0xB0, 11, peak * shape)
        midi_event(inst, t + a * dur, 0xB0, 1, 0 if a * dur < .35 else min(48, (a * dur - .35) * 60))


def pedal(t, dur):
    midi_event("piano", t + .04, 0xB0, 64, 127, 3)
    midi_event("piano", t + dur - .04, 0xB0, 64, 0, 0)


def voice_chord(root, qual, previous):
    """Three upper voices, moving as little as possible from the last chord."""
    tones = [(root + q) % 12 for q in qual]
    out = []
    for i, pc in enumerate(tones):
        target = previous[i] if previous else 60
        near = min((p for p in range(53, 70) if p % 12 in tones and p not in out), key=lambda p: abs(p - target))
        out.append(near)
    for pc in tones:  # make sure every chord tone is present
        if pc not in [p % 12 for p in out]:
            dup = next(i for i, p in enumerate(out) if [q % 12 for q in out].count(p % 12) > 1)
            out[dup] = min((p for p in range(53, 70) if p % 12 == pc), key=lambda p: abs(p - out[dup]))
    return sorted(out)


t = 1.6  # bare groove before the first note
voicing, counter = None, 65
marks = {}
for name, bars in SECTIONS:
    marks[name] = t
    for i, (root, qual, melody) in enumerate(bars):
        phrase = i % 8
        beat = 60 / 66
        if phrase == 7:
            beat *= 1.07  # lean back at the end of a phrase
        elif phrase in (3, 4):
            beat *= 1.015
        elif phrase in (1, 2):
            beat *= .975
        if name == "memory":
            beat *= 1.06
        if name == "coda":
            beat *= 1.04 + i * .035
        bar = 3 * beat
        arc = int(9 * np.sin(np.pi * (phrase + .5) / 8))  # each phrase rises and falls

        voicing = voice_chord(root, qual, voicing)
        low = 36 + root if root < 8 else 24 + root
        fifth = low + 7 if low + 7 <= 48 else low - 5
        bass = low if i % 2 == 0 or (i and bars[i - 1][:2] != (root, qual)) else fifth

        # piano: bass on one, soft chords on two and three
        if not (name == "coda" and i >= 6):
            note("piano", t, beat * 1.4, bass + (12 if bass < 36 else 0), 52 + arc)
            for b in (1, 2):
                for j, p in enumerate(voicing):
                    note("piano", t + b * beat + j * .012, beat * .7, p, 36 + arc - (b == 2) * 4)
        else:  # the last chords are simply rolled and left ringing
            for j, p in enumerate([low + 12] + voicing):
                note("piano", t + j * .09, bar * 1.5, p, 40)
        pedal(t, bar)
        if name not in ("intro", "coda"):
            note("bass", t, beat * 1.5, bass, 58 + arc)
        if name in ("verse2", "bridge", "verse3", "memory"):
            for j, p in enumerate(voicing):
                sing("strings", t, bar * 1.04, p, 38 + arc + (8 if name == "verse3" else 0))

        # a slow second line on the third and seventh of each chord
        guide = [(root + qual[1]) % 12, (root + qual[2]) % 12]
        counter = min((p for p in range(57, 74) if p % 12 in guide), key=lambda p: abs(p - counter))

        x = 0.0
        for p, beats in melody:
            at, d = t + x * beat, beats * beat
            v = 66 + arc + (4 if x == 0 else 0)
            if name == "intro":
                if i >= 4:  # the tune, hesitantly, on the piano alone
                    note("piano", at + .05, d, p, 44 + arc, .02)
            elif name == "verse1":
                sing("clarinet", at, d, p, v)
            elif name == "verse2":
                sing("violin", at, d, p, v + 2)
            elif name == "bridge":
                if i < 8:
                    sing("cello", at, d, p - 12, v + 4)
                else:
                    sing("violin", at, d, p, v + 4)
            elif name == "verse3":
                sing("violin", at, d, p, v + 10)
                sing("clarinet", at, d, p - 12, v - 6)
            elif name == "memory":
                sing("voices", at, d, p - 12, v)
                if i >= 8:
                    note("piano", at + .07, d, p, 40 + arc)
            else:
                note("piano", at + (.08 if i >= 4 else 0), d, p, 52 - i * 2, .02)
            x += beats

        if name == "verse2":
            sing("clarinet", t, bar, counter, 46 + arc)
        elif name == "verse3":
            sing("cello", t, bar, counter - 12, 54 + arc)
            if i % 2 == 0:
                sing("voices", t, bar * 2, counter, 40 + arc)
        elif name == "memory":
            sing("cello", t, bar, counter - 12, 40)
        t += bar
song_end = t
print(f"song ends at {song_end:.1f}s", {k: round(v) for k, v in marks.items()})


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


# ================================================================ the record
def curve(points):
    at, v = zip(*points)
    return np.interp(np.arange(N) / SR, at, v)


m, c = marks["memory"], marks["coda"]
# 0 = on the record player beside you, 1 = far down an empty corridor
distance = curve([(0, .75), (marks["verse1"] - 4, .75), (marks["verse1"] + 2, .15), (marks["bridge"], .25),
                  (marks["verse3"], .1), (m - 3, .2), (m + 5, .85), (c, .8), (c + 8, .45), (DUR, .7)])[:, None]

# the needle catches on the very last bar and goes round and round
bar_len = int(60 / 66 * 3 * SR)
start = int((song_end - 3.6) * SR)
for buf in (dry, send):
    loop = buf[start - bar_len: start].copy()
    xf = int(.03 * SR)
    loop[:xf] *= np.linspace(0, 1, xf)[:, None]
    loop[-xf:] *= np.linspace(1, 0, xf)[:, None]
    buf[start:] = 0
    at, gain = start, .9
    while at + bar_len < min(N, start + int(14 * SR)):
        buf[at:at + bar_len] += loop * gain
        at += bar_len
        gain *= .72

bright = filt(filt(dry, "high", 110), "low", 6500)
dull = filt(filt(dry, "high", 300), "low", 1900, 3)
music = bright * (1 - distance) + dull * distance
del bright, dull

n = int(4.8 * SR)
tt = np.arange(n) / SR
ir = np.zeros((n, 2))
for lo, hi, decay in [(120, 600, 1.0), (600, 2000, .8), (2000, 5500, .45)]:
    ir += filt(rng.standard_normal((n, 2)), "band", [lo, hi]) * np.exp(-6.9 * tt / (4.8 * decay))[:, None]
ir *= np.clip(tt / .05, 0, 1)[:, None]
ir = np.vstack([np.zeros((int(.035 * SR), 2)), ir])
ir /= np.sqrt((ir ** 2).sum(axis=0))
send *= .6 + distance
hall = np.stack([signal.oaconvolve(send[:, k], ir[:, k])[:N] for k in range(2)], 1)
music = music * (1 - .45 * distance) + filt(hall, "low", 5000) * .55
del hall, send, dry

# gramophone: a warm horn resonance, mild overload, a slightly off-centre disc
music *= .2 / np.percentile(np.abs(music[::7]), 99)
music = np.tanh(music * 1.6) / 1.6
music += .25 * filt(music, "band", [600, 1600])
idx = np.arange(N, dtype=np.float64)
sec = idx / SR
offset = .00028 * np.sin(2 * np.pi * 1.3 * sec) + .0021 * np.sin(2 * np.pi * .21 * sec) + .005 * np.sin(2 * np.pi * .043 * sec)
for k in range(2):
    music[:, k] = np.interp(idx + SR * offset, idx, music[:, k])

# surface noise, nearly the same in both ears
hiss = filt(rng.standard_normal(N), "band", [1200, 6000]) * .0028
ticks = np.zeros(N)
for i in rng.integers(0, N - 100, DUR * 5):
    ticks[i:i + 30] += rng.standard_normal(30) * np.exp(-np.arange(30) / 5) * rng.random() ** 5 * .09
period = int(SR * 60 / 78)
scratch = rng.standard_normal(500) * np.exp(-np.arange(500) / 90) * .007
for i in range(2000, N - 500, period):
    ticks[i:i + 500] += scratch
noise = hiss + filt(ticks, "band", [500, 6000]) + filt(rng.standard_normal(N), "low", 90) * .012
music += noise[:, None]

music = filt(music, "high", 45) * curve([(0, 0), (.4, 1), (DUR - 6, 1), (DUR - .2, 0), (DUR, 0)])[:, None]
music *= .82 / np.abs(music).max()

master = f"{TMP}/master.wav"
sf.write(master, music.astype(np.float32), SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastdance.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=Last Dance", out], check=True)
os.remove(master)
print("wrote", out)
