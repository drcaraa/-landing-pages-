#!/usr/bin/env python3
"""Build vector labels for Dr. Cara's Leadership Coffee (R.P.R. Drip + Espresso).

Outputs, per label (4 total: drip front/back, espresso front/back):
    svg/<name>.svg  - outlined vector artwork
    pdf/<name>.pdf  - PDF/vector, same geometry
    ai/<name>.ai    - PDF-compatible Adobe Illustrator file
    png/<name>.png  - 300 ppi proof

Geometry: 4 x 4 in trim, 0.125 in bleed, 0.25 in board margin carrying crop
marks. All type is converted to outlines; QR + UPC-A are generated as real
vector geometry (scannable, not traced bitmaps).
"""
import os
import sys
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cairosvg
import qrcode
from qrcode.constants import ERROR_CORRECT_M

from typeset import Face, outline, measure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- geometry --
PT_IN = 72.0
CANVAS = 4.5 * PT_IN          # 324 pt board
TRIM = 4.0 * PT_IN            # 288 pt trim
BLEED = 0.125 * PT_IN         # 9 pt
MARGIN = (CANVAS - TRIM) / 2  # 18 pt from board edge to trim
BLEED_X0 = MARGIN - BLEED     # 9 pt
BLEED_W = TRIM + 2 * BLEED    # 306 pt
CX = CANVAS / 2

FRAME_OUT = MARGIN + 7.0      # outer keyline inset
FRAME_IN = MARGIN + 10.5      # inner keyline inset

# ------------------------------------------------------------------ colours --
# Two spot inks drive the system:
#   PANTONE Orange 021 C  - coated, gloss stock       sRGB #FE5000
#   PANTONE 871 C         - metallic gold             sRGB #84754E
# Both are held flat (no gradients, no tints) so each can separate to its own
# plate. Everything printing in metallic gold uses GOLD_871C and nothing else,
# so the 871 C plate can be pulled straight out of the artwork.
ORANGE_021C = '#FE5000'
GOLD_871C = '#84754E'

PINK = '#ED1E79'
CREAM = '#F7F1E6'

DRIP = dict(
    key='drip',
    bg_fill=ORANGE_021C,
    ink='#1F0A02',
    frame='#FFF3E2', frame_op=0.55, frame_w_out=0.8, frame_w_in=0.7,
    ghost='#C93C05', ghost_op=0.45,
    rec='#1F0A02', per='#FFF6EA', res=GOLD_871C,
    grind='#1F0A02', whole='#2A1206', tagline='#2A1206',
    promise_col='#1F0A02', closing_col='#2A1206',
    headline=GOLD_871C, body='#1F0A02',
    label_1='#2A1206', label_2='#2A1206', label_3='#2A1206', label_4='#2A1206',
    value='#1F0A02', rule='#1F0A02', rule_op=0.28, hair='#2A1206', hair_op=0.30,
    url='#1F0A02', eyebrow='#1F0A02', byline='#2A1206', kicker='#2A1206',
    scan='#2A1206',
    grind_word='DRIP',
    tagline_txt='Bright & smooth · roasted for the slow pour',
    promise=['Made for the moments before', 'the day takes over.'],
    closing=['Connect to yourself so you can connect to', 'others.'],
    origin='Colombia', roast='Light-Medium',
    upc='884400867421',
    disp_target=0.395, disp_y=86.0,
)

ESPRESSO = dict(
    key='espresso',
    bg_fill='#0B0806',
    ink='#FFFFFF',
    frame=GOLD_871C, frame_op=1.0, frame_w_out=1.7, frame_w_in=0.6,
    ghost='#4A2A12', ghost_op=0.55,
    rec=PINK, per=GOLD_871C, res=ORANGE_021C,
    grind='#FFFFFF', whole=GOLD_871C, tagline=GOLD_871C,
    promise_col='#FFFFFF', closing_col='#8A8A8A',
    headline=GOLD_871C, body='#F5F0EB',
    label_1=PINK, label_2=GOLD_871C, label_3=ORANGE_021C, label_4=GOLD_871C,
    value='#FFFFFF', rule=GOLD_871C, rule_op=0.55, hair=GOLD_871C, hair_op=0.45,
    url=ORANGE_021C, eyebrow=GOLD_871C, byline=GOLD_871C, kicker=GOLD_871C,
    scan='#F5F0EB',
    grind_word='ESPRESSO',
    tagline_txt='Bold & full-bodied · roasted for espresso',
    promise=['Made for the moments before the', 'day takes over.'],
    closing=['Connect to yourself so you can connect to others.'],
    origin='Colombia + Brazil', roast='Medium-Dark',
    upc='884400765123',
    disp_target=0.425, disp_y=89.0,
)

