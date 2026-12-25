"""Kerning measured from the upright outlines of each master.

The gap between two glyphs is read on horizontal scanlines. A pair is tightened when its average gap (with deep
openings capped) is wider than the same measure between straight and round reference letters, and never so far
that the inks come closer than a floor. Italic masters are a shear of the romans, which leaves every horizontal
gap unchanged, so they take the same values.
"""
import unicodedata

from fontTools.pens.basePen import BasePen

STEP = 10
REACH = 3            # scanlines above and below that also count for clearance, so diagonals cannot graze
DEPTH = 180          # an opening deeper than this past the reference gap reads no looser
STRENGTH = 0.7
THRESHOLD = 20
LIMIT = 130

LOWER_ROUND = "acdeoqs"
LOWER = LOWER_ROUND + "gmnpruvwxyz"
PERIODS = ".,„‚"
OPEN_QUOTES = "“‘"
CLOSE_QUOTES = "”’\"'"
DASHES = "-–—"
ROUND_CAPS = "OCGQ"

PAIRS = {
    "T": LOWER + ROUND_CAPS + "AJ" + PERIODS + DASHES + ":;",
    "V": LOWER_ROUND + "ru" + ROUND_CAPS + "AJ" + PERIODS + DASHES + ":;",
    "W": LOWER_ROUND + "ru" + ROUND_CAPS + "AJ" + PERIODS + DASHES,
    "Y": LOWER_ROUND + "gmnpruv" + ROUND_CAPS + "AJ" + PERIODS + DASHES + ":;",
    "A": "TVWYOCGQUvwyt" + OPEN_QUOTES + CLOSE_QUOTES,
    "L": "TVWYOCGQUvwy" + OPEN_QUOTES + CLOSE_QUOTES,
    "F": "AJaeour" + PERIODS,
    "P": "AJaeo" + PERIODS,
    "K": ROUND_CAPS + "eouvwy" + DASHES,
    "X": ROUND_CAPS + "eo" + DASHES,
    "k": "cdeoq" + PERIODS + DASHES,
    "O": "ATVWXY" + PERIODS,
    "D": "ATVWY" + PERIODS,
    "r": "acdeoq" + PERIODS + DASHES,
    "v": "acdeoq" + PERIODS,
    "w": "acdeoq" + PERIODS,
    "y": "acdeoq" + PERIODS,
    "f": "aeo" + PERIODS,
    OPEN_QUOTES[0]: "AJacdeoqs",
    OPEN_QUOTES[1]: "AJacdeoqs",
    "-": "TVWXY",
    "–": "TVWXY",
    "—": "TVWXY",
}
# figures: 1, 4 and 7 leave open space beside them (Farhan, 25 Dec: no figure pair was kerned in 1.1.0)
FIGURES = "0123456789"
for _f in FIGURES:
    PAIRS[_f] = (FIGURES + PERIODS) if _f in "17" else "17" + (PERIODS if _f == "4" else "")
PAIRS["7"] += "A/"
PAIRS["/"] = "47"
FIGURE_STRENGTH = 0.45   # figures keep an even rhythm in numbers, so only part of the extra white is closed
FIGURE_LIMIT = 70

# these may only be pushed apart: the left glyph overhangs, so an accent or a mark can run into it
OVERHANG_PAIRS = {"f": CLOSE_QUOTES + "?!)]}" + "bhklit", "T": "ltbhk", "r": CLOSE_QUOTES,
                  # j's tail tucks under the letter before; next to another descender it can touch (qj in Bold)
                  "q": "j", "g": "j", "j": "j", "y": "j", "p": "j"}


class _Flatten(BasePen):
    def __init__(self):
        super().__init__()
        self.edges = []
        self._start = self._last = None

    def _moveTo(self, p):
        self._start = self._last = p

    def _lineTo(self, p):
        self.edges.append((self._last, p))
        self._last = p

    def _curveToOne(self, p1, p2, p3):
        p0 = self._last
        for i in range(1, 13):
            t = i / 12
            u = 1 - t
            self._lineTo(tuple(u ** 3 * p0[a] + 3 * u * u * t * p1[a] + 3 * u * t * t * p2[a] + t ** 3 * p3[a]
                               for a in (0, 1)))

    def _closePath(self):
        if self._last != self._start:
            self._lineTo(self._start)


