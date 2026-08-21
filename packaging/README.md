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
| `spot-plates/rpr-*-871c.{svg,pdf}` | The PANTONE 871 C plate on its own — only the metallic elements, same artboard and position. |
| `assets/dr-cara-wordmark.{ai,pdf,svg}` | The DR·CARA wordmark on its own, vectorized from `dr-cara-logo.png`, in PANTONE 871 C. `dr-cara-wordmark-black.svg` is the one-colour black version. |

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

Two spot inks drive the system:

| Ink | Where it prints | sRGB used in the files |
| --- | --- | --- |
| **PANTONE Orange 021 C** (coated, gloss stock) | Drip label field; "Respond." and NET WT. / URL accents on the Espresso label | `#FE5000` |
| **PANTONE 871 C** (metallic gold) | Every gold element — see the plate list below | `#84754E` |

Orange 021 C is held **flat** — no gradients or tints — so it separates cleanly.

The 871 C elements are drawn with a **metallic sheen** in the composite files, which is
how the ink reads on press and what the comps show. It is still one ink: `spot-plates/`
carries the same elements **flat** at `#84754E`, and that flat plate is what the 871 C
separation is made from. If your printer would rather receive the composite flat too,
say so and I will rebuild it that way in a minute.

### What prints in metallic 871 C

- The DR·CARA wordmark and its ™ — **all four labels**
- Drip front: **"Respond."**
- Espresso front: **"Perceive."**, plus the frame keylines, "WHOLE BEAN", the italic
  tagline and the eyebrow rule
- Both backs: **"Before the room. Before the reply. / Before the reaction."**
- Espresso back: the byline, hairlines, ROAST / BEST BY labels and "MEET YOUR VIRTUAL MIND"

Every one of those sits on the 871 C plate, so the metallic elements beyond the ones
you named cost nothing extra — they were already gold, and running them in a second
gold would read as a mistake. `spot-plates/` has that plate isolated per label.

### Supporting colours (not spot)

| Role | Hex | Naive CMYK |
| --- | --- | --- |
| Espresso field (rich black) | `#0B0806` | 60 / 50 / 50 / 100 |
| Pink | `#ED1E79` | 0 / 87 / 49 / 7 |
| Cream (QR + barcode panels, "Perceive." on Drip) | `#F7F1E6` / `#FFF6EA` | 2 / 3 / 8 / 0 |
| Ink (dark type on orange) | `#1F0A02` | 60 / 70 / 80 / 85 |
| Ghost R·P·R on Drip | `#C93C05` at 45 % | — |

CMYK figures here are naive conversions of the RGB, useful only as a starting point —
take the real values from your printer's profile. Pull the Orange 021 C and 871 C
values from a current Pantone Color Bridge guide rather than from any conversion here,
and proof on the actual gloss stock before the run.

### Two things to decide with the printer

1. **The sheen is a rendition, not a second ink.** The gradient in the composite files
   stands in for the reflectivity of 871 C so the artwork reads the way it will on the
   shelf. The plate is flat; judge the real colour from a drawdown on your gloss stock.
2. **The Drip ghost R·P·R is darker than the field.** A spot ink can be tinted lighter
   but not darker, so that watermark cannot be produced from Orange 021 C alone. Either
   run it in CMYK alongside the spots, or flip it to a lighter tint of 021 C (say 70 %)
   and let it read as a highlight instead of a shadow. Tell me which and I will rebuild.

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
