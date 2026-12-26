#!/usr/bin/env python3
"""Draw the Talks page bookshelf as one isometric wooden bookcase.

Usage: python3 tools/isoshelf.py [src/pages/Talks.dc.html]
It collects every <div class="book"> on the page (newest first, the order the page keeps them),
draws them on the shelves of an isometric bookcase (an inline SVG, ten books a shelf, newest
shelf on top) with a few GelasTinta things on and around it, and keeps the book blocks as the
pop out cards. The page's own shelf script still does the picking (data-pick, data-shelf),
so the arrows, keys and the page flip sound keep working. Safe to rerun: it rebuilds the block
between <div class="shelf-stack ..."> and <!-- /shelf-stack --> and its CSS and JS markers.
Use this instead of tools/shelves.py, which would put the flat shelves back.
"""
import html, math, re, sys

PAGE = sys.argv[1] if len(sys.argv) > 1 else 'src/pages/Talks.dc.html'
PER = 10
C, S = math.cos(math.radians(30)), 0.5
INK = '#10131C'
BW, GAP, BD = 46, 3, 84            # book width (X), gap, depth (Y)
D, T, PT, H = 100, 14, 14, 272     # case inner depth, panel thickness, plank thickness, clear height of a shelf
PLINTH = 22
OX, OY = 0, 0                      # filled in later


def P(x, y, z):
    return ((x + y) * C + OX, (x - y) * S - z + OY)


def pts(*ps):
    return ' '.join(f'{a:.1f},{b:.1f}' for a, b in (P(*p) for p in ps))


def poly(ps, fill, extra=''):
    return f'<polygon points="{pts(*ps)}" fill="{fill}" {extra}/>'


def shade(hexc, k):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, round(v * k)))
    return '#%02X%02X%02X' % (f(r), f(g), f(b))


def box(x, y, z, w, d, h, top, front, right, cls='e'):
    """the three faces of an axis aligned box you can see: top, front (min y) and right (max x)"""
    return (poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top, f'class="{cls}"') +
            poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], front, f'class="{cls}"') +
            poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right, f'class="{cls}"'))


def wood_top(x, y, z, w, d, seed=1):
    """a plank's top face with grain"""
    s = poly([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], '#E7BD82', 'class="e"')
    for k in range(3):
        yy = y + d * (0.22 + 0.28 * k)
        a = ' '.join('%.1f,%.1f' % P(x + 6 + (w - 12) * i / 10, yy + 1.6 * math.sin(i * 1.3 + seed + k), z) for i in range(11))
        s += f'<polyline points="{a}" class="gr"/>'
    return s


def wood_front(x, y, z, w, h, seed=1, fill='#D19D5E'):
    s = poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], fill, 'class="e"')
    zz = z + h * 0.5
    a = ' '.join('%.1f,%.1f' % P(x + 8 + (w - 16) * i / 12, y, zz + 1.2 * math.sin(i * 1.1 + seed)) for i in range(13))
    s += f'<polyline points="{a}" class="gr"/>'
    return s


def wood_side(x, y0, y1, z0, z1, fill='#D8A666', n=4, seed=2):
    """a panel face at constant x (facing +x) with grain running up"""
    s = poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], fill, 'class="e"')
    for k in range(n):
        yy = y0 + (y1 - y0) * (k + 0.6) / (n + 0.4)
        a = ' '.join('%.1f,%.1f' % P(x, yy + 1.8 * math.sin(i * 0.9 + k + seed), z0 + 10 + (z1 - z0 - 20) * i / 14) for i in range(15))
        s += f'<polyline points="{a}" class="gr"/>'
    return s


def cyl(x, y, z, r, h, side, top, rim=INK):
    """an upright cylinder: side band, then the top ellipse"""
    cx, cy = P(x, y, z); rx, ry = r * math.sqrt(2) * C, r * math.sqrt(2) * S
    tx, ty = P(x, y, z + h)
    return (f'<path d="M{cx - rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {cx + rx:.1f},{cy:.1f} L{tx + rx:.1f},{ty:.1f} L{tx - rx:.1f},{ty:.1f} Z" fill="{side}" class="e"/>'
            f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top}" class="e"/>')


