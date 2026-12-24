# Accented letters for Western European languages, plus the punctuation those languages need.
# An accented letter is the finished base letter with a mark drawn from the same parts: flat cuts, round dots.
# install(ks) registers sidebearings; glyph(ch, s, P, ks) draws one character with ks.glyph as the base.
import unicodedata

ACUTE, GRAVE, CIRCUMFLEX, TILDE, DIERESIS, RING, CEDILLA = "\u0301\u0300\u0302\u0303\u0308\u030a\u0327"
ACCENTED = "ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŸàáâãäåçèéêëìíîïñòóôõöùúûüýÿŮů"
LETTERS = "ıØøÆæŒœß"
SYMBOLS = "¡¿«»‹›„‚·°ªº×÷±©®"
CHARS = ACCENTED + LETTERS + SYMBOLS
DECOMPOSED = {ch: unicodedata.normalize("NFD", ch) for ch in ACCENTED}
SIDES = {"Ø": "O", "ø": "o", "Æ": (.3, 1), "æ": (.75, .8), "Œ": (.6, 1), "œ": (.6, .8), "ß": (1, .7), "ı": "i",
         "¡": "!", "¿": "?", "„": "\u201d", "‚": "\u2019", "«": (.7, .7), "»": (.7, .7), "‹": (.7, .7), "›": (.7, .7),
         "·": (.8, .8), "°": (.6, .6), "ª": (.6, .6), "º": (.6, .6), "×": "+", "÷": "+", "±": "+",
         "©": (.6, .6), "®": (.6, .6)}


def install(ks):
    for ch in ACCENTED:
        ks.SIDE[ch] = ks.SIDE.get(DECOMPOSED[ch][0], (1, 1))
    for ch, side in SIDES.items():
        ks.SIDE[ch] = ks.SIDE.get(side, (1, 1)) if isinstance(side, str) else side


def place(elements, xf):
    return [dict(e, xf=f"{xf} {e['xf'] or ''}".strip()) for e in elements]


def mark(kind, cx, y, s, P, ks, cap):
    """one mark whose lowest point is y; returns (half width, elements)"""
    F, S = ks.F, ks.S
    h = ks.hstroke(s, P)
    w = s * 0.96
    a = 120 if cap else 140                          # flatter over capitals, so lines do not collide
    if kind in (ACUTE, GRAVE):
        run = 42 + s * 0.16
        d = 1 if kind == ACUTE else -1
        return run + w / 2, [F(ks.diag(cx + d * run, cx - d * run, y + a, y, w))]
    if kind == CIRCUMFLEX:
        b, f = 92 + s * 0.52, w * 0.52
        drop = h * 0.66
        return b, [F(f"M{cx - b},{y} L{cx - f},{y + a} H{cx + f} L{cx + b},{y} H{cx + b - w} "
                     f"L{cx},{y + a - drop} L{cx - b + w},{y} Z")]
    if kind == TILDE:
        m, b = h * 0.74, 104 + s * 0.40
        ym, u = y + m / 2 + 34, 24 + s * 0.05        # the right half is the left half turned half a circle
        return b, [S(f"M{cx - b},{ym - u} C{cx - b*0.72},{ym + u*1.5} {cx - b*0.36},{ym + u*1.5} {cx},{ym} "
                     f"C{cx + b*0.36},{ym - u*1.5} {cx + b*0.72},{ym - u*1.5} {cx + b},{ym + u}", m)]
    if kind == DIERESIS:
        r = s * 0.50
        o = r + 30 + s * 0.14
        return o + r, [F(ks.loop(cx + d * o, y + r, r, r, 0.5523)) for d in (-1, 1)]
    if kind == RING:
        m = h * 0.62
        r = 52 + m * 0.75
        return r, [F(ks.ring(cx, y + r, r, r, m, m, 0.5523))]
    m = h * 0.68                                     # cedilla: the corner tail of j, small, hung under the letter
    yb, r = ks.DESC + 14 + m / 2, 40 + m / 2
    x1, x0 = cx + 26 + s * 0.16, cx - 58 - s * 0.24
    return x1 - cx, [S(f"M{x1},{h * 0.5} V{yb + r} C{x1},{yb + r*0.45} {x1 - r*0.45},{yb} {x1 - r},{yb} H{x0}", m)]


