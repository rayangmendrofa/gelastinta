#!/usr/bin/env python3
"""Reflow the Talks page bookshelf into shelves of at most 8 books, newest shelf on top.

Usage: python3 tools/shelves.py src/pages/Talks.dc.html [more pages...]
Run it after adding a book (newest first, as the first book of the first shelf); it
collects every book on the page's talks shelves, then rebuilds them in rows of 8.
Book order, colours and covers are kept; indices, ids and counters are renumbered.
"""
import re, sys

PER = 8
WRAP_RE = re.compile(r'<div class="shelf-stack">.*?</div><!-- /shelf-stack -->|<div class="shelf-wrap" data-shelf>.*?<span class="bookend" aria-hidden="true"></span></div></div>', re.S)
BOOK_RE = re.compile(r'<div class="book(?: open)?" data-book=.*?</a></div>', re.S)
CSS = ('.shelf-stack{display:flex;flex-direction:column;gap:44px}'
       '.shelf-row-k{font-family:\'Ubuntu Mono\',ui-monospace,monospace;font-size:12px;letter-spacing:.14em;text-transform:uppercase;opacity:.7;margin:0 0 -4px}')


WOOD = r"""/* wood:start · wooden shelves and the things on them (tools/shelves.py) */
.shelf-sign{position:relative;display:flex;justify-content:center;margin:0 0 -30px;z-index:1;pointer-events:none}
.shelf-sign svg{width:min(420px,80%);height:auto;display:block}
.shelf,.shelf.tall{background:#B98048 repeating-linear-gradient(90deg,rgba(16,19,28,0) 0 118px,rgba(122,80,40,.55) 118px 120px);border-left:16px solid #C99456;border-right:16px solid #C99456;border-bottom:0;padding:0 14px;margin-bottom:24px;box-shadow:inset 0 22px 22px -16px rgba(16,19,28,.5),inset 10px 0 14px -10px rgba(16,19,28,.35),0 0 0 2px #10131C}
.shelf::after{content:"";position:absolute;left:-18px;right:-18px;bottom:-26px;height:26px;background:linear-gradient(180deg,#EBC48C 0 7px,rgba(0,0,0,0) 7px),url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='24'%3E%3Cpath d='M0 7 C50 3 90 11 140 7 S210 3 240 7' stroke='%23A06B34' stroke-width='1.2' fill='none' opacity='.55'/%3E%3Cpath d='M0 16 C40 19 100 13 150 16 S220 19 240 16' stroke='%23A06B34' stroke-width='1' fill='none' opacity='.45'/%3E%3C/svg%3E"),#D19D5E;border:2px solid #10131C;border-radius:3px;box-shadow:0 8px 0 -3px rgba(16,19,28,.28);z-index:2}
.bookend{background:#8C5A2E;border:2px solid #10131C;border-bottom:0}
.shelf-deco{display:flex;align-items:flex-end;gap:10px;margin-left:auto;padding:0 6px;height:100%;pointer-events:none}
.shelf-deco svg{display:block;height:auto}
.shelf-deco .dk-plant{width:110px}.shelf-deco .dk-flask{width:150px}.shelf-deco .dk-pens{width:66px}.shelf-deco .dk-mug{width:104px}.shelf-deco .dk-box{width:140px}
.shelf-deco .e{stroke:#10131C;stroke-width:2.5;stroke-linejoin:round}
.shelf-deco .drop{animation:dk-drop 2.6s cubic-bezier(.5,0,.75,0) infinite}
@keyframes dk-drop{0%,55%{transform:translateY(0);opacity:0}60%{opacity:1}100%{transform:translateY(40px);opacity:0}}
.shelf-deco .steam{fill:none;stroke:#FBF9F6;stroke-width:3;stroke-linecap:round;opacity:0;animation:dk-steam 3.2s ease-in-out infinite}
.shelf-deco .steam.s2{animation-delay:1.6s}
@keyframes dk-steam{0%{opacity:0;transform:translateY(6px)}40%{opacity:.9}100%{opacity:0;transform:translateY(-12px)}}
html[data-theme="dark"] .shelf,html[data-theme="dark"] .shelf-sign{filter:invert(1) hue-rotate(180deg)}
html[data-theme="dark"] .shelf .book{filter:none}
@media (max-width:1100px){.shelf-deco .dk-mug,.shelf-deco .dk-box{display:none}}
@media (max-width:760px){
.shelf,.shelf.tall{background:none;border:0;padding:0;margin-bottom:0;box-shadow:none}
.shelf::after,.shelf-deco{display:none}
.shelf-sign{margin:0 0 6px}
}
@media (prefers-reduced-motion:reduce){.shelf-deco .drop,.shelf-deco .steam{animation:none}}
/* wood:end */
"""
SIGN = r"""<div class="shelf-sign" aria-hidden="true"><svg viewBox="0 0 420 96"><rect x="70" y="40" width="7" height="56" fill="#E8E2D2" class="e" stroke="#10131C" stroke-width="2.5"/><rect x="343" y="40" width="7" height="56" fill="#E8E2D2" stroke="#10131C" stroke-width="2.5"/><rect x="24" y="6" width="372" height="62" rx="6" fill="#F2C14E" stroke="#10131C" stroke-width="2.5"/><rect x="24" y="6" width="372" height="10" rx="5" fill="#F6D57C"/><circle cx="46" cy="37" r="4" fill="none" stroke="#10131C" stroke-width="2.5"/><circle cx="374" cy="37" r="4" fill="none" stroke="#10131C" stroke-width="2.5"/><text x="210" y="42" text-anchor="middle" font-family="Anton,'Titillium Web',system-ui,sans-serif" font-size="28" letter-spacing="3" fill="#10131C">GELASTINTA · TALKS</text><text x="210" y="60" text-anchor="middle" font-family="'Ubuntu Mono',ui-monospace,monospace" font-size="12" letter-spacing="2" fill="#5B4A16">Ideas as in Ink</text></svg></div>"""
DECO = r"""<div class="shelf-deco" aria-hidden="true"><svg class="dk-plant" viewBox="0 0 110 170"><g class="e"><path d="M55 112 Q50 70 56 30" fill="none" stroke="#3F7F3A" stroke-width="3"/><path d="M55 112 Q70 84 84 64" fill="none" stroke="#3F7F3A" stroke-width="3"/><path d="M55 112 Q38 90 22 76" fill="none" stroke="#3F7F3A" stroke-width="3"/><ellipse cx="56" cy="30" rx="15" ry="10" fill="#A9D27E" transform="rotate(-10 56 30)"/><ellipse cx="86" cy="60" rx="16" ry="10" fill="#7DB85A" transform="rotate(30 86 60)"/><ellipse cx="20" cy="72" rx="16" ry="10" fill="#A9D27E" transform="rotate(-30 20 72)"/><ellipse cx="40" cy="50" rx="14" ry="9" fill="#7DB85A" transform="rotate(-40 40 50)"/><ellipse cx="72" cy="38" rx="13" ry="8" fill="#A9D27E" transform="rotate(25 72 38)"/><ellipse cx="30" cy="96" rx="14" ry="8" fill="#7DB85A" transform="rotate(-15 30 96)"/><ellipse cx="80" cy="92" rx="14" ry="8" fill="#A9D27E" transform="rotate(15 80 92)"/><path d="M24 112 H86 L80 168 H30 Z" fill="#4F4086"/><rect x="20" y="106" width="70" height="12" rx="3" fill="#5D4D9A"/></g></svg><svg class="dk-flask" viewBox="0 0 150 200"><g class="e"><rect x="6" y="170" width="138" height="28" rx="2" fill="#2B44C8"/><rect x="12" y="144" width="126" height="26" rx="2" fill="#E2463A"/><rect x="18" y="120" width="114" height="24" rx="2" fill="#4F4086"/><path d="M50 120 L66 64 L66 30 L84 30 L84 64 L100 120 Z" fill="#EAF2F7"/><path d="M57 96 Q75 101 93 96 L100 120 L50 120 Z" fill="#2B44C8"/><rect x="62" y="22" width="26" height="9" rx="3" fill="#EAF2F7"/></g><text x="75" y="189" text-anchor="middle" font-family="'Ubuntu Mono',monospace" font-size="11" fill="#FFFFFF" letter-spacing="1.5">MECHANICS</text><text x="75" y="162" text-anchor="middle" font-family="'Ubuntu Mono',monospace" font-size="11" fill="#FFFFFF" letter-spacing="1.5">MATERIALS</text><text x="75" y="137" text-anchor="middle" font-family="'Ubuntu Mono',monospace" font-size="11" fill="#FFFFFF" letter-spacing="1.5">ELECTRONICS</text><path d="M70 50 L70 84" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".8"/><circle class="drop" cx="75" cy="12" r="4.5" fill="#2B44C8"/></svg><svg class="dk-pens" viewBox="0 0 66 150"><g stroke-linecap="round" stroke-width="5"><line x1="26" y1="80" x2="16" y2="12" stroke="#2B44C8"/><line x1="33" y1="80" x2="34" y2="6" stroke="#E2463A"/><line x1="40" y1="80" x2="52" y2="16" stroke="#3F7F3A"/></g><circle cx="16" cy="12" r="3" fill="#10131C"/><circle cx="34" cy="6" r="3" fill="#10131C"/><circle cx="52" cy="16" r="3" fill="#10131C"/><rect class="e" x="8" y="70" width="50" height="78" rx="6" fill="#F2C14E"/><rect x="8" y="70" width="50" height="8" rx="4" fill="#F6D57C"/></svg><svg class="dk-mug" viewBox="0 0 104 140"><path class="steam" d="M40 40 q-8 -10 0 -20 q8 -10 0 -20"/><path class="steam s2" d="M58 44 q-8 -10 0 -20 q8 -10 0 -20"/><g class="e"><rect x="2" y="118" width="100" height="20" rx="2" fill="#3F7F3A"/><rect x="8" y="100" width="90" height="18" rx="2" fill="#F2C14E"/><path d="M78 62 q20 0 18 16 q-2 14 -20 14" fill="none"/><path d="M22 52 H80 V92 Q80 100 72 100 H30 Q22 100 22 92 Z" fill="#FFFFFF"/><ellipse cx="51" cy="54" rx="26" ry="4" fill="#8A5A33"/></g></svg><svg class="dk-box" viewBox="0 0 140 120"><g class="e"><rect x="10" y="36" width="120" height="82" rx="2" fill="#C9A06A"/><rect x="4" y="22" width="132" height="20" rx="2" fill="#F2C14E"/><rect x="58" y="62" width="24" height="7" rx="3.5" fill="#10131C"/></g><text x="70" y="98" text-anchor="middle" font-family="'Ubuntu Mono',monospace" font-size="13" letter-spacing="3" fill="#5B3F1C">DRAFTS</text></svg></div>"""