def face_text(x, y, z, txt, size, fill, anchor='start', weight=700, family="'Titillium Web',system-ui,sans-serif", vertical=False, extra=''):
    """text lying on a front face (constant y): local x runs along +X, local y runs down"""
    ox, oy = P(x, y, z)
    rot = ' rotate(90)' if vertical else ''
    return (f'<g transform="matrix({C:.4f} {S:.4f} 0 1 {ox:.1f} {oy:.1f})"><text transform="translate(0 0){rot}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" font-family="{family}" {extra}>{txt}</text></g>')


def book_svg(i, b, x, z):
    y = 8
    h = b['h']
    c, t, b1, b2 = b['c'], b['t'], b['b1'], b['b2']
    g = [f'<g class="ib" data-ib="{i}" data-pick="{i}" role="button" tabindex="0" aria-label="{esc(b["label"])}">']
    g.append(f'<polygon points="{pts((x, y + BD, z), (x + BW, y + BD, z), (x + BW, y, z), (x, y, z))}" class="ib-sh"/>')
    g.append(poly([(x + BW, y, z), (x + BW, y + BD, z), (x + BW, y + BD, z + h), (x + BW, y, z + h)], shade(c, .8), 'class="e"'))
    g.append(poly([(x, y, z + h), (x + BW, y, z + h), (x + BW, y + BD, z + h), (x, y + BD, z + h)], '#FBF3E2', 'class="e"'))
    g.append(poly([(x, y, z + h), (x + BW, y, z + h), (x + BW, y + 4, z + h), (x, y + 4, z + h)], c, 'class="e"'))
    g.append(poly([(x, y, z), (x + BW, y, z), (x + BW, y, z + h), (x, y, z + h)], c, 'class="e sp"'))
    # one band at the foot, the number on a small label at the head
    g.append(poly([(x, y, z + 12), (x + BW, y, z + 12), (x + BW, y, z + 18), (x, y, z + 18)], b1, ''))
    g.append(poly([(x, y, z + 21), (x + BW, y, z + 21), (x + BW, y, z + 23), (x, y, z + 23)], b2, ''))
    g.append(poly([(x + 8, y, z + h - 10), (x + BW - 8, y, z + h - 10), (x + BW - 8, y, z + h - 30), (x + 8, y, z + h - 30)], '#FBF9F4', 'class="e thin"'))
    g.append(face_text(x + BW / 2, y, z + h - 24, esc(b['n']), 12.5, INK, 'middle', 700, "'Ubuntu Mono',ui-monospace,monospace"))
    words, avail, size = b['short'], h - 66, 16
    per = int(avail / (size * 0.54))
    lines = [words]
    if len(words) > per:
        # two lines, split at the space nearest the middle
        sp = [k for k, ch in enumerate(words) if ch == ' ']
        cut = min(sp, key=lambda k: abs(k - len(words) / 2)) if sp else len(words) // 2
        lines = [words[:cut].strip(), words[cut:].strip()]
        size = 14.5
    for k, ln in enumerate(lines):
        off = (k - (len(lines) - 1) / 2) * (size * 1.08)
        g.append(face_text(x + BW / 2 - off - size * 0.36, y, z + h - 40, esc(ln), size, t, 'start', 800, vertical=True))
    g.append('</g>')
    return ''.join(g)


def esc(s):
    return html.escape(s, quote=True)