def accented(ch, s, P, ks):
    base, kind = DECOMPOSED[ch]
    cap = base.isupper()
    W, els = ks.glyph("ı" if base == "i" else base, s, P)
    # c is cut short on the right, so its bowl centre is measured on the full bowl (see "c" in lekuk_glyphs.py)
    cx = ks.width("c", s, P) * 0.56 if base == "c" else W * (0.52 if base == "E" else 0.5)
    y = -1 if kind == CEDILLA else (ks.CAP + 62 if cap else P["xh"] + 96)
    if kind == RING:
        y -= 22
    half, m = mark(kind, cx, y, s, P, ks, cap)
    els = els + m
    over = half - cx - 0.55 * (45 + 0.12 * s)        # a mark wider than i or I gets room of its own
    if over > 0 and kind != CEDILLA:
        return W + 2 * over, place(els, f"translate({over},0)")
    return W, els


def slashed(ch, s, P, ks):
    W, els = ks.glyph("O" if ch == "Ø" else "o", s, P)
    H = ks.CAP if ch == "Ø" else P["xh"]
    e, w = H * 0.07, s * 0.72
    return W, els + [ks.F(ks.diag(W - w * 0.55, w * 0.55, H + e, -e, w))]


def cap_ae(s, P, ks):
    F, S, CAP = ks.F, ks.S, ks.CAP
    h, w = ks.hstroke(s, P), s * 1.05
    We, e = ks.glyph("E", s, P)
    x = 300 + s * 0.5                                # left edge of the E stem
    xt = x + s * 0.35
    xb = w / 2 + (xt - w / 2) * 0.27
    return x + We, [F(ks.diag(xt, w / 2, CAP, 0, w)), S(f"M{xb},{CAP * 0.24} H{x + s / 2}", h)] + place(e, f"translate({x},0)")


def cap_oe(s, P, ks):
    Wd, d = ks.glyph("D", s, P)
    We, e = ks.glyph("E", s, P)
    return Wd - s + We, place(d, f"translate({Wd},0) scale(-1,1)") + place(e, f"translate({Wd - s},0)")


def sharp_s(s, P, ks):
    h, top = ks.hstroke(s, P), ks.ASC
    m = (s + h) / 2
    W = 500 + s * 0.65
    xu, xl = W * 0.91 - m / 2, W - m / 2
    yt, yb, yw = top - m / 2, m / 2, ks.CAP * 0.56   # top, bottom and waist of the centre line
    mu = (s / 2 + xu) / 2
    ru = (yt - yw) / 2
    ym, ya = (yw + yb) / 2, yt - ru
    xs = s + max(s * 0.62, 66)                       # waist and foot stop short of the stem, like the open bowl of R
    xc = max(xl - (yw - yb) * 0.52, xs + 4)
    k = 0.5523
    # stem and left shoulder in one outline, so the change from stem to bowl weight leaves no step
    shoulder = (f"M0,0 V{ya} C0,{ya + (top - ya)*k} {mu*(1-k)},{top} {mu + 1},{top} V{top - m} "
                f"C{mu - (mu - s)*k},{top - m} {s},{ya + (top - m - ya)*k} {s},{ya} V0 Z")
    return W, [ks.F(shoulder),
               ks.S(f"M{mu},{yt} C{mu + (xu - mu)*k},{yt} {xu},{yt - ru*(1-k)} {xu},{ya} "
                    f"C{xu},{yw + ru*(1-k)} {xc + (xu - xc)*0.6},{yw} {xc},{yw} H{xs}", m),
               ks.S(f"M{xc - 2},{yw} H{xc} C{xc + (xl - xc)*k},{yw} {xl},{ym + (yw - ym)*k} {xl},{ym} "
                    f"C{xl},{ym - (ym - yb)*k} {xc + (xl - xc)*k},{yb} {xc},{yb} H{xs}", m)]


