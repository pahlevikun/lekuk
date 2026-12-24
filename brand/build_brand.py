# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "ufoLib2==0.19.1"]
# ///
"""Build the Lekuk brand assets from the UFO masters.

Follows the Levidev Studio icon law (levidev-studio-design-system/ECOSYSTEM.md 5b): radius-150 squircle,
diagonal gradient, cream glyph at 330 px (280 mono), one 5.2 s loop, 904x256 banner. The mark is a french
curve, the drafting template for drawing bends. All lettering is Lekuk outlines, so no file depends on an
installed font.

Usage: uv run brand/build_brand.py      (needs rsvg-convert for the PNG files)
"""
import pathlib
import subprocess
import xml.dom.minidom

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib.path import parse_path

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = HERE / "assets"
INFO = ROOT / "documentation" / "infographics"

FONTS = {s: ufoLib2.Font.open(ROOT / "sources" / f"Lekuk-{s}.ufo") for s in (
    "Light", "LightItalic", "Regular", "Italic", "Medium", "MediumItalic", "SemiBold", "SemiBoldItalic",
    "Bold", "BoldItalic")}
CMAP = {s: {u: g.name for g in f for u in g.unicodes} for s, f in FONTS.items()}

PLATE = ("M150 0H362A150 150 0 0 1 512 150V362A150 150 0 0 1 362 512H150"
         "A150 150 0 0 1 0 362V150A150 150 0 0 1 150 0Z")
TOP, BOTTOM = "#8B5AD6", "#35146B"
DARK_TOP, DARK_BOTTOM = "#4B2889", "#1D0B3B"
CREAM, INK, LILAC = "#FDF6EC", "#26252C", "#CDB2FF"
LIGHT = dict(bg="#FDFAF3", edge="#E9E2D3", ink="#241A38", soft="#5F5670", dim="#A79E8E",
             card="#F4EEE2", accent="#6B39B8")
DARK = dict(bg="#17121F", edge="#332A44", ink="#F3EDE2", soft="#BCB2CC", dim="#6F6684",
            card="#221B2E", accent=LILAC)
LOOP = "5.2s"
CURVE = ("M108 436C62 418 70 340 96 270C142 148 250 62 354 72C432 80 478 140 462 208C448 268 386 292 340 268"
         "C302 248 300 200 336 188C362 180 384 200 374 222C398 224 418 204 414 176C408 134 362 122 318 134"
         "C262 166 232 216 238 270C244 318 272 340 262 384C255 440 166 460 108 436Z"
         "M132 352C128 270 172 180 254 138C276 127 290 152 270 162C210 198 176 262 172 344C172 374 133 380 132 352Z")
# the line the template has just drawn; visible only while the animation runs
TRACE = "M62 452C40 262 190 30 398 30"


# ---------- outlines ----------

def glyph(ch, style):
    font = FONTS[style]
    g = font[CMAP[style][ord(ch)]]
    pen, bounds = SVGPathPen(font), BoundsPen(font)
    g.draw(pen)
    g.draw(bounds)
    return pen.getCommands(), g.width, bounds.bounds


def text_width(s, size, style="Regular", tracking=0.0):
    return sum(glyph(c, style)[1] * size / 1000 + tracking * size for c in s) - tracking * size


def text(s, x, y, size, fill, style="Regular", tracking=0.0, anchor="start", extra=""):
    """Outlined text with its baseline at y."""
    width = text_width(s, size, style, tracking)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    k, parts, pen_x = size / 1000, [], 0.0
    for c in s:
        d, advance, _ = glyph(c, style)
        if d:
            parts.append(f'<path transform="translate({pen_x / k:.1f} 0)" d="{d}"/>')
        pen_x += advance * k + tracking * size
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" fill="{fill}" {extra}>'
            f'{"".join(parts)}</g>')


def mark(fill, target=330, cls=False, trace=False):
    """The french curve centred on the 512 grid."""
    bounds = BoundsPen(None)
    parse_path(CURVE, bounds)
    x0, y0, x1, y1 = bounds.bounds
    k = target / max(x1 - x0, y1 - y0)
    tr = f"translate({256 - (x0 + x1) / 2 * k:.2f} {256 - (y0 + y1) / 2 * k:.2f}) scale({k:.4f})"
    line = (f'<path class="trace" d="{TRACE}" fill="none" stroke="{LILAC}" stroke-width="22" '
            f'stroke-linecap="round" opacity="0"/>') if trace else ""
    body_cls = ' class="body"' if cls else ""
    return (f'<g transform="{tr}">{line}<g{body_cls}>'
            f'<path fill="{fill}" fill-rule="evenodd" d="{CURVE}"/></g></g>')


