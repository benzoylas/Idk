"""Generate river.wav: a 30 s stereo flowing-river sound (loops seamlessly)."""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR, DUR = 44100, 30
N = SR * DUR
rng = np.random.default_rng(7)


def smooth_noise(cutoff_hz, n=N):
    """Slow random curve in roughly [-1, 1], used to modulate things."""
    b, a = signal.butter(2, cutoff_hz / (SR / 2))
    x = signal.lfilter(b, a, rng.standard_normal(n + SR))[SR:]
    return x / (np.abs(x).max() + 1e-9)


def channel():
    white = rng.standard_normal(N)
    # deep body: brown-ish noise, low-passed
    brown = np.cumsum(white)
    brown = signal.sosfilt(signal.butter(2, 20/(SR/2), 'high', output='sos'), brown)
    body = signal.sosfilt(signal.butter(2, 450/(SR/2), 'low', output='sos'), brown)
    body /= np.abs(body).max()
    body *= 0.8 + 0.2 * smooth_noise(0.3)

    # rushing mids: band-pass noise, gain wandering
    rush = signal.sosfilt(signal.butter(2, [500/(SR/2), 2500/(SR/2)], 'band', output='sos'), rng.standard_normal(N))
    rush /= np.abs(rush).max()
    rush *= 0.5 + 0.5 * (0.5 + 0.5 * smooth_noise(1.5))

    # splashy highs
    hi = signal.sosfilt(signal.butter(2, 4000/(SR/2), 'high', output='sos'), rng.standard_normal(N))
    hi /= np.abs(hi).max()
    hi *= 0.5 + 0.5 * (0.5 + 0.5 * smooth_noise(4))

    return 0.55 * body + 0.35 * rush + 0.08 * hi


def bubbles():
    L, R = np.zeros(N), np.zeros(N)
    t = 0
    while t < N - SR // 4:
        dur = int(SR * rng.uniform(0.05, 0.12))
        f0 = rng.uniform(300, 1800)
        f1 = f0 * rng.uniform(1.5, 2.5)
        tt = np.arange(dur) / SR
        freq = f0 * (f1 / f0) ** (tt / (dur / SR))
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.sin(np.pi * np.arange(dur) / dur) ** 2 * np.exp(-np.arange(dur) / (dur * 0.5))
        b = np.sin(phase) * env * rng.uniform(0.2, 0.7)
        pan = rng.uniform(0, 1)
        L[t:t+dur] += b * (1 - pan)
        R[t:t+dur] += b * pan
        t += int(SR * rng.uniform(0.02, 0.14))
    return L, R


bl, br = bubbles()
left = channel() + 0.12 * bl
right = channel() + 0.12 * br
out = np.stack([left, right], axis=1)

# seamless loop: crossfade the last 2 s into the first 2 s
X = 2 * SR
fade = np.linspace(0, 1, X)[:, None]
head = out[:X] * fade + out[-X:] * (1 - fade)
out = np.concatenate([head, out[X:-X]])

out = out / np.abs(out).max() * 0.85
wavfile.write("river.wav", SR, (out * 32767).astype(np.int16))
print("wrote river.wav", out.shape[0] / SR, "seconds")