def parse_books(s):
    m = re.search(r'<div class="shelf-stack[^"]*">.*?</div><!-- /shelf-stack -->', s, re.S)
    if not m: raise SystemExit('no shelf-stack block')
    blocks = re.findall(r'<div class="book(?: open)?" data-book=.*?</a></div>', m.group(0), re.S)
    books = []
    for k, bl in enumerate(blocks):
        st = re.search(r'style="([^"]*)"', bl).group(1)
        var = dict(re.findall(r'--(\w+):([^;]+)', st))
        n = re.search(r'class="sp-n">([^<]*)<', bl).group(1)
        short = html.unescape(re.search(r'class="sp-t">([^<]*)<', bl).group(1))
        label = html.unescape(re.search(r'aria-label="([^"]*)"', bl).group(1))
        hp = float(var.get('h', '94%').rstrip('%')) / 100
        hh = 234 + (k * 5 % 4) * 5
        books.append(dict(block=bl, c=var.get('c', '#FFFFFF'), t=var.get('t', INK), b1=var.get('b1', INK), b2=var.get('b2', '#888888'), n=n, short=short, label=label, h=hh))
    return m, books


def scene(books):
    rows = [books[k:k + PER] for k in range(0, len(books), PER)]
    nrow = len(rows)
    L = PER * (BW + GAP) + 10
    ztop = PLINTH + nrow * (PT + H) + PT       # top of the top plank
    parts = []
    # floor shadow
    parts.append(f'<polygon points="{pts((-T - 30, -40, 0), (L + T + 40, -40, 0), (L + T + 40, D + 30, 0), (-T - 30, D + 30, 0))}" class="flr"/>')
    # back panel, left panel inner face, plinth
    parts.append(poly([(-T, D, 0), (L + T, D, 0), (L + T, D, ztop), (-T, D, ztop)], '#B57F48', 'class="e"'))
    for k in range(1, 8):
        xx = -T + (L + 2 * T) * k / 8
        parts.append(f'<line x1="{P(xx, D, PLINTH)[0]:.1f}" y1="{P(xx, D, PLINTH)[1]:.1f}" x2="{P(xx, D, ztop - 2)[0]:.1f}" y2="{P(xx, D, ztop - 2)[1]:.1f}" class="bk"/>')
    parts.append(wood_side(0, 0, D, 0, ztop, '#C08A50', 3, 5))
    parts.append(box(0, 0, 0, L, D, PLINTH, '#D9AA6C', '#B9844A', '#A87640'))
    parts.append(poly([(-T, 0, 0), (0, 0, 0), (0, 0, ztop - PT), (-T, 0, ztop - PT)], '#C99456', 'class="e"'))
    # shelves, bottom shelf first (the oldest books), each under a plank
    for r in range(nrow - 1, -1, -1):
        level = nrow - 1 - r
        zb = PLINTH + level * (PT + H)
        parts.append(wood_top(0, 0, zb + PT, L, D, seed=r))
        parts.append(wood_front(0, 0, zb, L, PT, seed=r))
        # shadow from the plank above onto the back of this shelf
        za = zb + PT + H
        parts.append(f'<polygon points="{pts((0, D, za), (L, D, za), (L, D, za - 26), (0, D, za - 26))}" fill="rgba(16,19,28,.18)"/>')
        parts.append(f'<g class="row" data-row="{r}">')
        x = 6
        for b in rows[r]:
            i = books.index(b)
            parts.append(book_svg(i, b, x, zb + PT))
            x += BW + GAP
        if r == nrow - 1 and len(rows[r]) < PER:
            parts.append('<g class="deco">' + row_deco(x + 4, zb + PT, L) + '</g>')
        parts.append('</g>')
    # top plank, right panel
    parts.append(wood_top(-T, 0, ztop, L + 2 * T, D + 6, seed=9))
    parts.append(wood_front(-T, 0, ztop - PT, L + 2 * T, PT, seed=9))
    parts.append(poly([(L, 0, 0), (L + T, 0, 0), (L + T, 0, ztop - PT), (L, 0, ztop - PT)], '#C99456', 'class="e"'))
    parts.append(wood_side(L + T, 0, D + 6, 0, ztop - PT, '#D9A766', 4, 1))
    parts.append(top_deco(L, ztop))
    parts.append(floor_deco(L))
    return ''.join(parts), L, ztop