def gradient(top, bottom, uid="plate"):
    return (f'<linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')


def plate_icon(top=TOP, bottom=BOTTOM, uid="i"):
    return (f'<defs>{gradient(top, bottom, uid + "-p")}</defs><path d="{PLATE}" fill="url(#{uid}-p)"/>'
            + mark(CREAM))


ICON_CSS = f"""
.plate{{transform-origin:256px 256px;animation:plate {LOOP} cubic-bezier(.22,1,.36,1) infinite}}
@keyframes plate{{0%{{transform:scale(.93);opacity:0}}8%,92%{{transform:scale(1);opacity:1}}100%{{transform:scale(.93);opacity:0}}}}
.gate{{animation:gate {LOOP} ease-in-out infinite}}
@keyframes gate{{0%,10%{{opacity:0}}16%,84%{{opacity:1}}90%,100%{{opacity:0}}}}
.body{{transform-box:fill-box;transform-origin:20% 90%;animation:body {LOOP} cubic-bezier(.22,1,.36,1) infinite}}
@keyframes body{{0%,14%{{transform:rotate(-38deg);opacity:0}}34%,86%{{transform:rotate(0);opacity:1}}95%,100%{{transform:rotate(-38deg);opacity:0}}}}
.trace{{stroke-dasharray:640 660;animation:trace {LOOP} cubic-bezier(.45,0,.2,1) infinite}}
@keyframes trace{{0%,34%{{stroke-dashoffset:650;opacity:0}}36%{{opacity:1}}58%,72%{{stroke-dashoffset:0;opacity:1}}82%,100%{{stroke-dashoffset:0;opacity:0}}}}
"""
ICON_REDUCED = "@media (prefers-reduced-motion:reduce){.plate,.gate,.body,.trace{animation:none!important}}"


def animated_body(uid="a"):
    return (f'<defs>{gradient(TOP, BOTTOM, uid + "-p")}</defs>'
            f'<g class="plate"><path d="{PLATE}" fill="url(#{uid}-p)"/></g>'
            f'<g class="gate">{mark(CREAM, cls=True, trace=True)}</g>')


def svg(w, h, body, label, out=None, style=""):
    w_out, h_out = out or (w, h)
    css = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w_out}" height="{h_out}" '
            f'role="img" aria-label="{label}">{css}{body}</svg>\n')


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


# ---------- banner and lockup ----------

def banner(theme, animated):
    t = theme
    icon = animated_body("b") if animated else plate_icon(uid="b")
    body = [rect(0, 0, 904, 256, t["bg"], 16),
            rect(0.5, 0.5, 903, 255, "none", 15.5, f'stroke="{t["edge"]}"'),
            f'<g transform="translate(30 60) scale(0.26563)">{icon}</g>',
            text("Lekuk", 188, 102, 66, t["ink"], "Bold", 0.004),
            text("Round shoulders, corner tails.", 190, 134, 19, t["soft"])]
    x = 190
    for pill in ("Free non-commercial", "5 weights + italic"):
        w = text_width(pill, 13) + 22
        body += [rect(x, 150, f"{w:.1f}", 24, t["card"], 12), text(pill, x + 11, 167, 13, t["accent"])]
        x += w + 8
    body.append(text("A geometric sans drawn from code.", 190, 204, 13, t["soft"]))
    body.append(rect(520, 30, 1, 196, t["edge"]))
    body.append(text("From code to font", 552, 56, 17, t["ink"], "Bold"))
    steps = (("draw", "Python"), ("export", "UFO"), ("build", "WOFF2"))
    for i, (verb, noun) in enumerate(steps):
        cx = 552 + i * 112
        cls = f'class="step s{i}"' if animated else ""
        body.append(f'<g {cls}>{rect(cx, 78, 96, 96, t["card"], 14)}'
                    f'{text("Ag" if i == 2 else ("{ }" if i == 0 else "g"), cx + 48, 136, 36, t["accent"], "Bold", anchor="middle")}'
                    f'{text(verb, cx + 48, 164, 11, t["soft"], anchor="middle")}</g>')
        word = f'class="word w{i}"' if animated else ""
        body.append(f'<g {word}>{text(noun, cx + 48, 208, 15, t["ink"], "Bold", anchor="middle")}</g>')
    style = ""
    if animated:
        windows = ((11, 29), (38, 53), (62, 76))
        css = [ICON_CSS, f".step{{transform-box:fill-box;transform-origin:center}}"]
        for i, (a, b) in enumerate(windows):
            for name, cls, off, on in (("st", "s", "opacity:.42;transform:scale(.93)", "opacity:1;transform:scale(1)"),
                                       ("wd", "w", "opacity:.4", "opacity:1")):
                css.append(f".{cls}{i}{{animation:{name}{i} {LOOP} ease-in-out infinite}}"
                           f"@keyframes {name}{i}{{0%,{a}%{{{off}}}{a + 3}%,{b}%{{{on}}}{b + 3}%,80%{{{off}}}"
                           f"84%,91%{{{on}}}95%,100%{{{off}}}}}")
        css.append(ICON_REDUCED + "@media (prefers-reduced-motion:reduce){.step,.word{animation:none!important}}")
        style = "".join(css)
    return svg(904, 256, "".join(body), "Lekuk. Round shoulders, corner tails.", style=style)


