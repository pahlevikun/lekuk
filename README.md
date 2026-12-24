<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/assets/banner-animated-dark.svg">
    <img src="brand/assets/banner-animated.svg" alt="Lekuk. Round shoulders, corner tails." width="100%">
  </picture>
</p>

# Lekuk

![Lekuk specimen](documentation/specimen.png)

**Free for noncommercial use.** Commercial use needs a licence: see [License](#license).

Lekuk is a friendly geometric sans serif by Farhan Yuda Pahlevi (Levidev Studio). Round shoulders on h, m, n and r, flat terminals, and corner tails on l, j, t, a and g. Every glyph is drawn from scratch as parametric geometry; nothing is traced or copied from another typeface.

Status: v1.1.0. Ten styles: Light, Regular, Medium, SemiBold and Bold, each with an italic. Basic Latin, accented letters for Western and Central European languages, combining marks, figures and common punctuation.

## Use it from git

Built fonts are in [`fonts/`](fonts/), so no build step is needed.

```sh
git clone https://github.com/pahlevikun/lekuk.git
```

In a web project, install from the tag and import the stylesheet:

```sh
npm install github:pahlevikun/lekuk#v1.1.0
```

```js
import "lekuk/lekuk.css";   // then: font-family: "Lekuk", sans-serif;
```

Or link it from a CDN that serves GitHub tags:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/pahlevikun/lekuk@v1.1.0/lekuk.css">
```

For desktop use, install the files in `fonts/ttf` or `fonts/otf`.

## Brand board

![Lekuk brand board](brand/assets/brand-board.png)

## Styles

![Lekuk styles: Light to Bold, upright and italic](documentation/infographics/lekuk-styles.svg)

| Weight | Upright file | Italic file | Stem (units) | Use it for |
|---|---|---|---|---|
| Light 300 | `Lekuk-Light` | `Lekuk-LightItalic` | 62 | Large, quiet headings |
| Regular 400 | `Lekuk-Regular` | `Lekuk-Italic` | 92 | Body text |
| Medium 500 | `Lekuk-Medium` | `Lekuk-MediumItalic` | 106 | Buttons and navigation |
| SemiBold 600 | `Lekuk-SemiBold` | `Lekuk-SemiBoldItalic` | 121 | Subheadings |
| Bold 700 | `Lekuk-Bold` | `Lekuk-BoldItalic` | 136 | Headlines |

The italics are obliques: the upright outlines slanted by 10 degrees. No letter is redrawn for them.

## Anatomy

![Anatomy of Lekuk: corner tails, flat terminals and round shoulders](documentation/infographics/lekuk-anatomy.svg)

| Detail | Letters | What to look for |
|---|---|---|
| Corner tail | l, j, t, a, g | The stem ends by turning on a corner instead of stopping straight |
| Flat terminal | a, c, e and others | Strokes end in a straight cut, never a round cap |
| Round shoulder | h, m, n, r | The arch leaves the stem as a circle, so stem and shoulder read as two parts |
| The bend | g | The descender curves into its tail. *Lekuk* is Indonesian for this bend |

Other choices worth knowing:

- **t and f** have a crossbar on both sides, short on the left and longer on the right.
- **1** has a flag that starts at the top of the stem.
- **3 and 5** have round lower bowls with an angled cut at the lower left.
- **Z, z and 4** are single outlines, so their diagonals meet the bars without a step.

- **Accents** follow the letters: flat cuts on the acute, grave and circumflex, round dots, and a small corner tail for the cedilla.

Metrics, in font units: 1000 per em, cap height 720, x-height 530, typographic ascender 950 and descender -250 (line height 1.2).

## Languages

The accented letters cover English, Indonesian, Malay, Spanish, French, German, Portuguese, Italian, Dutch, Danish, Norwegian, Swedish, Finnish, Polish, Czech, Slovak, Slovenian, Croatian, Hungarian, Romanian, Turkish, Latvian and Lithuanian, with their punctuation: ¡ ¿ « » „ and the no-break spaces.

| Set | Characters |
|---|---|
| Accented capitals | À Á Â Ã Ä Å Ç È É Ê Ë Ì Í Î Ï Ñ Ò Ó Ô Õ Ö Ù Ú Û Ü Ý Ÿ Ø Æ Œ |
| Accented lowercase | à á â ã ä å ç è é ê ë ì í î ï ñ ò ó ô õ ö ù ú û ü ý ÿ ø æ œ ß ı |
| Central European | Latin Extended-A letters such as Ą Č Ę Ł Ő Ř Ş Ž, plus Ș Ț and combining marks |
| Symbols | ¡ ¿ « » ‹ › „ ‚ · ° ª º × ÷ ± © ® |

## Limits

- Kerning is measured from the letter shapes and covers the common pairs; it is not tuned pair by pair by hand.
- No Icelandic ð and þ, no capital ẞ, no Cyrillic, Greek or Vietnamese.
- No variable font.
- The italics are slanted, not separately drawn.

## Download

Each [release](https://github.com/pahlevikun/lekuk/releases) has a zip with `fonts/ttf`, `fonts/otf`, `fonts/webfonts` (WOFF2) and `lekuk.css`. The same zip is on [levidev.studio](https://levidev.studio/tools/lekuk/).

## How it is made

- `sources/design/` holds the design: `konsep_sistem.py` (shared geometry, metrics, spacing), `lekuk_glyphs.py` (signature letters and the locked `FINAL` parameters), `simbol_sistem.py` (punctuation and symbols) `aksen_sistem.py` (Western European accents and letters) and `aksen.py` (the other accent marks), plus `kerning.py` (pair spacing measured from each master's outlines).
- `scripts/export_ufo.py` turns that design into ten UFO masters in `sources/` (outlines unioned with skia-pathops, sidebearings from `SPACING_FINAL`).
- `gftools builder sources/config.yaml` builds the fonts into `fonts/`.

The masters are not point-compatible yet, so there is no variable font for now.

## Repository layout

| Path | What is in it |
|---|---|
| `sources/` | Design code, UFO masters, `config.yaml` |
| `fonts/` | Built TTF, OTF and WOFF2 |
| `documentation/` | Article, specimen and infographics |
| `brand/` | Logo, banners, brand board |
| `scripts/` | Export and specimen scripts |

## Building

```sh
make ufo      # export the design to the UFO masters
make build    # build TTF, OTF and WOFF2 into fonts/
make test     # run the FontBakery universal checks on the TTFs
make images   # render documentation/specimen.png
make brand    # rebuild the logo, banners and infographics
```

Requires Python 3.11 or newer. The Makefile sets up a venv from `requirements.txt`.

## Releasing

1. Bump `VERSION` in `scripts/export_ufo.py`, run `make ufo`, add a FONTLOG entry and commit.
2. Run `make build`, set the same version in `package.json`, and commit `fonts/`.
3. Tag and push: `git tag v1.1.0 && git push origin v1.1.0`. GitHub Actions attaches `Lekuk-v1.1.0.zip` to the release.

## Brand

The logo, banners and brand board live in [`brand/`](brand/README.md). `make brand` rebuilds them from the UFO masters.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md). This is source-available, not open source.

| You want to | Allowed |
|---|---|
| Use Lekuk in personal, study or hobby projects | Yes |
| Use it at a school, charity, research body or government institution | Yes |
| Change it, or share copies, for noncommercial purposes, with the licence text | Yes |
| Use it in a product, client work, advertising or a company website | No, ask for a [commercial licence](https://levidev.studio/tools/lekuk/support/) |