WEIGHT = r"""/* weight:start · books with thickness and weight (tools/shelves.py) */
.book{flex:0 0 var(--w,58px);border-radius:4px 4px 0 0;box-shadow:inset 0 4px 0 #F4ECDA,inset 0 5px 0 rgba(16,19,28,.35),4px 2px 0 -1px rgba(16,19,28,.28)}
.spine{flex:0 0 calc(var(--w,58px) - 2px);display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr) auto;justify-items:center;align-items:center;gap:0;padding:38px 0 34px;background:linear-gradient(90deg,rgba(16,19,28,.26) 0,rgba(16,19,28,.08) 6%,rgba(255,255,255,.12) 16%,rgba(255,255,255,.26) 30%,rgba(255,255,255,.06) 50%,rgba(16,19,28,.06) 72%,rgba(16,19,28,.2) 92%,rgba(16,19,28,.34) 100%)}
.spine::before{top:8px;height:6px;box-shadow:0 10px 0 -2px var(--b2),inset 0 1px 0 rgba(255,255,255,.35),inset 0 -1px 0 rgba(16,19,28,.3)}
.spine::after{bottom:8px;height:6px;box-shadow:0 -10px 0 -2px var(--b2),inset 0 1px 0 rgba(255,255,255,.35),inset 0 -1px 0 rgba(16,19,28,.3)}
.sp-n{margin:0;box-sizing:border-box;width:32px;max-width:calc(100% - 10px);padding:4px 0 3px;text-align:center;font-size:12px;line-height:1;letter-spacing:.02em;color:#10131C;background:#FBF6E9;border:1.5px solid #10131C;border-radius:3px;box-shadow:inset 0 -2px 0 rgba(16,19,28,.12),0 1px 0 rgba(255,255,255,.4)}
.sp-t{align-self:stretch;margin:14px 0;font-weight:700;font-size:15.5px;letter-spacing:.015em;line-height:1.05;text-align:center;text-shadow:none;max-height:none}
.sp-y{margin:0;font-size:9.5px;letter-spacing:.16em;opacity:.8;padding-top:10px;border-top:1.5px solid currentColor;border-top-color:color-mix(in srgb,currentColor 35%,transparent)}
.book:not(.open) .spine{flex:0 0 100%;min-width:0}
.book.open{box-shadow:inset 0 4px 0 #F4ECDA,inset 0 5px 0 rgba(16,19,28,.35),8px 4px 0 -2px rgba(16,19,28,.3)}
.book:not(.open):hover{transform:translateY(-8px);box-shadow:inset 0 4px 0 #F4ECDA,inset 0 5px 0 rgba(16,19,28,.35),5px 10px 0 -2px rgba(16,19,28,.25)}
.shelf:not([data-ready]):hover .book.open{flex:0 0 var(--w,58px)}
@media (max-width:760px){
.book{border-radius:4px;box-shadow:3px 3px 0 -1px rgba(16,19,28,.25)}
.spine{display:flex;padding:0 16px;height:calc(var(--w,58px) * .85);background:linear-gradient(180deg,rgba(255,255,255,.24) 0,rgba(255,255,255,.06) 40%,rgba(16,19,28,.08) 70%,rgba(16,19,28,.26) 100%)}
.spine::before,.spine::after{top:0;bottom:0;height:auto;box-shadow:none}
.sp-n{width:auto;padding:4px 6px 3px}
.sp-t{margin:0;text-align:left;align-self:auto}
.sp-y{padding:0;border:0}
}
/* weight:end */
"""


