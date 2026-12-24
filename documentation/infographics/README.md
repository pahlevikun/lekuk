# Infographics

Deterministic SVG, following the [studio infographic standard](https://github.com/pahlevikun/levidev-studio-creation-standard/tree/main/infographics). Rebuild with `make brand`.

## `lekuk-anatomy.svg` (1500×1000)

- **Takeaway (5s):** one bend and one flat cut repeat across the letters.
- **Visual job:** explain the parts. **Layout family:** annotated anatomy of one word.
- **Evidence pack:** verified. Outlines and metrics come from `sources/Lekuk-Bold.ufo`; the letter lists match `sources/design/lekuk_glyphs.py` as described in the README.
- **Method:** deterministic vector, text as Lekuk outlines, four direct labels.
- **Not verified:** legibility at thumbnail size is weak for the sublabels.

## `lekuk-styles.svg` (1500×1000)

- **Takeaway (5s):** five weights, each upright and italic.
- **Visual job:** compare styles. **Layout family:** one row per weight, upright beside italic.
- **Evidence pack:** verified. Every sample is drawn from its own UFO master.
- **Method:** deterministic vector, text as Lekuk outlines.
