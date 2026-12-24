"""Fast proof: draw one master's glyphs as SVG. preview.py out.html t 'text' ..."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sources'))
from letters import Design, glyph
import pathops
N = {' ': 'space'}
def d_of(c):
    s = f'M{c[0][0]:.1f} {c[0][1]:.1f}'
    for g in c[1]: s += ('L' if g[0] == 'l' else 'C') + ' '.join(f'{x:.1f} {y:.1f}' for x, y in g[1:])
    return s + 'Z'
def line(D, text, px=150, outline=False):
    x = 0; p = []
    for ch in text:
        g = glyph(D, ch); p.append(f'<path transform="translate({x:.1f} 0)" d="{"".join(d_of(c) for c in g.c)}"/>'); x += g.adv
    st = 'fill="none" stroke="#000" stroke-width="3"' if outline else 'fill="#111" fill-rule="nonzero"'
    return f'<svg width="{x*px/1000:.0f}" height="{px*1.12:.0f}" viewBox="0 -790 {x:.0f} 1120" {st}><g transform="scale(1 -1)">{"".join(p)}</g></svg>'
if __name__ == '__main__':
    out, t = sys.argv[1], float(sys.argv[2]); D = Design(t)
    def row(a):
        o = a.startswith('~'); a = a.lstrip('~'); px = 210 if len(a) < 18 else 150
        if a[0] == '@' and ':' in a: px, a = a[1:].split(':', 1); px = int(px)
        return '<div>' + line(D, a, px, o) + '</div>'
    rows = ''.join(row(a) for a in sys.argv[3:])
    open(out, 'w').write(f'<!doctype html><meta charset=utf-8><style>body{{margin:0;padding:16px 30px;background:#fff;width:1540px}}div{{white-space:nowrap}}svg{{display:block}}</style>{rows}')
