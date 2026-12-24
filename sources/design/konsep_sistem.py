# Concept glyph system: full A-Z and a-z for three concepts, drawn from scratch as parametric
# geometry (no outlines taken from any existing font). Quick concept-stage sketches.
#   2b         : wide and firm, technical flat cuts, slightly square rounds
#   3 Teknis   : narrower, taller x-height, squarer rounds, more stroke contrast
#   4 Ramah    : circular rounds, lower x-height, monolinear, single-storey a, round dots
# Units: 1000 per em, y up.
import math

CAP, ASC, DESC, OV = 720, 760, -210, 9

DEFAULTS = dict(term="flat", g="single", rleg="bowl", t="tail", ytail="straight", l="tail",
                one="flag", zero="plain", gspur=False, italic_a=False, e_open=True,
                capi="bars", emid=0.9)

CONCEPTS = {
    "2b": dict(name="Konsep 2b, lebar dan teknis", xh=530, wf=1.00, k=0.60, cf=0.0022, dot="square", a="double"),
    "3":  dict(name="Konsep 3, teknis rapat", xh=550, wf=0.88, k=0.68, cf=0.0022, dot="square", a="double"),
    "4":  dict(name="Konsep 4, geometris ramah", xh=505, wf=0.96, k=0.5523, cf=0.0012, dot="round", a="single"),
}

BASE_W = {
    "A": 680, "B": 600, "C": 640, "D": 680, "E": 540, "F": 520, "G": 690, "H": 680, "I": 340, "J": 480,
    "K": 620, "L": 500, "M": 820, "N": 690, "O": 810, "P": 580, "Q": 810, "R": 630, "S": 560, "T": 600,
    "U": 670, "V": 660, "W": 940, "X": 640, "Y": 620, "Z": 580, "0": 560, "1": 450,
    "2": 540, "3": 540, "4": 580, "5": 540, "6": 560, "7": 520, "8": 560, "9": 560,
    "a": 520, "b": 540, "c": 500, "d": 540, "e": 530, "f": 330, "g": 540, "h": 480, "k": 480, "l": 240,
    "m": 800, "n": 480, "o": 590, "p": 540, "q": 540, "r": 330, "s": 460, "t": 320, "u": 480, "v": 500,
    "w": 760, "x": 500, "y": 500, "z": 450,
}
SIDE = {"o": (.6, .6), "c": (.6, .9), "e": (.6, .8), "a": (.75, 1), "g": (.6, 1), "d": (.6, 1), "q": (.6, 1),
        "b": (1, .6), "p": (1, .6), "s": (.7, .7), "v": (.3, .3), "w": (.3, .3), "x": (.3, .3), "y": (.3, .3),
        "k": (1, .3), "t": (.5, .4), "0": (.7, .7), "2": (.6, .6), "3": (.6, .6),
        "4": (.4, .6), "5": (.7, .6), "6": (.7, .6), "7": (.5, .3), "8": (.6, .6), "9": (.6, .7), "1": (.5, .5), "f": (.5, .3), "r": (1, .35), "j": (.3, 1), "z": (.5, .5),
        "O": (.6, .6), "C": (.6, .9), "G": (.6, .9), "Q": (.6, .6), "S": (.7, .7), "D": (1, .6), "B": (1, .7),
        "P": (1, .6), "R": (1, .4), "L": (1, .3), "A": (.25, .25), "V": (.25, .25), "W": (.25, .25),
        "X": (.25, .25), "Y": (.25, .25), "T": (.3, .3), "K": (1, .3), "J": (.4, 1), "Z": (.5, .5),
        ".": (.8, .8), ",": (.8, .8)}


def width(ch, s, P):
    if ch == "i":
        return s
    if ch == "j":
        return s + 110
    if ch in ".,":
        return s * 1.05
    if ch == "I" and P.get("capi") == "plain":
        return s
    # shortcut: one widening rule for all weights (about 5 percent Regular to Bold), tune per glyph later
    return BASE_W[ch] * P["wf"] * (1 + (s - 84) * 0.0008)


def hstroke(s, P):
    return s * (1 - (s - 24) * P["cf"])


# ---------- geometry helpers ----------
def loop(cx, cy, rx, ry, k):
    return (f"M{cx+rx},{cy} C{cx+rx},{cy+ry*k} {cx+rx*k},{cy+ry} {cx},{cy+ry} "
            f"C{cx-rx*k},{cy+ry} {cx-rx},{cy+ry*k} {cx-rx},{cy} "
            f"C{cx-rx},{cy-ry*k} {cx-rx*k},{cy-ry} {cx},{cy-ry} "
            f"C{cx+rx*k},{cy-ry} {cx+rx},{cy-ry*k} {cx+rx},{cy} Z")


def ring(cx, cy, rx, ry, s, h, k):
    return loop(cx, cy, rx, ry, k) + " " + loop(cx, cy, rx - s, ry - h, k)


