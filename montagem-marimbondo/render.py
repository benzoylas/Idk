"""render.py <output-prefix>: build and master the track.

Writes <prefix>.wav plus a stems file that analyze.py and slowed.py read.
"""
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
    with open(out + "_meta.pkl", "wb") as f:
        pickle.dump((t.events, mutes, SECTIONS), f)
    print(f"rendered {y.shape[1] / SR:.2f} s; deepest limiter dip {20 * np.log10(g.min()):.1f} dB")