def chevrons(ch, s, P, ks):
    n = 2 if ch in "«»" else 1
    w, run, hh = s * 0.95, 96 + s * 0.12, P["xh"] * 0.30
    y = P["xh"] * 0.50
    step = w + 44 + s * 0.12
    W = run + w + step * (n - 1)
    els = [ks.F(f"M{x + run},{y + hh} H{x + run + w} L{x + w},{y} L{x + run + w},{y - hh} H{x + run} L{x},{y} Z")
           for x in (step * i for i in range(n))]
    return W, els if ch in "«‹" else place(els, f"translate({W},0) scale(-1,1)")


def enclosed(ch, s, P, ks):
    m = min(ks.hstroke(s, P) * 0.58, 58)
    R = ks.CAP / 2 + ks.OV
    f = 0.50 if ch == "©" else 0.44
    inner = min(m / f, 136)                          # the small letter is drawn heavier, then scaled down
    W, els = ks.glyph("C" if ch == "©" else "R", inner, P)
    x, y = R - W * f / 2, ks.CAP / 2 * (1 - f)
    return 2 * R, [ks.F(ks.ring(R, ks.CAP / 2, R, R, m, m, 0.5523))] + place(els, f"translate({x},{y}) scale({f})")


def glyph(ch, s, P, ks):
    F, S = ks.F, ks.S
    h, XH, CAP = ks.hstroke(s, P), P["xh"], ks.CAP
    if ch in DECOMPOSED:
        return accented(ch, s, P, ks)
    if ch == "ı":
        return s, [S(f"M{s / 2},0 V{XH}", s)]
    if ch in "Øø":
        return slashed(ch, s, P, ks)
    if ch == "Æ":
        return cap_ae(s, P, ks)
    if ch == "Œ":
        return cap_oe(s, P, ks)
    if ch in "æœ":
        Wl, left = ks.glyph("a" if ch == "æ" else "o", s, P)
        We, e = ks.glyph("e", s, P)
        x = Wl - s * 0.96
        return x + We, left + place(e, f"translate({x},0)")
    if ch == "ß":
        return sharp_s(s, P, ks)
    if ch in "¡¿":
        W, els = ks.glyph("!" if ch == "¡" else "?", s, P)
        return W, place(els, f"rotate(180 {W / 2} {XH / 2})")
    if ch in "«»‹›":
        return chevrons(ch, s, P, ks)
    if ch in "„‚":
        W, one = ks.glyph(",", s, P)
        step = s * 1.15 + 54
        return (W, one) if ch == "‚" else (W + step, one + place(one, f"translate({step},0)"))
    if ch == "·":
        d = s * 1.05
        return d, [F(ks.loop(d / 2, XH * 0.52, d / 2, d / 2, 0.5523))]
    if ch == "°":
        m = h * 0.66
        r = 78 + m * 0.75
        return 2 * r, [F(ks.ring(r, CAP + ks.OV - r, r, r, m, m, 0.5523))]
    if ch in "ªº":
        f = 0.58
        W, els = ks.glyph("a" if ch == "ª" else "o", min(s * 1.25, 146), P)
        return W * f, place(els, f"translate(0,{CAP - XH * f}) scale({f})")
    W, plus = ks.glyph("+", s, P)
    axis = XH * 0.52
    if ch == "×":
        return W, place(plus, f"rotate(45 {W / 2} {axis})")
    if ch == "÷":
        r, gap = s * 0.52, h / 2 + 46
        x0, x1 = W * 0.05, W * 0.95
        return W, [S(f"M{x0},{axis} H{x1}", h * 0.9)] + [
            F(ks.loop(W / 2, axis + d * (gap + r), r, r, 0.5523)) for d in (-1, 1)]
    if ch == "±":
        return W, place(plus, "translate(0,70)") + [S(f"M{W * 0.05},{h * 0.45} H{W * 0.95}", h * 0.9)]
    return enclosed(ch, s, P, ks)