def wordmark(fill):
    w = text_width("Lekuk", 200, "Bold") + 40
    return svg(round(w), 220, text("Lekuk", 20, 170, 200, fill, "Bold"), "Lekuk")


def lockup(fill):
    w = 232 + text_width("Lekuk", 170, "Bold") + 24
    body = f'<g transform="translate(24 24) scale(0.34375)">{plate_icon(uid="l")}</g>' + text(
        "Lekuk", 232, 172, 170, fill, "Bold")
    return svg(round(w), 224, body, "Lekuk")


def social():
    t = LIGHT
    body = [rect(0, 0, 1280, 640, t["bg"]),
            f'<g transform="translate(96 176) scale(0.5625)">{plate_icon(uid="s")}</g>',
            text("Lekuk", 448, 330, 220, t["ink"], "Bold"),
            text("Round shoulders, corner tails.", 456, 400, 44, t["soft"]),
            text("A friendly geometric sans by Levidev Studio", 456, 456, 28, t["accent"])]
    return svg(1280, 640, "".join(body), "Lekuk by Levidev Studio")


# ---------- brand board ----------

def board():
    d, l = DARK, LIGHT
    cw, ch, gap = 512, 376, 16
    out = [rect(0, 0, 1600, 1192, "#0E0B14")]

    def panel(col, row, fill, body, label, ink):
        x, y = 16 + col * (cw + gap + 0), 16 + row * (ch + gap)
        x = 16 + col * 528
        out.append(f'<svg x="{x}" y="{y}" width="{cw + 0}" height="{ch}" viewBox="0 0 {cw} {ch}">'
                   f'{rect(0, 0, cw, ch, fill)}{body}{text(label, 24, ch - 22, 13, ink)}</svg>')

    panel(0, 0, "url(#board-p)",
          f'<g transform="translate(166 30) scale(0.3516)">{mark(CREAM)}</g>'
          + text("Lekuk", 256, 298, 92, CREAM, "Bold", anchor="middle"), "Lekuk  01", LILAC)

    guides = "".join(f'<path d="M{v} 24V336M100 {v - 76}H412" stroke="{l["dim"]}" stroke-width="1" stroke-dasharray="3 5"/>'
                     for v in (150, 256, 362))
    wire = (f'<g transform="translate(106 30) scale(0.586)"><path d="{CURVE}" fill="{l["accent"]}" fill-opacity=".12" '
            f'fill-rule="evenodd" stroke="{l["accent"]}" stroke-width="4"/>'
            f'<path d="{TRACE}" fill="none" stroke="{l["accent"]}" stroke-width="3" stroke-dasharray="10 10"/></g>')
    panel(1, 0, l["bg"], guides + wire, "The curve  02", l["soft"])

    url = (rect(40, 56, 432, 264, d["card"], 14)
           + "".join(f'<circle cx="{62 + i * 16}" cy="78" r="4.5" fill="{d["dim"]}"/>' for i in range(3))
           + rect(130, 66, 220, 24, d["bg"], 12) + text("levidev.studio", 240, 83, 13, d["soft"], anchor="middle")
           + text("Levidev", 64, 180, 68, d["ink"], "Bold") + text("Studio", 64, 242, 68, d["ink"], "Bold")
           + rect(64, 266, 120, 34, TOP, 17) + text("Say hello", 124, 288, 15, CREAM, "Bold", anchor="middle"))
    panel(2, 0, d["bg"], url, "On screen  03", d["soft"])

    panel(0, 1, l["bg"],
          text("Drawn", 40, 140, 80, l["ink"], "Bold") + text("from zero.", 40, 226, 80, l["accent"], "Bold")
          + text("Dibuat dari nol.", 42, 272, 22, l["soft"]), "Essence  04", l["soft"])

    sw = ""
    for i, (name, c) in enumerate((("Violet", TOP), ("Deep", BOTTOM), ("Lilac", LILAC), ("Cream", CREAM),
                                   ("Ink", INK))):
        x = 24 + i * 93
        sw += rect(x, 48, 85, 236, c, 42.5, f'stroke="{d["edge"]}"') + text(name, x + 42, 306, 13, d["ink"], anchor="middle")
        sw += text(c[1:], x + 42, 324, 11, d["soft"], anchor="middle")
    panel(1, 1, d["bg"], sw, "Colour  05", d["soft"])

    ty = (text("Aa", 36, 190, 180, l["ink"], "Bold")
          + text("Light to Bold", 296, 118, 30, l["ink"]) + text("10 styles", 296, 164, 30, l["ink"], "Bold")
          + text("ABCDEFGHIJKLM", 40, 248, 36, l["ink"]) + text("nopqrstuvwxyz", 40, 292, 36, l["ink"])
          + text("0123456789 &@?!", 40, 328, 30, l["accent"], "Bold"))
    panel(2, 1, l["card"], ty, "Type  06", l["soft"])

    card = (f'<g transform="rotate(-7 256 180)">{rect(96, 80, 320, 196, CREAM, 14)}'
            f'<g transform="translate(120 104) scale(0.13)">{plate_icon(uid="c")}</g>'
            + text("Farhan Yuda Pahlevi", 120, 228, 22, INK, "Bold")
            + text("type and software, Levidev Studio", 120, 252, 14, "#5F5670") + "</g>")
    panel(0, 2, "#6B39B8", card, "In hand  07", CREAM)

    detail = f'<g transform="translate(-60 -40) scale(1.5)">{mark(LILAC)}</g>'
    panel(1, 2, BOTTOM, detail, "Detail  08", CREAM)

    chips, x, y = "", 40, 64
    for word, filled in (("Explore the tools", True), ("Release v1.1.0", False), ("Install", False),
                         ("Non-commercial", True), ("WOFF2", False), ("TTF", False), ("OTF", False)):
        w = text_width(word, 17, "Bold") + 36
        if x + w > 472:
            x, y = 40, y + 58
        chips += rect(x, y, f"{w:.1f}", 42, TOP if filled else d["card"], 21)
        chips += text(word, x + 18, y + 27, 17, CREAM if filled else d["ink"], "Bold")
        x += w + 12
    chips += rect(40, 260, 432, 52, d["card"], 10) + text("make build", 60, 293, 20, LILAC)
    panel(2, 2, d["bg"], chips, "System  09", d["soft"])

    return svg(1600, 1192, f'<defs>{gradient(TOP, BOTTOM, "board-p")}</defs>' + "".join(out), "Lekuk brand board")


