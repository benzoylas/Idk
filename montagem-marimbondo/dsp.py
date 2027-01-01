"""Low-level DSP: oscillators, filters, saturation, reverb, limiting. No samples anywhere."""
import numpy as np
from numba import njit
from scipy import signal

SR = 44100
TAU = 2 * np.pi


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def db(x):
    return 10 ** (x / 20)


# ---------------------------------------------------------------- oscillators
@njit(cache=True)
def _blep(t, dt):
    if t < dt:
        t /= dt
        return t + t - t * t - 1.0
    if t > 1.0 - dt:
        t = (t - 1.0) / dt
        return t * t + t + t + 1.0
    return 0.0


@njit(cache=True)
def saw(freq, sr, phase0=0.0):
    out = np.empty(len(freq))
    p = phase0
    for i in range(len(freq)):
        dt = freq[i] / sr
        out[i] = 2 * p - 1 - _blep(p, dt)
        p += dt
        if p >= 1:
            p -= 1
    return out


@njit(cache=True)
def pulse(freq, width, sr, phase0=0.0):
    out = np.empty(len(freq))
    p = phase0
    for i in range(len(freq)):
        dt = freq[i] / sr
        w = width[i]
        v = 1.0 if p < w else -1.0
        v += _blep(p, dt)
        q = p - w
        if q < 0:
            q += 1
        v -= _blep(q, dt)
        out[i] = v
        p += dt
        if p >= 1:
            p -= 1
    return out


def sine(freq, sr=SR, phase0=0.0):
    return np.sin(TAU * np.cumsum(freq) / sr + phase0)


# ------------------------------------------------------------------- filters
def _bq(b, a, x):
    return signal.lfilter(b, a, x, axis=-1)


def lp(x, fc, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, min(fc, sr * .49), "low", fs=sr, output="sos"), x, axis=-1)


def hp(x, fc, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, fc, "high", fs=sr, output="sos"), x, axis=-1)


def bp(x, lo, hi, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, [lo, min(hi, sr * .49)], "band", fs=sr, output="sos"), x, axis=-1)


def peak(x, fc, gain_db, q=1.0, sr=SR):
    A = 10 ** (gain_db / 40)
    w = TAU * fc / sr
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return _bq(b / a[0], a / a[0], x)


def shelf(x, fc, gain_db, high=True, sr=SR):
    A = 10 ** (gain_db / 40)
    w = TAU * fc / sr
    c, al = np.cos(w), np.sin(w) / 2 * np.sqrt(2)
    s = 1 if high else -1
    b = np.array([A * ((A + 1) + s * (A - 1) * c + 2 * np.sqrt(A) * al),
                  -2 * s * A * ((A - 1) + s * (A + 1) * c),
                  A * ((A + 1) + s * (A - 1) * c - 2 * np.sqrt(A) * al)])
    a = np.array([(A + 1) - s * (A - 1) * c + 2 * np.sqrt(A) * al,
                  2 * s * ((A - 1) - s * (A + 1) * c),
                  (A + 1) - s * (A - 1) * c - 2 * np.sqrt(A) * al])
    return _bq(b / a[0], a / a[0], x)


@njit(cache=True)
def svf(x, fc, q, mode, sr):
    """Time-varying TPT state-variable filter. mode 0 = LP, 1 = BP (unity peak), 2 = HP."""
    out = np.empty(len(x))
    s1 = s2 = 0.0
    for i in range(len(x)):
        f = min(max(fc[i], 20.0), sr * 0.45)
        g = np.tan(np.pi * f / sr)
        k = 1.0 / q[i]
        h = 1.0 / (1 + g * (g + k))
        v1 = h * (s1 + g * (x[i] - s2))
        v2 = s2 + g * v1
        s1 = 2 * v1 - s1
        s2 = 2 * v2 - s2
        if mode == 0:
            out[i] = v2
        elif mode == 1:
            out[i] = v1 * k
        else:
            out[i] = x[i] - k * v1 - v2
    return out


def vlp(x, fc, q=0.8, sr=SR):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape).copy()
    return svf(x, fc, np.full(len(x), float(q)), 0, sr)


def vbp(x, fc, q=2.0, sr=SR):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape).copy()
    qq = np.broadcast_to(np.asarray(q, float), x.shape).copy()
    return svf(x, fc, qq, 1, sr)


# ---------------------------------------------------------------- saturation
def oversampled(fn, x, k=4):
    up = signal.resample_poly(x, k, 1, axis=-1)
    return signal.resample_poly(fn(up), 1, k, axis=-1)[..., :x.shape[-1]]


