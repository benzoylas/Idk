"""Build Skyliner, an unofficial typeface inspired by the Airbus wordmark.

A I R B U S follow the outlines of the public wordmark; every other glyph is
original, drawn from the same stem weights, curves and cut-outs.
Needs: pip install fonttools skia-pathops brotli
"""
import pathlib, pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
CAP, XH, ASC, DESC = 700, 520, 740, -200
V, H, OV = 170, 148, 14          # vertical stem, horizontal bar, overshoot
LV, LH = 150, 126                # lowercase stem and bar
K = 0.58                         # curve tension (circle is 0.552)

# ---------------------------------------------------------------- primitives
def path(cmds):
    p = pathops.Path(); pen = p.getPen()
    for c in cmds:
        if c[0] == "M": pen.moveTo(c[1])
        elif c[0] == "L": pen.lineTo(c[1])
        elif c[0] == "C": pen.curveTo(*c[1:])
        elif c[0] == "Z": pen.closePath()
    return p

def poly(*pts):
    return path([("M", pts[0])] + [("L", q) for q in pts[1:]] + [("Z",)])

def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))

def op(a, b, kind):
    return pathops.op(a, b, kind, fix_winding=True, keep_starting_points=False)

def U(*shapes):
    out = shapes[0]
    for s in shapes[1:]: out = op(out, s, pathops.PathOp.UNION)
    return out

def D(a, *cuts):
    for c in cuts: a = op(a, c, pathops.PathOp.DIFFERENCE)
    return a

def I(a, b): return op(a, b, pathops.PathOp.INTERSECTION)

def rr(x0, y0, x1, y1, tl=(0, 0), tr=(0, 0), br=(0, 0), bl=(0, 0), k=K):
    """Rectangle with an elliptical radius (rx, ry) per corner."""
    j = 1 - k
    c = [("M", (x0, y0 + bl[1])), ("L", (x0, y1 - tl[1]))]
    if tl[0]: c.append(("C", (x0, y1 - tl[1]*j), (x0 + tl[0]*j, y1), (x0 + tl[0], y1)))
    c.append(("L", (x1 - tr[0], y1)))
    if tr[0]: c.append(("C", (x1 - tr[0]*j, y1), (x1, y1 - tr[1]*j), (x1, y1 - tr[1])))
    c.append(("L", (x1, y0 + br[1])))
    if br[0]: c.append(("C", (x1, y0 + br[1]*j), (x1 - br[0]*j, y0), (x1 - br[0], y0)))
    c.append(("L", (x0 + bl[0], y0)))
    if bl[0]: c.append(("C", (x0 + bl[0]*j, y0), (x0, y0 + bl[1]*j), (x0, y0 + bl[1])))
    return path(c + [("Z",)])

def oval(x0, y0, x1, y1, fx=0.5, fy=0.5, k=K):
    r = ((x1-x0)*fx, (y1-y0)*fy)
    return rr(x0, y0, x1, y1, r, r, r, r, k)

def ring(x0, y0, x1, y1, tx=V, ty=H, fx=0.5, fy=0.5):
    w, h = x1-x0, y1-y0
    rx, ry = w*fx, h*fy
    ix, iy = max(rx - tx*0.78, 20), max(ry - ty*0.78, 20)
    ix, iy = min(ix, (w-2*tx)/2), min(iy, (h-2*ty)/2)
    r, i = (rx, ry), (ix, iy)
    return D(rr(x0, y0, x1, y1, r, r, r, r), rr(x0+tx, y0+ty, x1-tx, y1-ty, i, i, i, i))

def diag(xb, xt, y0, y1, w):
    """Slanted stroke with flat ends; xb/xt = left edge at bottom/top."""
    return poly((xb, y0), (xt, y1), (xt+w, y1), (xb+w, y0))

def bowl(x0, y0, x1, y1, tx, ty, rx=None):
    """Right-facing D-shaped bowl whose left side is flat."""
    ry = (y1-y0)/2; rx = rx or min(ry*1.05, x1-x0)
    ih = (y1-y0-2*ty)/2; irx = max(rx - tx*0.8, 30)
    return D(rr(x0, y0, x1, y1, tr=(rx, ry), br=(rx, ry)),
             rr(x0+tx, y0+ty, x1-tx, y1-ty, tr=(irx, ih), br=(irx, ih)))

