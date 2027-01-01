"""render.py <version-tag>: build the track, master it, write WAV + stems for analysis."""
import pickle
import sys
from song import *

if __name__ == "__main__":
    out = sys.argv[1]
    t, o, mutes = premaster()
    pre = sum(o.values())
    y, g = master(pre)
    save(out + ".wav", y)
    np.savez(out + "_stems.npz", pre=pre.astype("f4"), gain=g.astype("f4"), **{k: v.astype("f4") for k, v in o.items()})
    pickle.dump((t.events, mutes, SECTIONS), open(out + "_meta.pkl", "wb"))
    print("rendered", y.shape[1] / SR, "s; max limiter GR", round(20 * np.log10(g.min()), 1), "dB")