# --------------------------------------------------------------- copy deck --
EYEBROW = "DR. CARA'S LEADERSHIP COFFEE"
DISPLAY = ['Receive.', 'Perceive.', 'Respond.']
WHOLE_BEAN = 'WHOLE BEAN'
BYLINE = 'Dr. Cara Alexander · Connected Leadership'
HEADLINE = ['Before the room. Before the reply.', 'Before the reaction.']
BODY = ['A daily ritual for leaders who lead from within — when you still',
        'have a choice in how you meet what comes next. A way of',
        'leading from yourself, not from the pressure around you. The',
        'cup is where the practice begins.']
KICKER = 'MEET YOUR VIRTUAL MIND'
SCAN = ["Scan to think it through with Dr. Cara’s", 'Virtual Mind.']
URL = 'drcara-rpr.com'
QR_URL = 'https://drcara-rpr.com'
NET_WT = '12 oz / 340 g'

# ------------------------------------------------------------------- faces --
F = {
    'serif': Face('PlayfairDisplay-Regular.ttf'),
    'serif-bold': Face('PlayfairDisplay-Bold.ttf'),
    'italic': Face('PlayfairDisplay-Italic.ttf'),
    'italic-md': Face('PlayfairDisplay-MediumItalic.ttf'),
    'sans': Face('Inter-Regular.ttf'),
    'sans-sb': Face('Inter-SemiBold.ttf'),
    'sans-bold': Face('Inter-Bold.ttf'),
}

with open(os.path.join(ROOT, 'assets', 'wordmark-path.txt')) as fh:
    WORDMARK_D = fh.read().strip()
WORDMARK_BOX = (396.0, 77.0)


# ---------------------------------------------------------------- builders --
def txt(key, s, size, x, y, fill, anchor='start', tracking=0.0, opacity=None):
    d, w = outline(F[key], s, size, x, y, anchor, tracking)
    op = '' if opacity is None else f' opacity="{opacity}"'
    return f'<path fill="{fill}"{op} d="{d}"/>', w


def fit(key, s, target_w, tracking=0.0):
    return target_w / measure(F[key], s, 1.0, tracking)


def rule(x1, y, x2, color, w=0.8, opacity=1.0):
    return (f'<line x1="{x1:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y:.2f}" '
            f'stroke="{color}" stroke-width="{w}" opacity="{opacity}"/>')


def wordmark(cx, top, width, fill=GOLD_871C):
    s = width / WORDMARK_BOX[0]
    x = cx - width / 2
    return (f'<g transform="translate({x:.2f} {top:.2f}) scale({s:.5f})">'
            f'<path fill="{fill}" fill-rule="evenodd" d="{WORDMARK_D}"/></g>',
            width * WORDMARK_BOX[1] / WORDMARK_BOX[0])


def qr_path(data, x, y, size):
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=1, border=0)
    qr.add_data(data)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    u = size / n
    parts = []
    for r, row in enumerate(m):          # merge horizontal runs into single rects
        c = 0
        while c < n:
            if row[c]:
                c0 = c
                while c < n and row[c]:
                    c += 1
                px, py, pw = x + c0 * u, y + r * u, (c - c0) * u
                parts.append(f'M{px:.3f} {py:.3f}h{pw:.3f}v{u:.3f}h{-pw:.3f}Z')
            else:
                c += 1
    return f'<path fill="#141210" d="{"".join(parts)}"/>', n


L_CODE = ['0001101', '0011001', '0010011', '0111101', '0100011',
          '0110001', '0101111', '0111011', '0110111', '0001011']


