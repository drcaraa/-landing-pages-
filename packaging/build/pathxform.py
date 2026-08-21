"""Apply an affine transform to SVG path data, producing absolute-coordinate output."""
import re

TOK = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+(?:[eE][-+]?\d+)?)')

def tokenize(d):
    out = []
    for m in TOK.finditer(d):
        out.append(m.group(1) if m.group(1) else float(m.group(2)))
    return out

def transform_path(d, a, b, c, dd, e, f, prec=3):
    """matrix(a b c d e f): x' = a*x + c*y + e ; y' = b*x + d*y + f"""
    def pt(x, y):
        return (a * x + c * y + e, b * x + dd * y + f)
    def vec(x, y):
        return (a * x + c * y, b * x + dd * y)

    toks = tokenize(d)
    i = 0
    cmd = None
    cx = cy = 0.0          # current point in source space
    sx = sy = 0.0          # subpath start in source space
    out = []

    def emit(letter, *coords):
        out.append(letter + ' '.join(f'{v:.{prec}f}' for v in coords))

    while i < len(toks):
        t = toks[i]
        if isinstance(t, str):
            cmd = t
            i += 1
            if cmd in 'Zz':
                out.append('Z')
                cx, cy = sx, sy
                continue
        nums = []
        need = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4, 'T': 2, 'A': 7}[cmd.upper()]
        while len(nums) < need:
            nums.append(toks[i]); i += 1
        rel = cmd.islower()
        u = cmd.upper()
        if u == 'M':
            x, y = (cx + nums[0], cy + nums[1]) if rel else (nums[0], nums[1])
            emit('M', *pt(x, y)); cx, cy = x, y; sx, sy = x, y
            cmd = 'l' if rel else 'L'
        elif u in ('L', 'T'):
            x, y = (cx + nums[0], cy + nums[1]) if rel else (nums[0], nums[1])
            emit('L' if u == 'L' else 'T', *pt(x, y)); cx, cy = x, y
        elif u == 'H':
            x = cx + nums[0] if rel else nums[0]
            emit('L', *pt(x, cy)); cx = x
        elif u == 'V':
            y = cy + nums[0] if rel else nums[0]
            emit('L', *pt(cx, y)); cy = y
        elif u == 'C':
            p = [(cx + nums[0], cy + nums[1]), (cx + nums[2], cy + nums[3]), (cx + nums[4], cy + nums[5])] if rel \
                else [(nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])]
            emit('C', *pt(*p[0]), *pt(*p[1]), *pt(*p[2])); cx, cy = p[2]
        elif u in ('S', 'Q'):
            p = [(cx + nums[0], cy + nums[1]), (cx + nums[2], cy + nums[3])] if rel \
                else [(nums[0], nums[1]), (nums[2], nums[3])]
            emit(u, *pt(*p[0]), *pt(*p[1])); cx, cy = p[1]
        else:
            raise ValueError('arc not supported')
    return ' '.join(out).replace('M', 'M ').replace('L', 'L ').replace('C', 'C ').replace('Z', 'Z ').strip()