def row_deco(x, z, L):
    """the gap at the end of the oldest shelf: a jar of pens and a small lying book"""
    s = ''
    jx, jy = x + 30, 40
    s += box(x + 6, 14, z, min(L - x - 14, 80), 52, 12, '#FBF3E2', '#5A82B3', '#46699A')
    for k, (dx, dy, col) in enumerate([(-3, 0, '#2B44C8'), (2, 3, '#E2463A'), (4, -2, '#F2C14E'), (-1, 4, '#3F7F3A')]):
        p0, p1 = P(jx + dx * .4, jy + dy * .4, z + 44), P(jx + dx * 1.6, jy + dy * 1.6, z + 92 + k * 3)
        s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{col}" stroke-width="3.4" stroke-linecap="round"/>'
        s += f'<circle cx="{p1[0]:.1f}" cy="{p1[1]:.1f}" r="2.3" fill="{INK}"/>'
    s += cyl(jx, jy, z + 12, 12, 36, '#F2C14E', '#F6D57C')
    return s


def top_deco(L, z):
    s = ''
    # the sign on two posts at the back: GELASTINTA TALKS
    sx0, sx1, sy = 70, L - 40, D - 12
    for px in (sx0 + 6, sx1 - 10):
        s += box(px, sy, z, 4, 4, 118, '#E8E2D2', '#CFC7B4', '#B8B09C')
    s += box(sx0, sy - 3, z + 52, sx1 - sx0, 6, 60, '#F6D57C', '#F2C14E', '#D9A93A')
    s += face_text((sx0 + sx1) / 2, sy - 3, z + 90, 'GELASTINTA · TALKS', min(24, (sx1 - sx0) / 11), INK, 'middle', 800, "'Anton','Titillium Web',system-ui,sans-serif", extra='letter-spacing="2"')
    s += face_text((sx0 + sx1) / 2, sy - 3, z + 68, 'Ideas as in Ink', 12, '#5B4A16', 'middle', 400, "'Ubuntu Mono',ui-monospace,monospace", extra='letter-spacing="1.5"')
    for px in (sx0 + 12, sx1 - 12):
        c = P(px, sy - 3, z + 82)
        s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="3" fill="none" class="e"/>'
    # stacked study packs, front right
    bx, by = L - 116, 10
    for k, (col, w, d) in enumerate([('#2B44C8', 86, 58), ('#E2463A', 80, 54), ('#4F4086', 74, 50)]):
        s += box(bx + k * 3, by + k * 2, z + k * 13, w, d, 13, '#FBF3E2', col, shade(col, .8))
        s += face_text(bx + k * 3 + w / 2, by + k * 2, z + k * 13 + 4, ['MECHANICS', 'MATERIALS', 'ELECTRONICS'][k], 6.5, '#FFFFFF', 'middle', 700, "'Ubuntu Mono',ui-monospace,monospace")
    # the ink flask, like the header logo, standing on the books
    s += flask(bx + 40, by + 26, z + 39)
    # a potted plant, front left
    s += plant(28, 36, z)
    return s


def flask(x, y, z):
    cx, cy = P(x, y, z)
    s = f'<g class="flask" transform="translate({cx:.1f} {cy:.1f})">'
    s += '<path d="M-24,0 L-7,-40 L-7,-62 L7,-62 L7,-40 L24,0 Q0,9 -24,0 Z" fill="#EAF2F7" class="e"/>'
    s += '<path d="M-19.5,-10 Q0,-4 19.5,-10 L24,0 Q0,9 -24,0 Z" fill="#2B44C8" class="e"/>'
    s += '<path d="M-19.5,-10 Q0,-16 19.5,-10" fill="none" stroke="#5A82B3" stroke-width="2"/>'
    s += '<ellipse cx="0" cy="-62" rx="9" ry="3" fill="#EAF2F7" class="e"/>'
    s += '<path d="M-3,-30 L-3,-50" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>'
    s += '<circle class="drop" cx="0" cy="-70" r="3.2" fill="#2B44C8"/>'
    s += '</g>'
    return s


