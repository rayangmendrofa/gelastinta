"""Art for the Talks shelves: wood textures, the sign, the bookend and the
things that sit on the shelves. Imported by tools/shelves.py.

Everything is drawn in code (inline SVG and SVG data URIs), ink outlines in
#10131C like the rest of the site. Nothing here is a copy of anyone's design.
"""
import math
from urllib.parse import quote

INK = '#10131C'


def uri(svg):
    return 'url("data:image/svg+xml,' + quote(svg, safe=" =:/',.()-") + '")'


# ── wood textures ─────────────────────────────────────────────────────────
def grain(fid, seed, fx, fy, rgb, a=1.6, b=-0.66, octaves=4):
    r, g, bl = rgb
    return (f"<filter id='{fid}' x='0' y='0' width='100%' height='100%'>"
            f"<feTurbulence type='fractalNoise' baseFrequency='{fx} {fy}' numOctaves='{octaves}' seed='{seed}' stitchTiles='stitch'/>"
            f"<feColorMatrix values='0 0 0 0 {r} 0 0 0 0 {g} 0 0 0 0 {bl} {a} 0 0 0 {b}'/></filter>")


def knot(x, y, s, c='#6E4422'):
    rings = ''.join(
        f"<ellipse cx='{x}' cy='{y}' rx='{s * k * .55:.1f}' ry='{s * k * 1.6:.1f}' fill='none' stroke='{c}' stroke-width='{1.1 - k * .12:.2f}' opacity='{.75 - k * .1:.2f}'/>"
        for k in range(1, 6))
    return (f"<ellipse cx='{x}' cy='{y}' rx='{s * .5:.1f}' ry='{s * 1.2:.1f}' fill='#5A3519' opacity='.85'/>"
            f"<ellipse cx='{x - s * .12:.1f}' cy='{y - s * .3:.1f}' rx='{s * .18:.1f}' ry='{s * .4:.1f}' fill='#8C5A30'/>" + rings)


TONES = ['#B57C45', '#BD8650', '#AE7540', '#C08A53', '#B37A43', '#BA834C', '#AF7842']


