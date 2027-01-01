"""analyze.py <render-prefix>: loudness, clipping, low end, timing, arrangement. Prints a report, writes a PNG."""
import io
import multiprocessing as mp
import pickle
import sys
from contextlib import redirect_stdout
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pyloudnorm as pyln
import soundfile as sf
from mix import *

dB = lambda p: 10 * np.log10(np.maximum(p, 1e-12))
BANDS = (("sub 20-60", 20, 60), ("bass 60-120", 60, 120), ("lowmid 120-350", 120, 350), ("mid 350-1.5k", 350, 1500),
         ("pres 1.5-5k", 1500, 5000), ("air 5-16k", 5000, 16000))


def spec(x):
    f, p = signal.welch(x, SR, nperseg=8192, axis=-1)
    return f, p.mean(0) if p.ndim == 2 else p


def bands(x):
    f, p = spec(x)
    tot = p[(f > 20) & (f < 16000)].sum()
    return [dB(p[(f >= a) & (f < b)].sum() / tot) for _, a, b in BANDS]


def onset(x, t0, pre=.012, post=.030):
    """Time where the high-passed envelope first reaches 30% of its local peak."""
    i, j = int((t0 - pre) * SR), int((t0 + post) * SR)
    if i < 0:
        return None
    e = np.abs(x[i:j])
    e = np.convolve(e, np.ones(22) / 22, "same")
    return (np.argmax(e > .3 * e.max()) + i) / SR - t0 if e.max() > 1e-4 else None