def plant(x, y, z):
    s = cyl(x, y, z, 19, 32, '#4F4086', '#3A2F66')
    st = P(x, y, z + 32)
    s += f'<path d="M{st[0]:.1f},{st[1]:.1f} q-4,-30 2,-60 M{st[0]:.1f},{st[1]:.1f} q10,-20 16,-40 M{st[0]:.1f},{st[1]:.1f} q-12,-16 -22,-30" fill="none" stroke="#3F7F3A" stroke-width="2.2" stroke-linecap="round"/>'
    cx, cy = P(x, y, z + 30)
    leaves = [(-26, -14, 15, -28), (20, -16, 15, 28), (-8, -26, 16, -8), (12, -36, 15, 20), (-30, -40, 14, -42), (28, -44, 13, 40), (-6, -52, 15, 4), (16, -64, 13, 24), (-20, -66, 13, -26), (2, -78, 12, -4)]
    s += f'<g transform="translate({cx:.1f} {cy:.1f})">'
    for k, (lx, ly, r, a) in enumerate(leaves):
        col = '#7DB85A' if k % 2 else '#A9D27E'
        s += f'<ellipse cx="{lx}" cy="{ly}" rx="{r}" ry="{r * 0.62:.1f}" transform="rotate({a} {lx} {ly})" fill="{col}" class="e"/>'
        s += f'<path d="M{lx - r * .6 * math.cos(math.radians(a)):.1f},{ly - r * .6 * math.sin(math.radians(a)):.1f} L{lx + r * .6 * math.cos(math.radians(a)):.1f},{ly + r * .6 * math.sin(math.radians(a)):.1f}" class="vein"/>'
    s += '</g>'
    return s


def floor_deco(L):
    s = ''
    # a box of drafts on the floor in front, lid on
    x, y = L - 150, -92
    s += box(x, y, 0, 70, 56, 46, '#E2BE88', '#C9A06A', '#B48C58')
    s += box(x - 3, y - 3, 46, 76, 62, 12, '#F6D57C', '#F2C14E', '#D9A93A')
    s += face_text(x + 35, y, 18, 'DRAFTS', 10, '#5B3F1C', 'middle', 700, "'Ubuntu Mono',ui-monospace,monospace", extra='letter-spacing="2"')
    h0, h1 = P(x + 28, y, 30), P(x + 42, y, 30)
    s += f'<line x1="{h0[0]:.1f}" y1="{h0[1]:.1f}" x2="{h1[0]:.1f}" y2="{h1[1]:.1f}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    # a mug of tea on a little stack of books, front left
    x, y = 20, -70
    s += box(x, y, 0, 60, 44, 12, '#FBF3E2', '#3F7F3A', '#2F6A2D')
    s += box(x + 4, y + 3, 12, 54, 40, 11, '#FBF3E2', '#F2C14E', '#D9A93A')
    s += cyl(x + 30, y + 22, 23, 11, 22, '#FFFFFF', '#8A5A33')
    hx, hy = P(x + 42, y + 22, 34)
    s += f'<path d="M{hx:.1f},{hy - 6:.1f} q9,1 8,8 q-1,6 -9,5" fill="none" class="e"/>'
    st = P(x + 30, y + 22, 50)
    s += f'<path class="steam" d="M{st[0] - 3:.1f},{st[1]:.1f} q-5,-7 0,-13 q5,-6 0,-13" fill="none"/><path class="steam s2" d="M{st[0] + 5:.1f},{st[1] + 2:.1f} q-5,-7 0,-13 q5,-6 0,-13" fill="none"/>'
    return s