def back_tile():
    w, h, bw = 840, 480, 120
    defs, body = [], []
    for i, t in enumerate(TONES):
        defs.append(grain(f'g{i}', 11 + i * 7, .17, .0055, (.33, .18, .07)))
        defs.append(grain(f'p{i}', 90 + i, .9, .03, (.28, .15, .06), 1.2, -.72, 2))
        x = i * bw
        body.append(f"<rect x='{x}' y='0' width='{bw}' height='{h}' fill='{t}'/>")
        body.append(f"<rect x='{x}' y='0' width='{bw}' height='{h}' filter='url(#g{i})'/>")
        body.append(f"<rect x='{x}' y='0' width='{bw}' height='{h}' filter='url(#p{i})' opacity='.55'/>")
        # board edges: a soft bevel each side, then the seam
        body.append(f"<rect x='{x}' y='0' width='5' height='{h}' fill='#FFE2B5' opacity='.18'/>")
        body.append(f"<rect x='{x + bw - 6}' y='0' width='6' height='{h}' fill='#3B220F' opacity='.18'/>")
        body.append(f"<rect x='{x + bw - 2}' y='0' width='2' height='{h}' fill='#4A2C14' opacity='.8'/>")
        # a nail near the top and the foot of each board
        for ny in (16, h - 22):
            body.append(f"<circle cx='{x + bw / 2}' cy='{ny}' r='2.6' fill='#3B3A38'/><circle cx='{x + bw / 2 - .8}' cy='{ny - .8}' r='1' fill='#A8A49C'/>")
    for (x, y, s) in ((182, 150, 9), (430, 330, 7), (655, 96, 8), (790, 260, 6)):
        body.append(knot(x, y, s))
    return uri(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'><defs>{''.join(defs)}</defs>{''.join(body)}</svg>")


def post_tile():
    w, h = 20, 480
    return uri(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'><defs>{grain('g', 5, .35, .006, (.32, .18, .07), 1.7, -.6)}"
               "<linearGradient id='s' x1='0' x2='1'><stop offset='0' stop-color='#FFE7C2' stop-opacity='.55'/><stop offset='.35' stop-color='#FFE7C2' stop-opacity='0'/><stop offset='.8' stop-color='#3B220F' stop-opacity='0'/><stop offset='1' stop-color='#3B220F' stop-opacity='.45'/></linearGradient></defs>"
               f"<rect width='{w}' height='{h}' fill='#C9915A'/><rect width='{w}' height='{h}' filter='url(#g)'/><rect width='{w}' height='{h}' fill='url(#s)'/></svg>")


def rail_tile():
    w, h = 900, 16
    return uri(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'><defs>{grain('g', 23, .004, .45, (.32, .18, .07), 1.7, -.6)}"
               "<linearGradient id='s' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#FFE7C2' stop-opacity='.5'/><stop offset='.4' stop-color='#FFE7C2' stop-opacity='0'/><stop offset='1' stop-color='#3B220F' stop-opacity='.5'/></linearGradient></defs>"
               f"<rect width='{w}' height='{h}' fill='#C38A52'/><rect width='{w}' height='{h}' filter='url(#g)'/><rect width='{w}' height='{h}' fill='url(#s)'/></svg>")


def plank_tile():
    w, h = 900, 30
    return uri(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'><defs>{grain('g', 41, .0035, .32, (.34, .19, .07), 1.6, -.58)}"
               f"{grain('p', 7, .6, .05, (.3, .16, .06), 1.3, -.7, 2)}"
               "<linearGradient id='s' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#FFF1D6'/><stop offset='.2' stop-color='#F0C78E'/><stop offset='.28' stop-color='#D49C5C'/><stop offset='.75' stop-color='#C68C4E'/><stop offset='1' stop-color='#93602F'/></linearGradient></defs>"
               f"<rect width='{w}' height='{h}' fill='url(#s)'/><rect y='8' width='{w}' height='{h - 8}' filter='url(#g)'/><rect y='8' width='{w}' height='{h - 8}' filter='url(#p)' opacity='.5'/>"
               f"<rect y='7' width='{w}' height='1.2' fill='#7A4E25' opacity='.55'/>"
               f"<path d='M120 18 q30 -6 60 0 t60 0' fill='none' stroke='#6E4422' stroke-width='.8' opacity='.5'/><path d='M560 21 q40 -7 80 0' fill='none' stroke='#6E4422' stroke-width='.8' opacity='.45'/></svg>")


def bookend():
    """a cast brass bookend seen from the front: arched slab, gear medallion"""
    cx, cy = 18, 52
    teeth = gear_path(cx, cy, 10, 2.2)
    return uri("<svg xmlns='http://www.w3.org/2000/svg' width='36' height='200' viewBox='0 0 36 200'>"
               "<defs><linearGradient id='b' x1='0' x2='1'><stop offset='0' stop-color='#F6DC93'/><stop offset='.3' stop-color='#D9AE52'/><stop offset='.75' stop-color='#A97A2A'/><stop offset='1' stop-color='#7E5A1C'/></linearGradient>"
               "<radialGradient id='m' cx='.35' cy='.3'><stop offset='0' stop-color='#FFF4CC'/><stop offset='1' stop-color='#B88A35'/></radialGradient></defs>"
               f"<path d='M3 199 V30 Q3 6 18 6 Q33 6 33 30 V199 Z' fill='url(#b)' stroke='{INK}' stroke-width='2' stroke-linejoin='round'/>"
               "<path d='M8 194 V32 Q8 12 18 12' fill='none' stroke='#FFF3C8' stroke-width='1.6' opacity='.7'/>"
               "<path d='M28 194 V32' fill='none' stroke='#6E4F17' stroke-width='1.2' opacity='.6'/>"
               f"<path d='{teeth}' fill='url(#m)' stroke='{INK}' stroke-width='1.3' stroke-linejoin='round'/>"
               f"<circle cx='{cx}' cy='{cy}' r='4.5' fill='#7E5A1C' stroke='{INK}' stroke-width='1'/><circle cx='{cx - 1}' cy='{cy - 1}' r='1.4' fill='#FFF0C0'/>"
               "<path d='M10 92 h16 M10 96 h16' stroke='#6E4F17' stroke-width='1' opacity='.7'/>"
               "<circle cx='18' cy='182' r='3.4' fill='url(#m)' stroke='#5A4012' stroke-width='1'/><path d='M15.8 183 l4.4 -2' stroke='#5A4012' stroke-width='1.1'/></svg>")


# ── CSS ───────────────────────────────────────────────────────────────────
def css():
    return f"""/* wood:start · wooden shelves and the things on them (tools/shelves.py, tools/shelfart.py) */
.shelf-sign{{position:relative;display:flex;justify-content:center;margin:0 0 -34px;z-index:1;pointer-events:none}}
.shelf-sign svg{{width:min(460px,82%);height:auto;display:block;filter:drop-shadow(0 8px 6px rgba(16,19,28,.25))}}
.shelf,.shelf.tall{{background:{back_tile()} left top/840px 480px repeat,#B57C45;border:0;padding:0 14px;margin:16px 20px 30px;gap:6px;box-shadow:0 0 0 2px {INK},inset 0 26px 22px -14px rgba(30,16,6,.6),inset 16px 0 16px -12px rgba(30,16,6,.45),inset -16px 0 16px -12px rgba(30,16,6,.45),inset 0 -18px 18px -14px rgba(30,16,6,.35)}}
.shelf::before{{content:"";position:absolute;left:-22px;right:-22px;top:-18px;bottom:0;pointer-events:none;z-index:1;outline:2px solid {INK};
background:linear-gradient({INK},{INK}) left 16px/100% 2px no-repeat,linear-gradient({INK},{INK}) 20px 16px/2px 100% no-repeat,linear-gradient({INK},{INK}) calc(100% - 20px) 16px/2px 100% no-repeat,
{rail_tile()} left top/900px 16px repeat-x,{post_tile()} left top/20px 480px repeat-y,{post_tile()} right top/20px 480px repeat-y}}
.shelf::after{{content:attr(data-plate);position:absolute;left:-24px;right:-24px;bottom:-30px;height:30px;display:flex;align-items:center;justify-content:center;padding-top:9px;box-sizing:border-box;
font:700 9px/1 'Ubuntu Mono',ui-monospace,monospace;letter-spacing:.18em;text-transform:uppercase;color:#4A3510;text-shadow:0 1px 0 rgba(255,240,200,.6);
background:radial-gradient(circle,#5A4012 0 1.4px,#F4DC95 1.6px 2.4px,rgba(0,0,0,0) 2.6px) calc(50% - 58px) 16px/6px 6px no-repeat,radial-gradient(circle,#5A4012 0 1.4px,#F4DC95 1.6px 2.4px,rgba(0,0,0,0) 2.6px) calc(50% + 58px) 16px/6px 6px no-repeat,
linear-gradient(180deg,#FBE9B4,#E0B95E 45%,#B88A35) center 10px/132px 13px no-repeat,linear-gradient(#5A4012,#5A4012) center 9px/134px 15px no-repeat,
radial-gradient(circle at 40% 35%,#E9E6DF 0 1.2px,#6A665E 1.8px 3px,rgba(0,0,0,0) 3.3px) 9px 15px/8px 8px no-repeat,radial-gradient(circle at 40% 35%,#E9E6DF 0 1.2px,#6A665E 1.8px 3px,rgba(0,0,0,0) 3.3px) calc(100% - 9px) 15px/8px 8px no-repeat,
linear-gradient(180deg,rgba(30,16,6,.45),rgba(30,16,6,0)) left 8px/100% 4px no-repeat,{plank_tile()} left top/900px 30px repeat-x;
border:2px solid {INK};border-radius:3px 3px 4px 4px;box-shadow:0 10px 0 -4px rgba(16,19,28,.3),0 18px 18px -10px rgba(16,19,28,.35);z-index:2}}
.bookend{{flex:0 0 34px;height:200px;margin-left:auto;background:{bookend()} center bottom/36px 200px no-repeat;border:0;border-radius:0;filter:drop-shadow(3px 0 0 rgba(16,19,28,.25))}}
.book{{flex:0 1 var(--w,58px);min-width:30px}}
.book.open{{flex:1 0 calc(var(--w,58px) + 422px);min-width:calc(var(--w,58px) + 422px)}}
.shelf:not([data-ready]):hover .book.open{{flex:0 1 var(--w,58px);min-width:30px}}
.shelf:not([data-ready]):hover .book:hover{{min-width:calc(var(--w,58px) + 422px)}}
.shelf-deco{{flex:3 1 0;min-width:0;align-self:stretch;display:flex;flex-wrap:wrap-reverse;align-content:flex-start;align-items:flex-end;justify-content:space-around;column-gap:8px;row-gap:80px;overflow:hidden;padding:0;pointer-events:none}}
.shelf-deco>.dk{{display:flex;align-items:flex-end;height:100%;flex:0 0 auto}}
.shelf-deco svg{{display:block;width:auto;overflow:visible;filter:drop-shadow(4px 3px 0 rgba(30,16,6,.22))}}
.shelf-deco .o{{stroke:{INK};stroke-width:2;stroke-linejoin:round;stroke-linecap:round}}
.shelf-deco .t{{font-family:'Ubuntu Mono',ui-monospace,monospace}}
.dk-lab{{height:188px}}.dk-cradle{{height:144px}}.dk-plant{{height:214px}}.dk-gears{{height:156px}}.dk-box{{height:134px}}.dk-mug{{height:118px}}.dk-pens{{height:176px}}
.dk-bub{{animation:dk-bub 3.4s ease-in infinite}}
@keyframes dk-bub{{0%{{transform:translateY(0);opacity:0}}12%{{opacity:.9}}85%{{opacity:.7}}100%{{transform:translateY(-34px);opacity:0}}}}
.dk-steam{{fill:none;stroke:#FFFFFF;stroke-width:3;stroke-linecap:round;opacity:0;animation:dk-steam 3.6s ease-in-out infinite}}
@keyframes dk-steam{{0%{{opacity:0;transform:translateY(8px)}}35%{{opacity:.85}}100%{{opacity:0;transform:translateY(-16px)}}}}
.dk-ball-l{{transform-origin:58px 44px;animation:dk-left 1.9s infinite}}
.dk-ball-r{{transform-origin:150px 44px;animation:dk-right 1.9s infinite}}
@keyframes dk-right{{0%{{transform:rotate(0);animation-timing-function:cubic-bezier(.2,.6,.4,1)}}25%{{transform:rotate(-30deg);animation-timing-function:cubic-bezier(.6,0,.8,.4)}}50%,100%{{transform:rotate(0)}}}}
@keyframes dk-left{{0%,50%{{transform:rotate(0);animation-timing-function:cubic-bezier(.2,.6,.4,1)}}75%{{transform:rotate(30deg);animation-timing-function:cubic-bezier(.6,0,.8,.4)}}100%{{transform:rotate(0)}}}}
.dk-gear-a{{transform-origin:56px 70px;animation:dk-spin 14s linear infinite}}
.dk-gear-b{{transform-origin:120px 70px;animation:dk-spin-b 8.4s linear infinite}}
@keyframes dk-spin{{to{{transform:rotate(360deg)}}}}
@keyframes dk-spin-b{{from{{transform:rotate(15deg)}}to{{transform:rotate(-345deg)}}}}
.dk-leaf{{transform-box:fill-box;transform-origin:50% 100%;animation:dk-sway 6s ease-in-out infinite}}
@keyframes dk-sway{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(3deg)}}}}
html[data-theme="dark"] .shelf,html[data-theme="dark"] .shelf-sign{{filter:invert(1) hue-rotate(180deg)}}
html[data-theme="dark"] .shelf .book{{filter:none}}
@media (max-width:1000px){{.cover{{flex-basis:360px}}.book.open{{flex-basis:calc(var(--w,58px) + 362px);min-width:calc(var(--w,58px) + 362px)}}}}
@media (max-width:760px){{
.shelf,.shelf.tall{{background:none;border:0;padding:0;margin:0;gap:6px;box-shadow:none}}
.shelf::before,.shelf::after,.shelf-deco{{display:none}}
.book,.book.open{{min-width:0}}
.shelf-sign{{margin:0 0 6px}}
}}
@media (prefers-reduced-motion:reduce){{.dk-bub,.dk-steam,.dk-ball-l,.dk-ball-r,.dk-gear-a,.dk-gear-b,.dk-leaf{{animation:none}}}}
/* wood:end */
"""


# ── the sign ──────────────────────────────────────────────────────────────
def sign():
    flask = lambda x: (f"<g transform='translate({x} 20)'><path d='M-5 0 h10 M-3 0 v9 l-8 15 q-2 4 3 4 h16 q5 0 3 -4 l-8 -15 v-9' fill='#FBF9F6' class='o' stroke='{INK}' stroke-width='2'/>"
                       f"<path d='M-8.6 19 q8.6 3 17.2 0 l2.6 5 q1 3 -2 3 h-18.4 q-3 0 -2 -3 z' fill='#2B44C8'/></g>")
    screws = ''.join(f"<circle cx='{x}' cy='{y}' r='4.2' fill='url(#gs-scr)' stroke='{INK}' stroke-width='1.4'/><path d='M{x - 2.6} {y + 1.2} l5.2 -2.4' stroke='#5A4012' stroke-width='1.3'/>"
                     for x, y in ((40, 22), (420, 22), (40, 74), (420, 74)))
    return f"""<div class="shelf-sign" aria-hidden="true"><svg viewBox="0 0 460 124">
<defs>
<filter id="gs-grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.22" numOctaves="4" seed="9"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .16  0 0 0 0 .06  1.7 0 0 0 -.62"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="gs-enamel" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .55  0 0 0 0 .4  0 0 0 0 .05  .5 0 0 0 -.18"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<linearGradient id="gs-scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0C0"/><stop offset=".5" stop-color="#D3A84E"/><stop offset="1" stop-color="#8A6420"/></linearGradient>
<linearGradient id="gs-post" x1="0" x2="1"><stop offset="0" stop-color="#E2B27A"/><stop offset=".5" stop-color="#C08650"/><stop offset="1" stop-color="#8E5A2C"/></linearGradient>
<linearGradient id="gs-shine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
</defs>
<rect x="84" y="86" width="10" height="38" fill="url(#gs-post)" stroke="{INK}" stroke-width="2"/><rect x="366" y="86" width="10" height="38" fill="url(#gs-post)" stroke="{INK}" stroke-width="2"/>
<rect x="22" y="6" width="416" height="84" rx="8" fill="#9C6534" stroke="{INK}" stroke-width="2.5"/>
<rect x="22" y="6" width="416" height="84" rx="8" fill="#9C6534" filter="url(#gs-grain)"/>
<rect x="24" y="8" width="412" height="5" rx="3" fill="#F2C99A" opacity=".45"/>
<rect x="34" y="16" width="392" height="64" rx="4" fill="#5E3A1A" opacity=".55"/>
<rect x="36" y="18" width="388" height="62" rx="4" fill="#F2C14E" stroke="{INK}" stroke-width="2"/>
<rect x="36" y="18" width="388" height="62" rx="4" fill="#F2C14E" filter="url(#gs-enamel)"/>
<rect x="38" y="20" width="384" height="26" rx="3" fill="url(#gs-shine)"/>
<rect x="44" y="26" width="372" height="46" rx="3" fill="none" stroke="#10131C" stroke-width="1" stroke-dasharray="2 3" opacity=".5"/>
{flask(62)}{flask(398)}
<text x="230" y="55" text-anchor="middle" font-family="Anton,'Titillium Web',system-ui,sans-serif" font-size="30" letter-spacing="3" fill="#FFF3C4">GELASTINTA · TALKS</text>
<text x="230" y="53.5" text-anchor="middle" font-family="Anton,'Titillium Web',system-ui,sans-serif" font-size="30" letter-spacing="3" fill="{INK}">GELASTINTA · TALKS</text>
<text x="230" y="71" text-anchor="middle" font-family="'Ubuntu Mono',ui-monospace,monospace" font-size="11.5" letter-spacing="3" fill="#5B4A16">IDEAS AS IN INK</text>
{screws}
</svg></div>"""


# ── things on the shelves ─────────────────────────────────────────────────
def lab(sfx):
    p = 'dl' + sfx
    pages = ''.join(f"<line x1='{24 + (k % 3)}' y1='{193 + k * 2.1:.1f}' x2='{148 - (k % 2)}' y2='{193 + k * 2.1:.1f}' stroke='#B8A47E' stroke-width='.7'/>" for k in range(9))
    ticks = ''.join(f"<line x1='{100 - (y - 112) * .42:.1f}' y1='{y}' x2='{108 - (y - 112) * .42:.1f}' y2='{y}' stroke='#FFFFFF' stroke-width='1.3' opacity='.85'/>" for y in (120, 130, 140, 150))
    bubs = ''.join(f"<circle class='dk-bub' cx='{x}' cy='{y}' r='{r}' fill='#BFD0FF' opacity='0' style='animation-delay:{d}s'/>" for x, y, r, d in ((76, 154, 2.2, 0), (90, 150, 1.6, 1.1), (84, 156, 2.6, 2.2), (100, 152, 1.4, .6)))
    return f"""<span class="dk"><svg class="dk-lab" viewBox="0 0 172 250"><defs>
<linearGradient id="{p}a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4C63E6"/><stop offset=".45" stop-color="#2B44C8"/><stop offset="1" stop-color="#1A2B8C"/></linearGradient>
<linearGradient id="{p}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E5DB0"/><stop offset=".45" stop-color="#4F4086"/><stop offset="1" stop-color="#352A63"/></linearGradient>
<linearGradient id="{p}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5D78F0"/><stop offset="1" stop-color="#16247A"/></linearGradient>
<linearGradient id="{p}g" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".9"/><stop offset=".5" stop-color="#E4EEF6" stop-opacity=".55"/><stop offset="1" stop-color="#B9CCDA" stop-opacity=".75"/></linearGradient>
<linearGradient id="{p}k" x1="0" x2="1"><stop offset="0" stop-color="#E0B07A"/><stop offset="1" stop-color="#A06A3A"/></linearGradient>
<clipPath id="{p}f"><path d="M75 52 V92 L49 150 Q45 160 55 160 H117 Q127 160 123 150 L97 92 V52 Z"/></clipPath>
</defs>
<rect x="5" y="214" width="160" height="32" rx="4" fill="url(#{p}a)" class="o"/>
<rect x="8" y="217" width="154" height="6" rx="3" fill="#FFFFFF" opacity=".22"/>
<path d="M24 214 v32 M30 214 v32 M140 214 v32 M146 214 v32" stroke="#F2C14E" stroke-width="1.6"/>
<text x="76" y="234.5" text-anchor="middle" class="t" font-size="10.5" letter-spacing="2.2" fill="#FFFFFF">MECHANICS</text>
<path d="M128 205 v34 l4 -5 l4 5 v-34 z" fill="#E2463A" class="o" stroke-width="1.4"/>
<rect x="14" y="187" width="144" height="27" rx="3" fill="#E2463A" class="o"/>
<rect x="18" y="191" width="136" height="19" rx="2" fill="#F7F0DC"/>{pages}
<path d="M18 191 q-3 9.5 0 19" fill="none" stroke="#B8A47E" stroke-width="1"/>
<rect x="18" y="191" width="136" height="19" rx="2" fill="none" stroke="{INK}" stroke-width="1"/>
<g transform="rotate(-2 85 175)">
<rect x="22" y="161" width="128" height="26" rx="4" fill="url(#{p}b)" class="o"/>
<rect x="25" y="164" width="122" height="5" rx="2.5" fill="#FFFFFF" opacity=".2"/>
<path d="M36 161 v26 M132 161 v26" stroke="#F2C14E" stroke-width="1.6"/>
<text x="84" y="178.5" text-anchor="middle" class="t" font-size="9.5" letter-spacing="1.8" fill="#FFFFFF">ELECTRONICS</text>
</g>
<ellipse cx="86" cy="161" rx="40" ry="3" fill="#10131C" opacity=".25"/>
<path d="M73 28 h26 l-2 18 h-22 z" fill="url(#{p}k)" class="o"/>
<g fill="#7C4E24" opacity=".7"><circle cx="79" cy="34" r="1"/><circle cx="88" cy="38" r="1.2"/><circle cx="93" cy="32" r=".9"/><circle cx="84" cy="42" r=".8"/></g>
<rect x="71" y="45" width="30" height="8" rx="3" fill="url(#{p}g)" class="o"/>
<path d="M75 52 V92 L49 150 Q45 160 55 160 H117 Q127 160 123 150 L97 92 V52 Z" fill="url(#{p}g)"/>
<g clip-path="url(#{p}f)">
<rect x="40" y="112" width="100" height="50" fill="url(#{p}c)"/>
<ellipse cx="86" cy="112" rx="23" ry="3" fill="#8DA2FF"/>
<path d="M66 116 q20 4 40 0" stroke="#FFFFFF" stroke-width="1" fill="none" opacity=".35"/>
{bubs}
</g>
{ticks}
<rect x="72" y="128" width="26" height="17" rx="2" fill="#FBF9F6" transform="rotate(-4 85 136)" class="o" stroke-width="1.2"/>
<text x="85" y="139" text-anchor="middle" class="t" font-size="7" font-weight="700" fill="{INK}" transform="rotate(-4 85 136)">INK</text>
<path d="M75 52 V92 L49 150 Q45 160 55 160 H117 Q127 160 123 150 L97 92 V52 Z" fill="none" class="o" stroke-width="2.4"/>
<path d="M79 58 V92 L58 140" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".85"/>
<circle cx="60" cy="148" r="2" fill="#FFFFFF" opacity=".9"/>
</svg></span>"""


def cradle(sfx):
    p = 'dc' + sfx
    xs = [58, 81, 104, 127, 150]
    balls = []
    for i, x in enumerate(xs):
        cls = ' class="dk-ball-l"' if i == 0 else (' class="dk-ball-r"' if i == 4 else '')
        balls.append(f"<g{cls}><path d='M{x - 15} 44 L{x} 146 L{x + 15} 44' fill='none' stroke='#5C6470' stroke-width='1'/>"
                     f"<circle cx='{x}' cy='158' r='11.5' fill='url(#{p}b)' class='o' stroke-width='1.8'/>"
                     f"<ellipse cx='{x - 4}' cy='153' rx='4' ry='2.6' fill='#FFFFFF' opacity='.9'/><path d='M{x - 7} 164 q7 5 14 0' stroke='#FFFFFF' stroke-width='1' fill='none' opacity='.5'/></g>")
    grain_lines = ''.join(f"<path d='M{14 + k * 40} {190 + (k % 3) * 4} q20 {-2 + k % 2 * 4} 40 0' fill='none' stroke='#6E4422' stroke-width='.8' opacity='.55'/>" for k in range(5))
    return f"""<span class="dk"><svg class="dk-cradle" viewBox="0 0 208 214"><defs>
<radialGradient id="{p}b" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".35" stop-color="#C9D0D8"/><stop offset=".75" stop-color="#7C8794"/><stop offset="1" stop-color="#4A535E"/></radialGradient>
<linearGradient id="{p}c" x1="0" x2="1"><stop offset="0" stop-color="#F6F8FA"/><stop offset=".45" stop-color="#A7B0BA"/><stop offset=".7" stop-color="#E5E9ED"/><stop offset="1" stop-color="#8D97A2"/></linearGradient>
<linearGradient id="{p}h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6F8FA"/><stop offset=".5" stop-color="#A7B0BA"/><stop offset="1" stop-color="#E5E9ED"/></linearGradient>
<linearGradient id="{p}w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7A4A26"/><stop offset=".25" stop-color="#5E3719"/><stop offset="1" stop-color="#3E2310"/></linearGradient>
<linearGradient id="{p}p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9B4"/><stop offset=".5" stop-color="#E0B95E"/><stop offset="1" stop-color="#B88A35"/></linearGradient>
</defs>
<ellipse cx="104" cy="176" rx="64" ry="4" fill="#10131C" opacity=".18"/>
<rect x="8" y="180" width="192" height="26" rx="5" fill="url(#{p}w)" class="o"/>
<rect x="11" y="182" width="186" height="4" rx="2" fill="#B07A48" opacity=".7"/>{grain_lines}
<rect x="14" y="205" width="16" height="5" rx="2" fill="#2A1A0C"/><rect x="178" y="205" width="16" height="5" rx="2" fill="#2A1A0C"/>
<rect x="80" y="190" width="48" height="11" rx="1.5" fill="url(#{p}p)" stroke="#5A4012" stroke-width="1"/>
<text x="104" y="198.5" text-anchor="middle" class="t" font-size="7" font-weight="700" fill="#4A3510" letter-spacing=".5">p = mv</text>
<rect x="24" y="40" width="7" height="142" rx="3" fill="url(#{p}c)" class="o" stroke-width="1.8"/>
<rect x="177" y="40" width="7" height="142" rx="3" fill="url(#{p}c)" class="o" stroke-width="1.8"/>
<rect x="24" y="38" width="160" height="7" rx="3.5" fill="url(#{p}h)" class="o" stroke-width="1.8"/>
<circle cx="27.5" cy="41.5" r="6" fill="url(#{p}b)" class="o" stroke-width="1.6"/><circle cx="180.5" cy="41.5" r="6" fill="url(#{p}b)" class="o" stroke-width="1.6"/>
<rect x="20" y="176" width="15" height="6" rx="2" fill="url(#{p}h)" class="o" stroke-width="1.4"/><rect x="173" y="176" width="15" height="6" rx="2" fill="url(#{p}h)" class="o" stroke-width="1.4"/>
{''.join(balls)}
</svg></span>"""


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def leaf(x, y, s, ang, c1, c2, sway=False):
    d = f"M0 {-.08 * s:.1f} C{-.55 * s:.1f} {.12 * s:.1f} {-.72 * s:.1f} {-.58 * s:.1f} 0 {-s:.1f} C{.72 * s:.1f} {-.58 * s:.1f} {.55 * s:.1f} {.12 * s:.1f} 0 {-.08 * s:.1f}Z"
    half = f"M0 {-.08 * s:.1f} C{-.55 * s:.1f} {.12 * s:.1f} {-.72 * s:.1f} {-.58 * s:.1f} 0 {-s:.1f} Q{.04 * s:.1f} {-.5 * s:.1f} 0 {-.08 * s:.1f}Z"
    veins = ''.join(f"<path d='M0 {-k * s:.1f} q{sx * .16 * s:.1f} {-.02 * s:.1f} {sx * .3 * s:.1f} {-.14 * s:.1f}' fill='none' stroke='#2F5F2B' stroke-width='.7' opacity='.6'/>"
                    for k in (.3, .48, .66) for sx in (-1, 1))
    cls = " class='dk-leaf'" if sway else ''
    return (f"<g transform='translate({x:.1f} {y:.1f}) rotate({ang:.0f})'><g{cls}>"
            f"<path d='{d}' fill='{c1}' class='o' stroke-width='1.5'/><path d='{half}' fill='{c2}' opacity='.9'/>"
            f"<path d='M0 {-.08 * s:.1f} Q{.04 * s:.1f} {-.5 * s:.1f} 0 {-.94 * s:.1f}' fill='none' stroke='#2F5F2B' stroke-width='1'/>{veins}"
            f"<path d='M{-.3 * s:.1f} {-.5 * s:.1f} q{.1 * s:.1f} {-.2 * s:.1f} {.25 * s:.1f} {-.3 * s:.1f}' fill='none' stroke='#E8F2B0' stroke-width='1.6' stroke-linecap='round' opacity='.55'/></g></g>")


def plant(sfx):
    p = 'dp' + sfx
    vines = [((66, 140), (60, 100), (40, 70), (34, 18)),
             ((66, 140), (74, 104), (92, 80), (108, 40)),
             ((70, 140), (92, 128), (120, 150), (124, 206))]
    out, stems = [], []
    pal = [('#5FA046', '#86C35E'), ('#4E8E3B', '#79B552'), ('#6DAE4E', '#9ACF6E')]
    for v, (a, b, c, d) in enumerate(vines):
        stems.append(f"<path d='M{a[0]} {a[1]} C{b[0]} {b[1]} {c[0]} {c[1]} {d[0]} {d[1]}' fill='none' stroke='#3F7F3A' stroke-width='2.4'/>")
        for k, t in enumerate((.25, .42, .58, .74, .9, 1.0)):
            x, y = bez(a, b, c, d, t)
            x2, y2 = bez(a, b, c, d, max(t - .02, 0))
            heading = math.degrees(math.atan2(x - x2, -(y - y2)))
            side = 1 if k % 2 else -1
            hanging = v == 2
            ang = heading + side * (55 if not hanging else 35) + (180 if hanging and t > .6 else 0) * 0
            if hanging:
                ang = 150 + side * 30 if t > .55 else heading + side * 60
            s = 15 + 7 * (1 - abs(t - .7)) + (k % 3)
            c1, c2 = pal[(v + k) % 3]
            out.append(leaf(x, y, s, ang, c1, c2, sway=(k % 2 == 0)))
    soil = ''.join(f"<circle cx='{32 + k * 7.3:.1f}' cy='{138.5 + (k * 37 % 5) * .5:.1f}' r='{.9 + (k % 3) * .4:.1f}' fill='{'#7A5233' if k % 2 else '#2A1A0E'}'/>" for k in range(10))
    waves = ''.join(f"<path d='M{38 + k * 14} 176 q3.5 -5 7 0 t7 0' fill='none' stroke='#FBF1E6' stroke-width='1.6' stroke-linecap='round'/>" for k in range(4))
    return f"""<span class="dk"><svg class="dk-plant" viewBox="0 0 136 222"><defs>
<linearGradient id="{p}t" x1="0" x2="1"><stop offset="0" stop-color="#E7895E"/><stop offset=".4" stop-color="#C8643B"/><stop offset="1" stop-color="#8F4021"/></linearGradient>
<linearGradient id="{p}r" x1="0" x2="1"><stop offset="0" stop-color="#F09A6E"/><stop offset=".5" stop-color="#D5714A"/><stop offset="1" stop-color="#9E4A27"/></linearGradient>
</defs>
<rect x="20" y="208" width="92" height="9" rx="3" fill="url(#{p}r)" class="o"/>
<path d="M30 150 L37 206 Q38 210 42 210 H90 Q94 210 95 206 L102 150 Z" fill="url(#{p}t)" class="o"/>{waves}
<path d="M36 156 L41 204" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".25"/>
<ellipse cx="66" cy="139" rx="36" ry="5" fill="#3A2414"/>{soil}
{''.join(stems)}{''.join(out)}
<rect x="25" y="134" width="82" height="16" rx="3" fill="url(#{p}r)" class="o"/>
<rect x="28" y="136" width="76" height="3" rx="1.5" fill="#FFFFFF" opacity=".25"/>
<g transform="rotate(8 94 126)"><rect x="92" y="108" width="3" height="34" fill="#E8D8B0" class="o" stroke-width="1"/><rect x="81" y="108" width="28" height="11" rx="1.5" fill="#FBF9F6" class="o" stroke-width="1.2"/><text x="95" y="116" text-anchor="middle" class="t" font-size="5.5" font-weight="700" fill="{INK}">POTHOS</text></g>
</svg></span>"""


def gear_path(cx, cy, n, m):
    r = m * n / 2
    ra, rr = r + m, r - 1.25 * m
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        step = 2 * math.pi / n
        for da, rad in ((-.5, rr), (-.28, rr), (-.16, ra), (.16, ra), (.28, rr), (.5, rr)):
            aa = a + da * step
            pts.append(f"{cx + rad * math.cos(aa):.1f} {cy + rad * math.sin(aa):.1f}")
    return 'M' + ' L'.join(pts) + 'Z'


def gears(sfx):
    p = 'dg' + sfx

    def gear(cx, cy, n, cls, holes):
        r = 3 * n / 2
        hs = ''.join(f"<circle cx='{cx + r * .55 * math.cos(2 * math.pi * k / holes):.1f}' cy='{cy + r * .55 * math.sin(2 * math.pi * k / holes):.1f}' r='{r * .17:.1f}' fill='#7E5A1C' class='o' stroke-width='1.2'/>" for k in range(holes))
        return (f"<g class='{cls}'><path d='{gear_path(cx, cy, n, 3)}' fill='url(#{p}b)' class='o' stroke-width='1.6'/>"
                f"<circle cx='{cx}' cy='{cy}' r='{r - 6:.1f}' fill='none' stroke='#8A6420' stroke-width='1.2'/>{hs}"
                f"<circle cx='{cx}' cy='{cy}' r='6' fill='url(#{p}s)' class='o' stroke-width='1.4'/><path d='M{cx - 3.5} {cy} h7' stroke='#4A535E' stroke-width='1.4'/></g>")
    screws = ''.join(f"<circle cx='{x}' cy='{y}' r='2.6' fill='#C9D0D8' stroke='{INK}' stroke-width='1'/>" for x, y in ((16, 20), (150, 20), (16, 118), (150, 118)))
    return f"""<span class="dk"><svg class="dk-gears" viewBox="0 0 166 162"><defs>
<linearGradient id="{p}b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FBE6A4"/><stop offset=".45" stop-color="#D9AE52"/><stop offset="1" stop-color="#9C7226"/></linearGradient>
<radialGradient id="{p}s" cx=".35" cy=".3"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#7C8794"/></radialGradient>
<linearGradient id="{p}w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3E5C8A"/><stop offset="1" stop-color="#26385A"/></linearGradient>
<pattern id="{p}g" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M10 0 H0 V10" fill="none" stroke="#FFFFFF" stroke-width=".5" opacity=".18"/></pattern>
</defs>
<rect x="8" y="12" width="150" height="114" rx="6" fill="url(#{p}w)" class="o"/>
<rect x="8" y="12" width="150" height="114" rx="6" fill="url(#{p}g)"/>
<text x="14" y="122" class="t" font-size="6" fill="#FFFFFF" opacity=".55">z 20 : 12</text>
<text x="152" y="31" text-anchor="end" class="t" font-size="6" fill="#FFFFFF" opacity=".55">m 3</text>
{screws}
<circle cx="120" cy="70" r="27" fill="none" stroke="#FFFFFF" stroke-width=".6" stroke-dasharray="2 2" opacity=".35"/>
{gear(56, 70, 20, 'dk-gear-a', 5)}{gear(120, 70, 12, 'dk-gear-b', 4)}
<rect x="2" y="126" width="162" height="28" rx="4" fill="#7A4A26" class="o"/>
<rect x="5" y="128" width="156" height="4" rx="2" fill="#B07A48" opacity=".7"/>
<path d="M14 142 q30 -4 60 0 t60 0" fill="none" stroke="#4A2C14" stroke-width=".8" opacity=".6"/>
</svg></span>"""


def box(sfx):
    p = 'db' + sfx
    corr = ''.join(f"<line x1='{18 + k * 6}' y1='60' x2='{18 + k * 6}' y2='146' stroke='#8C6236' stroke-width='.6' opacity='.25'/>" for k in range(22))
    lines = lambda x, y, n, w: ''.join(f"<line x1='{x}' y1='{y + k * 4}' x2='{x + w - (k * 7) % 14}' y2='{y + k * 4}' stroke='#9AA6C2' stroke-width='.8'/>" for k in range(n))
    return f"""<span class="dk"><svg class="dk-box" viewBox="0 0 164 150"><defs>
<linearGradient id="{p}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D7AE76"/><stop offset="1" stop-color="#B78A52"/></linearGradient>
<linearGradient id="{p}t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2DCB0" stop-opacity=".95"/><stop offset=".4" stop-color="#E3C48E" stop-opacity=".85"/><stop offset="1" stop-color="#C9A56A" stop-opacity=".9"/></linearGradient>
</defs>
<rect x="20" y="30" width="124" height="32" fill="#9E7140" class="o"/>
<path d="M16 60 L2 24 L26 22 L34 60 Z" fill="#C49A62" class="o"/>
<path d="M148 60 L162 24 L138 22 L130 60 Z" fill="#B68C55" class="o"/>
<g transform="rotate(-8 60 40)"><rect x="40" y="20" width="44" height="50" fill="#FBF9F6" class="o" stroke-width="1.4"/>{lines(45, 28, 6, 32)}<path d="M48 54 q6 -8 12 0 t12 0" fill="none" stroke="#E2463A" stroke-width="1.2"/></g>
<g transform="rotate(6 104 40)"><rect x="86" y="18" width="40" height="50" fill="#FFFFFF" class="o" stroke-width="1.4"/>{lines(91, 26, 5, 28)}<circle cx="106" cy="54" r="6" fill="none" stroke="#2B44C8" stroke-width="1.2"/><path d="M100 54 h12 M106 48 v12" stroke="#2B44C8" stroke-width=".8"/></g>
<rect x="14" y="58" width="136" height="88" rx="2" fill="url(#{p}c)" class="o"/>{corr}
<rect x="14" y="58" width="136" height="4" fill="#FFFFFF" opacity=".25"/>
<path d="M14 64 H124 l4 3 l-3 3 l4 3 l-3 3 H14 Z" fill="url(#{p}t)" stroke="#9C7A44" stroke-width=".8"/>
<path d="M18 68 H110" stroke="#FFFFFF" stroke-width="1.4" opacity=".55"/>
<rect x="68" y="92" width="28" height="9" rx="4.5" fill="#5A3A18" class="o" stroke-width="1.6"/>
<g transform="rotate(-3 54 118)"><rect x="26" y="106" width="58" height="26" fill="#FBF9F6" class="o" stroke-width="1.4"/>
<rect x="22" y="103" width="10" height="6" fill="#F2DCB0" opacity=".85" transform="rotate(-30 27 106)"/><rect x="78" y="103" width="10" height="6" fill="#F2DCB0" opacity=".85" transform="rotate(30 83 106)"/>
<text x="55" y="124" text-anchor="middle" font-family="'Permanent Marker','Titillium Web',system-ui,sans-serif" font-weight="800" font-size="11" letter-spacing="1" fill="{INK}">DRAFTS</text></g>
<g transform="translate(112 110)" fill="none" stroke="#5A3A18" stroke-width="1.4"><path d="M4 18 V6 l-3 3 M4 6 l3 3 M14 18 V6 l-3 3 M14 6 l3 3"/><rect x="-2" y="20" width="22" height="0.1"/></g>
<text x="123" y="138" text-anchor="middle" class="t" font-size="5" fill="#5A3A18" letter-spacing=".6">FRAGILE · IDEAS</text>
</svg></span>"""


def mug(sfx):
    p = 'dm' + sfx
    dots = ''.join(f"<circle cx='{14 + (k * 13) % 84}' cy='{121 + (k * 7) % 6}' r='.9' fill='#8A5A2E'/>" for k in range(16))
    return f"""<span class="dk"><svg class="dk-mug" viewBox="0 0 112 132"><defs>
<linearGradient id="{p}m" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".35" stop-color="#F3F1EC"/><stop offset="1" stop-color="#BDB8AE"/></linearGradient>
<radialGradient id="{p}c" cx=".45" cy=".45"><stop offset="0" stop-color="#C08A55"/><stop offset=".6" stop-color="#7A4A26"/><stop offset="1" stop-color="#4A2A12"/></radialGradient>
</defs>
<path class="dk-steam" d="M40 40 q-8 -10 0 -20 q8 -10 0 -20"/><path class="dk-steam" style="animation-delay:1.2s" d="M54 44 q-8 -10 0 -20 q8 -10 0 -20"/><path class="dk-steam" style="animation-delay:2.4s" d="M68 40 q-8 -10 0 -20 q8 -10 0 -20"/>
<ellipse cx="54" cy="122" rx="48" ry="7" fill="#C9A06A" class="o"/>{dots}
<path d="M84 64 q22 -2 20 20 q-2 18 -22 18" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
<path d="M84 64 q22 -2 20 20 q-2 18 -22 18" fill="none" stroke="#E9E6DF" stroke-width="5" stroke-linecap="round"/>
<path d="M22 50 V108 Q22 120 34 120 H74 Q86 120 86 108 V50 Z" fill="url(#{p}m)" class="o"/>
<ellipse cx="54" cy="50" rx="32" ry="6" fill="#FBF9F6" class="o"/>
<ellipse cx="54" cy="51" rx="27" ry="4" fill="url(#{p}c)"/>
<path d="M44 51 q6 -3 12 0 t10 0" fill="none" stroke="#F0D2A8" stroke-width="1" opacity=".8"/>
<path d="M28 58 V106" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" opacity=".8"/>
<g transform="translate(54 78)"><path d="M-4 -12 h8 M-2.5 -12 v7 l-7 13 q-1.5 3 2 3 h15 q3.5 0 2 -3 l-7 -13 v-7" fill="#FBF9F6" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/><path d="M-7.3 3 q7.3 2.6 14.6 0 l2.2 4.6 q.6 2.4 -1.6 2.4 h-15.8 q-2.2 0 -1.6 -2.4 z" fill="#2B44C8"/></g>
<text x="54" y="104" text-anchor="middle" class="t" font-size="5.5" font-weight="700" letter-spacing="1" fill="{INK}">IDEAS AS IN INK</text>
</svg></span>"""


def pens(sfx):
    p = 'dn' + sfx
    holes = ''.join(f"<circle cx='{16 + c * 6 + (r % 2) * 3}' cy='{132 + r * 5}' r='1.5' fill='#3A4150'/>" for r in range(12) for c in range(8))
    ticks = ''.join(f"<line x1='52' y1='{36 + k * 4}' x2='{52 + (5 if k % 5 == 0 else 2.5)}' y2='{36 + k * 4}' stroke='{INK}' stroke-width='.6'/>" for k in range(24))
    nums = ''.join(f"<text x='58' y='{38 + k * 20}' class='t' font-size='4.5' fill='{INK}'>{k}</text>" for k in range(5))
    return f"""<span class="dk"><svg class="dk-pens" viewBox="0 0 84 200"><defs>
<linearGradient id="{p}s" x1="0" x2="1"><stop offset="0" stop-color="#F4F6F8"/><stop offset=".4" stop-color="#B9C1CA"/><stop offset="1" stop-color="#7C8794"/></linearGradient>
<linearGradient id="{p}y" x1="0" x2="1"><stop offset="0" stop-color="#FFE48A"/><stop offset=".34" stop-color="#FFE48A"/><stop offset=".34" stop-color="#F2C14E"/><stop offset=".67" stop-color="#F2C14E"/><stop offset=".67" stop-color="#C99A2E"/><stop offset="1" stop-color="#C99A2E"/></linearGradient>
<linearGradient id="{p}b" x1="0" x2="1"><stop offset="0" stop-color="#6D82F0"/><stop offset=".34" stop-color="#6D82F0"/><stop offset=".34" stop-color="#2B44C8"/><stop offset=".67" stop-color="#2B44C8"/><stop offset=".67" stop-color="#1A2B8C"/><stop offset="1" stop-color="#1A2B8C"/></linearGradient>
</defs>
<g transform="rotate(12 40 130)"><path d="M38 20 L30 130 M40 20 L50 130" stroke="url(#{p}s)" stroke-width="3.2" stroke-linecap="round"/><path d="M38 20 L30 130 M40 20 L50 130" stroke="{INK}" stroke-width=".8" fill="none"/><circle cx="39" cy="20" r="4.5" fill="url(#{p}s)" class="o" stroke-width="1.4"/><rect x="37" y="8" width="4" height="9" rx="1.5" fill="#3A4150"/></g>
<rect x="49" y="30" width="12" height="110" fill="url(#{p}s)" class="o" stroke-width="1.4"/>{ticks}{nums}
<g transform="rotate(-9 26 130)"><rect x="21" y="44" width="10" height="96" fill="url(#{p}y)" class="o" stroke-width="1.4"/><path d="M21 44 L26 26 L31 44 Z" fill="#E7C08C" class="o" stroke-width="1.2"/><path d="M24.4 32 L26 26 L27.6 32 Z" fill="#3A4150"/></g>
<g transform="rotate(5 40 130)"><rect x="35" y="60" width="10" height="80" fill="url(#{p}b)" class="o" stroke-width="1.4"/><rect x="35" y="52" width="10" height="9" fill="url(#{p}s)" class="o" stroke-width="1.2"/><path d="M35 55 h10 M35 58 h10" stroke="#5C6470" stroke-width=".7"/><rect x="35.5" y="44" width="9" height="8" rx="2.5" fill="#F29BB0" class="o" stroke-width="1.2"/></g>
<rect x="12" y="124" width="56" height="70" rx="3" fill="url(#{p}s)" class="o"/>
{holes}
<rect x="10" y="120" width="60" height="9" rx="2.5" fill="url(#{p}s)" class="o"/>
<rect x="10" y="188" width="60" height="9" rx="2.5" fill="url(#{p}s)" class="o"/>
<rect x="14" y="128" width="5" height="60" fill="#FFFFFF" opacity=".35"/>
</svg></span>"""


def deco(items, sfx):
    return '<div class="shelf-deco" aria-hidden="true">' + ''.join(f(sfx) for f in items) + '</div>'


WOOD = css()
SIGN = sign()
DECO_LAST = deco([lab, cradle, plant, gears, box, mug, pens], 'l')
DECO_FULL = [deco([pens, mug], 'a'), deco([mug, pens], 'b')]