# ------------------------------------------------------- logo-derived glyphs
S_ = 700 / 70.86
G = {}   # char -> (shape, lsb, rsb)
def g(ch, shape, l=56, r=56): G[ch] = (shape, l, r)

def import_logo():
    import re
    src = (HERE / "wordmark.svg").read_text()
    d = re.search(r' d="([^"]+)"', src).group(1)
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.recordingPen import RecordingPen
    rec = RecordingPen(); parse_path(d, rec)
    contours, cur = [], []
    for o in rec.value:
        cur.append(o)
        if o[0] in ("closePath", "endPath"): contours.append(cur); cur = []
    def shape(*ids):
        p = pathops.Path(); pen = p.getPen(); pts = []
        for i in ids:
            b = BoundsPen(None)
            for o, a in contours[i]: getattr(b, o)(*a)
            pts.append(b.bounds)
        x0 = min(b[0] for b in pts)
        t = lambda q: ((q[0]-x0)*S_, (72.372-q[1])*S_)
        for i in ids:
            for o, a in contours[i]: getattr(pen, o)(*[t(q) for q in a])
        return U(p)
    g("I", shape(1), 58, 58)
    g("A", shape(2), 6, 6)
    g("R", shape(0), 62, 22)
    g("B", shape(3, 4, 5), 62, 36)
    g("U", shape(6), 50, 50)
    g("S", shape(7), 28, 28)

# ------------------------------------------------------------------ capitals
def capitals():
    T, O = CAP, OV
    # C and G are the O opened with cuts slanted like the S terminals
    g("C", D(ring(0, -O, 680, T+O, V, H+2), poly((250, 350), (850, 12), (850, 688))), 36, 26)
    g("D", bowl(0, 0, 680, T, V, H, rx=350) , 62, 40)
    g("E", U(rect(0, 0, V, T), rect(0, T-H, 540, T), rect(0, 288, 505, 418), rect(0, 0, 548, H)), 62, 30)
    g("F", U(rect(0, 0, V, T), rect(0, T-H, 530, T), rect(0, 262, 490, 392)), 62, 20)
    gee = D(ring(0, -O, 710, T+O, V, H+2), poly((300, 350), (900, 350), (900, 690)))
    g("G", U(gee, I(rect(370, 268, 710, 396), oval(0, -O, 710, T+O)), I(rect(540, 0, 710, 396), oval(0, -O, 710, T+O))), 36, 50)
    g("H", U(rect(0, 0, V, T), rect(490, 0, 660, T), rect(0, 280, 660, 414)), 62, 62)
    hook = D(rr(0, -O, 480, T, bl=(250, 260), br=(250, 270)),
             rr(170, H-O, 310, T+10, bl=(80, 110), br=(80, 110)), rect(-10, 215, 310, T+10))
    g("J", hook, 30, 60)
    # K: arm and leg break away from the stem, as R's bowl does from its stem
    arm = poly((215, 250), (480, T), (675, T), (405, 250))
    leg = poly((290, 380), (500, 0), (700, 0), (425, 450))
    g("K", U(rect(0, 0, V, T), arm, leg), 62, 8)
    g("L", U(rect(0, 0, V, T), rect(0, 0, 520, H)), 62, 14)
    m = poly((0, 0), (0, T), (215, T), (420, 300), (625, T), (840, T), (840, 0), (675, 0),
             (675, 455), (480, 80), (360, 80), (165, 455), (165, 0))
    g("M", m, 58, 58)
    n = poly((0, 0), (0, T), (185, T), (515, 254), (515, T), (680, T), (680, 0), (495, 0), (165, 446), (165, 0))
    g("N", n, 62, 62)
    g("O", ring(0, -O, 740, T+O, V+5, H+2), 36, 36)
    # P: lower bar of the bowl stops short of the stem (the R detail)
    p = U(rect(0, 0, V, T), rect(0, T-H, 320, T), D(bowl(150, 220, 630, T, V, H, rx=250), rect(0, 0, 320, 570)),
          rect(245, 220, 340, 220+H), rect(320, T-H, 340, T))
    g("P", D(p, rect(V, 220, 245, 220+H)), 62, 20)
    q = ring(0, -O, 740, T+O, V+5, H+2)
    tail = poly((350, 290), (545, 290), (790, -90), (590, -90))
    g("Q", U(q, tail), 36, 4)
    g("T", U(rect(0, T-H, 610, T), rect(220, 0, 390, T)), 18, 18)
    g("V", poly((0, T), (290, 0), (470, 0), (760, T), (572, T), (380, 208), (188, T)), 4, 4)
    w = poly((0, T), (185, 0), (375, 0), (530, 455), (685, 0), (875, 0), (1060, T), (885, T),
             (775, 235), (615, T), (445, T), (285, 235), (175, T))
    g("W", w, 10, 10)
    x = U(poly((5, T), (205, T), (710, 0), (510, 0)), poly((0, 0), (505, T), (705, T), (200, 0)))
    g("X", x, 8, 8)
    y = U(poly((0, T), (195, T), (440, 290), (270, 290)), poly((270, 290), (515, T), (710, T), (440, 290)),
          rect(270, 0, 440, 310))
    g("Y", y, 4, 4)
    z = poly((20, T), (600, T), (600, 565), (222, H), (610, H), (610, 0), (0, 0), (0, 135), (385, T-H), (20, T-H))
    g("Z", z, 32, 32)