CSS = r'''/* iso:start · isometric bookcase (tools/isoshelf.py) */
.iso-v{display:block}
.iso-wrap{display:flex;flex-direction:column;gap:14px}
.iso-stage{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,400px);gap:28px;align-items:start}
.iso-art{position:relative}
.iso-svg{display:block;width:100%;height:auto;overflow:visible}
.iso-svg .e{stroke:#10131C;stroke-width:2;stroke-linejoin:round}
.iso-svg .thin{stroke-width:1.2}
.iso-svg .gr{fill:none;stroke:#A9733A;stroke-width:1.2;stroke-linecap:round;opacity:.5}
.iso-svg text{paint-order:stroke;stroke:none}
.iso-svg .bk{stroke:#8F5F33;stroke-width:1.4;opacity:.6}
.iso-svg .pg{fill:none;stroke:#D9CDB2;stroke-width:1}
.iso-svg .flr{fill:rgba(16,19,28,.16)}
.iso-svg .vein{stroke:#3F7F3A;stroke-width:1.2;opacity:.7}
.iso-svg .doodle{fill:none;stroke:#2B44C8;stroke-width:2;stroke-linecap:round}
.iso-svg .steam{stroke:#FBF9F6;stroke-width:2;stroke-linecap:round;opacity:.0;animation:iso-steam 3.2s ease-in-out infinite}
.iso-svg .steam.s2{animation-delay:1.6s}
@keyframes iso-steam{0%{opacity:0;transform:translateY(4px)}40%{opacity:.85}100%{opacity:0;transform:translateY(-10px)}}
.iso-svg .flask .drop{animation:iso-drop 2.6s cubic-bezier(.5,0,.75,0) infinite}
@keyframes iso-drop{0%,55%{transform:translateY(0);opacity:0}60%{opacity:1}100%{transform:translateY(46px);opacity:0}}
.iso-svg .ib{cursor:pointer;outline:none;transition:transform .5s cubic-bezier(.16,1,.3,1)}
.iso-svg .ib .ib-sh{fill:rgba(16,19,28,.0)}
.iso-svg .ib:hover,.iso-svg .ib:focus-visible{transform:translate(0,-9px)}
.iso-svg .ib:focus-visible .sp{stroke:#2B44C8;stroke-width:3.5}
.iso-svg .ib.on{transform:translate(-46px,14px)}
.iso-svg .ib.on .ib-sh{fill:rgba(16,19,28,.18)}
.iso-pop{position:sticky;top:110px}
.iso-pop .book{display:none;position:relative;flex:none;height:auto;min-width:0;overflow:visible;background:none;border:0;color:#10131C;transform:none !important}
.iso-pop .book.open{display:block}
.iso-pop .spine{display:none}
.iso-pop .cover{display:grid;flex:none;grid-template-rows:240px auto;border:2px solid #10131C;background:#FFFFFF;box-shadow:10px 10px 0 var(--c,#2B44C8);transform-origin:12% 90%}
.iso-pop .cover .cv-p{-webkit-line-clamp:4}
.iso-pop .book.flip .cover{animation:iso-pop .55s cubic-bezier(.16,1,.3,1) both}
@keyframes iso-pop{0%{transform:translate(-40px,40px) scale(.35) rotate(-8deg);opacity:0}60%{opacity:1}100%{transform:none;opacity:1}}
.iso-pop .cv-n{position:absolute;top:-14px;left:-10px;z-index:2;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.12em;background:#10131C;color:#FBF9F6;padding:4px 9px;transform:rotate(-4deg)}
.iso-note{font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;opacity:.75;margin:12px 0 0}
.iso-swipe{display:none}
html[data-theme="dark"] .iso-art,html[data-theme="dark"] .iso-pop{filter:invert(1) hue-rotate(180deg)}
html[data-theme="dark"] .iso-pop img{filter:none}
@media (max-width:900px){
.iso-stage{grid-template-columns:minmax(0,1fr)}
.iso-art{width:100%;overflow-x:auto;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;scrollbar-width:thin}
.iso-art .iso-svg{width:auto;min-width:720px;max-width:none}
.iso-swipe{display:block}
.iso-pop{position:relative;top:auto}
.iso-pop .cover{grid-template-rows:200px auto}
}
@media (max-width:760px){.iso-pop .cover{display:grid !important;border-left:2px solid #10131C;border-top:2px solid #10131C}}
@media (prefers-reduced-motion:reduce){.iso-svg .ib{transition:none}.iso-svg .steam,.iso-svg .flask .drop{animation:none}.iso-pop .book.flip .cover{animation:none}}
/* iso:end */
'''