# ---------- infographic ----------

def anatomy():
    """Takeaway: one bend and one flat cut repeat across the letters."""
    t = LIGHT
    k, base = 0.52, 620
    card_w, gap = 320, 20
    out = [rect(0, 0, 1500, 1000, t["bg"])]
    out.append(text("One bend, one flat cut.", 80, 96, 52, t["ink"], "Bold"))
    out.append(text("The details that make Lekuk recognisable, shown on the Bold master.", 80, 136, 21, t["soft"]))
    cards = [
        ("l", "Corner tail", "l, j, t, a and g turn on a corner", lambda b: (b[2] - 15, b[3] - 7)),
        ("a", "Flat terminal", "strokes end square, never round", lambda b: (b[0] + 52, b[1] + 61)),
        ("n", "Round shoulder", "h, m, n and r", lambda b: ((b[0] + b[2]) / 2 + 22, b[1] + 6)),
        ("g", "The bend", "the g turns into its tail", lambda b: (b[2] - 57, b[3] - 46)),
    ]
    for i, (c, title, sub, anchor) in enumerate(cards):
        left = 80 + i * (card_w + gap)
        mid = left + card_w / 2
        out.append(f'<rect x="{left}" y="180" width="{card_w}" height="730" rx="24" fill="{t["accent"]}" '
                   f'fill-opacity="0.04" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="8 8"/>')
        for v in (720, 530, 0):
            out.append(f'<path d="M{left + 16} {base - v * k}H{left + card_w - 16}" stroke="{t["dim"]}" stroke-dasharray="2 7"/>')
        _, width, (x0, y0, x1, y1) = glyph(c, "Bold")
        x = mid - (x0 + x1) / 2 * k
        out.append(text(c, x, base, 1000 * k, t["ink"], "Bold"))
        px, py = anchor((x + x0 * k, base - y1 * k, x + x1 * k, base - y0 * k))
        out.append(f'<circle cx="{px}" cy="{py}" r="8" fill="{t["accent"]}" stroke="{t["bg"]}" stroke-width="3"/>')
        out.append(f'<path d="M{left + 24} 790H{left + card_w - 24}" stroke="{t["accent"]}" stroke-dasharray="8 8" opacity="0.5"/>')
        out.append(text(title, mid, 838, 26, t["accent"], "Bold", anchor="middle"))
        out.append(text(sub, mid, 872, 17, t["soft"], anchor="middle"))
    out.append(text("Source: sources/Lekuk-Bold.ufo. Dotted lines: cap height 720, x-height 530, baseline. 1000 units per em.",
                    80, 960, 15, t["soft"]))
    return svg(1500, 1000, "".join(out), "Anatomy of Lekuk: corner tails, flat terminals and round shoulders")