def main(pfx):
    y, _ = sf.read(pfx + ".wav")
    y = y.T
    st = {k: v.astype(float) for k, v in np.load(pfx + "_stems.npz").items()}
    gain = st.pop("gain")
    pre = st.pop("pre")
    events, mutes, SEC = pickle.load(open(pfx + "_meta.pkl", "rb"))
    sl = lambda x, a, b: x[..., int(a * BAR * SR):int(b * BAR * SR)]
    m = pyln.Meter(SR)
    lu = lambda x: m.integrated_loudness(x.T)

    def loud():
        print("== LOUDNESS / CLIPPING")
        tp = 20 * np.log10(np.abs(signal.resample_poly(y, 8, 1, axis=1)).max())
        pk = np.abs(y).max()
        at = np.abs(y) >= pk * .999
        runs = max((len(r) for c in at for r in "".join("1" if v else "0" for v in c).split("0")), default=0)
        print(f"length {y.shape[1]/SR:.2f}s  integrated {lu(y):.1f} LUFS  true peak {tp:.2f} dBTP  sample peak {20*np.log10(pk):.2f} dBFS")
        print(f"samples at peak {at.mean()*100:.3f}%  longest flat run {runs}  limiter: >1dB GR {np.mean(gain<db(-1))*100:.1f}% of time, max {20*np.log10(gain.min()):.1f} dB")
        print(f"{'section':9s} LUFS  crest  width   " + "  ".join(b[0] for b in BANDS))
        for n, a, b in SEC:
            s = sl(y, a, b)
            crest = 20 * np.log10(np.abs(s).max() / np.sqrt((s ** 2).mean()))
            M, D = s.mean(0), (s[0] - s[1]) / 2
            print(f"{n:9s} {lu(s):5.1f} {crest:5.1f}  {dB((D**2).mean()/(M**2).mean()):5.1f}   " + "  ".join(f"{v:{len(bb[0])}.1f}" for v, bb in zip(bands(s), BANDS)))

    def stems():
        print("\n== STEM LEVELS (LUFS, premaster)")
        print("          " + " ".join(f"{k:>6s}" for k in st))
        for n, a, b in SEC:
            print(f"{n:9s} " + " ".join(f"{max(lu(sl(v, a, b)), -70):6.1f}" if np.abs(sl(v, a, b)).max() > 1e-4 else "     -" for v in st.values()))

    def low():
        print("\n== LOW END")
        lo = lp(y, 120, 4)
        d = sl(lo, 4, 20)
        print(f"correlation <120Hz in drop: {np.corrcoef(d)[0,1]:.4f}   mono fold-down change: {lu(np.stack([y.mean(0)]*2)) - lu(y):+.1f} LU")
        for n, a, b in SEC:
            if n.startswith(("drop", "final", "half")):
                s = sl(y, a, b).mean(0)
                f, p = signal.welch(s, SR, nperseg=32768)
                r = (f > 30) & (f < 120)
                pkf = f[r][np.argmax(p[r])]
                phone = sl(hp(y, 250, 4), a, b)
                env = np.sqrt(lp(sl(bp(y, 120, 400), a, b).mean(0) ** 2, 25, 2).clip(1e-9))
                print(f"{n:9s} sub peak {pkf:5.1f} Hz  phone-speaker sim (HP250) {lu(phone):5.1f} LUFS  120-400Hz envelope dips {20*np.log10(np.percentile(env,10)/np.percentile(env,90)):.1f} dB (near 0 = mush)")

    def hook():
        print("\n== HOOK AUDIBILITY  (hook stems vs everything else, 0.5-5 kHz, 50ms frames)")
        for n, a, b in SEC:
            h = sl(bp(st["lead"] + (st["bell"] if n == "break" else 0), 500, 5000), a, b)
            r = sl(bp(sum(v for k, v in st.items() if k not in (("lead", "bell") if n == "break" else ("lead",))), 500, 5000), a, b)
            w = int(.05 * SR)
            fr = lambda x: (x[:, :x.shape[1] // w * w].reshape(2, -1, w) ** 2).mean((0, 2))
            H, R = fr(h), fr(r)
            on = H > H.max() * .03
            q = dB(H[on] / (R[on] + 1e-9))
            print(f"{n:9s} median {np.median(q):5.1f} dB   frames where hook is buried (<-6 dB): {np.mean(q<-6)*100:4.1f}%")

    def timing():
        print("\n== TIMING (measured on audio vs grid)")
        kk = hp(st["grit"].mean(0), 700, 2)
        cc = hp(st["clap"].mean(0), 1200, 2)
        full = hp(y.mean(0), 1500, 2)
        for nm, sig in (("kick", kk), ("clap", cc)):
            dv = np.array([d for d in (onset(sig, t) for lab, t, _ in events if lab == nm) if d is not None]) * 1000
            print(f"{nm}: {len(dv)} hits  mean {dv.mean():+.2f} ms  sd {dv.std():.2f}  worst {dv[np.argmax(np.abs(dv))]:+.2f}")
        print(f"drop 1 lands at {4*BAR:.2f}s, drop 2 at {26*BAR:.2f}s")
        for a, b in mutes:
            q = y[:, int((a + .01) * SR):int((b - .004) * SR)]
            print(f"gap {a:.2f}-{b:.2f}s ({(b-a)*1000:.0f} ms): RMS {dB((q**2).mean()):.0f} dBFS")

    def repeat():
        print("\n== REPETITION (bar-to-bar similarity of log-spectrogram, 1.0 = identical)")
        _, _, Z = signal.stft(y.mean(0), SR, nperseg=2048, noverlap=1024)
        fb = np.unique(np.geomspace(3, 700, 40).astype(int))
        L = np.log10(np.stack([np.abs(Z[u:v]).mean(0) for u, v in zip(fb[:-1], fb[1:])]) + 1e-4)
        fpb = BAR * SR / 1024
        bar = lambda b: signal.resample(L[:, int(b * fpb):int((b + 1) * fpb)], 64, axis=1).ravel()
        sim = lambda a, b: np.corrcoef(bar(a), bar(b))[0, 1]
        for nm, a, b, k in (("drop1 first 4 vs next 4", 4, 8, 4), ("drop1 vs drop1b", 4, 12, 8), ("drop1 vs drop2", 4, 26, 8), ("drop1 vs final", 4, 38, 8), ("drop2 vs final(2nd half)", 30, 42, 4)):
            print(f"{nm:26s} {np.mean([sim(a+i, b+i) for i in range(k)]):.2f}")

    def picture():
        # picture
        fig, ax = plt.subplots(4, 1, figsize=(18, 15), constrained_layout=True)
        T = np.arange(y.shape[1]) / SR
        ax[0].plot(T[::20], y.mean(0)[::20], lw=.3)
        st_lufs = [(i * .1 + .2, m2) for i, m2 in enumerate(dB(np.convolve((y ** 2).mean(0), np.ones(int(.4 * SR)) / (.4 * SR), "valid")[::int(.1 * SR)]))]
        ax2 = ax[0].twinx()
        ax2.plot(*zip(*st_lufs), c="C3", lw=1)
        ax2.set_ylim(-40, 0)
        for n, a, b in SEC:
            ax[0].axvline(a * BAR, c="k", lw=.6)
            ax[0].text(a * BAR + .1, .9, n)
        ax[0].set_xlim(0, T[-1])
        f, tt, Z = signal.stft(y.mean(0), SR, nperseg=4096, noverlap=3072)
        ax[1].pcolormesh(tt, f[3:], 20 * np.log10(np.abs(Z[3:]) + 1e-6), vmin=-95, vmax=-20, cmap="magma", rasterized=True)
        ax[1].set_yscale("log"); ax[1].set_ylim(30, 18000)
        for k, (a, b) in enumerate(((4, 8), (26, 30))):
            s = sl(y.mean(0), a - .5, b)
            f, tt, Z = signal.stft(s, SR, nperseg=2048, noverlap=1792)
            ax[2 + k].pcolormesh(tt / BAR + a - .5, f[2:], 20 * np.log10(np.abs(Z[2:]) + 1e-6), vmin=-90, vmax=-15, cmap="magma", rasterized=True)
            ax[2 + k].set_yscale("log"); ax[2 + k].set_ylim(40, 16000)
            ax[2 + k].set_xticks(np.arange(a - .5, b + .01, .25)); ax[2 + k].set_xlabel("bar")
        fig.savefig(pfx + ".png", dpi=65)

    def run(fn, q):
        buf = io.StringIO()
        with redirect_stdout(buf):
            fn()
        q.put(buf.getvalue())

    ctx, jobs = mp.get_context("fork"), []
    for fn in (loud, stems, low, hook, timing, repeat, picture):
        q = ctx.SimpleQueue()
        jobs.append((ctx.Process(target=run, args=(fn, q)), q))
        jobs[-1][0].start()
    for p, q in jobs:
        print(q.get(), end="")
        p.join()

if __name__ == "__main__":
    main(sys.argv[1])