# ----------------------------------------------------------------- lowercase
def lowercase():
    x, O, v, h = XH, 12, LV, LH
    def stem(x0, y0=0, y1=XH): return rect(x0, y0, x0+v, y1)
    def shoulder(x0, x1):
        """n-arch from a stem at x0 to a leg ending at x1."""
        r = ((x1-x0-v*0.5)*0.55, 215)
        outer = rr(x0+v*0.5, 0, x1, x+O, tl=r, tr=r)
        ir = (max((x1-v-x0-v)*0.5, 40), 110)
        return D(outer, rr(x0+v, -10, x1-v, x+O-h, tl=ir, tr=ir))
    a_bowl = ring(0, -O, 450, 340, v, h, 0.46, 0.5)
    a_top = D(rr(40, 200, 500, x+O, tr=(230, 210)), rr(20, 190, 350, x+O-h, tr=(110, 90)),
              poly((20, x-200), (20, 600), (90, 600), (40, x-200)))
    g("a", U(a_top, stem(350, 0, 340), rect(200, 214, 420, 340), a_bowl), 30, 54)
    def round_(x0, w): return ring(x0, -O, x0+w, x+O, v+4, h+2)
    g("b", U(stem(0, 0, ASC), D(round_(0, 540), rect(0, -20, 75, 600))), 56, 32)
    g("d", U(stem(390, 0, ASC), D(round_(0, 540), rect(465, -20, 560, 600))), 32, 56)
    cut = poly((270, 260), (500, 135), (640, 100), (640, 420), (545, 392), (440, 350))
    g("c", D(round_(0, 510), cut), 32, 20)
    e = D(round_(0, 520), poly((260, 215), (600, 215), (600, 70), (480, 130)))
    g("e", U(e, I(rect(80, 215, 520, 320), oval(0, -O, 520, x+O))), 32, 28)
    f = D(rr(60, 0, 440, ASC+O, tl=(220, 230)), rr(210, -10, 500, ASC+O-h, tl=(70, 90)))
    g("f", U(f, rect(0, x-h, 370, x)), 24, 6)
    desc = D(rr(70, DESC, 540, x, br=(240, 210)), rr(0, DESC+h, 390, x+10, br=(100, 100)))
    g("g", U(D(round_(0, 540), rect(465, -20, 560, 600)), desc), 32, 56)
    g("h", U(stem(0, 0, ASC), shoulder(0, 500)), 56, 52)
    g("i", U(stem(0), rect(0, 590, v, ASC)), 56, 56)
    jh = D(rr(-70, DESC, 210, x, br=(200, 200)), rr(-80, DESC+h, 60, x+10, br=(60, 70)))
    g("j", U(jh, rect(60, 590, 210, ASC)), -10, 56)
    g("k", U(stem(0, 0, ASC), poly((190, 170), (400, x), (580, x), (365, 170)),
             poly((255, 280), (400, 0), (580, 0), (375, 355))), 56, 8)
    g("l", D(U(stem(0, 200, ASC), rr(0, 0, 270, 250, bl=(200, 200))), rr(v, h, 300, 300, bl=(60, 60))), 56, 14)
    g("m", U(stem(0), shoulder(0, 450), shoulder(300, 750)), 56, 52)
    g("n", U(stem(0), shoulder(0, 500)), 56, 52)
    g("o", round_(0, 550), 32, 32)
    g("p", U(stem(0, DESC, x), D(round_(0, 540), rect(0, -20, 75, 600))), 56, 32)
    g("q", U(stem(390, DESC, x), D(round_(0, 540), rect(465, -20, 560, 600))), 32, 56)
    # r: the shoulder floats off the stem, echoing the R
    rsh = D(rr(195, 330, 440, x+O, tr=(220, 190)), rr(180, 300, 290, x+O-h, tr=(60, 60)))
    g("r", U(stem(0), rsh), 56, 10)
    from fontTools.pens.transformPen import TransformPen
    small = pathops.Path(); k = (XH+2*O)/(CAP+2*OV)
    G["S"][0].draw(TransformPen(small.getPen(), (0.80, 0, 0, k, 0, -O + OV*k)))
    g("s", small, 26, 26)
    t = D(U(stem(60, 200, 660), rr(60, 0, 380, 240, bl=(190, 190))), rr(60+v, h, 420, 300, bl=(60, 60)))
    g("t", U(t, rect(0, x-h, 360, x)), 18, 18)
    r = ((500-v*0.5)*0.55, 215); ir = (100, 110)
    u = D(rr(0, -O, 500-v*0.5, x, bl=r, br=r), rr(v, -O+h, 500-v, x+10, bl=ir, br=ir))
    g("u", U(u, stem(350)), 52, 56)
    g("v", poly((0, x), (205, 0), (385, 0), (590, x), (420, x), (295, 165), (170, x)), 6, 6)
    g("w", poly((0, x), (140, 0), (310, 0), (420, 330), (530, 0), (700, 0), (840, x), (680, x),
                (605, 185), (495, x), (345, x), (235, 185), (160, x)), 8, 8)
    g("x", U(poly((5, x), (185, x), (545, 0), (365, 0)), poly((0, 0), (360, x), (540, x), (180, 0))), 10, 10)
    g("y", U(poly((0, x), (175, x), (385, 40), (290, -20), (210, -20)),
             poly((130, DESC), (415, x), (590, x), (305, DESC))), 6, 6)
    g("z", poly((15, x), (470, x), (470, 410), (210, h), (480, h), (480, 0), (0, 0), (0, 110),
                (260, x-h), (15, x-h)), 30, 30)