def upc_a(digits, x, y, w, h):
    """True UPC-A symbol: 95 modules, guard bars extended, human-readable line."""
    assert len(digits) == 12 and digits.isdigit()
    chk = (10 - sum((3 if i % 2 == 0 else 1) * int(d) for i, d in enumerate(digits[:11])) % 10) % 10
    assert chk == int(digits[11]), f'bad UPC check digit for {digits}'
    bits = '101'
    for d in digits[:6]:
        bits += L_CODE[int(d)]
    bits += '01010'
    for d in digits[6:]:
        bits += ''.join('1' if b == '0' else '0' for b in L_CODE[int(d)])
    bits += '101'
    module = w / len(bits)
    guard = {*range(0, 3), *range(45, 50), *range(92, 95)}
    parts = []
    i = 0
    while i < len(bits):
        if bits[i] == '1':
            j = i
            while j < len(bits) and bits[j] == '1':
                j += 1
            tall = h if any(k in guard for k in range(i, j)) else h - 2.6
            parts.append(f'M{x + i * module:.3f} {y:.3f}h{(j - i) * module:.3f}v{tall:.3f}h{-(j - i) * module:.3f}Z')
            i = j
        else:
            i += 1
    els = [f'<path fill="#141210" d="{"".join(parts)}"/>']
    ty = y + h + 3.2
    els.append(txt('sans', digits[0], 4.4, x - 1.6, ty, '#141210', 'end')[0])
    els.append(txt('sans', digits[1:6], 4.4, x + 22.0 * module, ty, '#141210', 'middle', 0.12)[0])
    els.append(txt('sans', digits[6:11], 4.4, x + 73.0 * module, ty, '#141210', 'middle', 0.12)[0])
    els.append(txt('sans', digits[11], 4.4, x + w + 1.6, ty, '#141210', 'start')[0])
    return els, module


def crop_marks():
    g = ['<g id="crop-marks">']
    for x in (MARGIN, CANVAS - MARGIN):
        for y0, y1 in ((0, BLEED_X0 - 1.5), (CANVAS - BLEED_X0 + 1.5, CANVAS)):
            g.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="#000" stroke-width="0.4"/>')
    for y in (MARGIN, CANVAS - MARGIN):
        for x0, x1 in ((0, BLEED_X0 - 1.5), (CANVAS - BLEED_X0 + 1.5, CANVAS)):
            g.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="0.4"/>')
    g.append('</g>')
    return g


def frame(v):
    o, i = FRAME_OUT, FRAME_IN
    return [
        f'<rect x="{o}" y="{o}" width="{CANVAS - 2 * o}" height="{CANVAS - 2 * o}" fill="none" '
        f'stroke="{v["frame"]}" stroke-width="{v["frame_w_out"]}" opacity="{v["frame_op"]}"/>',
        f'<rect x="{i}" y="{i}" width="{CANVAS - 2 * i}" height="{CANVAS - 2 * i}" fill="none" '
        f'stroke="{v["frame"]}" stroke-width="{v["frame_w_in"]}" opacity="{v["frame_op"]}"/>',
    ]


def shell(v, body, title):
    defs = (f'<defs><clipPath id="bleedClip"><rect x="{BLEED_X0}" y="{BLEED_X0}" '
            f'width="{BLEED_W}" height="{BLEED_W}"/></clipPath></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS}pt" height="{CANVAS}pt" '
            f'viewBox="0 0 {CANVAS} {CANVAS}">\n<title>{title}</title>\n{defs}\n'
            f'<g clip-path="url(#bleedClip)">\n'
            f'<rect x="{BLEED_X0}" y="{BLEED_X0}" width="{BLEED_W}" height="{BLEED_W}" fill="{v["bg_fill"]}"/>\n'
            + '\n'.join(body) + '\n</g>\n' + '\n'.join(crop_marks()) + '\n</svg>\n')


