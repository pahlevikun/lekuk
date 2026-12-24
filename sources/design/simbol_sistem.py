# Punctuation and symbols for the final design, drawn from scratch with the same parts as the letters:
# round dots (SD3 cut-corner squares as the older option), flat terminals, stem / horizontal weights, round bowls.
# install(ks) adds widths and sidebearings to the concept system; glyph(ch, s, P, ks) draws one symbol.
import math

CHARS = "-/:;()$&@\".,?!'[]{}#%^*+=_\\|~<>€£¥•\u201c\u201d\u2018\u2019\u2013\u2014\u2026"

WIDTHS = {
    "-": 330, "/": 380, "\\": 380, ":": 170, ";": 170, "(": 300, ")": 300, "[": 290, "]": 290, "{": 320, "}": 320,
    "$": 560, "&": 660, "@": 860, '"': 410, "'": 170, ".": 170, ",": 170, "?": 470, "!": 170, "#": 600, "%": 760,
    "^": 520, "*": 460, "+": 560, "=": 560, "_": 500, "|": 160, "~": 560, "<": 560, ">": 560, "€": 620, "£": 560,
    "¥": 620, "•": 300, "\u2013": 520, "\u2014": 1000, "\u2026": 640, "\u201c": 330, "\u201d": 330, "\u2018": 170, "\u2019": 170,
}
SIDES = {"(": (1, .5), ")": (.5, 1), "[": (1, .5), "]": (.5, 1), "{": (1, .5), "}": (.5, 1),
         "/": (.3, .3), "\\": (.3, .3), "-": (.6, .6), "_": (0, 0), "\u201c": (.8, .8), "\u201d": (.8, .8),
         "\u2018": (.8, .8), "\u2019": (.8, .8), '"': (.8, .8), "'": (.8, .8), ":": (.8, .8), ";": (.8, .8),
         "!": (.8, .8), "?": (.6, .6), "•": (.8, .8),
         "\u2013": (.4, .4), "\u2014": (.2, .2), "\u2026": (.8, .8)}
TOP, BOT = 790, -150          # brackets, parentheses, braces, bar: a little above cap height and below the baseline


def install(ks):
    ks.BASE_W.update(WIDTHS)
    ks.SIDE.update(SIDES)


