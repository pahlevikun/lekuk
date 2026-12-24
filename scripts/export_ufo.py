"""Export the Lekuk design (sources/design/lekuk_glyphs.py, FINAL) to UFO masters.

The design code draws each glyph as SVG-style elements: filled paths (even-odd), stroked paths
(butt caps), an optional clip and an optional transform. This script turns every element into an
outline with skia-pathops (stroke, clip, transform), unions them into clean contours and writes
sources/Lekuk-Regular.ufo and sources/Lekuk-Bold.ufo.

Usage: python3 scripts/export_ufo.py
"""
import importlib.util
import math
import os
import re
import unicodedata

import pathops
import ufoLib2
from fontTools.agl import UV2AGL
from fontTools.misc.transform import Transform
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGN = os.path.join(ROOT, "sources", "design")
SOURCES = os.path.join(ROOT, "sources")

_sp = importlib.util.spec_from_file_location("lekuk_glyphs", os.path.join(DESIGN, "lekuk_glyphs.py"))
lg = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(lg)
ks, sym, aks = lg.ks, lg.sym, lg.aks
_ak = importlib.util.spec_from_file_location("aksen", os.path.join(DESIGN, "aksen.py"))
ak = importlib.util.module_from_spec(_ak)
_ak.loader.exec_module(ak)
_kp = importlib.util.spec_from_file_location("kerning", os.path.join(DESIGN, "kerning.py"))
kern = importlib.util.module_from_spec(_kp)
_kp.loader.exec_module(kern)

FAMILY = "Lekuk"
VERSION = (1, 100)                # 1.1.0
REPO_URL = "https://github.com/pahlevikun/lekuk"
COPYRIGHT = f"Copyright 2026 The Lekuk Project Authors ({REPO_URL})"
WEIGHTS = [("Light", 62, 300), ("Regular", lg.REGULAR, 400), ("Medium", 106, 500), ("SemiBold", 121, 600),
           ("Bold", lg.BOLD, 700)]
SLANT = 10                        # degrees; the italics are slanted romans, not redrawn italic letterforms
CHARS = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
         + "".join(c for c in sym.CHARS if c not in "0123456789")
         + aks.CHARS)
SP = ks.SPACING_FINAL
UPM = 1000
ASCENDER, DESCENDER = 950, -250   # line height 1.2 em, typo = hhea (USE_TYPO_METRICS)
WIN_ASCENT, WIN_DESCENT = 1000, 300   # the same in every master, so stacked accents fit