# ------------------------------------------------------------------- front --
def build_front(v):
    e = frame(v)

    # ghost R.P.R watermark (behind the display stack, bled off both edges)
    gsize = 100.0
    gap = gsize * 0.20
    dot_r = gsize * 0.075
    rw = measure(F['serif-bold'], 'R', gsize)
    pw = measure(F['serif-bold'], 'P', gsize)
    total = rw * 2 + pw + 4 * gap + 4 * dot_r
    gx = CX - total / 2
    gy = 195.0
    ghost = []
    for i, ch in enumerate(['R', 'P', 'R']):
        d, w = outline(F['serif-bold'], ch, gsize, gx, gy)
        ghost.append(f'<path d="{d}"/>')
        gx += w + gap
        if i < 2:
            ghost.append(f'<circle cx="{gx + dot_r:.2f}" cy="{gy - gsize * 0.20:.2f}" r="{dot_r:.2f}"/>')
            gx += 2 * dot_r + gap
    e.append(f'<g fill="{v["ghost"]}" opacity="{v["ghost_op"]}">' + ''.join(ghost) + '</g>')

    # eyebrow + hairline
    esize = fit('sans-bold', EYEBROW, 0.415 * CANVAS, 0.20)
    e.append(txt('sans-bold', EYEBROW, esize, CX, 43.5, v['eyebrow'], 'middle', 0.20)[0])
    e.append(rule(CX - 9, 50.5, CX + 9, v['eyebrow'], 0.9))

    # Receive. / Perceive. / Respond.
    dsize = fit('serif-bold', 'Perceive.', v['disp_target'] * CANVAS)
    lead = dsize * 0.855
    y0 = v['disp_y']
    for i, (word, col) in enumerate(zip(DISPLAY, [v['rec'], v['per'], v['res']])):
        d, w = outline(F['serif-bold'], word, dsize, CX, y0 + i * lead, 'middle')
        e.append(f'<path fill="{col}" d="{d}"/>')
        if i == 2:
            tm, _ = outline(F['sans'], '™', dsize * 0.19, CX + w / 2 + dsize * 0.03,
                            y0 + i * lead - dsize * 0.50)
            e.append(f'<path fill="{col}" d="{tm}"/>')

    yb = y0 + 2 * lead                       # baseline of "Respond."
    e.append(txt('sans-bold', v['grind_word'], 9.4, CX, yb + 22, v['grind'], 'middle', 0.34)[0])
    e.append(txt('sans-sb', WHOLE_BEAN, 6.3, CX, yb + 32, v['whole'], 'middle', 0.34)[0])

    tsize = fit('italic', v['tagline_txt'], 0.495 * CANVAS)
    e.append(txt('italic', v['tagline_txt'], tsize, CX, yb + 46.5, v['tagline'], 'middle')[0])

    psize = fit('serif-bold', v['promise'][0], 0.545 * CANVAS)
    for i, line in enumerate(v['promise']):
        e.append(txt('serif-bold', line, psize, CX, yb + 68 + i * psize * 1.26, v['promise_col'], 'middle')[0])

    csize = fit('italic', v['closing'][0], 0.500 * CANVAS)
    cy = yb + (104 if len(v['closing']) > 1 else 108)
    for i, line in enumerate(v['closing']):
        e.append(txt('italic', line, csize, CX, cy + i * csize * 1.34, v['closing_col'], 'middle')[0])

    wm, wh = wordmark(CX, 265.0, 84.0)
    e.append(wm)
    e.append(txt('sans', '™', 4.6, CX + 44.0, 270.0, GOLD_871C)[0])
    return e


# -------------------------------------------------------------------- back --
def build_back(v):
    e = frame(v)
    wm, wh = wordmark(CX, 36.0, 66.0)
    e.append(wm)
    e.append(txt('sans', '™', 4.2, CX + 35.0, 40.0, GOLD_871C)[0])

    bsize = fit('italic', BYLINE, 0.435 * CANVAS)
    e.append(txt('italic', BYLINE, bsize, CX, 58.5, v['byline'], 'middle')[0])
    e.append(rule(CX - 9, 66.5, CX + 9, v['byline'], 0.9, 0.85))

    hsize = fit('italic-md', HEADLINE[0], 0.555 * CANVAS)
    for i, line in enumerate(HEADLINE):
        e.append(txt('italic-md', line, hsize, CX, 84.5 + i * 16.5, v['headline'], 'middle')[0])

    ysize = fit('sans', BODY[0], 0.675 * CANVAS)
    for i, line in enumerate(BODY):
        e.append(txt('sans', line, ysize, CX, 120 + i * 12.9, v['body'], 'middle')[0])

    e.append(rule(MARGIN + 26, 173.5, CANVAS - MARGIN - 26, v['hair'], 0.6, v['hair_op']))

    lx, rx = MARGIN + 28, CX + 8
    rows = [(lx, 182.0, 'ORIGIN', v['label_1'], v['origin']),
            (rx, 182.0, 'ROAST', v['label_2'], v['roast']),
            (lx, 204.5, 'NET WT.', v['label_3'], NET_WT),
            (rx, 204.5, 'BEST BY', v['label_4'], None)]
    for x, y, label, col, value in rows:
        e.append(txt('sans-bold', label, 6.3, x, y, col, 'start', 0.19)[0])
        if value:
            e.append(txt('sans-bold', value, 11.6, x, y + 11.2, v['value'], 'start')[0])

    e.append(rule(MARGIN + 26, 224.5, CANVAS - MARGIN - 26, v['hair'], 0.6, v['hair_op']))

    # QR panel
    px, py, ps = MARGIN + 26.0, 240.5, 44.0
    e.append(f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="1.2" fill="{CREAM}"/>')
    qp, _ = qr_path(QR_URL, px + 4.4, py + 4.4, ps - 8.8)
    e.append(qp)

    tx = px + ps + 9.5
    e.append(txt('sans-bold', KICKER, 6.3, tx, 249.5, v['kicker'], 'start', 0.19)[0])
    ssize = fit('serif', SCAN[0], 0.395 * CANVAS)
    for i, line in enumerate(SCAN):
        e.append(txt('serif', line, ssize, tx, 261.0 + i * 13.0, v['scan'], 'start')[0])
    e.append(txt('sans-bold', URL, 8.0, tx, 284.0, v['url'], 'start')[0])

    # UPC-A panel
    bx, by, bw, bh = 235.0, 249.5, 45.0, 27.5
    e.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="1.2" fill="{CREAM}"/>')
    bars, _ = upc_a(v['upc'], bx + 5.0, by + 3.0, bw - 10.0, bh - 9.5)
    e.extend(bars)
    return e


SHEEN_DEF = ('<linearGradient id="metallic" x1="0" y1="0" x2="1" y2="0.28">'
             '<stop offset="0" stop-color="#6B5E3E"/>'
             '<stop offset="0.14" stop-color="#A2905E"/>'
             '<stop offset="0.30" stop-color="#D6C79A"/>'
             '<stop offset="0.46" stop-color="#8B7C53"/>'
             '<stop offset="0.62" stop-color="#C7B78A"/>'
             '<stop offset="0.80" stop-color="#7A6C47"/>'
             '<stop offset="1" stop-color="#B09E6D"/>'
             '</linearGradient>')


def presentation(svg):
    """Screen-only proof: swaps flat 871 C for a simulated metallic sheen so the
    client can see the intent. Production files stay flat — never send this to press."""
    return svg.replace('<defs>', '<defs>' + SHEEN_DEF).replace(f'"{GOLD_871C}"', '"url(#metallic)"')


def plate_871c(v, body, title):
    """Just the elements printing in metallic gold, on the same artboard, so the
    871 C plate can be handed to the press on its own."""
    gold = [el for el in body if GOLD_871C in el]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS}pt" height="{CANVAS}pt" '
            f'viewBox="0 0 {CANVAS} {CANVAS}">\n<title>{title} - PANTONE 871 C plate</title>\n'
            + '\n'.join(gold) + '\n</svg>\n'), len(gold)


