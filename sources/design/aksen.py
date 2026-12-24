# Lekuk accent marks, drawn from scratch with the same parts as the letters: the apostrophe wedge (acute, grave,
# double acute), monoline strokes with flat cuts (circumflex, caron, macron, tilde), circle arcs (breve, ring),
# the round i dot (dot, dieresis) and the comma (comma below, turned comma, vertical caron).
# Every mark is centred on x = 0. Top marks sit above y = XH (lowercase) or y = CAP (.case, for capitals).
# mark(name, s, P, ks, sym) returns (elements, height_of_top) in glyph units, y up.

TOP_MARKS = ["grave", "acute", "circumflex", "tilde", "macron", "breve", "dotaccent", "dieresis", "ring",
             "hungarumlaut", "caron", "commaturnedabove"]
BOTTOM_MARKS = ["commaaccent", "cedilla"]
OGONEK = "ogonek"


def _wedge(cx_bot, cx_top, yb, yt, wb, wt):
    # leaning wedge with flat (horizontal) cuts, like the straight apostrophe: wide at the top, narrow at the bottom
    return (f"M{cx_bot - wb},{yb} H{cx_bot + wb} L{cx_top + wt},{yt} H{cx_top - wt} Z")


def mark(name, s, P, ks, sym, case=False):
    F, S = ks.F, ks.S
    XH, CAP = P["xh"], ks.CAP
    h = ks.hstroke(s, P)
    t = h * (0.84 if case else 0.90)          # mark stroke: a little lighter than the letter strokes
    b = (CAP + 72) if case else (XH + 108)    # bottom of a top mark; 108 keeps the i dot gap
    H = 122 if case else 168                  # height of acute, circumflex, caron
    big = 1.0 if not case else 1.08           # capital marks are a little wider and flatter
    r_dot = s * 0.58                          # same round dot as i and j
    box = "M-600,{y0} H600 V{y1} H-600 Z"

    if name in ("acute", "grave"):
        dx = (92 if case else 70)
        sg = 1 if name == "acute" else -1
        d = _wedge(-dx * sg, dx * sg, b, b + H, s * 0.34, s * 0.58)
        return [F(d)], b + H
    if name == "hungarumlaut":
        dx = (82 if case else 62)
        g = s * 0.52 + 42
        out = [F(_wedge(x - dx, x + dx, b, b + H, s * 0.27, s * 0.46)) for x in (-g, g)]
        return out, b + H
    if name in ("circumflex", "caron"):
        wc = (128 + 0.34 * s) * big
        if name == "circumflex":
            d = f"M{-wc - t},{b - H * 0.5} L{-wc},{b} L0,{b + H} L{wc},{b} L{wc + t},{b - H * 0.5}"
            clip = box.format(y0=b, y1=b + H)
        else:
            d = f"M{-wc - t},{b + H * 1.5} L{-wc},{b + H} L0,{b} L{wc},{b + H} L{wc + t},{b + H * 1.5}"
            clip = box.format(y0=b - t * 0.25, y1=b + H)
            # the point of the V would dip below b by the miter, so the clip keeps a short flat cut there
        return [S(d, t, clip=clip)], b + H
    if name == "macron":
        wm = (118 + 0.32 * s) * big
        y = b + t / 2 + (0 if case else 10)
        return [S(f"M{-wm},{y} H{wm}", t)], y + t / 2
    if name == "tilde":
        w = (128 + 0.30 * s) * big
        A = 52 if case else 66                # height of the wave's centre line
        y0 = b + t / 2
        y1 = y0 + A
        # one smooth wave, cut upright at both ends (flat terminals)
        d = (f"M{-w - 40},{y0 - 8} C{-w * 0.75},{y1 + A * 0.15} {-w * 0.35},{y1 + A * 0.10} {0},{(y0 + y1) / 2} "
             f"C{w * 0.35},{y0 - A * 0.10} {w * 0.75},{y0 - A * 0.15} {w + 40},{y1 + 8}")
        clip = f"M{-w},{b - 100} H{w} V{y1 + 200} H{-w} Z"
        return [S(d, t, clip=clip)], y1 + t / 2 + 6
    if name == "breve":
        rc = (92 if case else 96) * big       # centre-line radius: a half circle, like the round shoulders
        cy = b + rc + t / 2
        k = 0.5523
        d = (f"M{-rc},{cy} C{-rc},{cy - rc * k} {-rc * k},{cy - rc} 0,{cy - rc} "
             f"C{rc * k},{cy - rc} {rc},{cy - rc * k} {rc},{cy}")
        top = cy if case else cy + 18
        d = f"M{-rc},{top} L{-rc},{cy} " + d[d.index("C"):] + f" L{rc},{top}"
        return [S(d, t)], top
    if name == "ring":
        tr = t * 0.92
        ro = (78 if case else 88) + 0.12 * s  # outer radius
        bb = b - (16 if case else 0)          # the ring sits a little closer to A
        cy = bb + ro
        return [F(ks.ring(0, cy, ro, ro, tr, tr, 0.5523))], bb + 2 * ro
    if name == "dotaccent":
        yb = b - (8 if case else 0)
        return [F(ks.loop(0, yb + r_dot, r_dot, r_dot, 0.5523))], yb + 2 * r_dot
    if name == "dieresis":
        r = r_dot * 0.94
        g = r + (0.45 * r + 38) * big
        yb = b - (8 if case else 0)
        return [F(ks.loop(x, yb + r, r, r, 0.5523)) for x in (-g, g)], yb + 2 * r

    # comma-based marks: the comma glyph itself, scaled and moved (round dot with a tail running down-left)
    d_ = s * 1.05
    Wc, els = sym.glyph(",", s, P, ks)
    x0 = (Wc - d_) / 2                         # left edge of the comma's dot
    if name == "commaaccent":
        c = 0.66
        top = -42                               # gap below the baseline
        xf = f"translate({-c * (x0 + d_ * 0.46)},{top - c * d_}) scale({c})"
        return [dict(e, xf=xf) for e in els], top
    if name == "commaturnedabove":            # g cedilla: the comma turned half a circle, above the x-height
        c = 0.66
        # rotate the comma about its dot centre, then put the (now lower) dot just above b
        cx, cy = x0 + d_ / 2, d_ / 2
        xf = (f"translate({-c * 0},{b - 20 + c * d_ / 2}) scale({c}) rotate(180) translate({-cx},{-cy})")
        return [dict(e, xf=xf) for e in els], b - 20 + c * (d_ / 2 + 1.80 * d_)
    if name == "caronvertical":               # d, l, t, L caron: a comma beside the stem top, top at y = 0
        c = 0.84
        xf = f"translate({-c * (x0 - d_ * 0.12)},{-c * d_}) scale({c})"
        return [dict(e, xf=xf) for e in els], 0

    if name == "cedilla":                     # short stem from the letter, then a round hook to the right and back
        tc = t * 0.92
        d = (f"M0,14 V-48 C{60},-48 {104},-74 {104},-112 C{104},-152 {70},-182 {12},-182 L-52,-182")
        return [S(d, tc)], 0
    if name == "ogonek":                      # hangs from the letter's right foot, curls left and ends pointing right
        to = t * 0.92
        d = "M0,14 C0,-52 -78,-84 -78,-140 C-78,-176 -46,-196 4,-196 L46,-196"
        return [S(d, to)], 0
    raise KeyError(name)


def dotless(ch, s, P, ks):
    """dotless i (U+0131) and dotless j (U+0237): the letter with its dot element dropped."""
    W, els = ks.glyph(ch, s, P)
    keep = [e for e in els if not (e["kind"] == "fill" and e["d"].startswith("M") and _is_dot(e, P))]
    assert len(keep) == len(els) - 1, f"dotless {ch}: expected to drop exactly one dot"
    return W, keep


def _is_dot(el, P):
    # the dot is the only element drawn wholly above the x-height
    import re
    ys = [float(v) for v in re.findall(r"[-\d.]+,([-\d.]+)", el["d"])]
    return bool(ys) and min(ys) > P["xh"] + 50