def dshape(x0, x1, y0, y1, rx, flat, k):
    ry = (y1 - y0) / 2
    cy = y0 + ry
    if flat == "right":
        cx = x0 + rx
        return (f"M{x1},{y1} H{cx} C{cx-rx*k},{y1} {x0},{cy+ry*k} {x0},{cy} "
                f"C{x0},{cy-ry*k} {cx-rx*k},{y0} {cx},{y0} H{x1} Z")
    cx = x1 - rx
    return (f"M{x0},{y1} H{cx} C{cx+rx*k},{y1} {x1},{cy+ry*k} {x1},{cy} "
            f"C{x1},{cy-ry*k} {cx+rx*k},{y0} {cx},{y0} H{x0} Z")


def dring(x0, x1, y0, y1, s, h, k):
    # bowl with a flat left side that joins a stem (B, D, P, R)
    rx = (x1 - x0) * 0.6
    return dshape(x0, x1, y0, y1, rx, "left", k) + " " + dshape(x0, x1 - s, y0 + h, y1 - h, rx - s, "left", k)


def bowlring(x_left, x_stem_c, y0, y1, s, h, k):
    # round bowl whose right side hides in a stem; counter ends at the stem's left edge (a, d, g, q)
    rxo = (x_stem_c - x_left) / 2
    cxo = x_left + rxo
    ryo = (y1 - y0) / 2
    cy = y0 + ryo
    return loop(cxo, cy, rxo, ryo, k) + " " + loop(cxo + 0.25 * s, cy, rxo - 0.75 * s, ryo - h, k)