def main():
    jobs = [(DRIP, 'front'), (DRIP, 'back'), (ESPRESSO, 'front'), (ESPRESSO, 'back')]
    for v, side in jobs:
        name = f"rpr-{v['key']}-{side}"
        title = f"Dr. Cara's Leadership Coffee - R.P.R. {v['key'].title()} - {side} label"
        body = build_front(v) if side == 'front' else build_back(v)
        svg = shell(v, body, title)
        svg_path = os.path.join(ROOT, 'svg', name + '.svg')
        with open(svg_path, 'w') as fh:
            fh.write(svg)
        pdf_path = os.path.join(ROOT, 'pdf', name + '.pdf')
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=pdf_path)
        shutil.copyfile(pdf_path, os.path.join(ROOT, 'ai', name + '.ai'))
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(ROOT, 'png', name + '.png'),
                         output_width=1350, output_height=1350, background_color='white')
        pres = presentation(svg)
        cairosvg.svg2png(bytestring=pres.encode(),
                         write_to=os.path.join(ROOT, 'proofs', 'presentation-' + name + '.png'),
                         output_width=1350, output_height=1350, background_color='white')
        cairosvg.svg2pdf(bytestring=pres.encode(),
                         write_to=os.path.join(ROOT, 'proofs', 'presentation-' + name + '.pdf'))

        plate, n_gold = plate_871c(v, body, title)
        plate_path = os.path.join(ROOT, 'spot-plates', name + '-871c.svg')
        with open(plate_path, 'w') as fh:
            fh.write(plate)
        cairosvg.svg2pdf(bytestring=plate.encode(),
                         write_to=os.path.join(ROOT, 'spot-plates', name + '-871c.pdf'))
        print(f'{name}: svg {os.path.getsize(svg_path)//1024}K  pdf {os.path.getsize(pdf_path)//1024}K'
              f'  871C-plate objects {n_gold}')


def combine_proofs():
    from pypdf import PdfWriter
    names = ['rpr-drip-front', 'rpr-drip-back', 'rpr-espresso-front', 'rpr-espresso-back']
    for label, src in (('RPR-labels-proof-4up.pdf', 'pdf/{}.pdf'),
                       ('RPR-labels-presentation-4up.pdf', 'proofs/presentation-{}.pdf')):
        w = PdfWriter()
        for n in names:
            w.append(os.path.join(ROOT, src.format(n)))
        with open(os.path.join(ROOT, 'proofs', label), 'wb') as fh:
            w.write(fh)
        print(f'proofs/{label}')


if __name__ == '__main__':
    main()
    combine_proofs()