sys.path.insert(0, __import__('os').path.dirname(__file__))
from shelfart import WOOD, SIGN, DECO_LAST, DECO_FULL  # noqa: E402


def bar(n):
    return ('<div class="shelf-bar"><button type="button" class="sh-btn" data-shelf-step="-1" aria-label="Previous book">←</button>'
            f'<span class="sh-count" aria-live="polite"><b data-shelf-pos>1</b> / {n}</span>'
            '<button type="button" class="sh-btn" data-shelf-step="1" aria-label="Next book">→</button>'
            '<span class="sh-hint">Click a spine to pull it out · click the cover to read</span>'
            '<button type="button" class="sh-btn sh-sound" data-shelf-sound aria-pressed="true">♪ Sound on</button></div>')


def weight(b):
    """a book's thickness follows its read time: 6 min is slim, 21 min is fat"""
    m = re.search(r'(\d+) min read', b)
    w = max(46, min(84, 40 + 2 * int(m.group(1)))) if m else 58
    if '--w:' in b:
        return re.sub(r'--w:\d+px', f'--w:{w}px', b, count=1)
    return re.sub(r'(class="book(?: open)?" data-book="\d+" style=")', rf'\g<1>--w:{w}px;', b, count=1)


def renum(b, i, gid):
    b = weight(b)
    b = re.sub(r'class="book(?: open)?" data-book="\d+"', f'class="book{" open" if i == 0 else ""}" data-book="{i}"', b)
    b = re.sub(r'data-pick="\d+" aria-expanded="\w+" aria-controls="sh-talks-\d+"',
               f'data-pick="{i}" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="sh-talks-{gid}"', b)
    return re.sub(r'id="sh-talks-\d+"', f'id="sh-talks-{gid}"', b)


