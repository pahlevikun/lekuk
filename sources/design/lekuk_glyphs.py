# Lekuk glyph design: the signature details (R, t, e, k, f, a, g, j, y, r shoulders, digits) drawn from scratch
# on top of konsep_sistem.py, plus symbols from simbol_sistem.py. Nothing is taken from another font.
# FINAL is the locked design (23 Dec 2026). scripts/export_ufo.py turns it into UFO masters.
import os, math, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("ks", os.path.join(HERE, "konsep_sistem.py"))
ks = importlib.util.module_from_spec(sp); sp.loader.exec_module(ks)

CAP, ASC, OV, DESC = ks.CAP, ks.ASC, ks.OV, ks.DESC
F, S, diag, dring, dshape = ks.F, ks.S, ks.diag, ks.dring, ks.dshape
REGULAR, BOLD = 92, 136   # master stems (Regular raised from 84 to 92 in the legibility pass, 23 Dec 2026)

base_glyph = ks.glyph
_sp = importlib.util.spec_from_file_location("simbol", os.path.join(HERE, "simbol_sistem.py"))
sym = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(sym)
sym.install(ks)
_sp = importlib.util.spec_from_file_location("aksen", os.path.join(HERE, "aksen_sistem.py"))
aks = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(aks)
aks.install(ks)


def long_j(s, P):
    # same as the base j, but the tail runs further left than the advance (it tucks under the letter before)
    P = {**ks.DEFAULTS, **P}
    W = ks.width("j", s, P)
    h = ks.hstroke(s, P)
    x = W - s / 2
    tail, ys = ks.corner_tail(0, s, s + P.get("jtail", P["dtail"]), s, h, P.get("tsoft", 1.0))
    return W, [S(f"M{x},{P['xh']} V{DESC + ys}", s), F(tail, xf=f"translate({W},{DESC}) scale(-1,1)"),
               ks.dot(x, P["xh"] + 110, s, P)]


def kbuild(W, H, s, w, yj, frac, stem_h):
    # arm from the top right down into the stem (meets the stem's right edge at about yj);
    # leg branches off the arm's centre line at frac of the way from the stem and lands on the baseline
    ax, ay = W - w / 2, H
    m = (ay - yj) / (ax - s)
    x0 = s * 0.25
    y0 = yj - m * (s - x0)
    arm = F(f"M{ax - w/2},{ay} L{ax + w/2},{ay} L{x0 + w/2},{y0} L{x0 - w/2},{y0} Z",
            clip=f"M0,-300 H{W + 300} V{H + 300} H0 Z")
    lx = s + (ax - s) * frac
    ly = yj + m * (lx - s)
    leg = F(f"M{lx - w/2},{ly} L{lx + w/2},{ly} L{W},0 L{W - w},0 Z")
    return [S(f"M{s/2},0 V{stem_h}", s), arm, leg]


def cross_cut(ex, ey, c2x, c2y, t, side):
    # (ex, ey) is the outer end of a curve that arrives from control point (c2x, c2y).
    # returns the inner end so the cut runs straight across the stroke (width t), on the given side (+1 right, -1 left)
    dx, dy = ex - c2x, ey - c2y
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    nx, ny = -dy, dx
    if nx * side < 0: nx, ny = -nx, -ny
    return ex + nx * t, ey + ny * t, dx, dy


