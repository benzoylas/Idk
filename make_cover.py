"""Render cover.png: an empty ballroom, as a worn old photograph. Needs numpy, Pillow."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2000
rng = np.random.default_rng(13)

# ---------------------------------------------------------------- the room
boxes = []  # (min corner, max corner, albedo)


def box(x0, y0, z0, x1, y1, z1, a):
    boxes.append((np.array([x0, y0, z0], float), np.array([x1, y1, z1], float), a))


box(-5.2, 0, 0, -5, 7, 26, .55)                       # side walls
box(5, 0, 0, 5.2, 7, 26, .55)
for a, b in [((-5, 0), (-1.2, 7)), ((1.2, 0), (5, 7)), ((-1.2, 4.2), (1.2, 7))]:
    box(a[0], a[1], 22, b[0], b[1], 22.4, .5)        # far wall with a doorway
box(-1.4, 0, 21.85, -1.2, 4.35, 22, .8)              # door frame
box(1.2, 0, 21.85, 1.4, 4.35, 22, .8)
box(-1.4, 4.2, 21.85, 1.4, 4.4, 22, .8)
for z in (7, 11.5, 16, 20.5):                        # pillars
    for x in (-4.3, 3.8):
        box(x, 0, z, x + .5, 7, z + .5, .7)
        box(x - .12, 0, z - .12, x + .62, .45, z + .62, .6)
        box(x - .12, 5.3, z - .12, x + .62, 5.55, z + .62, .6)
# one chair, turned slightly away
cx, cz = -1.75, 8.4
for dx in (0, .62):
    box(cx + dx, 0, cz, cx + dx + .07, .75, cz + .07, .45)
    box(cx + dx, 0, cz + .62, cx + dx + .07, 1.75, cz + .69, .6)
box(cx - .03, .72, cz - .03, cx + .72, .8, cz + .72, .6)
for y in (1.2, 1.42, 1.64):
    box(cx, y, cz + .63, cx + .69, y + .09, cz + .68, .6)


def trace(o, d):
    """Nearest hit: distance, normal, albedo."""
    n = len(d)
    best = np.full(n, 1e9)
    normal = np.zeros((n, 3))
    albedo = np.zeros(n)
    inv = 1 / np.where(np.abs(d) < 1e-9, 1e-9, d)
    for lo, hi, a in boxes:
        t0, t1 = (lo - o) * inv, (hi - o) * inv
        near, far = np.minimum(t0, t1), np.maximum(t0, t1)
        tn, tf = near.max(1), far.min(1)
        hit = (tf > tn) & (tn > 1e-3) & (tn < best)
        if hit.any():
            axis = near[hit].argmax(1)
            nn = np.zeros((len(axis), 3))
            nn[np.arange(len(axis)), axis] = -np.sign(d[hit, axis])
            best[hit], normal[hit], albedo[hit] = tn[hit], nn, a
    with np.errstate(divide="ignore", invalid="ignore"):
        tf = -o[:, 1] / d[:, 1]                      # floor
    hit = (tf > 1e-3) & (tf < best)
    p = o[hit] + d[hit] * tf[hit, None]
    tile = (np.floor(p[:, 0] / .9) + np.floor(p[:, 2] / .9)) % 2
    best[hit], albedo[hit] = tf[hit], np.where(tile > 0, .55, .07)
    normal[hit] = [0, 1, 0]
    return best, normal, albedo


LIGHTS = [((-.2, 6.3, 7.8), 17.0, .5),   # the chandelier over the chair
          ((0, 3.4, 24.0), 30.0, .7),    # whatever is beyond the door
          ((2.5, 5.5, 1.0), 5.0, .8)]


def shade(o, d, bounce=True):
    t, n, a = trace(o, d)
    col = np.zeros(len(d))
    hit = t < 1e8
    p = o[hit] + d[hit] * t[hit, None]
    nn, al = n[hit], a[hit]
    p = p + nn * .004
    lum = al * .012
    for pos, power, radius in LIGHTS:
        to = np.array(pos) + rng.normal(0, radius * .35, (len(p), 3)) - p
        dist = np.linalg.norm(to, axis=1)
        to /= dist[:, None]
        facing = np.clip((nn * to).sum(1), 0, 1)
        st, _, _ = trace(p, to)
        lum += al * facing * (st > dist) * power / (1 + dist ** 2) * 1.6
    if bounce:                                       # polished floor
        floor = nn[:, 1] > .9
        floor &= p[:, 1] < .05
        r = d[hit][floor] * [1, -1, 1] + rng.normal(0, .012, (floor.sum(), 3))
        r /= np.linalg.norm(r, axis=1)[:, None]
        lum[floor] += .22 * shade(p[floor], r, False)
    col[hit] = lum
    return col


def camera(px, py):
    eye = np.array([0, 2.1, 0.0])
    d = np.stack([(px / S - .5) * .86, (.5 - py / S) * .86 + .03, np.ones_like(px)], 1)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return np.tile(eye, (len(px), 1)), d


img = np.zeros((S, S))
SAMPLES = 6
for s in range(SAMPLES):
    for y0 in range(0, S, 200):
        yy, xx = np.mgrid[y0:y0 + 200, 0:S]
        o, d = camera(xx.ravel() + rng.random(xx.size), yy.ravel() + rng.random(xx.size))
        img[y0:y0 + 200] += shade(o, d).reshape(200, S) / SAMPLES
    print("pass", s + 1, flush=True)


# ---------------------------------------------------------------- what is in the doorway
def project(x, y, z):
    return (x / z / .86 + .5) * S, (.5 - ((y - 2.1) / z - .03) / .86) * S


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(r)), float) / 255


yy, xx = np.mgrid[0:S, 0:S].astype(float)
# light spilling through the door
lx, ly = project(0, 2.1, 22.4)
x0, y0 = project(-1.2, 4.2, 22)
x1, y1 = project(1.2, 0, 22)
door = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
img[door] = .78 - .3 * ((yy[door] - y0) / (y1 - y0))
glow = blur(door * 1.0, 45)
img += glow * .28 + blur(door * 1.0, 160) * .35

# a tall, thin figure standing just inside it, head tilted
fig = Image.new("L", (S, S), 0)
g = ImageDraw.Draw(fig)


def P(x, y):
    return project(x, y, 21.6)


def limb(a, b, w):
    g.line([P(*a), P(*b)], fill=255, width=max(1, int(w / 21.6 / .86 * S)), joint="curve")


g.ellipse([P(-.085, 2.16), P(.175, 1.84)], fill=255)       # head
g.ellipse([P(-.115, 2.2), P(.17, 1.93)], fill=255)        # pinned-up hair
g.ellipse([P(-.17, 2.2), P(-.04, 2.07)], fill=255)
limb((.02, 1.9), (0, 1.72), .09)
g.polygon([P(*p) for p in [
    (-.06, 1.76), (.07, 1.76), (.22, 1.68), (.25, 1.55), (.14, 1.35), (.11, 1.12), (.17, .95),
    (.24, .65), (.31, .3), (.46, 0), (-.42, 0), (-.3, .3), (-.22, .65), (-.17, .95), (-.11, 1.12),
    (-.14, 1.35), (-.25, 1.55), (-.22, 1.68)]], fill=255)
limb((-.22, 1.63), (-.29, 1.25), .075)
limb((-.29, 1.25), (-.27, .86), .055)
limb((.22, 1.63), (.3, 1.25), .075)
limb((.3, 1.25), (.3, .86), .055)
f = np.asarray(fig.filter(ImageFilter.GaussianBlur(4.5)), float) / 255
img = img * (1 - f * .93)

# chandelier, unlit crystals catching a little light
ch = Image.new("L", (S, S), 0)
g = ImageDraw.Draw(ch)
g.line([(project(-.2, 4.5, 7.8)[0], 330), project(-.2, 4.5, 7.8)], fill=90, width=4)
for radius, height, count in [(.75, 3.9, 20), (.43, 4.22, 12)]:
    for i in range(count):
        a = 2 * np.pi * i / count
        px, py = project(-.2 + radius * np.cos(a), height, 7.8 + radius * np.sin(a))
        qx, qy = project(-.2, height + .28, 7.8)
        g.line([(qx, qy), ((qx + px) / 2, py + 22), (px, py)], fill=110, width=3)
        g.ellipse([px - 4, py - 13, px + 4, py], fill=255)
        for k in range(1, 4):
            g.ellipse([px - 3, py + k * 15 - 3, px + 3, py + k * 15 + 3], fill=170 - k * 30)
c = np.asarray(ch, float) / 255
img = img * (1 - (c > .05) * .6) + c * .6 + blur(c, 22) * .9

# ---------------------------------------------------------------- the photograph
# haze, filmic tone, soft lens, vignette
img += blur(img, 40) * .16
img = 1 - np.exp(-img * 1.75)
r = np.hypot(xx - S / 2, yy - S * .52) / S
soft = blur(img, 5)
edge = np.clip((r - .25) / .35, 0, 1)
img = img * (1 - edge) + soft * edge
img *= np.clip(1.08 - 1.55 * r ** 2, .06, 1)
img = np.clip((img - .02) * 1.08, 0, 1) ** 1.08

# grain, dust, scratches
grain = rng.normal(0, 1, (S // 2, S // 2))
grain = np.asarray(Image.fromarray(grain.astype(np.float32), "F").resize((S, S), Image.BICUBIC))
img += grain * .045 * (1 - .5 * img)
dust = Image.new("L", (S, S), 128)
g = ImageDraw.Draw(dust)
for _ in range(900):
    x, y, q = rng.integers(0, S), rng.integers(0, S), rng.random() ** 4 * 4 + .6
    g.ellipse([x - q, y - q, x + q, y + q], fill=int(rng.choice([45, 215])))
for _ in range(9):
    x = rng.integers(0, S)
    g.line([(x, rng.integers(0, S // 2)), (x + rng.integers(-25, 25), rng.integers(S // 2, S))], fill=175, width=1)
img += (np.asarray(dust, float) - 128) / 255 * .6
img = np.clip(img, 0, 1)

# sepia
stops = [0, .35, .7, 1]
rgb = np.stack([np.interp(img, stops, c) for c in
                ([8, 88, 190, 240], [6, 72, 168, 228], [5, 54, 132, 198])], 2)
out = Image.fromarray(rgb.astype(np.uint8))

# ---------------------------------------------------------------- title
g = ImageDraw.Draw(out)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 92)
title, gap = "LAST DANCE", 38
width = sum(g.textlength(ch_, font=font) for ch_ in title) + gap * (len(title) - 1)
x = (S - width) / 2
for ch_ in title:
    g.text((x, 150), ch_, font=font, fill=(206, 192, 160))
    x += g.textlength(ch_, font=font) + gap
out.save("cover.png")
print("wrote cover.png")