def reflow(s):
    m = WRAP_RE.search(s)
    if not m:
        raise SystemExit('no talks shelf found')
    books = BOOK_RE.findall(m.group(0))
    rows = [books[k:k + PER] for k in range(0, len(books), PER)]
    out = ['<div class="shelf-stack">']
    g = 0
    for r, row in enumerate(rows):
        first = re.search(r'sp-n">(\d+)', row[0]).group(1)
        last = re.search(r'sp-n">(\d+)', row[-1]).group(1)
        label = 'Newest first' if r == 0 else 'Older talks'
        out.append(f'<p class="shelf-row-k">{label} · Talks {first} to {last}</p>')
        out.append('<div class="shelf-wrap" data-shelf>' + bar(len(row)) +
                   f'<div class="shelf tall" role="group" aria-label="Talks {first} to {last}" data-plate="Talks {first} to {last}">')
        for i, b in enumerate(row):
            out.append(renum(b, i, g)); g += 1
        out.append(DECO_LAST if r == len(rows) - 1 and len(row) < PER else DECO_FULL[r % 2])
        out.append('<span class="bookend" aria-hidden="true"></span></div></div>')
    out.append('</div><!-- /shelf-stack -->')
    s = s[:m.start()] + ''.join(out) + s[m.end():]
    s = re.sub(r'/\* wood:start .*?/\* wood:end \*/\n', '', s, flags=re.S)
    s = re.sub(r'/\* weight:start .*?/\* weight:end \*/\n', '', s, flags=re.S)
    s = s.replace('/* shelf:end */\n', '/* shelf:end */\n' + WEIGHT + WOOD, 1)
    if False:
        s = s.replace('/* shelf:end */\n', '/* shelf:end */\n' + WEIGHT, 1)
    if '.shelf-stack{' not in s:
        s = s.replace('.shelf-wrap{display:flex;', CSS + '\n.shelf-wrap{display:flex;', 1)
    return s, [len(r) for r in rows]


if __name__ == '__main__':
    for p in sys.argv[1:]:
        s, rows = reflow(open(p, encoding='utf-8').read())
        open(p, 'w', encoding='utf-8').write(s)
        print(p, 'shelves:', rows)