def khas_glyph(ch, s, P):
    P = {**ks.DEFAULTS, **P}
    if P.get("sym") and ch in sym.CHARS:
        return sym.glyph(ch, s, P, ks)
    if ch in aks.CHARS:
        return aks.glyph(ch, s, P, ks)
    XH, k = P["xh"], P["k"]
    W = ks.width(ch, s, P)
    h = ks.hstroke(s, P)
    L = s / 2
    w = s * 1.05

    if ch == "R" and P.get("sr"):
        j = CAP * 0.44
        x0, x1 = s - 2, W - s * 0.15
        stem = S(f"M{L},0 V{CAP}", s)
        bowl = F(dring(x0, x1, j - h/2, CAP, s, h, k))
        xa = x0 + (x1 - x0) * 0.32
        leg = F(diag(xa, W - w/2, j, 0, w))
        v = P["sr"]
        if v == 1:   # open bowl: lower bar stops short of the stem
            xg = s + max(s * 0.9, 72)
            bowl["clip"] = f"M-300,-300 H{x0 - 5} V{j + h/2 + 2} H{xg} V-300 H{W + 300} V{CAP + 300} H-300 Z"
            xa = x0 + (x1 - x0) * 0.42
            # the leg starts at the bar's cut end, so its top corner never sticks out into the opening (Bold)
            leg = F(diag(xa, W - w/2, j, 0, w), clip=f"M{xg},-300 H{W + 300} V{CAP} H{xg} Z")
        elif v == 2:  # curved leg that turns upright and lands flat on the baseline
            xs = x0 + (x1 - x0) * 0.40
            xe = W - s * 0.5
            leg = S(f"M{xs},{j} C{xs + (xe - xs) * 0.7},{j * 0.92} {xe},{j * 0.55} {xe},{j * 0.25} V0", s * 0.95)
        elif v == 3:  # detached leg: a small gap under the bowl
            yt = j - h/2 - s * 0.45
            xt = xa + (W - w/2 - xa) * (j - yt) / j
            leg = F(diag(xt, W - w/2, yt, 0, w))
        elif v == 4:  # squared bowl
            rx = (x1 - x0) * 0.28
            ks2 = 0.78
            y0 = j - h/2
            bowl = F(dshape(x0, x1, y0, CAP, rx, "left", ks2) + " " +
                     dshape(x0, x1 - s, y0 + h, CAP - h, max(rx - s * 0.6, 10), "left", ks2))
        return W, [stem, bowl, leg]

    if ch == "t" and P.get("st"):
        xc = W * 0.42
        top = XH + 170
        tail_d, ys = ks.corner_tail(xc - s/2, xc + s/2, W, s, h)
        stem = S(f"M{xc},{top} V{ys}", s)
        tail = F(tail_d)
        bar = S(f"M0,{XH - h/2} H{W*0.9}", h)
        v = P["st"]
        if v == 1:   # top cut on a slope, rising to the right
            stem = S(f"M{xc},{top + 5} V{ys}", s,
                     clip=f"M-300,-300 H{W + 300} V{top} L{xc + s/2},{top} L{xc - s/2},{top - 70} H-300 Z")
            return W, [stem, tail, bar]
        if v == 2:   # square corner instead of a curved tail
            return W, [S(f"M{xc},{top} V0", s), S(f"M{xc - s/2},{h/2} H{W}", h), bar]
        if v == 3:   # crossbar on the right side only; the glyph starts at the stem, so no empty space on the left
            inset = xc - s / 2
            W2 = W - inset
            tail_d, ys = ks.corner_tail(0, s, W2, s, h)
            arm = W2 - W*0.05 - s                      # right side of the crossbar
            stub = min(s * 0.45, arm * 0.5)
            shift = f"translate({stub},0)"
            return W2 + stub, [S(f"M{s/2},{top} V{ys}", s, xf=shift), F(tail_d, xf=shift),
                               S(f"M0,{XH - h/2} H{stub + W2 - W*0.05}", h)]
        if v == 4:   # wedge: the top ramps down into the crossbar's left end
            xl = (xc - s / 2) * 0.12
            return W, [stem, tail, bar, F(f"M{xl},{XH - 1} L{xc - s/2 + 1},{top} L{xc - s/2 + 1},{XH - 1} Z")]

    if ch == "e" and P.get("se"):
        W = W * 1.04
        he, hb = h * 0.85, h * 0.75
        yb = XH * 0.50
        rng = ks.ring(W/2, XH/2, W/2, XH/2 + OV, s, he, k)
        v = P["se"]
        if v == 1:   # crossbar rising to the right
            ylo, yhi = yb - 32, yb + 38
            return W, [F(rng, clip=ks.notch(W, W*0.52, XH*0.21, yhi - hb/2 - 4, XH)),
                       S(f"M{s*0.6},{ylo} L{W - s*0.5},{yhi}", hb)]
        bar = S(f"M{s*0.6},{yb} H{W - s*0.5}", hb)
        if v == 2:   # angled terminal cut
            return W, [F(rng, clip=ks.notch_angled(W, W*0.52, XH*0.21, yb - hb/2, XH)), bar]
        if v == 3 and P.get("eterm") == "flat":
            # like the l tail: the bowl's bottom carries on as a straight run and ends in an upright cut
            cyr = XH / 2
            xend_e = W * P.get("eflat", 0.92)
            keep = f"M-300,-300 H{W/2} V{yb - hb/2} H{W + 300} V{XH + 300} H-300 Z"
            run = F(f"M{W/2 - 1},{-OV} H{xend_e} V{-OV + he} H{W/2 - 1} Z")
            return W, [F(rng, clip=keep), run, bar]
        if v == 3 and P.get("eterm") == "cross":
            # lower tail runs further round and is cut across the stroke, along a line from the bowl's centre
            th = math.radians(P.get("eang", -30))
            cx0, cy0 = W / 2, yb - hb / 2
            fx, fy = cx0 + 900 * math.cos(th), cy0 + 900 * math.sin(th)
            clip = (f"M{cx0},{cy0} L{fx},{fy} L{W + 900},-900 L-900,-900 L-900,{XH + 900} "
                    f"L{W + 900},{XH + 900} L{W + 900},{cy0} Z")
            return W, [F(rng, clip=clip), bar]
        if v == 3:   # upright terminal: the bowl ends in a vertical cut
            xcut = W * P.get("ecut", 0.70)   # where the lower terminal ends; larger = longer tail
            if xcut <= W * 0.70:
                clip = f"M-300,-300 H{xcut} V{yb - hb/2} H{W + 300} V{XH + 300} H-300 Z"
            else:
                # longer tail: still cut upright at xcut, but trimmed flat on top at XH*0.21 so the
                # opening above it stays as tall as in the other e variants
                yap = XH * 0.21
                clip = f"M-300,-300 H{xcut} V{yap} H{W*0.52} V{yb - hb/2} H{W + 300} V{XH + 300} H-300 Z"
            return W, [F(rng, clip=clip), bar]
        if v == 4:   # crossbar sticks out past the bowl
            ext = s * 0.38
            return W + ext, [F(rng, clip=ks.notch(W, W*0.52, XH*0.21, yb - hb/2, XH)),
                             S(f"M{s*0.6},{yb} H{W + ext}", hb)]

    if ch == "c" and P.get("ccut") == "upright":
        # both terminals cut upright at the same x, like the f hook end (Farhan)
        Wr = W * 1.12                              # a slightly wider bowl, so the cut c keeps about its old width
        xcut = min(Wr * P.get("cx", 0.74), Wr - s - 12)   # the cut must pass through the counter in Bold too
        return xcut, [F(ks.ring(Wr/2, XH/2, Wr/2, XH/2 + OV, s, h, k), clip=f"M-300,-300 H{xcut} V{XH + 300} H-300 Z")]

    if ch == "r" and P.get("rterm") == "upright":
        # arm runs right and ends in an upright cut, like the f hook end (Farhan)
        top, xe = XH + OV, W
        mid = (s + xe) / 2
        ro = xe - mid
        yo = top - ro * 0.30                       # outer end
        yi = yo - h * 1.05                         # inner end, straight below: the cut is upright
        f = (f"M{s*0.4},{top - ro*0.85} C{s*0.4 + ro*0.25},{top} {mid - ro*k},{top} {mid},{top} "
             f"C{mid + ro*0.58},{top} {xe},{top - ro*0.10} {xe},{yo} L{xe},{yi} "
             f"C{xe - ro*0.10},{top - h - ro*0.02} {mid + ro*0.35},{top - h} {mid},{top - h} "
             f"C{mid - ro*0.8},{top - h} {s},{top - h - ro*0.45} {s},{top - h - ro*0.9} Z")
        return W, [S(f"M{L},0 V{XH}", s), F(f)]

    if ch == "r" and P.get("rterm") == "cut":
        # arm droops a little and ends in a slanted cut, the same kind of end as the g tail
        top, xe = XH + OV, W
        mid = (s + xe) / 2
        ro = xe - mid
        yo = top - ro * 0.28                       # outer end, on the right
        xi, yi = xe - h * 0.75, top - h - ro * 0.06   # inner end, lower and to the left: a slanted cut
        aj = P.get("archjoin")
        if aj:   # shoulder branches off the stem lower down, like n (Farhan, 23 Dec)
            jo = aj[0]
            nk = P.get("rneck", aj[2] if len(aj) > 2 else 1.0)   # r takes a fuller neck than n (Farhan)
            xj, yso = s - 1, top - XH * jo
            c1x, c1y, c2x = xj + ro*0.08, yso + (top - yso)*0.62, mid - ro*k*1.05
            dv = nk * h * 1.7
            rnd = aj[3] if len(aj) > 3 else None
            P0, P1, P2, P3 = (xj, yso), (c1x, c1y), (c2x, top), (mid, top)
            pre = f"M{xj},{yso} "
            if rnd:   # round shoulder like n: outer top is a circle arc reached by a short tangent line
                ta = ks.tangent_up(xj, yso, mid, top - ro, ro)
                pts = ks.arc_pts(mid, top - ro, ro, ta, 90)
                P0 = (mid + ro*math.cos(math.radians(ta)), top - ro + ro*math.sin(math.radians(ta)))
                P1, P2, P3 = pts[0]
                pre = f"M{xj},{yso} L{P0[0]:.2f},{P0[1]:.2f} "
            ostart = pre + f"C{P1[0]},{P1[1]} {P2[0]},{P2[1]} {P3[0]},{P3[1]} "
            # fill most of the white notch between the stem top and the flag (Farhan, 23 Dec: Regular only), so the
            # joint reads denser; the outer edge now leaves the stem higher in a rounded turn and joins the old curve,
            # a short notch stays under the stem top so its corner still shows. rfill = depth of the notch that
            # remains, as a share of x-height; it fades back to the full notch towards Bold
            rf = P.get("rfill")
            wt = max(0.0, min(1.0, (136 - s) / 44))
            if rf and wt > 0:
                ystop = yso + (top - XH * rf - yso) * wt
                # the neck keeps the same share of h in every weight as in Bold; lower down it tore open in SemiBold
                ystop = max(ystop, top - h - (ro - s / 2) * (rnd or 1) + h * 0.43)
                def bz(t):
                    u = 1 - t
                    return tuple(u**3*a0 + 3*u*u*t*a1 + 3*u*t*t*a2 + t**3*a3 for a0, a1, a2, a3 in zip(P0, P1, P2, P3))
                def split(t):
                    lerp = lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                    a1, a2, a3 = lerp(P0, P1), lerp(P1, P2), lerp(P2, P3)
                    b1, b2 = lerp(a1, a2), lerp(a2, a3)
                    return lerp(b1, b2), b1, b2, a3
                # join where the chord from the stem lies between the start direction (75 degrees, leaning right)
                # and the curve's own direction, so the new edge turns one way only (no bump)
                t = 0.02
                while t < 0.95:
                    B, b1, b2, a3 = split(t)
                    tang = math.degrees(math.atan2(b2[1] - b1[1], b2[0] - b1[0]))
                    chord = math.degrees(math.atan2(B[1] - ystop, B[0] - xj))
                    if B[1] > ystop and tang + 6 < chord < 72:
                        break
                    t += 0.005
                tx, ty = b2[0] - b1[0], b2[1] - b1[1]
                tl = (tx*tx + ty*ty) ** 0.5 or 1
                dist = ((B[0] - xj)**2 + (B[1] - ystop)**2) ** 0.5
                k1, k2 = dist * 0.42, dist * 0.42
                ostart = (f"M{xj},{yso} L{xj},{ystop} C{xj + k1*math.cos(math.radians(75))},{ystop + k1*math.sin(math.radians(75))} "
                          f"{B[0] - tx/tl*k2},{B[1] - ty/tl*k2} {B[0]},{B[1]} "
                          f"C{b2[0]},{b2[1]} {a3[0]},{a3[1]} {mid},{top} ")
            if rnd:   # counter top: the left half of n's half circle (half width ro - s/2), into the stem upright
                r2 = ro - s / 2
                cx, cy = xj + r2, top - h - r2 * rnd
                inner = " ".join(f"C{c0[0]:.2f},{cy + (c0[1] - cy)*rnd:.2f} {c1[0]:.2f},{cy + (c1[1] - cy)*rnd:.2f} "
                                 f"{q[0]:.2f},{cy + (q[1] - cy)*rnd:.2f}" for c0, c1, q in ks.arc_pts(cx, cy, r2, 90, 180))
                f = (ostart +
                     f"C{mid + ro*0.58},{top} {xe - ro*0.04},{top - ro*0.08} {xe},{yo} L{xi},{yi} "
                     f"C{xi - (xi - cx)*0.3},{top - h + 2} {cx + (xi - cx)*0.35},{top - h} {cx},{top - h} "
                     f"{inner} L{xj},{min(cy, yso) - 1:.2f} Z")
                return W, [S(f"M{L},0 V{XH}", s), F(f)]
            f = (ostart +
                 f"C{mid + ro*0.58},{top} {xe - ro*0.04},{top - ro*0.08} {xe},{yo} L{xi},{yi} "
                 f"C{xi - ro*0.18},{top - h + 2} {mid + ro*0.30},{top - h} {mid},{top - h} "
                 f"C{c2x + h*0.35},{top - h} {c1x + h*0.15},{c1y - dv*0.85} {xj},{yso - dv} Z")
            return W, [S(f"M{L},0 V{XH}", s), F(f)]
        f = (f"M{s*0.4},{top - ro*0.85} C{s*0.4 + ro*0.25},{top} {mid - ro*k},{top} {mid},{top} "
             f"C{mid + ro*0.58},{top} {xe - ro*0.04},{top - ro*0.08} {xe},{yo} L{xi},{yi} "
             f"C{xi - ro*0.18},{top - h + 2} {mid + ro*0.30},{top - h} {mid},{top - h} "
             f"C{mid - ro*0.8},{top - h} {s},{top - h - ro*0.45} {s},{top - h - ro*0.9} Z")
        return W, [S(f"M{L},0 V{XH}", s), F(f)]

    if ch == "k" and P.get("sk"):
        stem = S(f"M{L},0 V{ASC}", s)
        ax, ay = W - w/2, XH
        bx, by = s + w*0.25, XH * 0.30
        v = P["sk"]
        if v == 4:   # arm runs into the stem, leg starts from the arm
            return W, kbuild(W, XH, s, w, XH * 0.34, 0.40, ASC)
        if v == 1:   # arm and leg meet on the stem
            return W, [stem, F(diag(W - w/2, s + w*0.3, XH, XH*0.38, w)), F(diag(s + w*0.3, W - w/2, XH*0.42, 0, w))]
        if v == 2:   # curved leg that turns upright and lands flat, same idea as SR2
            xs = s + (W - s) * 0.38
            ys = by + (ay - by) * (xs - bx) / (ax - bx)
            xe = W - s * 0.5
            leg = S(f"M{xs},{ys} C{xs + (xe - xs) * 0.7},{ys * 0.92} {xe},{ys * 0.55} {xe},{ys * 0.25} V0", s * 0.95)
            return W, [stem, F(diag(ax, bx, ay, by, w)), leg]
        if v == 3:   # arm stops short of the stem
            t = 0.80
            ex, ey = ax + (bx - ax) * t, ay + (by - ay) * t
            return W, [stem, F(diag(ax, ex, ay, ey, w)), F(diag(s + (W - s)*0.36, W - w/2, XH*0.50, 0, w))]

    if ch == "f" and P.get("sf"):
        v = P["sf"]
        if v == 3:
            W = W * 0.82
        xc = W * 0.40
        bar = S(f"M0,{XH - h/2} H{W*0.9}", h)
        if P.get("fbar") == "right":
            # crossbar on the right side only, same rule as t (ST3): the glyph starts at the stem
            W0 = W
            W = W - (xc - s / 2)
            xc = s / 2
            bar = S(f"M0,{XH - h/2} H{W - W0*0.05}", h)
        fx = P.get("fhook", 0)                    # longer hook (Farhan): it reaches this much past the old end
        xe = W + fx
        hook_d, ys = ks.corner_tail(xc - s/2, xc + s/2, xe, s, h)
        stem = S(f"M{xc},0 V{ASC - ys}", s)
        hook = F(hook_d, xf=f"translate(0,{ASC}) scale(1,-1)")
        if v == 1 and P.get("fcut") == "upright":
            # same length as the angled cut had at its middle, but the end is cut upright (Farhan)
            xe2 = xe - 0.45 * h
            hook_d, ys = ks.corner_tail(xc - s/2, xc + s/2, xe2, s, h)
            stub = 0
            if P.get("fbar") == "right":              # the same short left crossbar as t
                stub = min(s * 0.45, (W - W0 * 0.05 - s) * 0.5)
                bar = S(f"M0,{XH - h/2} H{stub + W - W0*0.05}", h)
                stem = S(f"M{stub + xc},0 V{ASC - ys}", s)
            hook = F(hook_d, xf=f"translate({stub},{ASC}) scale(1,-1)")
            return W + fx * 0.8 + stub, [stem, hook, bar]
        if v == 1:   # hook ends in an angled cut
            # clip is in the hook's own (unflipped) space: there the hook's thin end sits at y 0..h
            hook["clip"] = (f"M-300,-300 H{xe - 0.9*(h + 300)} "
                            f"L{xe + 0.9*(ASC + 300 - h)},{ASC + 300} H-300 Z")
            return W + fx * 0.8, [stem, hook, bar]   # most of the extra length adds width, so fi does not touch
        if v == 2:   # square corner at the top
            return W, [S(f"M{xc},0 V{ASC - h}", s), S(f"M{xc - s/2},{ASC - h/2} H{W}", h), bar]
        if v == 3:   # short hook, narrower f
            return W, [stem, hook, bar]

    if ch == "a" and P.get("a") == "double" and P.get("abowl") == "arch":
        # two-storey a: a round arch over a straight stem, the terminal cut
        # across the stroke, and a bowl with a nearly straight top that leaves the stem and rounds down.
        top = XH + OV
        xs = W - s                                    # stem's left edge
        mid = W * 0.50
        ro, ri = W - mid, xs - mid
        ryo = XH * 0.30
        ryi = ryo - h * 0.4
        # terminal: outer point on the left, inner point a little higher, so the cut is roughly across the stroke
        tx, ty = W * 0.04, XH * 0.68
        c2x, c2y = tx + XH * 0.02, ty + XH * 0.20
        tix, tiy, dx, dy = cross_cut(tx, ty, c2x, c2y, s * 1.0, +1)
        Lb = (top - h - tiy) * 0.65
        if P.get("ahook") == "corner":
            # hook built like the l / j tail turned upside down: stem on the right, rounded corner at the top,
            # then a straight run to the left that ends in an upright cut
            xend_l = W * 0.06
            # A (FINAL): corner as soft as the g, j, y tails; B: asoft=1.0, corner exactly like l
            tail, ys = ks.corner_tail(0, s, W - xend_l, s, h, P.get("asoft", P.get("tsoft", 1.0)))
            if P.get("acurl"):
                # like the g tail turned over: two equally soft corners, the left one set in from the edge,
                # ending in a short rounded tuft that points down and is cut flat. One outline, no joins.
                r0 = s * 0.75 + 55
                soft = P.get("asoft", P.get("tsoft", 1.0))
                x0 = W * P.get("ainset", 0.08)
                sl = s * 0.88
                rr = rl = r0 * soft
                rl = min(rl, top - XH * 0.56 - h * 0.6)   # the tuft ends above the bowl, never touching it
                if rr + rl > W - x0 - 10:                 # narrow a (Bold): the right corner gives way
                    rr = W - x0 - 10 - rl
                ria = rl * (0.45 + 0.30 * (rl / r0 - 1))
                ria = min(ria, ((W - s) - (x0 + sl)) / 2 - 2)  # inner corners must not overlap either
                kk = 0.5523
                ybot = min(top - rl, max(top - rl - P["acurl"], XH * 0.56 + h * 0.5))   # stays clear of the bowl
                ria = min(ria, top - h - ybot)            # inner corner fits inside the short tuft
                hook_d = (f"M{W},0 V{top - rr} C{W},{top - rr*(1-kk)} {W - rr*(1-kk)},{top} {W - rr},{top} "
                          f"H{x0 + rl} C{x0 + rl*(1-kk)},{top} {x0},{top - rl*(1-kk)} {x0},{top - rl} "
                          f"V{ybot} H{x0 + sl} V{top - h - ria} C{x0 + sl},{top - h - ria*(1-kk)} {x0 + sl + ria*(1-kk)},{top - h} "
                          f"{x0 + sl + ria},{top - h} H{W - s - ria} C{W - s - ria*(1-kk)},{top - h} {W - s},{top - h - ria*(1-kk)} "
                          f"{W - s},{top - h - ria} V0 Z")
                # the tuft only hangs a little below the top stroke (Farhan): cut it flat at ycut
                # the cut runs across the stroke, along the corner's radius, so the end follows the curve
                # like the end of the g tail (Farhan); it drops about h + 0.35 * stem below the top
                drop = min(h + s * P.get("atuft", 0.35), rl * 0.55)   # stays on the curve, so the cut stays slanted
                cxc, cyc = x0 + rl, top - rl
                phi = math.pi - math.asin(max(0.0, min(1.0, 1 - drop / rl)))
                ux, uy = math.cos(phi), math.sin(phi)
                L = 3000
                tuft_clip = (f"M{cxc},{-L} H{W + L} V{top + L} H{-L} "
                             f"L{cxc + ux * L},{cyc + uy * L} L{cxc},{cyc} Z")
                hookparts = [F(hook_d, clip=tuft_clip)]
            else:
                hookparts = [S(f"M{W - s/2},0 V{top - ys + 2}", s),
                             F(tail, xf=f"translate({W},{top}) scale(-1,-1)")]
        hook = (f"M{W},0 L{W},{top - ryo} C{W},{top - ryo + ryo*k} {mid + ro*k},{top} {mid},{top} "
                f"C{mid - (mid - tx)*0.60},{top} {c2x},{c2y} {tx},{ty} L{tix},{tiy} "
                f"C{tix - dx*Lb},{tiy - dy*Lb} {mid - (mid - tix)*0.55},{top - h} {mid},{top - h} "
                f"C{mid + ri*k},{top - h} {xs},{top - h - ryi + ryi*k} {xs},{top - h - ryi} L{xs},0 Z")
        # bowl: outer and inner outlines, both end inside the stem
        bt = XH * 0.56                                 # top of the bowl
        hb = h * 0.85
        xl = W * 0.02
        cyo = bt / 2 - OV / 2
        bx = W * 0.42                                  # where the straight top starts to curve
        yj = XH * 0.16                                 # where the bottom curve meets the stem
        def bowl(x0, y0, y1, xr, xb, yjn):
            cy = (y0 + y1) / 2
            ry = (y1 - y0) / 2
            return (f"M{xr},{y1} H{xb} C{xb - (xb - x0)*0.62},{y1} {x0},{cy + ry*0.62} {x0},{cy} "
                    f"C{x0},{cy - ry*0.60} {xb - (xb - x0)*0.60},{y0} {xb},{y0} "
                    f"C{xb + (xr - xb)*0.55},{y0} {xr},{y0 + (yjn - y0)*0.35} {xr},{yjn} Z")
        outer = bowl(xl, -OV, bt, xs + 2, bx, yj)
        inner = bowl(xl + s, -OV + hb, bt - hb, xs + 1, bx + s * 0.15, yj + hb * 1.1)
        if P.get("ahook") == "corner":
            return W, hookparts + [F(outer + " " + inner)]
        return W, [F(hook), F(outer + " " + inner)]

    if ch == "j" and P.get("jlong") and not P.get("sd"):
        return long_j(s, P)

    if ch == "g" and P.get("gtail") == "round":
        # option B for Farhan: round tail, ending in a cut across the stroke
        R = W - s / 2
        xs = W - s
        cxm = W * 0.50
        yc = DESC + W * 0.42
        xo, yo = -W * 0.02, DESC + W * 0.34
        c2x_, c2y_ = xo, DESC + (yo - DESC) * 0.35
        xi, yi, _, _ = cross_cut(xo, yo, xo + 1, yo - 60, s * 0.95, +1)
        top = yc + 20
        tail = (f"M{W},{top} V{yc} C{W},{yc - (yc - DESC)*k} {cxm + (W - cxm)*k},{DESC} {cxm},{DESC} "
                f"C{cxm - (cxm - xo)*0.62},{DESC} {xo},{DESC + (yo - DESC)*0.35} {xo},{yo} L{xi},{yi} "
                f"C{xi},{DESC + h + (yi - DESC - h)*0.25} {cxm - (cxm - xi)*0.50},{DESC + h} {cxm},{DESC + h} "
                f"C{cxm + (xs - cxm)*k},{DESC + h} {xs},{yc - (yc - DESC - h)*k} {xs},{yc} V{top} Z")
        return W, [F(ks.bowlring(0, R, -OV, XH + OV, s, h, k)), S(f"M{R},{XH} V{top - 10}", s), F(tail)]

    if ch == "g" and P.get("gtail") == "j":
        # descender tail drawn exactly like j: same corner, radius, length and upright cut
        R = W - s / 2
        tail, ys = ks.corner_tail(0, s, s + P.get("dtail", 110), s, h, P.get("tsoft", 1.0))
        return W, [F(ks.bowlring(0, R, -OV, XH + OV, s, h, k)), S(f"M{R},{XH} V{DESC + ys}", s),
                   F(tail, xf=f"translate({W},{DESC}) scale(-1,1)")]

    if ch == "y" and P.get("ytail") == "j":
        # right arm runs down as a diagonal, then bends into a j-style tail on the descender line.
        # drawn as one stroke whose width matches the diagonal's thickness across the stroke
        xtop = W - w / 2
        xj = W * 0.52
        dxdy = (xj - xtop) / XH                       # x moves this much per unit of y going down
        xc = lambda y: xtop + dxdy * (XH - y)
        wp = w / (1 + dxdy * dxdy) ** 0.5             # diagonal thickness measured across the stroke
        r = (s * 0.75 + 55) * P.get("tsoft", 1.0)     # same corner size as the j tail
        yt = DESC + wp / 2                            # tail centre line, so its bottom sits on the descender
        y1 = DESC + r
        a = y1 - yt
        p3 = xc(y1) + dxdy * a - a * 0.30
        xe = p3 - (s + P.get("dtail", 110) - r)       # same straight run as the j tail
        tail = S(f"M{xc(XH + 60)},{XH + 60} L{xc(y1)},{y1} "
                 f"C{xc(y1) + dxdy * a * 0.55},{y1 - a * 0.55} {p3 + a * 0.35},{yt} {p3},{yt} H{xe}", wp,
                 clip=f"M-300,-300 H{W + 300} V{XH} H-300 Z")
        return W, [F(ks.diag(w / 2, xj, XH, 0, w)), tail]

    if ch == "7" and P.get("digits") == "v2":
        # straight diagonal that starts flush with the bar's right end, like the reference's 7
        xb = W * 0.30 + w / 2                      # the diagonal's right edge runs from (W, CAP) to (xb, 0)
        xe = W + (W - xb) * 300 / CAP
        bar_clip = f"M-300,-300 L{xb - (W - xb) * 300 / CAP},-300 L{xe},{CAP + 300} L-300,{CAP + 300} Z"
        return W, [S(f"M{W*0.04},{CAP - h/2} H{W}", h, clip=bar_clip), F(diag(W - w/2, W * 0.30, CAP, 0, w))]

    if ch in "123569" and P.get("digits") == "v2":
        sw = (s + h) / 2
        if ch == "1":
            # shorter flag, close to horizontal
            x = W * 0.58
            # one outline: the flag's top edge starts at the stem's top, so no ledge is left on the stem
            xl, xr, run = x - s/2, x + s/2, W * 0.36 - s/2
            n = math.hypot(1, 0.30)
            ux, uy = -1 / n, -0.30 / n
            tx, ty = xl + ux * run * n, CAP + uy * run * n
            bx, by = tx - uy * h, ty + ux * h
            return W, [F(f"M{xr},{CAP} H{xl} L{tx},{ty} L{bx},{by} L{xl},{by + (xl - bx) * 0.30} V0 H{xr} Z")]
        if ch == "2":
            # short round top, then one straight diagonal down to the base
            xl, xr = sw / 2 + W * 0.04, W - sw / 2 - W * 0.04
            yt = CAP + OV - sw / 2
            mid, ww = (xl + xr) / 2, xr - xl
            px, py = xr - ww * 0.12, CAP * 0.50           # where the curve hands over to the straight line
            ey = h * 0.5

            def miss(ex):                                  # distance of (0, h) from the line, minus half the stroke
                return abs((0 - px) * (ey - py) - (h - py) * (ex - px)) / math.hypot(ex - px, ey - py) - sw / 2
            lo, hi = -sw, sw * 2
            for _ in range(40):
                ex = (lo + hi) / 2
                lo, hi = (ex, hi) if (miss(ex) > 0) == (miss(lo) > 0) else (lo, ex)
            dx, dy = ex - px, ey - py
            n = (dx * dx + dy * dy) ** 0.5
            c2x, c2y = px - dx / n * 70, py - dy / n * 70  # tangent matches the straight line, so no kink
            base = f"M0,0 H{W + 300} V{CAP + 300} H0 Z"      # also trims the diagonal's corner at the left edge
            y0 = CAP * 0.70
            q = 0.5523                                    # quarter-circle handles for a round top
            return W, [S(f"M{xl},{y0} C{xl},{y0 + (yt - y0)*q} {mid - (mid - xl)*q},{yt} {mid},{yt} "
                         f"C{mid + (xr - mid)*q},{yt} {xr},{y0 + (yt - y0)*q} {xr},{y0} "
                         f"C{xr},{CAP*0.62} {c2x},{c2y} {px},{py} L{ex},{ey}", sw, clip=base),
                       S(f"M0,{h/2} H{W}", h)]
        # 3, 5, 6 and 9:
        # round lower bowls on 3 and 5 with an angled lower-left cut; 6 and 9 a round bowl with a straight stroke.
        R = CAP * 0.32
        cx = W / 2
        q = 0.5523
        if ch in "35":
            cyb = R - OV
            ang = math.radians(215)
            qx, qy = cx + R * 1.4 * math.cos(ang), cyb + R * 1.4 * math.sin(ang)   # terminal cut runs out through here
            if ch == "3":
                xtop = cx - R * 0.15
            else:
                xs_bot = cx - R * 0.55                    # 5: stem centre at the bottom
                xtop = xs_bot + s / 2 - 4                 # the bowl starts at the stem's right edge
            keep = (f"M-300,-300 H{W + 300} V{CAP + 300} H{xtop} V{cyb} L{qx},{qy} "
                    f"L-300,{qy - (qx + 300) * 0.0} Z")
            bowl = F(ks.ring(cx, cyb, R, R + OV, s, h, q), clip=keep)
            ytop = cyb + (R + OV) * math.sqrt(max(0.0, 1 - ((xtop - cx) / R) ** 2))    # top of the bowl at xtop
            if ch == "3":
                xr = W * 0.86
                bar = S(f"M{W*0.10},{CAP - h/2} H{xr}", h)
                # one straight diagonal whose inner edge lands on the top of the lower counter, so no horn is left there
                yin = cyb + R + OV - h
                xtr = xr + sw * 0.62
                xtl = xtr - sw * 1.1
                m = (xtl - cx) / (CAP - yin)              # run per unit of height
                diagp = F(f"M{xtl},{CAP} H{xtr} L{cx + sw * 1.1},{yin} H{cx} Z")
                bowl = F(ks.ring(cx, cyb, R, R + OV, s, h, q),
                         clip=f"M{cx},-300 H{W + 300} V{CAP + 300} H{cx + (CAP + 300 - yin) * m} L{cx},{yin} "
                              f"V{cyb} L{qx},{qy} L-300,{qy} V-300 Z")
                return W, [bowl, bar, diagp]
            xs_top = xs_bot + W * 0.07                                   # stem leans, like the reference
            top = cyb + R + OV
            yj = top - h                                  # the stem ends flush with the underside of the bowl's top
            xl, xr = xs_bot - s/2, xs_bot + s/2
            stem = F(f"M{xs_top - s/2},{CAP} H{xs_top + s/2} L{xr},{yj} H{xl} Z")
            neck = F(f"M{xl},{yj} L{xr - 2},{top - h*0.3} C{xr + (cx - xr)*0.35},{top} {cx - (cx - xr)*0.3},{top} "
                     f"{cx},{top} V{yj} Z")
            bowl = F(ks.ring(cx, cyb, R, R + OV, s, h, q),
                     clip=f"M{cx},-300 H{W + 300} V{CAP + 300} H{cx} V{cyb} L{qx},{qy} L-300,{qy} V-300 Z")
            bar = S(f"M{xs_top - s/2},{CAP - h/2} H{W*0.90}", h)
            return W, [bowl, neck, stem, bar]
        # 6 (and 9 as 6 turned half a circle): round bowl, straight stroke leaving it as a tangent
        cy = R - OV
        rxc, ryc = R - s / 2, R + OV - h / 2               # centre line of the bowl
        tx, ty = W * 0.70, CAP + 40
        sy = rxc / ryc                                    # squash y so the centre line is a circle
        dx, dy = tx - cx, (ty - cy) * sy
        dist = math.hypot(dx, dy)
        phi = math.atan2(dy, dx) + math.acos(rxc / dist)  # tangent point on the left side
        px, py = cx + rxc * math.cos(phi), cy + rxc * math.sin(phi) / sy
        t = math.hypot(s * math.cos(phi), h * math.sin(phi))   # bowl thickness there
        ux, uy = px - tx, py - ty
        un = math.hypot(ux, uy); ux, uy = ux / un, uy / un
        nx, ny = -uy, ux                                  # normal; flip it so it points away from the bowl's centre
        if (px - cx) * nx + (py - cy) * ny < 0: nx, ny = -nx, -ny
        hw = t / 2
        # filled stroke: outer edge stops on the bowl's outside, inner edge runs on a little inside the bowl,
        # so neither a corner nor a notch shows at the join
        stroke = (f"M{tx + nx*hw},{ty + ny*hw} L{tx - nx*hw},{ty - ny*hw} "
                  f"L{px - nx*hw + ux*t*0.8},{py - ny*hw + uy*t*0.8} L{px + nx*hw},{py + ny*hw} Z")
        parts = [F(ks.ring(cx, cy, R, R + OV, s, h, q)),
                 F(stroke, clip=f"M-300,-300 H{W + 300} V{CAP} H-300 Z")]
        if ch == "9":
            parts = [dict(e, xf=f"rotate(180 {W/2} {CAP/2})") for e in parts]
        return W, parts

    if ch == "J" and P.get("jcap") == "corner":
        Wj = max(s + 150, (s * 0.75 + 55) * P.get("tsoft", 1.0) + 35)
        R = Wj - s / 2
        tail, ys = ks.corner_tail(0, s, Wj, s, h, P.get("tsoft", 1.0))
        return Wj, [S(f"M{R},{CAP} V{ys}", s), F(tail, xf=f"translate({Wj},0) scale(-1,1)")]

    if ch == "J" and P.get("jcap") == "short":
        # straight stem with a short hook: the curve takes only the bottom quarter, ending in a flat cut
        cy = W * 0.40
        R = W - s / 2
        return W, [S(f"M{R},{CAP} V{cy - 1}", s),
                   F(ks.ring(W/2, cy, W/2, cy + OV, s, h, k), clip=f"M-300,-300 H{W + 300} V{cy} H-300 Z")]

    if ch == "K" and P.get("kcap") == "arm":
        return W, kbuild(W, CAP, s, w, CAP * 0.32, 0.38, CAP)

    if ch == "K" and P.get("kcap") == "stem":   # arm and leg meet on the stem, like k in SK1
        stem = S(f"M{L},0 V{CAP}", s)
        return W, [stem, F(diag(W - w/2, s + w*0.3, CAP, CAP*0.38, w)), F(diag(s + w*0.3, W - w/2, CAP*0.42, 0, w))]

    if ch in "ij" and P.get("sd"):
        Wb, els = long_j(s, P) if (ch == "j" and P.get("jlong")) else base_glyph(ch, s, P)
        cx = (s / 2) if ch == "i" else (Wb - s / 2)
        y = XH + 110
        v = P["sd"]
        if v == 1:   # diamond
            r = s * 0.66
            cy = y + r
            d = f"M{cx},{cy + r} L{cx + r},{cy} L{cx},{cy - r} L{cx - r},{cy} Z"
        elif v == 2:  # tall bar
            d = f"M{cx - s/2},{y} H{cx + s/2} V{y + s*1.45} H{cx - s/2} Z"
        else:         # square with one corner cut
            c = s * 0.42
            d = f"M{cx - s/2},{y} H{cx + s/2} V{y + s - c} L{cx + s/2 - c},{y + s} H{cx - s/2} Z"
        return Wb, els[:-1] + [F(d)]

    return base_glyph(ch, s, P)