def glyph(ch, s, P, ks):
    F, S, diag, ring = ks.F, ks.S, ks.diag, ks.ring
    XH, CAP, OV = P["xh"], ks.CAP, ks.OV
    k = P["k"]
    h = ks.hstroke(s, P)
    w = s * 1.05
    sw = (s + h) / 2
    W = ks.width(ch, s, P)
    axis = XH * 0.52                   # centre line for math signs, dash and bullet
    d = s * 1.05                       # dot size
    bh = min(h, s * 0.72)              # bars on € and ¥: thinner than h in Bold so the pair stays two bars

    def dot(x0, y0, size=d):
        if P.get("dot") == "round":     # plain round dot, same as on i and j (Farhan, 23 Dec)
            r = size / 2
            return F(ks.loop(x0 + r, y0 + r, r, r, 0.5523))
        c = size * 0.42                # SD3: square with the top-right corner cut
        return F(f"M{x0},{y0} H{x0 + size} V{y0 + size - c} L{x0 + size - c},{y0 + size} H{x0} Z")

    def comma(x0, y0, size=d, flip=False):
        # SD3 dot with a flat tail running down and to the left
        if P.get("dot") == "round":
            # tail leaves the round dot from its right side and runs down to the left
            # 23 Dec: tail made longer and fuller, at 15-16 px the shorter one read like a period
            tail = (f"M{x0 + size},{y0 + size*0.5} L{x0 + size*0.40},{y0 - size*1.30} "
                    f"L{x0 - size*0.12},{y0 - size*1.30} L{x0 + size*0.18},{y0 + size*0.2} Z")
        else:
            tail = (f"M{x0 + size*0.30},{y0 + 1} L{x0 + size},{y0 + 1} L{x0 + size*0.45},{y0 - size*1.05} "
                    f"L{x0 - size*0.10},{y0 - size*1.05} Z")
        parts = [dot(x0, y0, size), F(tail)]
        if flip:   # opening quote: the same shape turned half a circle
            cx, cy = x0 + size / 2, y0 + (size - size * 1.05) / 2
            parts = [dict(p, xf=f"rotate(180 {cx} {cy})") for p in parts]
        return parts

    mid = W / 2
    if ch == ".":
        return W, [dot((W - d) / 2, 0)]
    if ch == ",":
        return W, comma((W - d) / 2, 0)
    if ch == ":":
        return W, [dot((W - d) / 2, 0), dot((W - d) / 2, XH - d)]
    if ch == ";":
        return W, comma((W - d) / 2, 0) + [dot((W - d) / 2, XH - d)]
    if ch == "!":
        return W, [S(f"M{mid},{CAP} V{d * 1.9}", s), dot((W - d) / 2, 0)]
    if ch == "?":
        xl, xr = sw / 2 + W * 0.04, W - sw / 2 - W * 0.04
        yt = CAP + OV - sw / 2
        y0 = CAP * 0.72
        q = 0.5523
        cxm = W / 2
        path = (f"M{xl},{y0} C{xl},{y0 + (yt - y0)*q} {cxm - (cxm - xl)*q},{yt} {cxm},{yt} "
                f"C{cxm + (xr - cxm)*q},{yt} {xr},{y0 + (yt - y0)*q} {xr},{y0} "
                f"C{xr},{CAP*0.55} {cxm + s*0.1},{CAP*0.50} {cxm},{CAP*0.42} L{cxm},{d * 1.9}")
        return W, [S(path, sw), dot(cxm - d / 2, 0)]
    # straight quotes: a tall wedge, wide at the top and narrowing down (Farhan, 23 Dec: like the one in the
    # original hero, not the short square bar); drawn from the stem width, nothing traced
    def wedge(cx):
        top, bot = s * 1.12 / 2, s * 0.68 / 2
        y1 = CAP * 0.60
        return F(f"M{cx - top},{CAP} H{cx + top} L{cx + bot},{y1} H{cx - bot} Z")
    if ch == "'":
        return W, [wedge(mid)]
    if ch == '"':
        g = s * 0.56 + 40               # half the distance between the two wedges, keeps a clear gap in Bold
        return W, [wedge(mid - g), wedge(mid + g)]
    q = d * 1.15                       # curly quotes are drawn 15% larger than the comma (23 Dec review)
    if ch == "\u2019":
        return W, comma((W - q) / 2, CAP - q, q)
    if ch == "\u2018":
        return W, comma((W - q) / 2, CAP - q * 2.05, q, flip=True)
    if ch == "\u201d":
        return W, comma(W * 0.5 - q * 1.15, CAP - q, q) + comma(W * 0.5 + q * 0.15, CAP - q, q)
    if ch == "\u201c":
        return W, (comma(W * 0.5 - q * 1.15, CAP - q * 2.05, q, flip=True) +
                   comma(W * 0.5 + q * 0.15, CAP - q * 2.05, q, flip=True))
    if ch == "\u2013":
        return W, [S(f"M0,{axis} H{W}", h)]
    if ch == "\u2014":
        return W, [S(f"M0,{axis} H{W}", h)]
    if ch == "\u2026":
        g = (W - 3 * d) / 2
        return W, [dot(i * (d + g), 0) for i in range(3)]
    if ch == "•":
        big = d * 2.1
        return W, [dot((W - big) / 2, axis - big / 2, big)]
    if ch == "-":
        return W, [S(f"M0,{axis} H{W}", h)]
    if ch == "_":
        return W, [S(f"M0,{-120} H{W}", h)]
    if ch == "|":
        return W, [S(f"M{mid},{TOP + 40} V{BOT - 40}", s)]
    if ch == "/":
        return W, [F(diag(W - w / 2, w / 2, CAP + 40, -100, w))]
    if ch == "\\":
        return W, [F(diag(w / 2, W - w / 2, CAP + 40, -100, w))]
    if ch in "()":
        xr, xl = W - s * 0.2, s / 2 + W * 0.12
        ym = (TOP + BOT) / 2
        path = (f"M{xr},{TOP + 60} C{xl + (xr - xl)*0.15},{TOP - 60} {xl},{ym + (TOP - ym)*0.55} {xl},{ym} "
                f"C{xl},{ym - (ym - BOT)*0.55} {xl + (xr - xl)*0.15},{BOT + 60} {xr},{BOT - 60}")
        el = S(path, s, clip=f"M-300,{BOT} H{W + 300} V{TOP} H-300 Z")
        if ch == ")":
            el["xf"] = f"translate({W},0) scale(-1,1)"
        return W, [el]
    if ch in "[]":
        x = s / 2 + W * 0.15
        parts = [S(f"M{x},{TOP} V{BOT}", s), S(f"M{x - s/2},{TOP - h/2} H{W}", h), S(f"M{x - s/2},{BOT + h/2} H{W}", h)]
        if ch == "]":
            parts = [dict(p, xf=f"translate({W},0) scale(-1,1)") for p in parts]
        return W, parts
    if ch in "{}":
        x0, x1, x2 = W * 0.08, W * 0.42, W - sw * 0.2
        r = (x2 - x1) * 0.8
        ym = (TOP + BOT) / 2
        r2 = (x1 - x0) * 1.1
        q = 0.5523
        path = (f"M{x2},{TOP - sw/2} H{x1 + r} C{x1 + r*(1-q)},{TOP - sw/2} {x1},{TOP - sw/2 - r*(1-q)} {x1},{TOP - sw/2 - r} "
                f"V{ym + r2} C{x1},{ym + r2*(1-q)} {x0 + (x1 - x0)*0.3},{ym} {x0},{ym} "
                f"C{x0 + (x1 - x0)*0.3},{ym} {x1},{ym - r2*(1-q)} {x1},{ym - r2} "
                f"V{BOT + sw/2 + r} C{x1},{BOT + sw/2 + r*(1-q)} {x1 + r*(1-q)},{BOT + sw/2} {x1 + r},{BOT + sw/2} H{x2}")
        el = S(path, sw)
        if ch == "}":
            el["xf"] = f"translate({W},0) scale(-1,1)"
        return W, [el]
    if ch in "+=<>~":
        xa, xb = W * 0.10, W * 0.90
        half = (xb - xa) / 2
        if ch == "+":
            return W, [S(f"M{xa},{axis} H{xb}", h), S(f"M{mid},{axis - half} V{axis + half}", s)]
        if ch == "=":
            g = XH * 0.15
            return W, [S(f"M{xa},{axis + g} H{xb}", h), S(f"M{xa},{axis - g} H{xb}", h)]
        if ch in "<>":
            off = half * 0.80
            el = S(f"M{xb},{axis + off} L{xa + sw*0.3},{axis} L{xb},{axis - off}", sw,
                   clip=f"M-300,-300 H{xb} V{XH + 300} H-300 Z")
            if ch == ">":
                el["xf"] = f"translate({W},0) scale(-1,1)"
            return W, [el]
        amp = XH * 0.07   # ~
        pts = []
        for i in range(0, 41):
            t = i / 40
            pts.append(f"{xa + (xb - xa) * t},{axis + amp * math.sin(t * 2 * math.pi)}")
        return W, [S("M" + " L".join(pts), h)]
    if ch == "^":
        yb = CAP * 0.50
        return W, [S(f"M{W*0.10},{yb} L{mid},{CAP - sw*0.4} L{W*0.90},{yb}", sw,
                     clip=f"M-300,{yb} H{W + 300} V{CAP} H-300 Z")]
    if ch == "*":
        cy, r = CAP * 0.70, CAP * 0.26
        aw = min(sw * 0.85, r * 0.38)     # arm width capped so Bold keeps clear gaps between the six arms
        parts = []
        for ang in (90, 30, 150):
            dx, dy = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
            parts.append(S(f"M{mid - dx},{cy - dy} L{mid + dx},{cy + dy}", aw))
        return W, parts
    if ch == "#":
        ht = CAP * 0.88
        return W, [S(f"M{W*0.33},0 V{ht}", s * 0.9), S(f"M{W*0.67},0 V{ht}", s * 0.9),
                   S(f"M{W*0.05},{ht*0.66} H{W*0.95}", h), S(f"M{W*0.05},{ht*0.33} H{W*0.95}", h)]
    if ch == "%":
        r = CAP * 0.20
        return W, [F(ring(W * 0.21, CAP - r, r, r + OV, s * 0.85, h, 0.5523)),
                   F(ring(W * 0.79, r - OV, r, r + OV, s * 0.85, h, 0.5523)),
                   F(diag(W * 0.80, W * 0.20, CAP, 0, w))]
    if ch == "$":
        W0, sp = ks.glyph("S", s, P)
        dx = (W - W0) / 2
        return W, [dict(e, xf=f"translate({dx},0)") for e in sp] + [S(f"M{mid},{CAP + 90} V{-90}", h)]
    if ch == "€":
        W0, cp = ks.glyph("C", s, P)
        dx = W - W0
        return W, [dict(e, xf=f"translate({dx},0)") for e in cp] + [
            S(f"M0,{CAP*0.61} H{dx + W0*0.58}", bh), S(f"M0,{CAP*0.39} H{dx + W0*0.58}", bh)]
    if ch == "£":
        xc = W * 0.34
        hook, ys = ks.corner_tail(xc - s / 2, xc + s / 2, W * 0.92, s, h)
        return W, [S(f"M{xc},{h} V{CAP - ys}", s), F(hook, xf=f"translate(0,{CAP}) scale(1,-1)"),
                   S(f"M0,{h/2} H{W}", h), S(f"M{W*0.06},{CAP*0.44} H{W*0.68}", h)]
    if ch == "¥":
        W0, yp = ks.glyph("Y", s, P)
        dx = (W - W0) / 2
        return W, [dict(e, xf=f"translate({dx},0)") for e in yp] + [
            S(f"M{W*0.16},{CAP*0.37} H{W*0.84}", bh), S(f"M{W*0.16},{CAP*0.16} H{W*0.84}", bh)]
    if ch == "&":
        # small top loop, round lower bowl, and a straight leg to the bottom right
        rt = CAP * 0.17 + s * 0.12        # top loop grows with weight so Bold keeps an open counter
        cxt, cyt = W * 0.40, CAP - rt
        rb = CAP * 0.28
        cxb, cyb = W * 0.40, rb - OV
        top = F(ring(cxt, cyt, rt * 1.15, rt + OV, s * 0.9, h, 0.5523))
        bowl = F(ring(cxb, cyb, rb * 1.25, rb + OV, s, h, k),
                 clip=f"M-300,-300 H{W + 300} V{cyb + rb*0.25} H{cxb + rb*0.2} V{cyb + rb + 300} H-300 Z")
        leg = F(diag(cxt - rt * 0.6, W - w / 2, cyt - rt * 0.6, 0, w))
        arm = S(f"M{cxb + rb*1.0},{cyb + rb*0.25 - h/2} H{W * 0.98}", h)
        return W, [top, bowl, leg, arm]
    if ch == "@":
        # rebuilt 23 Dec for small sizes: a single-storey a in the middle, its stem foot curls out to the right
        # and runs on as the outer ring, which ends open at the lower right
        so = s * 0.85                                   # outer ring a little lighter than the stems
        R = W * 0.47
        Rm = R - so / 2                                 # centre line of the outer ring
        cx, cy = W / 2, CAP * 0.36
        a1, a2 = math.radians(-12), math.radians(-58)   # outer ring is cut away between these angles
        far = R * 3
        ray = lambda t: (cx + far * math.cos(t), cy + far * math.sin(t))
        p1, p2 = ray(a1), ray(a2)
        clip = (f"M{cx},{cy} L{p1[0]},{p1[1]} L{cx + far},{cy + far} L{cx - far},{cy + far} "
                f"L{cx - far},{cy - far} L{p2[0]},{p2[1]} Z")
        outer = F(ring(cx, cy, R, R, so, so, 0.5523), clip=clip)
        ri = R * 0.47 + s * 0.12
        ci = cx - s * 0.35
        bowl = F(ring(ci, cy, ri, ri + OV * 0.5, s, h, 0.5523))
        xs = ci + ri - s / 2
        jx, jy = cx + Rm * math.cos(a1), cy + Rm * math.sin(a1)
        tx, ty = -math.sin(a1), math.cos(a1)            # direction of the ring at the joint, anticlockwise
        lt = (jx - xs) * 0.55
        stem = S(f"M{xs},{cy + ri + OV * 0.5} V{cy - ri * 0.2}", s)
        x0 = xs + s / 2 - so / 2                        # the foot keeps the stem's right edge and thins to the ring
        foot = S(f"M{x0},{cy - ri * 0.2 + 1} C{x0},{cy - ri * 0.2 - lt * 0.75} {jx - tx * lt * 0.8},{jy - ty * lt * 0.8} {jx},{jy}", so)
        return W, [outer, bowl, stem, foot]
    raise KeyError(ch)