def profile(path, lsb, advance):
    """{scanline: (left side bearing, right side bearing)} at that height."""
    pen = _Flatten()
    path.draw(pen)
    xs = {}
    for (x0, y0), (x1, y1) in pen.edges:
        if y0 == y1:
            continue
        lo, hi = sorted((y0, y1))
        for n in range(int((lo - STEP / 2) // STEP) + 1, int((hi - STEP / 2) // STEP) + 1):
            y = n * STEP + STEP / 2
            xs.setdefault(n, []).append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return {n: (lsb + min(v), advance - lsb - max(v)) for n, v in xs.items()}


def optical(left, right, top, cap):
    gaps = [min(left[n][1] + right[n][0], cap) if n in left and n in right else cap
            for n in range(0, top // STEP)]
    return sum(gaps) / len(gaps)


def closest(left, right):
    gaps = [left[n][1] + right[m][0]
            for n in left for m in range(n - REACH, n + REACH + 1) if m in right]
    return min(gaps) if gaps else None


def base_letter(ch):
    return {"Ø": "O", "ø": "o", "Đ": "D", "Ł": "L", "Ŧ": "T"}.get(ch) or unicodedata.normalize("NFD", ch)[0]


def kerning(profiles, xheight, capheight):
    """(members of each base letter, {(left base, right base): value}, {(left char, right char): exception})."""
    members = {}
    for ch in profiles:
        members.setdefault(base_letter(ch), []).append(ch)

    def reference(chars, top):
        pairs = [(profiles[a], profiles[b]) for a in chars for b in chars]
        near = sum(optical(a, b, top, 10_000) for a, b in pairs) / len(pairs)
        return near, sum(optical(a, b, top, near + DEPTH) for a, b in pairs) / len(pairs)

    low, high = reference("no", xheight), reference("HO", capheight)
    floor = 0.45 * low[0]
    classes, exceptions = {}, {}
    for table, may_tighten in ((PAIRS, True), (OVERHANG_PAIRS, False)):
        for a, rights in table.items():
            for b in rights:
                if a not in profiles or b not in profiles:
                    continue
                caps = (a.isupper() or a.isdigit()) and (b.isupper() or b.isdigit())   # figures sit at cap height
                top = capheight if caps else xheight
                near, target = high if caps else low
                value = 0
                if may_tighten:
                    excess = optical(profiles[a], profiles[b], top, near + DEPTH) - target
                    figure = a.isdigit() and (b.isdigit() or b in PERIODS)
                    strength, limit = (FIGURE_STRENGTH, FIGURE_LIMIT) if figure else (STRENGTH, LIMIT)
                    if excess * strength > THRESHOLD:
                        value = -min(limit, 5 * round(excess * strength / 5))

                def allowed(x, y, wanted):
                    gap = closest(profiles[x], profiles[y])
                    if gap is None or gap + wanted >= floor:
                        return wanted
                    least = 5 * -(-(floor - gap) // 5)
                    return int(min(0, least) if gap >= floor else least)

                base = allowed(a, b, value)
                if base:
                    classes[a, b] = base
                for x in members[a]:
                    for y in members[b]:
                        own = allowed(x, y, value)
                        if own != base:
                            exceptions[x, y] = own
    # self-check: what the font will apply to any listed pair never brings the inks closer than the floor
    for table in (PAIRS, OVERHANG_PAIRS):
        for a, rights in table.items():
            for b in rights:
                for x in members.get(a, ()):
                    for y in members.get(b, ()):
                        value = exceptions.get((x, y), classes.get((a, b), 0))
                        gap = closest(profiles[x], profiles[y])
                        assert gap is None or gap + value >= floor, f"{x}{y} closer than {floor:.0f}"
    return members, classes, exceptions