def bar(n):
    return ('<div class="shelf-bar"><button type="button" class="sh-btn" data-shelf-step="-1" aria-label="Previous book">←</button>'
            f'<span class="sh-count" aria-live="polite"><b data-shelf-pos>1</b> / {n}</span>'
            '<button type="button" class="sh-btn" data-shelf-step="1" aria-label="Next book">→</button>'
            '<span class="sh-hint">Pick a book to pull it off the shelf · the card takes you to the talk</span>'
            '<button type="button" class="sh-btn sh-sound" data-shelf-sound aria-pressed="true">♪ Sound on</button></div>')


def build(s):
    global OX, OY
    m, books = parse_books(s)
    # first pass to find the extent, second pass with the offsets applied
    OX = OY = 0
    art, L, ztop = scene(books)
    xs = [float(v) for v in re.findall(r'(-?\d+\.?\d*),(-?\d+\.?\d*)', art) for v in [v[0]]]
    ys = [float(v[1]) for v in re.findall(r'(-?\d+\.?\d*),(-?\d+\.?\d*)', art)]
    minx, maxx, miny, maxy = min(xs) - 40, max(xs) + 30, min(ys) - 90, max(ys) + 20
    OX, OY = -minx, -miny
    art, L, ztop = scene(books)
    W, Hh = maxx - minx, maxy - miny
    open_i = next((k for k, b in enumerate(books) if 'class="book open"' in b['block']), 0)
    art = art.replace(f'class="ib" data-ib="{open_i}"', f'class="ib on" data-ib="{open_i}"', 1)
    cards = []
    for k, b in enumerate(books):
        bl = re.sub(r'class="book(?: open)?" data-book="\d+"', f'class="book{" open" if k == open_i else ""}" data-book="{k}"', b['block'])
        bl = re.sub(r'data-pick="\d+"', f'data-pick="{k}"', bl)
        bl = re.sub(r'aria-controls="sh-talks-\d+"', f'aria-controls="sh-talks-{k}"', bl)
        bl = re.sub(r'id="sh-talks-\d+"', f'id="sh-talks-{k}"', bl)
        bl = bl.replace('<a class="cover"', f'<span class="cv-n" aria-hidden="true">No. {esc(b["n"])}</span><a class="cover"', 1)
        cards.append(bl)
    first, last = books[0]['n'], books[-1]['n']
    out = (f'<div class="shelf-stack iso-v"><div class="iso-wrap" data-shelf>' + bar(len(books)) +
           '<div class="iso-stage">'
           f'<div class="iso-left"><div class="iso-art"><svg class="iso-svg" viewBox="0 0 {W:.0f} {Hh:.0f}" role="group" aria-label="A bookcase of talks {first} to {last}. Pick a book to see it.">{art}</svg>'
           '</div><p class="iso-note">Newest on the top shelf · every book is one talk<span class="iso-swipe">Swipe along the shelf to see every book →</span></p></div>'
           '<div class="iso-pop" aria-live="polite">' + ''.join(cards) + '</div>'
           '</div></div></div><!-- /shelf-stack -->')
    s = s[:m.start()] + out + s[m.end():]
    # CSS
    s = re.sub(r'/\* iso:start .*?/\* iso:end \*/\n', '', s, flags=re.S)
    s = s.replace('/* shelf:end */\n', '/* shelf:end */\n' + CSS, 1)
    # JS: keep the drawn books in step with the open card, and let Enter or Space pick a book
    # take out an earlier copy of the snippets, then put the current ones in
    if '// iso:open' in s:
        a = s.index("    // iso:open"); b = s.index("\n", s.index("fo.focus", a)) + 1
        s = s[:a] + s[b:]
        s = re.sub(r"    const fo = document.activeElement;\n(?=    const pos)", "", s)
        s = s.replace("    const fo = document.activeElement;\n", "")
    if '// iso:key' in s:
        a = s.index("    // iso:key"); b = s.index("return; }\n", a) + len("return; }\n")
        s = s[:a] + s[b:]
    s = re.sub(r"    const sp = \(t\.querySelector\(.*?\n", "    const sp = b && b.querySelector('.spine'); if (sp) sp.focus();\n", s)
    if True:
        s = s.replace("    const pos = w.querySelector('[data-shelf-pos]'); if (pos) pos.textContent = String(i + 1);",
                      "    const pos = w.querySelector('[data-shelf-pos]'); if (pos) pos.textContent = String(i + 1);\n"
                      "    // iso:open · the drawn book slides off its shelf, drawn last so it sits in front of its neighbours\n"
                      "    const fo = document.activeElement;\n"
                      "    Array.from(w.querySelectorAll('[data-ib]')).forEach((g) => g.classList.toggle('on', +g.getAttribute('data-ib') === i));\n"
                      "    Array.from(w.querySelectorAll('.row')).forEach((r) => { const dg = r.querySelector('.deco'); Array.from(r.querySelectorAll('[data-ib]')).sort((a, b) => a.getAttribute('data-ib') - b.getAttribute('data-ib')).forEach((g) => r.insertBefore(g, dg)); });\n"
                      "    const gi = w.querySelector('[data-ib=\"' + i + '\"]'); if (gi) gi.parentNode.appendChild(gi);\n"
                      "    const art = gi && gi.closest('.iso-art'); if (art && art.scrollWidth > art.clientWidth + 4) { const r = gi.getBoundingClientRect(), ar = art.getBoundingClientRect(); try { art.scrollTo({ left: art.scrollLeft + r.left - ar.left - ar.width / 2 + r.width / 2, behavior: 'smooth' }); } catch (err) { art.scrollLeft += r.left - ar.left - ar.width / 2; } }\n"
                      "    if (fo && fo !== document.activeElement && fo.closest && fo.closest('[data-ib]')) { try { fo.focus({ preventScroll: true }); } catch (err) { fo.focus(); } }", 1)
        s = s.replace("  shKey(e) {\n    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;",
                      "  shKey(e) {\n    // iso:key · Enter or Space on a drawn book picks it\n"
                      "    const ib = (e.key === 'Enter' || e.key === ' ') && e.target && e.target.closest ? e.target.closest('[data-ib]') : null;\n"
                      "    if (ib) { e.preventDefault(); const w = ib.closest('[data-shelf]'); if (w) this.shOpen(w, +ib.getAttribute('data-ib'), 'tap'); return; }\n"
                      "    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;", 1)
        s = s.replace("    const sp = b && b.querySelector('.spine'); if (sp) sp.focus();",
                      "    const sp = (t.querySelector('[data-ib=\"' + Math.max(0, Math.min(i, t.querySelectorAll('.book').length - 1)) + '\"]')) || (b && b.querySelector('.spine')); if (sp) sp.focus();", 1)
    return s, len(books), W, Hh


if __name__ == '__main__':
    s = open(PAGE).read()
    s, n, W, Hh = build(s)
    open(PAGE, 'w').write(s)
    print(f'{n} books, bookcase {W:.0f} by {Hh:.0f}')