# --------------------------------------------------------- figures and marks
def figures():
    T, O = CAP, OV
    g("0", ring(0, -O, 610, T+O, V, H), 40, 40)
    g("1", poly((0, 470), (0, 620), (190, T), (340, T), (340, 0), (170, 0), (170, 545)), 70, 120)
    two = path([("M", (20, 0)), ("L", (590, 0)), ("L", (590, H)), ("L", (265, H)), ("L", (470, 300)),
                ("C", (545, 360), (580, 420), (580, 500)), ("C", (580, 630), (465, 714), (300, 714)),
                ("C", (155, 714), (45, 645), (12, 535)), ("L", (172, 490)),
                ("C", (190, 540), (235, 570), (298, 570)), ("C", (365, 570), (405, 540), (405, 488)),
                ("C", (405, 452), (385, 422), (345, 390)), ("L", (20, 130)), ("Z",)])
    g("2", two, 40, 40)
    three = path([("M", (40, 565)), ("C", (80, 658), (175, 714), (300, 714)),
                  ("C", (455, 714), (565, 635), (565, 525)), ("C", (565, 455), (530, 405), (470, 378)),
                  ("C", (548, 350), (598, 290), (598, 205)), ("C", (598, 75), (478, -14), (305, -14)),
                  ("C", (162, -14), (55, 50), (15, 158)), ("L", (170, 220)),
                  ("C", (192, 168), (238, 134), (305, 134)), ("C", (375, 134), (422, 165), (422, 218)),
                  ("C", (422, 272), (377, 302), (305, 302)), ("L", (200, 302)), ("L", (200, 440)),
                  ("L", (295, 440)), ("C", (355, 440), (395, 465), (395, 510)),
                  ("C", (395, 550), (355, 576), (298, 576)), ("C", (248, 576), (212, 552), (192, 510)), ("Z",)])
    g("3", three, 36, 40)
    g("4", D(U(poly((0, 160), (330, T), (540, T), (195, 160+H-10)), rect(0, 160, 660, 298),
              rect(400, 0, 570, 520)), rect(-10, -10, 0, 700)), 30, 24)
    five = path([("M", (60, 700)), ("L", (540, 700)), ("L", (540, 552)), ("L", (218, 552)), ("L", (211, 450)),
                 ("C", (245, 462), (282, 468), (322, 468)), ("C", (482, 468), (592, 372), (592, 232)),
                 ("C", (592, 80), (470, -14), (300, -14)), ("C", (162, -14), (55, 45), (14, 148)),
                 ("L", (168, 222)), ("C", (188, 168), (236, 134), (300, 134)),
                 ("C", (370, 134), (420, 174), (420, 230)), ("C", (420, 290), (370, 326), (296, 326)),
                 ("C", (232, 326), (180, 308), (150, 282)), ("L", (35, 320)), ("Z",)])
    g("5", five, 40, 40)
    six = D(rr(0, 230, 545, T+O, tl=(340, 430)), rr(V, 220, 700, T+O-H, tl=(190, 310)))
    g("6", U(six, ring(0, -O, 600, 460, V, H-4)), 36, 36)
    g("7", poly((0, T), (580, T), (580, 575), (320, 0), (125, 0), (390, T-H), (0, T-H)), 24, 24)
    g("8", U(ring(35, 300, 565, T+O, V-5, H-8), ring(0, -O, 600, 440, V, H-8)), 36, 36)
    from fontTools.pens.transformPen import TransformPen
    nine = pathops.Path(); G["6"][0].draw(TransformPen(nine.getPen(), (-1, 0, 0, -1, 600, 700)))
    g("9", nine, 36, 36)

    dot = lambda x, y=0: rect(x, y, x+170, y+165)
    comma = lambda x, y=0: poly((x, y), (x, y+165), (x+170, y+165), (x+170, y), (x+95, y-135), (x+5, y-135), (x+55, y))
    g(".", dot(0), 50, 50)
    g(",", comma(0), 50, 50)
    g(":", U(dot(0), dot(0, 355)), 60, 60)
    g(";", U(comma(0), dot(0, 355)), 60, 60)
    g("!", U(dot(0), poly((0, T), (170, T), (150, 225), (20, 225))), 60, 60)
    q = D(ring(0, 310, 520, T+O, V, H), rect(-10, 250, 230, 540), rect(-10, 250, 260, 460))
    g("?", U(q, rect(180, 225, 350, 390), dot(180)), 34, 34)
    g("-", rect(0, 262, 300, 392), 50, 50)
    g("–", rect(0, 270, 520, 382), 40, 40)
    g("_", rect(0, -150, 500, -40), 0, 0)
    g("+", U(rect(0, 290, 500, 420), rect(185, 105, 315, 605)), 46, 46)
    g("=", U(rect(0, 390, 480, 510), rect(0, 190, 480, 310)), 50, 50)
    g("/", diag(0, 280, -60, 760, 160), 8, 8)
    g("\\", diag(280, 0, -60, 760, 160), 8, 8)
    g("'", poly((0, T), (150, T), (130, 440), (20, 440)), 45, 45)
    g('"', U(poly((0, T), (150, T), (130, 440), (20, 440)), poly((230, T), (380, T), (360, 440), (250, 440))), 45, 45)
    g("’", poly((0, T-150), (0, T), (150, T), (150, T-150), (80, T-280), (0, T-280), (45, T-150)), 45, 45)
    par = path([("M", (230, 790)), ("C", (80, 660), (0, 510), (0, 330)), ("C", (0, 150), (80, 0), (230, -130)),
                ("L", (380, -130)), ("C", (230, 0), (160, 150), (160, 330)), ("C", (160, 510), (230, 660), (380, 790)), ("Z",)])
    g("(", par, 50, 30)
    par2 = pathops.Path(); par.draw(TransformPen(par2.getPen(), (-1, 0, 0, 1, 380, 0)))
    g(")", par2, 30, 50)
    import math
    def spoke(deg):
        a = math.radians(deg); c, n = (math.cos(a), math.sin(a)), (-math.sin(a)*50, math.cos(a)*50)
        tip = (200 + c[0]*190, 540 + c[1]*190)
        return poly((200+n[0], 540+n[1]), (tip[0]+n[0], tip[1]+n[1]), (tip[0]-n[0], tip[1]-n[1]), (200-n[0], 540-n[1]))
    g("*", U(*[spoke(d) for d in (90, 162, 234, 306, 18)]), 40, 40)
    g("#", U(diag(60, 200, 0, T, 110), diag(330, 470, 0, T, 110), rect(20, 430, 650, 535), rect(0, 165, 630, 270)), 36, 36)
    amp = U(ring(80, 330, 500, T+O, 140, 125), ring(0, -O, 520, 420, 160, 132))
    amp = D(amp, poly((300, 120), (700, 120), (700, 520), (300, 330)))
    g("&", U(amp, poly((150, 400), (325, 440), (680, 0), (470, 0))), 36, 14)
    at = U(D(ring(0, -110, 860, 700, 95, 90), poly((430, 190), (900, 190), (900, -200), (600, -200))),
           ring(230, 130, 600, 470, 100, 90), rect(520, 130, 610, 470), rect(520, 130, 800, 220))
    g("@", at, 50, 50)
    bar = lambda s: U(s, rect(245, -80, 355, 780))
    sm = pathops.Path(); G["S"][0].draw(TransformPen(sm.getPen(), (0.95, 0, 0, 0.95, 0, 17)))
    g("$", bar(sm), 36, 36)
    g("%", U(ring(0, 340, 320, T+O, 105, 95), ring(520, -O, 840, 360, 105, 95), diag(150, 560, 0, T, 130)), 36, 36)