ks.glyph = khas_glyph   # text_svg looks the glyph function up in its module

# the final design, shared by every sheet that shows it. "side" overrides sidebearing factors for t and f,
# whose left side is now a plain stem.
FINAL = dict(ks.CONCEPTS["4"], sr=1, st=3, se=3, sk=4, sf=1, sd=None, dot="round", capi="plain", emid=0.74,
             fbar="right", fhook=55, fcut="upright", kcap="arm", sk4=True, rterm="cut", eterm="flat", ahook="corner", acurl=25, ainset=0.08, eang=-30, ecut=0.86, jcap="corner", a="double", aopen=True, abowl="arch", jlong=True, jtail=110, tsoft=1.6, gtail="j", ytail="j", dtail=260, sym=True, digits="v2", side={"t": (.5, .4), "f": (.5, .3),
                   # 24 Dec 2026 (Farhan: some pairs looked joined at text sizes): the flat-cut tips of diagonals and
                   # the r flag got more room, so tip-to-tip gaps stay near half of the n-n gap instead of a third
                   "v": (.45, .45), "w": (.45, .45), "x": (.45, .45), "y": (.45, .45), "k": (1, .45), "r": (1, .45),
                   # capitals (Farhan: "seperti APTV"): the T bar end and the flat tips of A V W X Y K L meet their
                   # neighbour at the same height, so they get a little more room than the lowercase
                   "A": (.6, .6), "V": (.6, .6), "W": (.6, .6), "X": (.6, .6), "Y": (.6, .6),
                   "K": (1, .6), "T": (.6, .6), "L": (1, .6), "J": (.8, 1)},
             xh=530, wf=0.93, archjoin=(0.42, 0.44, 1.0, 1.0), rneck=1.2, rfill=0.25)
