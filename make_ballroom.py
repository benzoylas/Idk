"""Render ballroom.mp3: 30 minutes of liminal "old record" music.

Six original dance tunes are played by sampled instruments, treated like worn
78 rpm records, and remembered less and less clearly as the piece goes on.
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
DUR = 1800
N = SR * DUR
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(1927)
TMP = tempfile.mkdtemp()

# ================================================================ tunes
# chord | melody as note:beats ("r" is a rest). One line per bar.
TUNES = {
    "lantern": (3, 138, """
        F  | A4:2 C5:1
        F  | F5:2 E5:1
        Dm | D5:1 C#5:1 D5:1
        Dm | A4:3
        Gm | Bb4:2 D5:1
        Gm | G5:2 F5:1
        C7 | E5:1 D5:1 C5:1
        C7 | E5:3
        F  | F5:2 A5:1
        A7 | G5:2 E5:1
        Dm | F5:1 E5:1 D5:1
        Bb | D5:3
        Bbm | Db5:2 F5:1
        F  | C5:2 A4:1
        C7 | G4:1 Bb4:1 E5:1
        F  | F5:3
    """),
    "veranda": (4, 104, """
        Eb  | G4:1.5 Bb4:.5 Eb5:1 D5:1
        C7  | E5:1.5 D5:.5 C5:2
        Fm  | C5:1.5 Ab4:.5 F4:1 Ab4:1
        Bb7 | D5:2 Bb4:2
        Eb  | G5:1.5 F5:.5 Eb5:1 Bb4:1
        Ab  | C5:1 Eb5:1 Ab5:2
        Abm | Ab5:1.5 Eb5:.5 B4:2
        Eb  | Bb4:3 r:1
        F7  | A4:1 C5:1 Eb5:1.5 C5:.5
        Bb7 | D5:1 F5:1 Ab5:2
        Gm  | G5:1.5 D5:.5 Bb4:2
        C7  | C5:1 E5:1 G5:2
        Fm  | Ab5:1.5 G5:.5 F5:1 C5:1
        Bb7 | D5:1.5 F5:.5 Bb4:2
        Eb  | Eb5:4
        Bb7 | r:2 Bb4:1 D5:1
    """),
    "moth": (3, 112, """
        Am | E5:3
        E7 | D5:1 B4:1 G#4:1
        Am | C5:2 A4:1
        Am | E4:3
        Dm | F5:3
        Am | E5:1 C5:1 A4:1
        B7 | D#5:2 F#5:1
        E7 | E5:3
        C  | G5:2 E5:1
        G7 | F5:2 D5:1
        C  | E5:1 D5:1 C5:1
        A7 | C#5:3
        Dm | D5:1 F5:1 A5:1
        Am | C5:2 E5:1
        E7 | B4:1 G#4:1 D5:1
        Am | A4:3
    """),
    "harbour": (4, 88, """
        C   | E4:1 G4:1 C5:1.5 B4:.5
        Am  | A4:3 E4:1
        Dm  | F4:1 A4:1 D5:1.5 C5:.5
        G7  | B4:3 r:1
        C   | E5:2 D5:1 C5:1
        C7  | Bb4:2 G4:2
        F   | A4:1.5 C5:.5 F5:2
        Fm  | Ab4:1.5 C5:.5 F5:2
        C   | E5:1.5 C5:.5 G4:2
        A7  | C#5:1.5 E5:.5 G5:2
        D7  | F#5:1 D5:1 A4:2
        G7  | F5:1 D5:1 B4:2
        C   | E5:1 G5:1 C6:2
        Ab  | C6:2 Eb5:2
        G7  | D5:2 B4:2
        C   | C5:4
    """),
    "gloves": (3, 160, """
        G  | D5:1 G5:1 B5:1
        G  | A5:2 G5:1
        Em | G5:1 F#5:1 E5:1
        Em | B4:3
        Am | C5:1 E5:1 A5:1
        D7 | F#5:2 C5:1
        G  | B4:1 D5:1 G5:1
        D7 | A5:3
        G  | B5:2 G5:1
        B7 | A5:1 F#5:1 D#5:1
        Em | G5:2 E5:1
        C  | E5:3
        Cm | Eb5:2 G5:1
        G  | D5:2 B4:1
        D7 | A4:1 C5:1 F#5:1
        G  | G5:3
    """),
    "lamp": (4, 76, """
        Dm  | A4:2 D5:1.5 E5:.5
        Bbm | F5:3 Db5:1
        F   | C5:2 A4:2
        E7  | G#4:3 r:1
        Dm  | F5:2 A5:1.5 F5:.5
        Gm  | D5:3 Bb4:1
        A7  | C#5:1 E5:1 G5:1 E5:1
        Dm  | D5:4
    """),
}
PITCH = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6,
         "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "7": (4, 7, 10)}


def parse(text):
    bars = []
    for line in text.strip().splitlines():
        chord, tune = [s.strip() for s in line.split("|")]
        root = chord[:2] if len(chord) > 1 and chord[1] in "#b" else chord[:1]
        notes = []
        for item in tune.split():
            name, beats = item.split(":")
            midi = None if name == "r" else 12 * (int(name[-1]) + 1) + PITCH[name[:-1]]
            notes.append((midi, float(beats)))
        bars.append((PITCH[root], QUALITY[chord[len(root):]], notes))
    return bars


# ================================================================ bands
# lead, second voice, pad  (General MIDI programs)
CLARINET, TRUMPET, TROMBONE, VIOLIN, PIANO, STRINGS, ACCORDION, REED, SAX, CHOIR = \
    71, 59, 57, 40, 0, 48, 21, 20, 65, 52
BASS, TUBA = 32, 58
BANDS = {
    "dance":  (CLARINET, TRUMPET, STRINGS),
    "salon":  (VIOLIN, CLARINET, ACCORDION),
    "late":   (SAX, TROMBONE, STRINGS),
    "parlour": (PIANO, VIOLIN, REED),
    "ghost":  (VIOLIN, CHOIR, REED),
}


def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def play_band(tune, band, seconds, tempo_scale, shift):
    """Arrange a tune for a small orchestra and render it to mono audio."""
    meter, bpm, text = TUNES[tune]
    bars = parse(text)
    beat = 60 / (bpm * tempo_scale)
    lead, second, pad = BANDS[band]
    programs = {0: lead, 1: second, 2: pad, 3: PIANO, 4: TUBA if meter == 3 else BASS}
    volume = {0: 110, 1: 86, 2: 62, 3: 82, 4: 90, 9: 52}
    ev = []

    def note(ch, t, d, p, v):
        v = int(np.clip(v + rng.integers(-6, 7), 1, 127))
        t = max(0, t + rng.uniform(-.018, .018))
        ev.append((int(t * 1000), 1, bytes([0x90 | ch, p, v])))
        ev.append((int((t + d) * 1000), 0, bytes([0x80 | ch, p, 0])))

    t, i = .1, 0
    while t < seconds:
        root, qual, melody = bars[i % len(bars)]
        chorus = i // len(bars)
        low = 36 + root if root < 8 else 24 + root
        voicing = sorted(55 + (root + q - 55) % 12 for q in qual)
        # rhythm section: oom-pah-pah for waltzes, two-beat for foxtrots
        for b in range(meter):
            strong = b == 0 or (meter == 4 and b == 2)
            if strong:
                note(4, t + b * beat, beat * .9, low if b == 0 else low + 7, 72)
            else:
                for p in voicing:
                    note(3, t + b * beat, beat * .45, p, 54)
                if meter == 4:
                    note(9, t + b * beat, .1, 38, 38)
        for p in voicing:
            note(2, t, meter * beat * .98, p, 46)
        # the tune, handed between players on each chorus
        who = [0, 1, 0, 0][chorus % 4]
        x = 0.0
        for p, beats in melody:
            if p is not None:
                swing = beat * .12 if x % 1 else 0
                note(who, t + x * beat + swing, beats * beat * .94, p, 84)
                if chorus % 4 >= 2 and beats >= 1:
                    below = [q for q in range(p - 9, p - 2) if (q - root) % 12 in qual]
                    if below:
                        note(1, t + x * beat, beats * beat * .9, below[-1], 58)
            x += beats
        t += meter * beat
        i += 1

    ev.sort()
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    for ch, prog in programs.items():
        track += b"\x00" + bytes([0xC0 | ch, prog])
    for ch, vol in volume.items():
        track += b"\x00" + bytes([0xB0 | ch, 7, vol])
    track += b"\x00" + bytes([0xC9, 40])  # brush kit
    last = 0
    for tick, _, data in ev:
        tick = max(tick, last)
        track += vlq(tick - last) + bytes([data[0]]) + (
            bytes([data[1] + shift, data[2]]) if data[0] & 0x0F != 9 else data[1:])
        last = tick
    track += vlq(1500) + b"\xff\x2f\x00"
    mid, wav = f"{TMP}/band.mid", f"{TMP}/band.wav"
    with open(mid, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(track)) + track)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0", "-r", str(SR),
                    "-O", "float", "-F", wav, SF, mid], check=True, stdout=subprocess.DEVNULL)
    x, _ = sf.read(wav, dtype="float32")
    x = x.mean(axis=1)
    return x / np.sqrt(np.mean(x ** 2))


# ================================================================ age and memory
def filt(x, kind, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, kind, fs=SR, output="sos"), x, axis=0)


def fade(x, sec_in, sec_out):
    a, b = int(sec_in * SR), int(sec_out * SR)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def wobble(x, depth):
    """Off-centre record: pitch swings once per turn, plus drift and flutter."""
    i = np.arange(len(x), dtype=np.float64)
    t = i / SR
    p = rng.uniform(0, 6)
    off = depth * (.0011 * np.sin(2 * np.pi * 1.3 * t + p) + .012 * np.sin(2 * np.pi * .07 * t + p)
                   + .00006 * np.sin(2 * np.pi * 7.3 * t))
    return np.interp(i + off * SR, i, x)


def stick(x, times, beat):
    """The needle catches: a fragment repeats before the record goes on."""
    out, last = [], 0
    xf = int(.012 * SR)
    ramp = np.linspace(0, 1, xf)
    for at, repeats, beats in times:
        a, b = int(at * len(x)), int(at * len(x)) + int(beats * beat * SR)
        if a <= last or b >= len(x):
            continue
        loop = x[a:b].copy()
        loop[:xf] *= ramp
        loop[-xf:] *= ramp[::-1]
        out += [x[last:a]] + [loop] * repeats
        last = a
    return np.concatenate(out + [x[last:]])


def smear(x, stretch=3.0, win=1 << 15):
    """Dissolve the music into a haze by scrambling phase (paulstretch)."""
    hop_out = win // 4
    hop_in = hop_out / stretch
    w = np.hanning(win)
    out = np.zeros(int(len(x) * stretch) + win)
    pos, o = 0.0, 0
    while int(pos) + win < len(x) and o + win < len(out):
        spec = np.abs(np.fft.rfft(x[int(pos):int(pos) + win] * w))
        out[o:o + win] += np.fft.irfft(spec * np.exp(2j * np.pi * rng.random(len(spec)))) * w
        pos += hop_in
        o += hop_out
    return out / (np.sqrt(np.mean(out ** 2)) + 1e-9)


def surface(n, amount):
    """Shellac noise: hiss, dust ticks and the thump of each turn."""
    hiss = filt(rng.standard_normal(n), "band", [900, 5500]) * .022
    ticks = np.zeros(n)
    for i in rng.integers(0, n - 100, int(n / SR * 9)):
        ticks[i:i + 30] += rng.standard_normal(30) * np.exp(-np.arange(30) / 5) * rng.random() ** 5 * 1.1
    period = int(SR * 60 / 78)
    scratch = rng.standard_normal(500) * np.exp(-np.arange(500) / 90) * .12
    for i in range(int(rng.integers(period)), n - 500, period):
        ticks[i:i + 500] += scratch
    ticks = filt(ticks, "band", [500, 6000])
    rumble = filt(rng.standard_normal(n), "low", 90) * .25
    return (hiss + ticks + rumble) * (.55 + amount)


def record(tune, band, seconds, age, slow, shift=0, sticks=()):
    """age 0..1: how worn and far away. slow: tape-speed factor (lowers pitch)."""
    meter, bpm, _ = TUNES[tune]
    music_sec = (seconds - 5) / slow
    # render a little extra; the loops only ever make it longer
    x = play_band(tune, band, music_sec + 4, 1.0, shift)[: int((music_sec + 4) * SR)]
    x = np.interp(np.arange(int(len(x) * slow)) / slow, np.arange(len(x)), x)
    x = stick(x, sticks, 60 / bpm * slow)
    x = x[: int((seconds - 4) * SR)]
    x = wobble(x, .5 + 1.6 * age)
    x = np.tanh(x * (.55 + .5 * age)) / (.55 + .5 * age)  # overdriven old cutting
    x = filt(filt(x, "high", 170 + 180 * age), "low", 4200 - 2500 * age, 3)
    horn = signal.butter(2, [800, 1900], "band", fs=SR, output="sos")
    x += .5 * signal.sosfilt(horn, x)  # the nasal bloom of a gramophone horn
    # dropouts in badly worn records
    for _ in range(int(age * 14)):
        a = int(rng.integers(0, len(x) - SR))
        d = int(rng.uniform(.1, .6) * SR)
        x[a:a + d] *= 1 - np.hanning(d) * rng.uniform(.4, .95)
    x *= .11 / np.sqrt(np.mean(x ** 2))
    out = np.zeros(int(seconds * SR))
    at = int(1.8 * SR)  # a moment of bare groove before the band starts
    out[at:at + len(x)] += fade(x, .25, 5)
    out += fade(surface(len(out), age) * .11, .15, 1.5)
    return out


# ================================================================ the programme
# (tune, band, seconds, age, slow, semitone shift, sticks[(position, repeats, beats)])
PROGRAMME = [
    ("lantern", "dance", 150, .05, 1.06, 0, []),
    ("veranda", "salon", 150, .12, 1.08, 0, [(.62, 2, 4)]),
    ("moth", "parlour", 140, .2, 1.10, 0, []),
    ("gloves", "dance", 135, .26, 1.14, 0, [(.35, 3, 3), (.8, 2, 3)]),
    ("harbour", "late", 160, .34, 1.14, 0, []),
    ("lantern", "salon", 150, .46, 1.20, -2, [(.28, 4, 3), (.7, 5, 1)]),
    ("veranda", "late", 160, .55, 1.24, -1, [(.2, 3, 2), (.52, 6, 1), (.78, 4, 3)]),
    ("lamp", "parlour", 150, .55, 1.22, 0, [(.5, 3, 4)]),
    ("moth", "ghost", 155, .68, 1.30, -2, [(.3, 5, 3), (.66, 7, 1)]),
    ("harbour", "ghost", 160, .78, 1.38, -3, [(.25, 6, 2), (.55, 4, 4), (.8, 9, 1)]),
    ("lantern", "ghost", 165, .9, 1.55, -4, [(.15, 8, 2), (.4, 6, 1), (.6, 5, 3), (.82, 10, 1)]),
    ("lamp", "ghost", 142, .82, 1.50, 0, []),
]

mix = np.zeros((N, 2), np.float32)
haze = np.zeros((N, 2), np.float32)
t = 0.0
history = []
for k, (tune, band, sec, age, slow, shift, sticks) in enumerate(PROGRAMME):
    print(f"record {k + 1}: {tune} ({band}) at {int(t // 60)}:{int(t % 60):02d}", flush=True)
    x = record(tune, band, sec, age, slow, shift, sticks)
    i = int(t * SR)
    n = min(len(x), N - i)
    if k == len(PROGRAMME) - 1:
        x[-int(30 * SR):] *= np.linspace(1, 0, int(30 * SR))
    mix[i:i + n] += np.stack([x[:n], x[:n]], 1).astype(np.float32)
    history.append(x)
    # from the fifth record on, earlier songs drift back as a haze underneath
    if k >= 4:
        old = history[int(rng.integers(0, k - 2))]
        a = int(rng.uniform(10, 60) * SR)
        for c in range(2):  # independent phases make it wide
            s = smear(old[a:a + int(sec / 3.5 * SR)], 3.6)[:n]
            s = fade(filt(filt(s, "low", 1800), "high", 120), 12, 12)
            haze[i:i + len(s), c] += (s * .075 * min(1, (k - 3) / 5)).astype(np.float32)
    t += sec - 1.5  # each record starts as the last one runs out


# ================================================================ the empty hall
def impulse(seconds):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for lo, hi, decay in [(100, 500, 1.0), (500, 1800, .8), (1800, 5000, .45)]:
        ir += filt(rng.standard_normal((n, 2)), "band", [lo, hi]) * np.exp(-6.9 * t / (seconds * decay))[:, None]
    ir *= np.clip(t / .06, 0, 1)[:, None]
    ir = np.vstack([np.zeros((int(.05 * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0))


print("hall", flush=True)
ir = impulse(6.5)
ages = [p[3] for p in PROGRAMME]
marks = np.cumsum([0] + [p[2] - 1.5 for p in PROGRAMME[:-1]]) + 20
wetness = np.interp(np.arange(N, dtype=np.float32) / SR, marks, [.25 + .8 * a for a in ages]).astype(np.float32)
for c in range(2):
    send = mix[:, c] * wetness + haze[:, c]
    wet = signal.oaconvolve(send, ir[:, c].astype(np.float32))[:N]
    mix[:, c] = mix[:, c] * (1.05 - wetness * .6) + haze[:, c] * .4 + wet * .85
del haze, wetness

mix = filt(mix, "high", 35).astype(np.float32)
# even out the volume: reverb build-up must not make fading memories louder
hop = 10 * SR
rms = np.array([np.sqrt(np.mean(mix[i:i + hop] ** 2)) for i in range(0, N, hop)])
rms = np.convolve(np.pad(rms, 2, mode="edge"), np.ones(5) / 5, "valid")
centres = (np.arange(len(rms)) + .5) * hop
target = np.interp(centres, [0, N], [1.0, .75])
mix *= np.interp(np.arange(N), centres, target / rms).astype(np.float32)[:, None]
mix[-2 * SR:] *= np.linspace(1, 0, 2 * SR, dtype=np.float32)[:, None]
mix *= np.float32(.42 / np.percentile(np.abs(mix[::5]), 99.9))
over = np.abs(mix) > .6
mix[over] = np.sign(mix[over]) * (.6 + .29 * np.tanh((np.abs(mix[over]) - .6) / .29))

master = f"{TMP}/master.wav"
sf.write(master, mix, SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ballroom.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "192k",
                "-metadata", "title=Ballroom", out], check=True)
os.remove(master)
print("wrote", out)