# --------------------------------------------------------------------- build
def build():
    import_logo(); capitals(); lowercase(); figures()
    from fontTools.agl import UV2AGL
    name = lambda ch: UV2AGL.get(ord(ch), "uni%04X" % ord(ch))
    order = [".notdef", "space"] + [name(c) for c in G]
    cmap = {32: "space", 160: "space"}
    charstrings, metrics = {}, {}
    def add(gn, shape, adv, dx=0):
        pen = T2CharStringPen(adv, None)
        if shape is not None:
            from fontTools.pens.transformPen import TransformPen
            from fontTools.pens.roundingPen import RoundingPen
            shape.draw(TransformPen(RoundingPen(pen), (1, 0, 0, 1, dx, 0)))
        charstrings[gn] = pen.getCharString()
        lsb = 0
        if shape is not None:
            lsb = round(shape.bounds[0] + dx)
        metrics[gn] = (adv, lsb)
    add(".notdef", D(rect(50, 0, 550, 700), rect(130, 80, 470, 620)), 600)
    add("space", None, 260)
    for ch, (s, l, r) in G.items():
        x0, _, x1, _ = s.bounds
        adv = round(x1 - x0 + l + r)
        if ch.isdigit(): adv = 700; l = (700 - (x1-x0))/2     # tabular figures
        add(name(ch), s, adv, round(l - x0)); cmap[ord(ch)] = name(ch)
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    fb.setupCFF("Skyliner-Bold", {"FullName": "Skyliner Bold"}, charstrings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-260)
    fb.setupNameTable({"familyName": "Skyliner", "styleName": "Bold", "psName": "Skyliner-Bold",
                       "description": "Unofficial fan typeface inspired by the Airbus wordmark. Not affiliated with Airbus."})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=900,
                usWinDescent=260, sCapHeight=CAP, sxHeight=XH, usWeightClass=700, fsSelection=0x20)
    fb.setupPost()
    fb.font["head"].macStyle = 1
    pairs = {("A", "T"): -70, ("A", "V"): -75, ("A", "W"): -50, ("A", "Y"): -80, ("L", "T"): -110,
             ("L", "V"): -100, ("L", "W"): -70, ("L", "Y"): -110, ("F", "A"): -60, ("P", "A"): -70,
             ("T", "J"): -60, ("F", "."): -90, ("P", "."): -110, ("T", "."): -90, ("V", "."): -90,
             ("Y", "."): -100, ("r", "."): -70}
    for a, b in list(pairs):
        if a == "A": pairs[(b, a)] = pairs[(a, b)]
    for c in "aceosdgqu": pairs[("T", c)] = -80; pairs[("Y", c)] = -65; pairs[("V", c)] = -45
    for c in "aeo": pairs[("W", c)] = -30
    fea = "feature kern {\n" + "".join(f"pos {name(a)} {name(b)} {v};\n" for (a, b), v in pairs.items()) + "} kern;"
    addOpenTypeFeaturesFromString(fb.font, fea)
    otf = HERE / "Skyliner-Bold.otf"; fb.save(otf)
    f = TTFont(otf); f.flavor = "woff2"; f.save(HERE / "Skyliner-Bold.woff2")
    print("built", len(order), "glyphs")

if __name__ == "__main__":
    build()
