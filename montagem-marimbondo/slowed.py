"""slowed.py <render-prefix> <output-dir>: slowed versions.

Pitch and tempo fall together (varispeed). The unmastered mix is slowed first and mastered again at the
new speed, so clipping artefacts are not stretched and loudness matches the original.
"""
import sys
from fractions import Fraction
from multiprocessing import Pool
from mix import *

VERSIONS = (("slowed", -3, 2.0), ("super slowed", -6, 3.5))      # name, semitones, extra dB of air to replace lost top


def make(job):
    pfx, outdir, name, semis, air = job
    pre = np.load(pfx + "_stems.npz")["pre"].astype(float)
    r = Fraction(2 ** (-semis / 12)).limit_denominator(100)
    x = signal.resample_poly(pre, r.numerator, r.denominator, axis=1)
    y, g = master(x, dict(MIX, air=MIX["air"] + air))
    save(f"{outdir}/MONTAGEM MARIMBONDO ({name}).wav", y)
    return f"{name}: x{float(1/r):.4f} speed, {BPM/float(r):.1f} BPM, root {55/float(r):.1f} Hz, {y.shape[1]/SR:.1f} s"


if __name__ == "__main__":
    with Pool(2) as p:
        print("\n".join(p.map(make, [(sys.argv[1], sys.argv[2], *v) for v in VERSIONS])))