def tanh_sat(x, drive, bias=0.0, k=4):
    off = np.tanh(bias)
    return oversampled(lambda u: (np.tanh(u * drive + bias) - off) / np.tanh(drive), x, k)


def hard_sat(x, drive, knee=0.7, k=4):
    """Linear to `knee`, then a fast curve into the rail: harder and squarer than tanh."""
    def f(u):
        u = u * drive
        a = np.abs(u)
        return np.sign(u) * np.where(a < knee, a, knee + (1 - knee) * np.tanh((a - knee) / (1 - knee)))
    return oversampled(f, x, k)


# --------------------------------------------------------------------- space
def make_ir(seconds, lo=250, hi=7000, pre=0.012, seed=1):
    """Stereo reverb impulse: noise whose highs die faster than its lows."""
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for a, b, k in ((lo, 900, 1.0), (900, 3000, 1.45), (3000, hi, 2.4)):
        ir += bp(r.standard_normal((2, n)), a, b) * np.exp(-6.9 * k * t / seconds)
    ir *= np.minimum(1, t / 0.004)
    ir = np.concatenate([np.zeros((2, int(pre * SR))), ir], axis=1)
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def conv(x, ir):
    return signal.fftconvolve(x, ir, axes=-1)[..., :x.shape[-1]]


def pingpong(x, t, fb=0.4, n=6, lpf=4500, hpf=400):
    """x stereo -> wet only."""
    d = int(round(t * SR))
    out = np.zeros_like(x)
    w = x.mean(axis=0)
    g = 1.0
    for i in range(1, n + 1):
        w = hp(lp(w, lpf, 1), hpf, 1)
        g *= fb if i > 1 else 1
        if d * i >= x.shape[1]:
            break
        out[i % 2, d * i:] += w[:x.shape[1] - d * i] * g
    return out


def stereo(m):
    return np.stack([m, m])


def pan(m, p):
    a = (p + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)]) * np.sqrt(2)


def fade(x, a=0.002, r=0.005):
    x = x.copy()
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    x[..., :na] *= np.linspace(0, 1, na)
    x[..., -nr:] *= np.linspace(1, 0, nr)
    return x


# ------------------------------------------------------------------ mastering
@njit(cache=True)
def _limit_gain(pk, ceil, look, rel):
    n = len(pk)
    g = np.ones(n)
    for i in range(n):
        if pk[i] > ceil:
            g[i] = ceil / pk[i]
    # minimum over the look-ahead window (monotonic deque)
    m = np.empty(n)
    dq = np.empty(n, np.int64)
    h = t = 0
    for i in range(n + look):
        if i < n:
            while t > h and g[dq[t - 1]] >= g[i]:
                t -= 1
            dq[t] = i
            t += 1
        j = i - look
        if j >= 0:
            while dq[h] < j:
                h += 1
            m[j] = g[dq[h]]
    # instant attack (smoothed afterwards), exponential release
    cur = 1.0
    for i in range(n):
        cur = m[i] if m[i] < cur else cur + (m[i] - cur) * rel
        g[i] = cur
    return g


def limiter(x, ceiling_db=-1.0, look_ms=2.0, rel_ms=60):
    """Look-ahead limiter keyed off a 4x oversampled peak so it holds true peak."""
    c = db(ceiling_db)
    up = np.abs(signal.resample_poly(x, 4, 1, axis=1)).max(axis=0)[:x.shape[1] * 4]
    pk = up.reshape(-1, 4).max(axis=1)
    L = int(look_ms * SR / 1000)
    g = _limit_gain(pk, c, L, 1 - np.exp(-1 / (rel_ms * SR / 1000)))
    w = np.hanning(L + 2)[1:-1]
    g = np.convolve(np.concatenate([np.ones(L - 1), g]), w / w.sum(), "valid")[:x.shape[1]]
    return x * g, g


@njit(cache=True)
def _comp(level_db, thr, ratio, att, rel):
    g = np.empty(len(level_db))
    cur = 0.0
    for i in range(len(level_db)):
        over = level_db[i] - thr
        tgt = -over * (1 - 1 / ratio) if over > 0 else 0.0
        cur += (tgt - cur) * (att if tgt < cur else rel)
        g[i] = cur
    return g


def compress(x, thr=-12, ratio=3, att_ms=10, rel_ms=100, makeup=0, hpf=100):
    k = hp(x.mean(axis=0) if x.ndim == 2 else x, hpf)
    lv = np.sqrt(lp(k ** 2, 60, 1).clip(1e-12))
    f = lambda ms: 1 - np.exp(-1 / (ms * SR / 1000))
    return x * db(_comp(20 * np.log10(lv), thr, ratio, f(att_ms), f(rel_ms)) + makeup)
