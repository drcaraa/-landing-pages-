# R.P.R. Coffee Labels — Vector Artwork

Vector rebuilds of the four Dr. Cara's Leadership Coffee label comps (R.P.R. Drip
and R.P.R. Espresso, front and back). Everything here is real vector geometry —
no traced bitmaps, no embedded raster images, no font dependencies.

## What to hand the printer

| File | Use |
| --- | --- |
| `ai/rpr-*.ai` | **Adobe Illustrator (PDF-compatible).** Opens natively in Illustrator CS4+ and in any PDF tool. This is the master. |
| `pdf/rpr-*.pdf` | Identical artwork as plain PDF, for printers who ask for PDF. |
| `svg/rpr-*.svg` | Same artwork as SVG, for web/preview or non-Adobe editors (Affinity, Inkscape, Figma). |
| `png/rpr-*.png` | 300 ppi flattened proofs — for review only, not for print. |
| `proofs/RPR-labels-proof-4up.pdf` | All four labels in one 4-page PDF for sign-off. |
| `assets/dr-cara-wordmark.{ai,pdf,svg}` | The DR·CARA wordmark on its own, vectorized from `dr-cara-logo.png`. |

The four labels:

- `rpr-drip-front` / `rpr-drip-back` — orange, Colombia, Light-Medium
- `rpr-espresso-front` / `rpr-espresso-back` — black/gold, Colombia + Brazil, Medium-Dark

## Specs

- **Trim:** 4 × 4 in (288 × 288 pt), square
- **Bleed:** 0.125 in on all four sides — artwork extends to 4.25 × 4.25 in
- **Artboard:** 4.5 × 4.5 in (324 × 324 pt), i.e. trim + bleed + a 0.25 in board
  margin that carries the crop marks
- **Safe area:** keep live copy inside the inner keyline (0.146 in inside trim)
- **Crop marks:** grouped as `crop-marks` in the SVG / a separate top-level group
  in the .ai — delete it if your press adds its own marks
- **Color space:** RGB (see conversion table below)
- **Type:** fully converted to outlines. Nothing to install, nothing to reflow.
- **Resolution:** n/a — it's vector, scale it to any size without loss

## Color

| Role | Hex | CMYK starting point |
| --- | --- | --- |
| RPR Orange field (radial: center → edge) | `#FA6A22` → `#EC4907` | 0 / 72 / 92 / 0 → 0 / 82 / 96 / 0 |
| Espresso black field (radial) | `#14100B` → `#050403` | 60 / 50 / 50 / 100 |
| Gold (rules, type) | `#C9A850` | 20 / 31 / 79 / 3 |
| Gold gradient (wordmark, "Perceive.") | `#EFD289` → `#D8B45E` → `#BE8F35` | — |
| Pink | `#ED1E79` | 0 / 95 / 26 / 0 |
| Orange accent | `#F26B1F` | 0 / 72 / 92 / 0 |
| Cream (panels, "Perceive." on drip) | `#F7F1E6` / `#FFF6EA` | 2 / 3 / 8 / 0 |
| Ink (dark type on orange) | `#1F0A02` | 60 / 70 / 80 / 85 |
| Pale khaki (headline on orange) | `#EADD9F` | 10 / 8 / 45 / 0 |

CMYK values are starting points, not press-ready separations — convert against
your printer's profile (US Web Coated SWOP or whatever the press runs) and pull a
proof before the run. The espresso field should be a **rich black**, not 100 K.

## Type

| Use | Font | Weight |
| --- | --- | --- |
| "Receive. Perceive. Respond.", promise lines | Playfair Display | Bold |
| Headline + taglines (italic) | Playfair Display Italic | Regular / Medium |
| "Scan to think it through…" | Playfair Display | Regular |
| Body copy, spec labels, DRIP / ESPRESSO, URL | Inter | Regular / SemiBold / Bold |

Both families are SIL Open Font License and are included in `fonts/` with their
licenses, so the artwork can be re-set without a font purchase. The comps were
matched by eye — if the original designer used a different licensed serif, swap
the face in the build script and rebuild.

## Codes

- **QR** encodes `https://drcara-rpr.com` — generated as vector modules
  (ECC level M), verified to decode from the 300 ppi proof.
- **UPC-A** `8 84400 86742 1` (Drip) and `8 84400 76512 3` (Espresso) — generated
  as a true UPC-A symbol with valid check digits, verified to decode.

⚠️ **Barcode size.** The comps draw the UPC at roughly **33 % magnification**
(≈0.49 in of bars). GS1 requires 80–200 % for retail point-of-sale — a nominal
UPC-A is 1.469 in wide, minimum 1.175 in. It decodes from a clean 300 ppi file,
but at this size it may fail on a real scanner, especially printed on a matte or
kraft bag. Recommend enlarging the barcode block to ≥1.175 in wide before the run
(and keeping the light quiet zone around it). Say the word and I'll rebuild the
backs at compliant size.

## Rebuilding / editing

Type is outlined in the deliverables, so copy changes are easiest to make at the
source and re-export:

```bash
cd packaging/build
pip install cairosvg fonttools uharfbuzz qrcode
python3 build_labels.py     # writes svg/, pdf/, ai/, png/
```

- Copy, colors, sizes and positions all live at the top of `build_labels.py`.
- `typeset.py` shapes text with HarfBuzz and converts glyphs to outlines.
- `assets/wordmark-path.txt` is the traced DR·CARA wordmark path.

For one-off tweaks in Illustrator, edit the `.ai` directly — every element is a
selectable path.

## Known differences from the comps

These are reconstructions, not traces: the comps were supplied as flattened
images, so measurements, fonts and colors were matched visually. Before print,
check the color swatches against the brand standard, and confirm the serif
matches the intended face.