def styles():
    """Takeaway: five weights, each upright and slanted."""
    t = LIGHT
    out = [rect(0, 0, 1500, 1000, t["bg"])]
    out.append(text("Five weights, each with an italic.", 80, 96, 52, t["ink"], "Bold"))
    out.append(text("The italic is the upright drawing slanted by 10 degrees.", 80, 136, 21, t["soft"]))
    rows = [("Light 300", "Light", "LightItalic"), ("Regular 400", "Regular", "Italic"),
            ("Medium 500", "Medium", "MediumItalic"), ("SemiBold 600", "SemiBold", "SemiBoldItalic"),
            ("Bold 700", "Bold", "BoldItalic")]
    for i, (name, upright, italic) in enumerate(rows):
        top = 180 + i * 156
        out.append(f'<rect x="80" y="{top}" width="1340" height="140" rx="20" fill="{t["accent"]}" fill-opacity="0.04" '
                   f'stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="8 8"/>')
        out.append(text(name, 112, top + 34, 18, t["accent"], "Bold"))
        out.append(text("Zebra title 12345", 112, top + 108, 68, t["ink"], upright))
        out.append(text("Zebra title 12345", 780, top + 108, 68, t["ink"], italic))
    return svg(1500, 1000, "".join(out), "Lekuk styles: Light to Bold, upright and italic")


def png(src, dst, width):
    subprocess.run(["rsvg-convert", "-w", str(width), str(src), "-o", str(dst)], check=True)


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    INFO.mkdir(parents=True, exist_ok=True)
    mono = lambda ink: svg(512, 512, mark(ink, 280), "Lekuk")
    files = {
        "icon.svg": svg(512, 512, plate_icon(), "Lekuk icon"),
        "icon-dark.svg": svg(512, 512, plate_icon(DARK_TOP, DARK_BOTTOM), "Lekuk icon"),
        "icon-mono-light.svg": mono(INK),
        "icon-mono-dark.svg": mono(CREAM),
        "icon-animated.svg": svg(512, 512, animated_body(), "Lekuk icon, animated", style=ICON_CSS + ICON_REDUCED),
        "banner-animated.svg": banner(LIGHT, True),
        "banner-animated-dark.svg": banner(DARK, True),
        "banner-static.svg": banner(LIGHT, False),
        "banner-static-dark.svg": banner(DARK, False),
        "wordmark.svg": wordmark(LIGHT["ink"]),
        "wordmark-dark.svg": wordmark(DARK["ink"]),
        "logo.svg": lockup(LIGHT["ink"]),
        "logo-dark.svg": lockup(DARK["ink"]),
        "social-card.svg": social(),
        "brand-board.svg": board(),
    }
    for name, body in files.items():
        xml.dom.minidom.parseString(body)
        (ASSETS / name).write_text(body)
    info = anatomy()
    xml.dom.minidom.parseString(info)
    (INFO / "lekuk-anatomy.svg").write_text(info)
    weights = styles()
    xml.dom.minidom.parseString(weights)
    (INFO / "lekuk-styles.svg").write_text(weights)
    png(ASSETS / "social-card.svg", ASSETS / "social-card.png", 1280)
    png(ASSETS / "brand-board.svg", ASSETS / "brand-board.png", 1600)
    png(ASSETS / "icon.svg", ASSETS / "icon-512.png", 512)
    png(INFO / "lekuk-anatomy.svg", INFO / "lekuk-anatomy-preview.png", 1400)
    print(f"built {len(files) + 2} svg files")


if __name__ == "__main__":
    main()