def svg_transform(xf):
    """SVG transform list -> fontTools Transform (translate, scale, rotate with optional centre)."""
    t = Transform()
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", xf):
        v = [float(a) for a in re.split(r"[ ,]+", args.strip()) if a]
        if name == "translate":
            t = t.translate(v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            t = t.scale(v[0], v[1] if len(v) > 1 else v[0])
        elif name == "rotate":
            cx, cy = (v[1], v[2]) if len(v) == 3 else (0, 0)
            t = t.translate(cx, cy).rotate(v[0] * 3.141592653589793 / 180).translate(-cx, -cy)
        elif name == "matrix":
            t = t.transform(v)
        else:
            raise ValueError(f"unsupported transform {name}")
    return t


def parse(d, fill_type=pathops.FillType.WINDING):
    p = pathops.Path(fillType=fill_type)
    parse_path(d, p.getPen(allow_open_paths=True))
    return p


def element_path(el):
    if el["kind"] == "fill":
        p = parse(el["d"], pathops.FillType.EVEN_ODD)
        p.simplify(fix_winding=True, clockwise=False)
    else:
        p = parse(el["d"])
        p.stroke(el["w"], pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)   # SVG defaults
        p.simplify(fix_winding=True, clockwise=False)
    if el.get("clip"):
        p = pathops.op(p, parse(el["clip"]), pathops.PathOp.INTERSECTION, clockwise=False)
    if el.get("xf"):
        out = pathops.Path()
        p.draw(TransformPen(out.getPen(), svg_transform(el["xf"])))
        out.simplify(fix_winding=True, clockwise=False)
        p = out
    return p


def outline(elements):
    result = pathops.Path()
    for el in elements:
        result = pathops.op(result, element_path(el), pathops.PathOp.UNION, clockwise=False)
    return result


class CubicPen(BasePen):
    """Passes contours on, with skia's quadratic stroke offsets raised to exact cubics (one curve type per font)."""

    def __init__(self, out):
        super().__init__()
        self.out = out

    def _moveTo(self, p):
        self.out.moveTo(p)

    def _lineTo(self, p):
        self.out.lineTo(p)

    def _curveToOne(self, p1, p2, p3):
        self.out.curveTo(p1, p2, p3)

    def _closePath(self):
        self.out.closePath()


def glyph_name(ch):
    return UV2AGL.get(ord(ch)) or f"uni{ord(ch):04X}"


SIDE_EXTRA = {"Ø": (.6, .6), "ø": (.6, .6), "Đ": (.6, .6), "đ": (.6, .5), "Ħ": (.5, .5),
              "ħ": (.5, 1), "Ł": (.5, .3), "ł": (.5, .3), "Ŧ": (.3, .3), "ŧ": (.5, .4), "Ŀ": (1, .3), "ŀ": (1, .5),
              "·": (.8, .8)}


def sidebearings(ch, s):
    sb = SP["sb"][0] + s * SP["sb"][1]
    l, r = lg.FINAL.get("side", {}).get(ch, SIDE_EXTRA.get(ch, ks.SIDE.get(ch, (1, 1))))
    return sb * l, sb * r


# ---------- accents ----------
COMB = {0x0300: "grave", 0x0301: "acute", 0x0302: "circumflex", 0x0303: "tilde", 0x0304: "macron",
        0x0306: "breve", 0x0307: "dotaccent", 0x0308: "dieresis", 0x030A: "ring", 0x030B: "hungarumlaut",
        0x030C: "caron", 0x0312: "commaturnedabove", 0x0326: "commaaccent", 0x0327: "cedilla", 0x0328: "ogonek"}
MARK_UNI = {v: k for k, v in COMB.items()}
SPACING_MARKS = {"\u0060": "grave", "\u00b4": "acute", "\u02c6": "circumflex", "\u02dc": "tilde", "\u00af": "macron",
                 "\u02d8": "breve", "\u02d9": "dotaccent", "\u00a8": "dieresis", "\u02da": "ring",
                 "\u02dd": "hungarumlaut", "\u02c7": "caron", "\u00b8": "cedilla", "\u02db": "ogonek"}
# Latvian and Romanian letters drawn with a comma below (Unicode decomposes the Latvian ones with a cedilla)
COMMA_BELOW = set("ĢĶķĻļŅņŖŗģ")
CARON_VERTICAL = set("ďľťĽ")
ACCENT_RANGES = list(range(0xC0, 0x180)) + list(range(0x218, 0x21C)) + list(range(0x1E80, 0x1E86)) + [0x1EF2, 0x1EF3]


def mark_glyph_name(mark, case=False):
    return glyph_name(chr(MARK_UNI[mark])) + (".case" if case else "")


def decompose(cp):
    d = unicodedata.decomposition(chr(cp))
    if not d or d.startswith("<"):
        return [cp]
    out = []
    for x in d.split():
        out += decompose(int(x, 16))
    return out


def accented_chars():
    """char -> (base char, [mark names]) for every precomposed Latin letter that is an ASCII letter plus our marks."""
    out = {}
    for cp in ACCENT_RANGES:
        parts = decompose(cp)
        if len(parts) < 2 or not chr(parts[0]).isascii() or not all(p in COMB for p in parts[1:]):
            continue
        ch = chr(cp)
        marks = [COMB[p] for p in parts[1:]]
        if ch in COMMA_BELOW:
            marks = ["commaturnedabove" if ch == "ģ" else "commaaccent"]
        if ch in CARON_VERTICAL:
            marks = ["caronvertical"]
        out[ch] = (chr(parts[0]), marks)
    return out


ACCENTED = accented_chars()


def band_box(path, y0, y1):
    """horizontal extent of the ink between y0 and y1, or None."""
    box = pathops.Path()
    pen = box.getPen()
    pen.moveTo((-2000, y0)); pen.lineTo((4000, y0)); pen.lineTo((4000, y1)); pen.lineTo((-2000, y1)); pen.closePath()
    cut = pathops.op(path, box, pathops.PathOp.INTERSECTION)
    return cut.bounds if cut.bounds != (0, 0, 0, 0) else None   # an empty path reports (0, 0, 0, 0)


def anchors_for(ch, path, stem):
    """top, bottom and ogonek anchors in upright glyph units (before the sidebearing shift)."""
    xh, cap = lg.FINAL["xh"], ks.CAP
    H = xh if (ch.islower() or ch in "ıȷ") else cap
    out = {}
    if ch in "bdhkl":
        b = band_box(path, xh + 40, ks.ASC - 10)          # over the ascender stem (ĥ ĺ)
        out["top"] = ((b[0] + b[2]) / 2, ks.ASC)
    else:
        b = band_box(path, H * 0.5, H + ks.OV + 1)
        out["top"] = ((b[0] + b[2]) / 2, H)
    lo = band_box(path, H * 0.25, H * 0.55) if ch in "tlT" else band_box(path, -ks.OV - 1, H * 0.25)
    out["bottom"] = ((lo[0] + lo[2]) / 2, 0)
    foot = band_box(path, -ks.OV - 1, 40)
    out["ogonek"] = (foot[2] - stem * 0.5, 0)
    return out


def special_elements(ch, s):
    """letters made from a base letter plus a bar, slash or dot: (advance, elements)."""
    P = lg.FINAL
    xh, cap, asc = P["xh"], ks.CAP, ks.ASC
    h = ks.hstroke(s, P)
    t = h * 0.88
    F, S = ks.F, ks.S

    def shifted(els, dx):
        return [dict(e, xf=f"translate({dx},0) " + (e.get("xf") or "")) for e in els]

    def slash(x0, y0, x1, y1):
        # a straight stroke with upright cuts at both ends (flat terminals)
        ex = (x1 - x0) * 0.2
        ey = (y1 - y0) * 0.2
        return S(f"M{x0 - ex},{y0 - ey} L{x1 + ex},{y1 + ey}", t, clip=f"M{x0},-600 H{x1} V1600 H{x0} Z")

    if ch == "Đ":
        W, els = ks.glyph("D", s, P)
        dx = s * 0.85
        return W + dx, shifted(els, dx) + [S(f"M0,{cap * 0.47} H{dx + s + s * 0.85}", t)]
    if ch == "đ":
        W, els = ks.glyph("d", s, P)
        xr = W - s / 2
        y = (xh + asc) / 2 + 15
        return W + s * 0.85, els + [S(f"M{xr - s / 2 - s * 0.95},{y} H{xr + s / 2 + s * 0.85}", t)]
    if ch == "Ħ":
        W, els = ks.glyph("H", s, P)
        e = s * 0.55
        return W + 2 * e, shifted(els, e) + [S(f"M0,{cap * 0.77} H{W + 2 * e}", t)]
    if ch == "ħ":
        W, els = ks.glyph("h", s, P)
        e = s * 0.85
        y = (xh + asc) / 2 + 15
        return W + e, shifted(els, e) + [S(f"M0,{y} H{e + s + s * 0.85}", t)]
    if ch in "Łł":
        W, els = ks.glyph("L" if ch == "Ł" else "l", s, P)
        e = s * 0.7
        cx = e + s / 2
        cy = cap * 0.45 if ch == "Ł" else (xh + asc) / 2 - 20
        a = s * 0.5 + 78
        return W + e, shifted(els, e) + [slash(cx - a, cy - a * 0.62, cx + a, cy + a * 0.62)]
    if ch in "Ŧŧ":
        W, els = ks.glyph("T" if ch == "Ŧ" else "t", s, P)
        path = outline(els)
        y = cap * 0.47 if ch == "Ŧ" else xh * 0.40
        b = band_box(path, y - 20, y + 20)
        xc = (b[0] + b[2]) / 2
        a = (W * 0.24) if ch == "Ŧ" else (s / 2 + s * 0.75)
        return W, els + [S(f"M{max(0, xc - a)},{y} H{xc + a}", t)]
    if ch in "Ŀŀ":
        d = s * 1.05
        r = d / 2
        if ch == "Ŀ":
            W, els = ks.glyph("L", s, P)
            return W, els + [F(ks.loop(s + (W - s) * 0.42, cap * 0.45, r, r, 0.5523))]
        W, els = ks.glyph("l", s, P)
        cx = s + 55 + r
        return max(W, cx + r + 10), els + [F(ks.loop(cx, xh * 0.55, r, r, 0.5523))]
    raise KeyError(ch)


SPECIALS = "ĐđĦħŁłŦŧĿŀ"   # Ð waits for ð, so the pair is added together


def style_name(weight, italic):
    if not italic:
        return weight
    return "Italic" if weight == "Regular" else f"{weight} Italic"


def add_kerning(font, profiles):
    members, classes, exceptions = kern.kerning(profiles, lg.FINAL["xh"], ks.CAP)
    for (a, b), value in classes.items():
        keys = (f"public.kern1.{glyph_name(a)}", f"public.kern2.{glyph_name(b)}")
        for key, base in zip(keys, (a, b)):
            font.groups[key] = [glyph_name(c) for c in members[base]]
        font.kerning[keys] = value
    for (x, y), value in exceptions.items():
        font.kerning[glyph_name(x), glyph_name(y)] = value


def stat_table(weight_class, italic):
    """STAT for a static font: where this file sits on the weight and italic axes."""
    weight = next(w for w, _, c in WEIGHTS if c == weight_class)
    elide = " flag ElidableAxisValueName;"
    return f'''table STAT {{
    ElidedFallbackName {{ name "Regular"; }};
    DesignAxis wght 0 {{ name "Weight"; }};
    DesignAxis ital 1 {{ name "Italic"; }};
    AxisValue {{ location wght {weight_class}{" 700" if weight_class == 400 else ""}; name "{weight}";{elide if weight_class == 400 else ""} }};
    AxisValue {{ location ital {1 if italic else "0 1"}; name "{"Italic" if italic else "Roman"}";{"" if italic else elide} }};
}} STAT;
'''


def build_master(weight, stem, weight_class, italic):
    style = style_name(weight, italic)
    k = math.tan(math.radians(SLANT)) if italic else 0
    slant = Transform(1, 0, k, 1, -k * lg.FINAL["xh"] / 2, 0)   # pivot at half x-height keeps the spacing centred
    font = ufoLib2.Font()
    info = font.info
    info.familyName = FAMILY
    info.styleName = style
    ribbi = weight in ("Regular", "Bold")
    info.styleMapFamilyName = FAMILY if ribbi else f"{FAMILY} {weight}"
    info.styleMapStyleName = " ".join(w for w in ("bold" if weight == "Bold" else "", "italic" if italic else "") if w) or "regular"
    info.italicAngle = -SLANT if italic else 0
    info.versionMajor, info.versionMinor = VERSION
    info.copyright = COPYRIGHT
    info.openTypeNameDesigner = "Farhan Yuda Pahlevi"
    info.openTypeNameManufacturer = "Levidev Studio"
    info.openTypeNameDesignerURL = "https://pahlevikun.id"
    info.openTypeNameManufacturerURL = "https://levidev.studio"
    info.openTypeNameLicense = ("This Font Software is licensed under the PolyForm Noncommercial License 1.0.0: free for "
                                "noncommercial use. Commercial use needs a separate licence from Levidev Studio.")
    info.openTypeNameLicenseURL = "https://polyformproject.org/licenses/noncommercial/1.0.0"
    info.unitsPerEm = UPM
    info.capHeight = ks.CAP
    info.xHeight = lg.FINAL["xh"]
    info.ascender = ASCENDER
    info.descender = DESCENDER
    info.openTypeOS2WeightClass = weight_class
    info.openTypeOS2WidthClass = 5
    info.openTypeOS2Selection = [7]   # USE_TYPO_METRICS
    info.openTypeOS2TypoAscender = ASCENDER
    info.openTypeOS2TypoDescender = DESCENDER
    info.openTypeOS2TypoLineGap = 0
    info.openTypeHheaAscender = ASCENDER
    info.openTypeHheaDescender = DESCENDER
    info.openTypeHheaLineGap = 0
    info.openTypeOS2VendorID = "NONE"
    info.postscriptUnderlinePosition = -100
    info.postscriptUnderlineThickness = round(lg.REGULAR * 0.6)     # one value for the whole family

    order = [".notdef", "space"]
    nd = font.newGlyph(".notdef")
    nd.width = 500
    pen = nd.getPen()
    i = stem / 2
    for pts in ([(50, 0), (450, 0), (450, ks.CAP), (50, ks.CAP)],                         # outer, counter-clockwise
                [(50 + i, i), (50 + i, ks.CAP - i), (450 - i, ks.CAP - i), (450 - i, i)]):  # inner, clockwise
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    sp_glyph = font.newGlyph("space")
    sp_glyph.unicodes = [0x20, 0xA0]
    sp_glyph.width = round(SP["space"][0] + stem * SP["space"][1])
    narrow = font.newGlyph("uni202F")   # narrow no-break space, set before French punctuation
    narrow.unicodes = [0x202F]
    narrow.width = round(sp_glyph.width * 0.55)
    order.append("uni202F")

    ymin, ymax = 0, 0
    names = {" ": "space"}
    upright = {}        # glyph name -> (outline before slant, lsb), for anchors and kerning
    profiles = {}

    def add_drawn(name, W, path, lsb, rsb, uni=None, mark=False):
        nonlocal ymin, ymax
        g = font.newGlyph(name)
        if uni is not None:
            g.unicodes = [uni]
        g.width = 0 if mark else round(W + lsb + rsb)
        path.draw(CubicPen(TransformPen(g.getPen(), slant.translate(lsb, 0))))
        assert path.bounds, f"{name} drew no outline"   # self-check: every exported glyph has ink
        ymin, ymax = min(ymin, path.bounds[1]), max(ymax, path.bounds[3])
        upright[name] = (path, lsb)
        order.append(name)
        return g

    def add_letter(ch, W, els, side=None):
        lsb, rsb = sidebearings(side or ch, stem)
        path = outline(els)
        if ch == "J" and path.bounds[0] < 0:
            # J's corner tail grows left of the drawing box in the heavier weights (it touched R, A, K in Bold);
            # its left sidebearing is counted from the tail's tip instead
            lsb -= path.bounds[0]
        names[ch] = glyph_name(ch)
        g = add_drawn(names[ch], W, path, lsb, rsb, ord(ch))
        profiles[ch] = kern.profile(path, lsb, g.width)

    for ch in CHARS:
        add_letter(ch, *lg.ks.glyph(ch, stem, lg.FINAL))
    add_letter("ȷ", *ak.dotless("j", stem, lg.FINAL, ks), side="j")
    for ch in SPECIALS:
        add_letter(ch, *special_elements(ch, stem))

    # combining marks (zero width, centred on x = 0) with their anchors
    def mark_anchor_y(m, case):
        if m in ak.BOTTOM_MARKS or m == ak.OGONEK:
            return 0
        return ks.CAP if case else lg.FINAL["xh"]

    def put_anchor(g, name, x, y):
        X, Y = slant.transformPoint((x, y))
        g.appendAnchor({"name": name, "x": round(X), "y": round(Y)})

    marks = ak.TOP_MARKS + ak.BOTTOM_MARKS + [ak.OGONEK]
    for m in marks:
        for case in ((False, True) if m in ak.TOP_MARKS and m != "commaturnedabove" else (False,)):
            els, top = ak.mark(m, stem, lg.FINAL, ks, sym, case)
            name = mark_glyph_name(m, case)
            g = add_drawn(name, 0, outline(els), 0, 0, None if case else MARK_UNI[m], mark=True)
            kind = "top" if m in ak.TOP_MARKS else ("bottom" if m in ak.BOTTOM_MARKS else "ogonek")
            y0 = mark_anchor_y(m, case)
            put_anchor(g, "_" + kind, 0, y0)
            if kind == "top":                          # mark on mark: the next mark starts 40 units above this one
                gap_base = (ks.CAP + 72) if case else (lg.FINAL["xh"] + 108)
                put_anchor(g, "top", 0, y0 + top + 40 - gap_base)
    els, _ = ak.mark("caronvertical", stem, lg.FINAL, ks, sym)
    add_drawn("caronvertical", 0, outline(els), 0, 0, mark=True)

    # spacing accents: the lowercase mark with sidebearings, drawn as outlines
    for ch, m in SPACING_MARKS.items():
        if ch in names:
            continue
        els, _ = ak.mark(m, stem, lg.FINAL, ks, sym)
        path = outline(els)
        x0, y0, x1, y1 = path.bounds
        sb = SP["sb"][0] + stem * SP["sb"][1]
        moved = pathops.Path()
        path.draw(TransformPen(moved.getPen(), Transform().translate(-x0, 0)))
        names[ch] = glyph_name(ch)
        add_drawn(names[ch], x1 - x0, moved, sb * 0.8, sb * 0.8, ord(ch))

    # anchors on the base letters
    bases = sorted({b for c, (b, _) in ACCENTED.items() if c not in names} | {"ı", "ȷ"})
    base_anchor = {}
    for ch in bases:
        bname = names[ch]
        path, lsb = upright[bname]
        anc = anchors_for(ch, path, stem)
        base_anchor[ch] = {k: (x + lsb, y) for k, (x, y) in anc.items()}
        for k, (x, y) in base_anchor[ch].items():
            if ch in "ij" and k == "top":
                continue                                # i and j keep their dot; top marks go on ı and ȷ
            put_anchor(font[bname], k, x, y)

    # accented letters: components placed by anchors
    parts = []

    def comp(g, name, dx, dy):
        path, lsb = upright[name]
        moved = pathops.Path()
        path.draw(TransformPen(moved.getPen(), Transform().translate(lsb + dx, dy)))
        parts.append(moved)
        X, Y = slant.transformPoint((dx, dy))
        X0, Y0 = slant.transformPoint((0, 0))
        g.getPen().addComponent(name, (1, 0, 0, 1, round(X - X0), round(Y - Y0)))

    for ch, (base, ms) in ACCENTED.items():
        if ch in names:
            continue
        top_marks = [m for m in ms if m in ak.TOP_MARKS]
        b = {"i": "ı", "j": "ȷ"}.get(base, base) if top_marks else base
        g = font.newGlyph(glyph_name(ch))
        g.unicodes = [ord(ch)]
        g.width = font[names[b]].width
        parts.clear()
        comp(g, names[b], 0, 0)
        case = base.isupper()
        stack = 0
        for m in ms:
            if m == "caronvertical":
                path, lsb = upright[names[b]]
                top_y = path.bounds[3]
                ink = band_box(path, top_y - 60, top_y)
                comp(g, "caronvertical", lsb + ink[2] + (0.2 * stem + 22), top_y + (0 if base.islower() else 0))
                continue
            kind = "top" if m in ak.TOP_MARKS else ("bottom" if m in ak.BOTTOM_MARKS else "ogonek")
            ax, ay = base_anchor[b][kind]
            # marks over an ascender (ĥ ĺ) use the flatter capital marks
            use_case = case or (kind == "top" and ay > lg.FINAL["xh"] + 1)
            my = mark_anchor_y(m, use_case)
            name = mark_glyph_name(m, use_case and kind == "top")
            if kind == "top" and stack:
                ay += stack
            comp(g, name, ax, ay - my)
            if kind == "top":
                els, top = ak.mark(m, stem, lg.FINAL, ks, sym, use_case)
                stack += top + 40 - ((ks.CAP + 72) if use_case else (lg.FINAL["xh"] + 108))
        names[ch] = g.name
        order.append(g.name)
        flat = pathops.Path()
        for part in parts:
            flat = pathops.op(flat, part, pathops.PathOp.UNION, clockwise=False)
        profiles[ch] = kern.profile(flat, 0, g.width)

    add_kerning(font, profiles)
    font.features.text = stat_table(weight_class, italic)
    font.glyphOrder = order
    info.openTypeOS2WinAscent = max(WIN_ASCENT, round(ymax))
    info.openTypeOS2WinDescent = max(WIN_DESCENT, round(-ymin))
    path = os.path.join(SOURCES, f"{FAMILY}-{style.replace(' ', '')}.ufo")
    font.save(path, overwrite=True)
    return path, len(order)


if __name__ == "__main__":
    for weight, stem, wc in WEIGHTS:
        for italic in (False, True):
            p, n = build_master(weight, stem, wc, italic)
            print(f"{os.path.relpath(p, ROOT)}: {n} glyphs, stem {stem}")