def arc_pts(cx, cy, r, a0, a1):
    """cubic pieces of a circle arc from angle a0 to a1 in degrees (y up), each (c0, c1, end), at most 90 degrees"""
    n = max(1, int(abs(a1 - a0) // 90.0001) + 1)
    out, step = [], (a1 - a0) / n
    for i in range(n):
        b0, b1 = math.radians(a0 + step*i), math.radians(a0 + step*(i + 1))
        t = 4 / 3 * math.tan((b1 - b0) / 4)
        p0 = (cx + r*math.cos(b0), cy + r*math.sin(b0))
        p1 = (cx + r*math.cos(b1), cy + r*math.sin(b1))
        out.append(((p0[0] - t*r*math.sin(b0), p0[1] + t*r*math.cos(b0)),
                    (p1[0] + t*r*math.sin(b1), p1[1] - t*r*math.cos(b1)), p1))
    return out


def arc_c(cx, cy, r, a0, a1):
    """the same arc as path text, without its start point"""
    return " ".join(f"C{c0[0]:.2f},{c0[1]:.2f} {c1[0]:.2f},{c1[1]:.2f} {p[0]:.2f},{p[1]:.2f}"
                    for c0, c1, p in arc_pts(cx, cy, r, a0, a1))


def tangent_up(px, py, cx, cy, r):
    """angle (degrees, 90..270) of the upper tangent point on a circle seen from the point (px, py) on its left"""
    d = math.hypot(px - cx, py - cy)
    phi = math.degrees(math.atan2(py - cy, px - cx)) % 360
    if d <= r:
        return 180.0
    return phi - math.degrees(math.acos(r / d))

def arch(xs, xe, s, h, height, k, join=None):
    # shoulder from a stem centred at xs to a right stem whose outer edge is xe (right stem included).
    # join=(jo, ji[, nk[, round]]): the shoulder branches off the stem's right side instead of growing out of its top,
    # its outer edge leaving the stem jo*height below the top and its inner edge meeting it at ji*height
    # (Farhan, 23 Dec: stem and shoulder should read as two parts, with a rounded shoulder)
    xl = xs - s / 2
    top = height + OV
    mid = (xs + s / 2 + xe) / 2
    ro, ri = xe - mid, (xe - s) - mid
    if join:
        # join=(jo, ji, nk): with nk the inner edge runs parallel to the outer one, nk*h thick across the neck
        # (Farhan, 23 Dec: the neck must not be a thin diagonal), and ji is not used
        jo, ji = join[:2]
        nk = join[2] if len(join) > 2 else None
        xj = xs + s / 2 - 1
        yo = top - height * jo
        c1x, c1y, c2x = xj + ro*0.06, yo + (top - yo)*0.62, mid - ro*k*1.05
        if nk and len(join) > 3 and join[3]:
            # round shoulder (Farhan, 23 Dec: round like a circle, not an oval): the outer top is a true circle arc
            # that meets the stem at the same branch point through a short tangent line; the counter top is a half
            # circle as wide as the counter, so its left end runs into the stem upright; the right side drops
            # straight to the foot. join[3] = height of the counter's half circle over its half width (1 = circle,
            # a little more = between this and the older taller arch)
            e = join[3]
            co = (mid, top - ro)
            r2 = (xe - s - xj) / 2
            cx, cy = xj + r2, top - h - r2 * e
            ta = tangent_up(xj, yo, co[0], co[1], ro)
            tx, ty = co[0] + ro*math.cos(math.radians(ta)), co[1] + ro*math.sin(math.radians(ta))
            inner = " ".join(f"C{c0[0]:.2f},{cy + (c0[1] - cy)*e:.2f} {c1[0]:.2f},{cy + (c1[1] - cy)*e:.2f} "
                             f"{p[0]:.2f},{cy + (p[1] - cy)*e:.2f}" for c0, c1, p in arc_pts(cx, cy, r2, 0, 180))
            return (f"M{xj},{yo} L{tx:.2f},{ty:.2f} {arc_c(co[0], co[1], ro, ta, 0)} L{xe},0 L{xe - s},0 "
                    f"L{xe - s},{cy:.2f} {inner} L{xj},{min(cy, yo) - 1:.2f} Z")
        if nk:
            dv = nk * h * 1.7                         # vertical drop that gives about nk*h across a ~55 degree neck
            yi = yo - dv
            return (f"M{xj},{yo} C{c1x},{c1y} {c2x},{top} {mid},{top} "
                    f"C{mid + ro*k},{top} {xe},{top - ro + ro*k} {xe},{top - ro} L{xe},0 L{xe - s},0 "
                    f"L{xe - s},{top - h - ri} C{xe - s},{top - h - ri + ri*k} {mid + ri*k},{top - h} {mid},{top - h} "
                    f"C{c2x + h*0.35},{top - h} {c1x + h*0.15},{c1y - dv*0.85} {xj},{yi} Z")
        yi = height * ji
        return (f"M{xj},{yo} C{c1x},{c1y} {c2x},{top} {mid},{top} "
                f"C{mid + ro*k},{top} {xe},{top - ro + ro*k} {xe},{top - ro} L{xe},0 L{xe - s},0 "
                f"L{xe - s},{top - h - ri} C{xe - s},{top - h - ri + ri*k} {mid + ri*k},{top - h} {mid},{top - h} "
                f"C{mid - ri*k*1.1},{top - h} {xj},{yi + (top - h - yi)*0.55} {xj},{yi} Z")
    return (f"M{xl + s*0.4},{top - ro*0.85} C{xl + s*0.4 + ro*0.25},{top} {mid - ro*k},{top} {mid},{top} "
            f"C{mid + ro*k},{top} {xe},{top - ro + ro*k} {xe},{top - ro} L{xe},0 L{xe - s},0 "
            f"L{xe - s},{top - h - ri} C{xe - s},{top - h - ri + ri*k} {mid + ri*k},{top - h} {mid},{top - h} "
            f"C{mid - ri*0.8},{top - h} {xs + s/2},{top - h - ri*0.45} {xs + s/2},{top - h - ri*0.95} Z")


def diag(xt, xb, yt, yb, w):
    # diagonal stroke with horizontal (flat) top and bottom cuts; w = horizontal thickness
    return f"M{xt - w/2},{yt} L{xt + w/2},{yt} L{xb + w/2},{yb} L{xb - w/2},{yb} Z"


def zed(W, H, h, w):
    # one outline for Z and z, so the diagonal meets both bar ends without a step
    xl, xr = W * 0.04, W * 0.96
    return (f"M{xl},{H} H{xr} V{H - h} L{w},{h} H{W} V0 H0 V{h} L{xr - w},{H - h} H{xl} Z")


def notch(W, x, y0, y1, ymax):
    # glyph box with a slot cut in from the right edge (aperture of c, e, C, G)
    return f"M-300,-300 H{W+300} V{y0} H{x} V{y1} H{W+300} V{ymax+300} H-300 Z"


def notch_angled(W, x, y0, y1, ymax, slope=0.9):
    # same slot, but its cut edges slope, giving angled terminals
    far = W + 300
    return (f"M-300,-300 H{far} V{y0 - slope*(far - x)} L{x},{y0} L{x},{y1} "
            f"L{far},{y1 + slope*(far - x)} V{ymax+300} H-300 Z")


def s_path(W, H, sw):
    xl, xr = sw / 2 + W * 0.03, W - sw / 2 - W * 0.03
    yt, yb, ym = H + OV - sw / 2, -OV + sw / 2, H * 0.51
    mid, w = (xl + xr) / 2, xr - xl
    t1, b1 = yt - (yt - ym) * 0.42, yb + (ym - yb) * 0.42
    return (f"M{xr},{t1} C{xr},{yt - (yt-ym)*0.08} {mid + w*0.28},{yt} {mid},{yt} "
            f"C{mid - w*0.3},{yt} {xl},{yt - (yt-ym)*0.22} {xl},{(yt+ym)/2} "
            f"C{xl},{ym + (yt-ym)*0.12} {mid - w*0.25},{ym} {mid},{ym} "
            f"C{mid + w*0.25},{ym} {xr},{ym - (ym-yb)*0.12} {xr},{(ym+yb)/2} "
            f"C{xr},{yb + (ym-yb)*0.22} {mid + w*0.3},{yb} {mid},{yb} "
            f"C{mid - w*0.28},{yb} {xl},{yb + (ym-yb)*0.08} {xl},{b1}")


def corner_tail(xl, xr, xend, s, h, soft=1.0):
    # filled tail: the stem (xl..xr, s wide) bends into a thinner horizontal (h thick) on the baseline,
    # both edges curve, so there is no step where the stem meets the tail (t, l, f, j)
    # soft > 1 gives a wider, smoother corner (descender tails of g, j, y and J)
    r = (s * 0.75 + 55) * soft
    ri = r * (0.45 + 0.30 * (soft - 1))
    xend = max(xend, xl + r + 25, xr + ri + 25)   # the straight part never gets shorter than the corner
    kk = 0.5523
    top = r + 40
    return (f"M{xl},{top} V{r} C{xl},{r*(1-kk)} {xl + r*(1-kk)},0 {xl + r},0 H{xend} V{h} H{xr + ri} "
            f"C{xr + ri*(1-kk)},{h} {xr},{h + ri*(1-kk)} {xr},{h + ri} V{top} Z"), top - 10


def F(d, clip=None, xf=None):
    return dict(kind="fill", d=d, clip=clip, xf=xf)


def S(d, w, clip=None, xf=None):
    return dict(kind="stroke", d=d, w=w, clip=clip, xf=xf)


def dot(cx, y, s, P):
    if P["dot"] == "round":
        r = s * 0.58
        return F(loop(cx, y + r, r, r, 0.5523))
    return F(f"M{cx - s/2},{y} H{cx + s/2} V{y + s} H{cx - s/2} Z")


# ---------- glyphs ----------
def glyph(ch, s, P):
    """returns (advance width W, list of elements). Elements use glyph units, y up."""
    P = {**DEFAULTS, **P}
    XH, k = P["xh"], P["k"]
    cut = notch_angled if P["term"] == "angled" else notch
    W = width(ch, s, P)
    h = hstroke(s, P)
    L, R = s / 2, W - s / 2
    w = s * 1.05            # horizontal thickness of diagonals
    e = []
    if ch == "n":
        e = [S(f"M{L},0 V{XH}", s), F(arch(L, W, s, h, XH, k, P.get("archjoin")))]
    elif ch == "h":
        e = [S(f"M{L},0 V{ASC}", s), F(arch(L, W, s, h, XH, k, P.get("archjoin")))]
    elif ch == "m":
        aj = P.get("archjoin")
        e = [S(f"M{L},0 V{XH}", s), F(arch(L, W/2 + s/2, s, h, XH, k, aj)), F(arch(W/2, W, s, h, XH, k, aj))]
    elif ch == "u":
        rot = f"rotate(180 {W/2} {XH/2})"
        e = [S(f"M{L},0 V{XH}", s, xf=rot), F(arch(L, W, s, h, XH, k, P.get("archjoin")), xf=rot)]
    elif ch == "o":
        e = [F(ring(W/2, XH/2, W/2, XH/2 + OV, s, h, k))]
    elif ch == "c":
        e = [F(ring(W/2, XH/2, W/2, XH/2 + OV, s, h, k), clip=cut(W, W*0.62, XH*0.27, XH*0.73, XH))]
    elif ch == "e" and P["e_open"]:
        # open e: thinner bowl top and bar, lower bar, wider aperture, so the eye stays open in Bold
        W = W * 1.04
        he, hb = h * 0.85, h * 0.75
        yb = XH * 0.50
        e = [F(ring(W/2, XH/2, W/2, XH/2 + OV, s, he, k), clip=cut(W, W*0.52, XH*0.21, yb - hb/2, XH)),
             S(f"M{s*0.6},{yb} H{W - s*0.5}", hb)]
    elif ch == "e":
        yb = XH * 0.52
        e = [F(ring(W/2, XH/2, W/2, XH/2 + OV, s, h, k), clip=cut(W, W*0.55, XH*0.25, yb - h/2, XH)),
             S(f"M{s*0.6},{yb} H{W - s*0.5}", h)]
    elif ch == "a":
        if P["a"] == "single":
            e = [F(bowlring(0, R, -OV, XH + OV, s, h, k)), S(f"M{R},0 V{XH}", s)]
        else:
            top, mid = XH + OV, W * 0.52
            ro, ri = W - mid, (W - s) - mid
            ryo = ro * 0.55
            ryi = ryo * 0.75
            tw = (s + h) / 2
            tx, ty = W * 0.04, top - XH * 0.26
            hook = (f"M{W},0 L{W},{top - ryo} C{W},{top - ryo + ryo*k} {mid + ro*k},{top} {mid},{top} "
                    f"C{mid - (mid - tx)*0.6},{top} {tx},{ty + XH*0.10} {tx},{ty} L{tx + tw},{ty} "
                    f"C{tx + tw},{ty + XH*0.06} {mid - (mid - tx - tw)*0.5},{top - h} {mid},{top - h} "
                    f"C{mid + ri*k},{top - h} {W - s},{top - h - ryi + ryi*k} {W - s},{top - h - ryi} L{W - s},0 Z")
            btop = min(XH * 0.58, ty - 50)
            e = [F(hook), F(bowlring(0, R, -OV, btop, s, h, 0.56))]
    elif ch in "dq":
        y0, y1 = (0, ASC) if ch == "d" else (DESC, XH)
        e = [F(bowlring(0, R, -OV, XH + OV, s, h, k)), S(f"M{R},{y0} V{y1}", s)]
    elif ch in "bp":
        _, inner = glyph("d" if ch == "b" else "q", s, P)
        mir = f"translate({W},0) scale(-1,1)"
        e = [dict(el, xf=mir) for el in inner]
    elif ch == "g" and P["g"] == "double":
        # binocular g: small upper bowl, ear, link, wide lower loop
        ub0 = XH * 0.30
        e = [F(ring(W*0.45, (ub0 + XH + OV)/2, W*0.40, (XH + OV - ub0)/2, s, h, k)),
             S(f"M{W*0.62},{XH - h/2} H{W}", h),
             F(ring(W/2, (DESC + XH*0.12)/2, W/2, (XH*0.12 - DESC)/2, s*0.95, h, k)),
             S(f"M{W*0.30},{ub0 + h*0.3} C{W*0.12},{ub0 - 20} {W*0.22},{XH*0.12 - h/2 + 8} {W*0.45},{XH*0.12 - h/2}", h)]
    elif ch == "g":
        bot, mid = DESC, W * 0.48
        ro, ri = W - mid, (W - s) - mid
        # tail ends in a flat vertical cut on the descender line, like the j, t and l tails
        tx = W * 0.10
        tail = (f"M{W},{XH} L{W},{bot + ro} C{W},{bot + ro - ro*k} {mid + ro*k},{bot} {mid},{bot} "
                f"H{tx} V{bot + h} H{mid} "
                f"C{mid + ri*k},{bot + h} {W - s},{bot + h + ri - ri*k} {W - s},{bot + h + ri} L{W - s},{XH} Z")
        e = [F(bowlring(0, R, -OV, XH + OV, s, h, k)), F(tail)]
    elif ch == "i":
        e = [S(f"M{L},0 V{XH}", s), dot(L, XH + 110, s, P)]
    elif ch == "j":
        x = W - s / 2
        tail, ys = corner_tail(0, s, W, s, h)
        e = [S(f"M{x},{XH} V{DESC + ys}", s), F(tail, xf=f"translate({W},{DESC}) scale(-1,1)"),
             dot(x, XH + 110, s, P)]
    elif ch == "l" and P["l"] == "plain":
        W = s
        e = [S(f"M{s/2},{ASC} V0", s)]
    elif ch == "l":
        tail, ys = corner_tail(0, s, W, s, h)
        e = [S(f"M{L},{ASC} V{ys}", s), F(tail)]
    elif ch == "t" and P["t"] == "plain":
        xc = W * 0.45
        e = [S(f"M{xc},{XH + 170} V0", s), S(f"M0,{XH - h/2} H{W*0.9}", h)]
    elif ch == "t":
        xc = W * 0.42
        tail, ys = corner_tail(xc - s/2, xc + s/2, W, s, h)
        e = [S(f"M{xc},{XH + 170} V{ys}", s), F(tail), S(f"M0,{XH - h/2} H{W*0.9}", h)]
    elif ch == "f":
        xc = W * 0.40
        hook, ys = corner_tail(xc - s/2, xc + s/2, W, s, h)
        e = [S(f"M{xc},0 V{ASC - ys}", s), F(hook, xf=f"translate(0,{ASC}) scale(1,-1)"),
             S(f"M0,{XH - h/2} H{W*0.9}", h)]
    elif ch == "r":
        top, xe = XH + OV, W
        mid = (s + xe) / 2
        ro = xe - mid
        f = (f"M{s*0.4},{top - ro*0.85} C{s*0.4 + ro*0.25},{top} {mid - ro*k},{top} {mid},{top} "
             f"C{mid + ro*0.55},{top} {xe},{top - ro*0.15} {xe},{top - ro*0.3} L{xe},{top - ro*0.3 - h*0.95} "
             f"C{xe},{top - h - ro*0.05} {mid + ro*0.4},{top - h} {mid},{top - h} "
             f"C{mid - ro*0.8},{top - h} {s},{top - h - ro*0.45} {s},{top - h - ro*0.9} Z")
        e = [S(f"M{L},0 V{XH}", s), F(f)]
    elif ch == "s":
        e = [S(s_path(W, XH, (s + h) / 2 * 0.95), (s + h) / 2 * 0.95)]
    elif ch == "k":
        e = [S(f"M{L},0 V{ASC}", s), F(diag(W - w/2, s + w*0.25, XH, XH*0.3, w)),
             F(diag(s + (W - s)*0.32, W - w/2, XH*0.52, 0, w))]
    elif ch == "v":
        e = [F(diag(w/2, W/2, XH, 0, w)), F(diag(W - w/2, W/2, XH, 0, w))]
    elif ch == "w":
        ww = s * 0.98
        e = [F(diag(ww/2, W*0.27, XH, 0, ww)), F(diag(W*0.5, W*0.27, XH, 0, ww)),
             F(diag(W*0.5, W*0.73, XH, 0, ww)), F(diag(W - ww/2, W*0.73, XH, 0, ww))]
    elif ch == "x":
        e = [F(diag(w/2, W - w/2, XH, 0, w)), F(diag(W - w/2, w/2, XH, 0, w))]
    elif ch == "y" and P["ytail"] == "curved":
        xj = W * 0.50
        yk = DESC * 0.12
        xk = xj - (W - w/2 - xj) * (-yk / XH)
        xt = xk - w/2 + h/2
        e = [F(diag(w/2, xj, XH, 0, w)), F(diag(W - w/2, xk, XH, yk, w)),
             S(f"M{xt},{yk + 2} C{xt - 25},{DESC*0.75} {xt - 60},{DESC + h/2} {xt - 150},{DESC + h/2} H{W*0.0}", h)]
    elif ch == "y":
        xj = W * 0.52
        xd = xj - (W - w/2 - xj) * (-DESC / XH)
        e = [F(diag(w/2, xj, XH, 0, w)), F(diag(W - w/2, xd, XH, DESC, w))]
    elif ch == "z":
        e = [F(zed(W, XH, h, w))]
    # ---- capitals ----
    elif ch == "A":
        xl0 = W/2 - w*0.35
        e = [F(diag(xl0, w/2, CAP, 0, w)), F(diag(W/2 + w*0.35, W - w/2, CAP, 0, w))]
        xb = w/2 + (xl0 - w/2) * 0.3
        e.append(S(f"M{xb},{CAP*0.3} H{W - xb}", h))
    elif ch == "B":
        j = CAP * 0.53
        e = [S(f"M{L},0 V{CAP}", s), F(dring(s - 2, W*0.9, j - h/2, CAP, s, h, k)), F(dring(s - 2, W, 0, j + h/2, s, h, k))]
    elif ch == "C":
        e = [F(ring(W/2, CAP/2, W/2, CAP/2 + OV, s, h, k), clip=notch(W, W*0.6, CAP*0.28, CAP*0.72, CAP))]
    elif ch == "D":
        e = [S(f"M{L},0 V{CAP}", s), F(dring(s - 2, W, 0, CAP, s, h, k))]
    elif ch in "EF":
        e = [S(f"M{L},0 V{CAP}", s), S(f"M{L},{CAP - h/2} H{W}", h), S(f"M{L},{CAP*0.52} H{W*P['emid']}", h)]
        if ch == "E":
            e.append(S(f"M{L},{h/2} H{W}", h))
    elif ch == "G":
        e = [F(ring(W/2, CAP/2, W/2, CAP/2 + OV, s, h, k), clip=notch(W, W*0.6, CAP*0.5, CAP*0.74, CAP)),
             S(f"M{W*0.55},{CAP*0.5 - h/2} H{W - s*0.3}", h)]
        if P["gspur"]:
            e.append(S(f"M{W - s/2},-30 V{CAP*0.5}", s))
    elif ch == "H":
        e = [S(f"M{L},0 V{CAP}", s), S(f"M{R},0 V{CAP}", s), S(f"M{L},{CAP*0.52} H{R}", h)]
    elif ch == "I" and P["capi"] == "plain":
        e = [S(f"M{W/2},0 V{CAP}", s)]
    elif ch == "I":
        e = [S(f"M{W/2},0 V{CAP}", s), S(f"M{W*0.10},{CAP - h/2} H{W*0.90}", h), S(f"M{W*0.10},{h/2} H{W*0.90}", h)]
    elif ch == "J":
        hj = CAP * 0.55
        rot = f"rotate(180 {W/2} {hj/2})"
        e = [S(f"M{R},{CAP} V{hj*0.45}", s),
             F(arch(L, W, s, h, hj, k), xf=rot, clip=f"M-300,{hj - CAP*0.3} H{W+300} V{hj + 300} H-300 Z")]
    elif ch == "K":
        e = [S(f"M{L},0 V{CAP}", s), F(diag(W - w/2, s + w*0.2, CAP, CAP*0.32, w)),
             F(diag(s + (W - s)*0.3, W - w/2, CAP*0.52, 0, w))]
    elif ch == "L":
        e = [S(f"M{L},0 V{CAP}", s), S(f"M{L},{h/2} H{W}", h)]
    elif ch == "M":
        e = [S(f"M{L},0 V{CAP}", s), S(f"M{R},0 V{CAP}", s),
             F(diag(L + w*0.4, W/2, CAP, 0, w)), F(diag(R - w*0.4, W/2, CAP, 0, w))]
    elif ch == "N":
        e = [S(f"M{L},0 V{CAP}", s), S(f"M{R},0 V{CAP}", s), F(diag(L + w*0.4, R - w*0.4, CAP, 0, w))]
    elif ch == "O":
        e = [F(ring(W/2, CAP/2, W/2, CAP/2 + OV, s, h, k))]
    elif ch == "P":
        e = [S(f"M{L},0 V{CAP}", s), F(dring(s - 2, W, CAP*0.42 - h/2, CAP, s, h, k))]
    elif ch == "Q":
        e = [F(ring(W/2, CAP/2, W/2, CAP/2 + OV, s, h, k)), F(diag(W*0.6, W*0.9, CAP*0.22, -70, w))]
    elif ch == "R":
        j = CAP * 0.44
        x0, x1 = s - 2, W - s * 0.15
        e = [S(f"M{L},0 V{CAP}", s), F(dring(x0, x1, j - h/2, CAP, s, h, k))]
        if P["rleg"] == "stem":
            e.append(F(diag(s + w*0.35, W - w/2, j, 0, w)))
        elif P["rleg"] == "vertical":
            e.append(S(f"M{x0 + (x1 - x0)*0.58},0 V{j}", s))
        else:
            e.append(F(diag(x0 + (x1 - x0)*0.32, W - w/2, j, 0, w)))
    elif ch == "S":
        e = [S(s_path(W, CAP, (s + h) / 2), (s + h) / 2)]
    elif ch == "T":
        e = [S(f"M0,{CAP - h/2} H{W}", h), S(f"M{W/2},0 V{CAP - h/2}", s)]
    elif ch == "U":
        # symmetric U: two stems on a half ring, so both sides match at display sizes
        cy = W * 0.45
        e = [S(f"M{L},{CAP} V{cy - 1}", s), S(f"M{R},{CAP} V{cy - 1}", s),
             F(ring(W/2, cy, W/2, cy + OV, s, h, k), clip=f"M-300,-300 H{W + 300} V{cy} H-300 Z")]
    elif ch == "V":
        e = [F(diag(w/2, W/2, CAP, 0, w)), F(diag(W - w/2, W/2, CAP, 0, w))]
    elif ch == "W":
        ww = s * 0.98
        e = [F(diag(ww/2, W*0.27, CAP, 0, ww)), F(diag(W*0.5, W*0.27, CAP, 0, ww)),
             F(diag(W*0.5, W*0.73, CAP, 0, ww)), F(diag(W - ww/2, W*0.73, CAP, 0, ww))]
    elif ch == "X":
        e = [F(diag(w/2, W - w/2, CAP, 0, w)), F(diag(W - w/2, w/2, CAP, 0, w))]
    elif ch == "Y":
        jy = CAP * 0.42
        e = [F(diag(w/2, W/2, CAP, jy, w)), F(diag(W - w/2, W/2, CAP, jy, w)), S(f"M{W/2},0 V{jy + 10}", s)]
    elif ch == "Z":
        e = [F(zed(W, CAP, h, w))]
    elif ch in "23567":
        sw = (s + h) / 2
        xl, xr = sw / 2 + W * 0.04, W - sw / 2 - W * 0.04
        yt, yb = CAP + OV - sw / 2, -OV + sw / 2
        mid, ww = (xl + xr) / 2, xr - xl
        base = f"M-300,0 H{W + 300} V{CAP + 300} H-300 Z"
        if ch == "2":
            e = [S(f"M{xl},{CAP*0.70} C{xl},{yt - 15} {mid - ww*0.3},{yt} {mid},{yt} "
                   f"C{mid + ww*0.32},{yt} {xr},{yt - CAP*0.08} {xr},{CAP*0.70} "
                   f"C{xr},{CAP*0.55} {xr - ww*0.15},{CAP*0.45} {xr - ww*0.3},{CAP*0.36} L{xl - sw*0.1},{h*0.6}", sw, clip=base),
                 S(f"M{xl - sw/2},{h/2} H{W}", h)]
        elif ch == "3":
            ym = CAP * 0.54
            xm = xr - ww * 0.06
            e = [S(f"M{xl},{CAP*0.78} C{xl},{yt - 5} {mid - ww*0.25},{yt} {mid},{yt} "
                   f"C{mid + ww*0.3},{yt} {xm},{yt - CAP*0.06} {xm},{(yt + ym)/2} "
                   f"C{xm},{ym + CAP*0.06} {mid + ww*0.2},{ym} {mid - ww*0.12},{ym}", sw),
                 S(f"M{mid - ww*0.12},{ym} C{mid + ww*0.3},{ym} {xr},{ym - CAP*0.05} {xr},{(ym + yb)/2} "
                   f"C{xr},{yb + CAP*0.06} {mid + ww*0.3},{yb} {mid},{yb} "
                   f"C{mid - ww*0.28},{yb} {xl},{yb + CAP*0.06} {xl},{CAP*0.22}", sw)]
        elif ch == "5":
            x5 = W * 0.16 + s / 2
            e = [S(f"M{W*0.16},{CAP - h/2} H{W*0.94}", h), S(f"M{x5},{CAP - h + 1} V{CAP*0.44}", s),
                 S(f"M{x5 + (s - sw)/2},{CAP*0.44} C{x5 + (s - sw)/2},{CAP*0.56} {mid - ww*0.15},{CAP*0.60} {mid},{CAP*0.60} "
                   f"C{mid + ww*0.35},{CAP*0.60} {xr},{CAP*0.50} {xr},{CAP*0.30} "
                   f"C{xr},{yb + CAP*0.06} {mid + ww*0.3},{yb} {mid},{yb} "
                   f"C{mid - ww*0.28},{yb} {xl},{yb + CAP*0.06} {xl},{CAP*0.20}", sw)]
        elif ch == "6":
            ry = CAP * 0.31
            e = [F(ring(W/2, ry, W/2, ry + OV, s, h, k)),
                 S(f"M{sw/2},{ry} C{sw/2},{CAP*0.78} {mid - ww*0.1},{yt} {mid + ww*0.12},{yt} "
                   f"C{mid + ww*0.32},{yt} {xr - ww*0.04},{yt - CAP*0.05} {xr - ww*0.02},{CAP*0.84}", sw)]
        else:  # 7
            e = [S(f"M{W*0.04},{CAP - h/2} H{W}", h), F(diag(W - w/2 - W*0.02, W*0.30, CAP - h*0.9, 0, w))]
    elif ch == "9":
        _, inner = glyph("6", s, P)
        rot = f"rotate(180 {W/2} {CAP/2})"
        e = [dict(el, xf=rot) for el in inner]
    elif ch == "4":
        # one outline: the diagonal runs straight into the bar's left end, and the counter is cut out of it
        xs = W * 0.72
        yc = CAP * 0.28
        xl, xr, yb, yt = xs - s/2, xs + s/2, yc - h/2, yc + h/2
        xa = xl - w * 0.35                            # apex, left corner
        m = xa / (CAP - yc)                           # run per unit of height along the diagonal
        inner = lambda y: xa + w - (CAP - y) * m
        d = (f"M{xa},{CAP} H{xr} V{yt} H{W} V{yb} H{xr} V0 H{xl} V{yb} H0 V{yc} Z "
             f"M{inner(yt)},{yt} H{xl} V{CAP - (xa + w - xl) / m} Z")
        e = [F(d)]
    elif ch == "8":
        e = [F(ring(W/2, CAP*0.29, W/2, CAP*0.29 + OV, s, h, k)),
             F(ring(W/2, CAP*0.765, W*0.43, CAP*0.235 + OV, s*0.92, h, k))]
    elif ch == "0":
        e = [F(ring(W/2, CAP/2, W/2, CAP/2 + OV, s, h, k))]
        if P["zero"] == "slash":
            e.append(F(diag(W*0.66, W*0.34, CAP*0.70, CAP*0.30, s*0.9)))
    elif ch == "1":
        x = W * 0.58
        top_flag = f"M{x},{CAP - h*0.4} L{W*0.08},{CAP*0.70 - h*0.3}"
        if P["one"] == "flagbase":
            e = [S(f"M{x},{h} V{CAP}", s), S(top_flag, h), S(f"M{W*0.12},{h/2} H{W*0.98}", h)]
        else:
            e = [S(f"M{x},0 V{CAP}", s), S(top_flag, h)]
        e = [dict(el, clip=f"M-300,0 H{W+300} V{CAP} H-300 Z") for el in e]
    elif ch == ".":
        d = s * 1.05
        e = [F(f"M0,0 H{d} V{d} H0 Z")] if P["dot"] == "square" else [F(loop(d/2, d/2, d/2, d/2, 0.5523))]
    elif ch == ",":
        d = s * 1.05
        e = [F(f"M0,{d} H{d} V{-d*0.1} L{d*0.35},{-d*1.2} L{-d*0.15},{-d*1.2} L0,{-d*0.1} Z")]
    else:
        raise KeyError(ch)
    return W, e


def element_svg(el, uid):
    if el["kind"] == "fill":
        body = f'<path d="{el["d"]}" fill="#111" fill-rule="evenodd"/>'
    else:
        body = f'<path d="{el["d"]}" fill="none" stroke="#111" stroke-width="{el["w"]}" stroke-linecap="butt"/>'
    if el.get("clip"):
        body = f'<clipPath id="{uid}"><path d="{el["clip"]}"/></clipPath><g clip-path="url(#{uid})">{body}</g>'
    if el.get("xf"):
        body = f'<g transform="{el["xf"]}">{body}</g>'
    return body


# sidebearing and word space as (base, per unit of stem). The concept sheets use the first, loose values;
# the final spec sets SPACING = SPACING_FINAL, which brings paragraph width down to a comfortable text measure.
SPACING = {"sb": (50, 0.12), "space": (250, 0.4)}
# legibility pass 23 Dec: straight sides were too tight next to the round letters at text sizes
SPACING_FINAL = {"sb": (45, 0.12), "space": (220, 0.3)}
SPACING_FINAL_V1 = {"sb": (30, 0.10), "space": (220, 0.3)}


def text_svg(text, s, P, size, max_w=None, line_h=None, slant=0.0, color="#111"):
    """lays text out; returns (svg body string, width px, height px). slant in degrees (italic oblique)."""
    sc = size / 1000
    sb = SPACING["sb"][0] + s * SPACING["sb"][1]
    space = (SPACING["space"][0] + s * SPACING["space"][1]) * sc
    line_h = line_h or size * 1.3
    t = math.tan(math.radians(slant))

    def adv(c):
        l, r = P.get("side", {}).get(c, SIDE.get(c, (1, 1)))
        return (width(c, s, P) + sb * (l + r)) * sc

    words = text.split(" ")
    lines, cur, cur_w = [], [], 0
    for wd in words:
        ww = sum(adv(c) for c in wd)
        if max_w and cur and cur_w + space + ww > max_w:
            lines.append(cur)
            cur, cur_w = [], 0
        cur_w += (space if cur else 0) + ww
        cur.append(wd)
    if cur:
        lines.append(cur)
    out, n, max_x = [], 0, 0
    for li, line in enumerate(lines):
        x = 0
        base = size * 0.95 + li * line_h
        for wi, wd in enumerate(line):
            if wi:
                x += space
            for c in wd:
                l, r = P.get("side", {}).get(c, SIDE.get(c, (1, 1)))
                x += sb * l * sc
                Pg = dict(P, a="single") if (slant and P.get("italic_a") and c == "a") else P
                W, els = glyph(c, s, Pg)
                inner = "".join(element_svg(el, f"u{id(out)}_{n}_{i}") for i, el in enumerate(els))
                out.append(f'<g transform="translate({x},{base}) scale({sc},{-sc}) matrix(1 0 {t} 1 0 0)">{inner}</g>')
                n += 1
                x += (W + sb * r) * sc
        max_x = max(max_x, x)
    height = size * 0.95 + (len(lines) - 1) * line_h + size * 0.35
    return "".join(out), max_x + size * 0.3, height
