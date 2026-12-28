"""Sketches: the GelasTinta pixel character acting out the polaroid situations.
128 x 80 scenes like the owner's v3 scene pack, character frames from his sprite sheets."""
from PIL import Image, ImageDraw, ImageFont
import math, os

A = '/home/claude/gelastinta/src/assets/'
SHEETS = {'inspect': 'abb3bf9b38e58b145b90221cfdc2e9b2', 'eureka': 'cecfa839f65d924244169b8f91ad87c7', 'hwave': '723c80f6c3239c1eb034218c7a3249a4', 'hsurprised': '8fd913bdbee174cb92b497d3321baed6', 'labcoat': '0adff87b8a0ce54aa1d503767bf28772', 'hoodie': '4c1e039267cfd582c0ee4d5930f6998b',
          'suit': '36e3f4b4d1181d7f9e6ca9560d607250', 'teach': '5693ad8832d1d2ead719089b76f76150',
          'thinking': '1777a946f341b1e9e5f78755bd62c712', 'happy': 'c86bf217f8e4735869fc0fcabfe44c9f',
          'hthink': 'e88a75bea0e274305b8af51e265cba31'}
INK = (30, 26, 42)


T = 0          # animation frame, set by anim.py
LOOPS = {'labcoat': list(range(8)), 'hoodie': list(range(8)), 'suit': list(range(8)),
         ('happy', 3): [2, 3, 3, 2, 3, 3], ('thinking', 0): [4, 5, 6, 7, 8, 9], ('thinking', 4): [4, 5, 6, 7, 8, 9],
         ('thinking', 5): [4, 5, 6, 7, 8, 9], ('thinking', 6): [4, 5, 6, 7, 8, 9], ('hthink', 0): [4, 5, 6, 7, 8, 9],
         ('inspect', 3): [3, 4, 5, 6, 7, 8], ('eureka', 6): [4, 5, 6, 7, 8, 9], ('hwave', 3): [1, 2, 3, 4, 5, 4],
         ('hsurprised', 3): [2, 3, 3, 4, 3, 3]}
_cache = {}


def frame(name, k=0):
    if name not in _cache:
        _cache[name] = Image.open(A + SHEETS[name] + '.png').convert('RGBA')
    loop = LOOPS.get((name, k)) or (LOOPS.get(name) if k == 0 else None)
    if loop:
        k = loop[T % len(loop)]
    return _cache[name].crop((76 * k, 0, 76 * k + 76, 58))


class S:
    def __init__(s, bg, w=128, h=80):
        s.im = Image.new('RGBA', (w, h), bg)
        s.d = ImageDraw.Draw(s.im)

    def r(s, x, y, w, h, c):
        s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

    def box(s, x, y, w, h, c, o=INK):
        s.r(x, y, w, h, o); s.r(x + 1, y + 1, w - 2, h - 2, c)

    def p(s, x, y, c):
        s.d.point((x, y), fill=c)

    def l(s, a, b, c):
        s.d.line([a, b], fill=c)

    def put(s, img, x, y):
        s.im.alpha_composite(img, (x, y))


def wall(s, c1=(233, 226, 211), c2=(224, 216, 199), floor=True, fy=64):
    W, H = s.im.size
    for x in range(0, W, 6):
        s.r(x, 0, 3, fy, c2)
    if floor:
        s.r(0, fy, W, H - fy, (110, 68, 50))
        for x in range(0, W, 16):
            s.r(x, fy, 1, H - fy, (88, 52, 38))
        s.r(0, fy, W, 1, (70, 42, 30))


def window(s, x, y, w=30, h=24, night=False):
    s.box(x, y, w, h, (32, 70, 94) if night else (150, 205, 225))
    s.r(x + w // 2, y + 1, 1, h - 2, INK); s.r(x + 1, y + h // 2, w - 2, 1, INK)
    s.r(x - 2, y + h, w + 4, 2, INK)
    if not night:
        for cx, cy in ((x + 6, y + 6), (x + 20, y + 15)):
            s.r(cx, cy, 6, 2, (240, 248, 252)); s.r(cx + 1, cy - 1, 4, 1, (240, 248, 252))


def desk(s, y=56, x=14, w=100):
    s.box(x, y, w, 24, (98, 64, 48))
    s.r(x + 1, y + 1, w - 2, 2, (128, 86, 62))
    s.r(x + w // 2 - 4, y + 10, 8, 1, (190, 150, 110))


def pil(t):
    return t


def sketch_crane():
    s = S((233, 226, 211)); wall(s); window(s, 86, 10)
    s.put(frame('labcoat'), 34, 14)               # behind the desk
    desk(s)
    # folded sheet with zigzag creases, and a crane
    s.box(26, 50, 20, 7, (250, 250, 246))
    for i in range(27, 45, 3):
        s.l((i, 51), (i + 1, 55), (190, 190, 200))
    cx, cy = 74, 47 - (1 if (T // 3) % 2 else 0)
    pts = [(cx, cy + 8), (cx + 6, cy + 2), (cx + 9, cy + 8)]
    s.d.polygon([(cx - 6, cy + 4), (cx + 2, cy + 8), (cx + 10, cy + 8), (cx + 16, cy + 1), (cx + 9, cy + 6), (cx + 4, cy - 2)], fill=(226, 70, 58), outline=INK)
    s.l((cx + 4, cy - 2), (cx + 6, cy + 7), INK); s.p(cx - 6, cy + 3, INK); s.p(cx - 7, cy + 3, INK)
    for k, (x, y) in enumerate(((cx + 3, cy + 1), (cx + 6, cy + 3), (cx + 9, cy + 4))):
        s.p(x, y, (255, 160, 150))
    # a second, cream crane
    s.d.polygon([(90, 52), (96, 55), (102, 55), (106, 49), (101, 53), (98, 47)], fill=(246, 236, 210), outline=INK)
    s.l((98, 47), (99, 54), INK)
    # thought sparkle
    if T % 4 < 2:
        s.p(66, 30, (242, 193, 78)); s.p(65, 31, (242, 193, 78)); s.p(67, 31, (242, 193, 78)); s.p(66, 32, (242, 193, 78))
    return s.im


def sketch_piano():
    s = S((233, 226, 211)); wall(s)
    # frame on the wall with a treble clef shape
    s.box(14, 10, 16, 20, (250, 246, 236)); s.l((22, 14), (22, 25), INK); s.d.arc([18, 15, 26, 23], 30, 330, fill=INK)
    s.put(frame('hoodie'), 38, 10)
    # upright piano body in front, keyboard facing up
    s.box(10, 50, 108, 30, (60, 34, 26))
    s.r(11, 51, 106, 2, (92, 56, 40))
    s.box(14, 54, 100, 9, (250, 248, 240))
    for x in range(14, 114, 5):
        s.r(x, 55, 1, 7, (190, 186, 178))
    for x in (16, 21, 31, 36, 41, 51, 56, 66, 71, 76, 86, 91, 101, 106):
        s.r(x + 1, 55, 3, 4, INK)
    # notes floating up
    for (x, y, c) in ((84, 30, (43, 68, 200)), (94, 22, (226, 70, 58)), (104, 32, (79, 64, 134))):
        y = 14 + (y - 14 - T) % 22
        s.r(x, y, 3, 2, c); s.r(x + 2, y - 7, 1, 8, c); s.r(x + 3, y - 7, 2, 1, c)
    return s.im


def sketch_coffee():
    s = S((233, 226, 211)); wall(s); window(s, 12, 10)
    s.put(frame('hthink', 0), 72, 16)
    desk(s, 58)
    # big mug on the desk, seen a little from above so the swirl shows
    mx, my = 30, 40
    s.d.ellipse([mx, my, mx + 30, my + 10], fill=(250, 250, 246), outline=INK)
    s.r(mx, my + 5, 31, 14, (250, 250, 246)); s.l((mx, my + 5), (mx, my + 18), INK); s.l((mx + 30, my + 5), (mx + 30, my + 18), INK)
    s.d.ellipse([mx, my + 13, mx + 30, my + 21], fill=(250, 250, 246), outline=INK); s.r(mx + 1, my + 12, 29, 6, (250, 250, 246))
    s.d.ellipse([mx + 3, my + 2, mx + 27, my + 8], fill=(150, 98, 52))
    # spiral of milk
    for t in range(0, 220):
        a = t / 18; rr = t / 22
        x = mx + 15 + rr * math.cos(a) * 1.15; y = my + 5 + rr * math.sin(a) * 0.45
        s.p(round(x), round(y), (236, 210, 168))
    s.d.arc([mx + 26, my + 7, mx + 36, my + 17], 270, 90, fill=INK, width=2)
    for k, x in enumerate((mx + 10, mx + 16, mx + 22)):
        for j in range(5):
            if (j + T) % 6 < 4:
                s.p(x + (1 if (j + k + T // 2) % 2 else 0), my - 3 - 2 * j, (255, 255, 255))
    return s.im


def sketch_sudoku():
    s = S((233, 226, 211)); wall(s); window(s, 88, 10)
    s.put(frame('thinking', 0), 66, 14)
    desk(s)
    # newspaper with a 9x9 grid, a few digits and pencil marks
    s.box(20, 46, 36, 11, (246, 242, 230))
    gx, gy = 24, 47
    for i in range(10):
        c = INK if i % 3 == 0 else (170, 166, 156)
        s.l((gx + i * 3, gy), (gx + i * 3, gy + 9), c)
    for j in range(4):
        s.l((gx, gy + j * 3), (gx + 27, gy + j * 3), INK if j % 3 == 0 else (170, 166, 156))
    for (x, y) in ((1, 1), (4, 1), (13, 4), (22, 1), (19, 7), (7, 7)):
        s.p(gx + x, gy + y, INK)
    for (x, y) in ((10, 1), (16, 4), (25, 7)):
        s.p(gx + x, gy + y, (226, 70, 58))
    # pencil
    dx = (0, 1, 2, 1)[T % 4]
    s.l((44 + dx, 54), (58 + dx, 45), (242, 193, 78)); s.l((44 + dx, 55), (58 + dx, 46), (200, 150, 50)); s.p(43 + dx, 55, INK); s.r(57 + dx, 44, 2, 2, (240, 150, 170))
    s.box(100, 50, 10, 7, (250, 250, 246)); s.r(101, 51, 8, 3, (150, 98, 52))    # mug
    return s.im


def sketch_launch():
    s = S((40, 52, 96))
    for y in range(80):                       # dusk sky
        t = y / 80
        c = (int(40 + 200 * t * t), int(52 + 90 * t * t), int(96 + 20 * t))
        s.r(0, y, 128, 1, c)
    for (x, y) in ((10, 6), (30, 12), (52, 4), (100, 8), (118, 16), (76, 10)):
        s.p(x, y, (255, 255, 255))
    s.r(0, 62, 128, 18, (58, 92, 58)); s.r(0, 62, 128, 1, (40, 70, 44))
    for x in range(0, 128, 7):
        s.p(x + 2, 66 + (x % 3), (90, 130, 80))
    # launch tower and rocket far away, with a plume
    s.r(92, 30, 3, 32, (60, 60, 70))
    for y in range(32, 60, 4):
        s.l((92, y), (95, y + 3), (90, 90, 100))
    ry = -(T % 12)
    s.box(99, 22 + ry, 6, 24, (236, 236, 236)); s.r(100, 19 + ry, 4, 3, (236, 236, 236)); s.p(101, 18 + ry, (236, 236, 236)); s.p(102, 18 + ry, (236, 236, 236))
    s.r(97, 32 + ry, 2, 14, (236, 236, 236)); s.r(105, 32 + ry, 2, 14, (236, 236, 236))
    s.r(100, 46 + ry, 4, 3 + T % 2, (255, 200, 80)); s.r(101, 49 + ry, 2, 3 + (T + 1) % 3, (255, 140, 60))
    s.d.ellipse([84, 50, 122, 66], fill=(240, 232, 216)); s.d.ellipse([78, 54, 100, 66], fill=(228, 220, 204)); s.d.ellipse([106, 54, 128, 66], fill=(228, 220, 204))
    s.put(frame('hoodie'), 14, 22)
    # exclamation mark
    s.r(34, 18, 2, 6, (242, 193, 78)); s.r(34, 26, 2, 2, (242, 193, 78))
    return s.im


def sketch_starman():
    s = S((10, 12, 28))
    for i, (x, y) in enumerate(((8, 6), (22, 18), (40, 4), (60, 14), (90, 6), (118, 22), (104, 40), (12, 44), (70, 30))):
        s.p(x, y, (230, 230, 255) if (i + T) % 5 else (120, 120, 160))
    # Earth arc
    s.d.ellipse([40, 46, 220, 190], fill=(46, 92, 170)); s.d.ellipse([60, 54, 120, 80], fill=(90, 140, 90))
    s.d.ellipse([90, 60, 150, 76], fill=(240, 244, 250)); s.d.arc([40, 46, 220, 190], 180, 300, fill=(140, 190, 255))
    # character in a small red roadster
    bob = (0, 0, 1, 1, 1, 0)[T % 6]
    s.put(frame('suit').crop((0, 0, 76, 40)), 26, 10 + bob)
    b = bob
    car = [(x, y + b) for x, y in [(8, 50), (20, 44), (52, 44), (62, 40), (72, 46), (78, 52), (76, 58), (10, 58)]]
    s.d.polygon(car, fill=(204, 40, 40), outline=INK)
    s.l((12, 49 + b), (74, 49 + b), (240, 110, 100))
    s.d.ellipse([14, 54 + b, 26, 66 + b], fill=INK); s.d.ellipse([17, 57 + b, 23, 63 + b], fill=(150, 150, 160))
    s.d.ellipse([56, 54 + b, 68, 66 + b], fill=INK); s.d.ellipse([59, 57 + b, 65, 63 + b], fill=(150, 150, 160))
    s.l((60, 43 + b), (64, 36 + b), (180, 200, 220)); s.l((64, 36 + b), (68, 36 + b), (180, 200, 220))   # windscreen
    return s.im


def crisp_text(s, xy, text, color, size=1):
    f = ImageFont.load_default()
    m = Image.new('1', (128, 12), 0)
    ImageDraw.Draw(m).text((0, 0), text, fill=1, font=f)
    for y in range(12):
        for x in range(128):
            if m.getpixel((x, y)):
                s.p(xy[0] + x, xy[1] + y, color)


def sketch_board():
    s = S((233, 226, 211)); wall(s)
    s.box(44, 8, 78, 44, (44, 70, 58)); s.r(42, 52, 82, 2, (110, 68, 50))
    chalk = (230, 236, 230)
    crisp_text(s, (48, 12), "plenty of", chalk); crisp_text(s, (48, 23), "room at the", chalk); crisp_text(s, (48, 34), "bottom", chalk)
    crisp_text(s, (92, 34), "1959", (242, 193, 78))
    s.r(110, 50, 6, 2, (250, 250, 246))          # a stick of chalk on the ledge
    s.put(frame('labcoat'), 8, 22)
    return s.im


SKETCHES = [
    ('11 · Origami robot', 'Paper with a memory', 'Lab coat, behind his desk, a red paper crane and a creased sheet', sketch_crane),
    ('12 · Practice makes plastic', 'Same keys, again and again', 'Hoodie, at an upright piano, notes floating up', sketch_piano),
    ('17 · Crowds', 'Nobody thinks about the molecules', 'Hoodie thinking, a big mug with a milk swirl and steam', sketch_coffee),
    ('18 · WaveFunctionCollapse', 'Pencil marks, the original propagation', 'Lab coat thinking over a newspaper Sudoku, pencil and mug', sketch_sudoku),
    ('14 · Voyager', 'Lift off, 1977', 'Hoodie on the grass at dusk, a rocket leaving its tower', sketch_launch),
    ('16 · Flying Roadster', 'The last Roadster that flew had a rocket', 'Suit, at the wheel of a red roadster, Earth below', sketch_starman),
    ('19 · Edible battery', 'Plenty of room at the bottom', 'Lab coat at a chalkboard, the 1959 talk', sketch_board),
]

if __name__ == '__main__':
    out = os.path.dirname(os.path.abspath(__file__))
    Z, cols = 4, 2
    cw, ch = 128 * Z + 40, 80 * Z + 96
    rows = (len(SKETCHES) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols + 20, ch * rows + 20), (251, 249, 246))
    d = ImageDraw.Draw(sheet)
    try:
        F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
        F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
    except Exception:
        F1 = F2 = ImageFont.load_default()
    for k, (talk, cap, note, fn) in enumerate(SKETCHES):
        im = fn().convert('RGB')
        im.resize((128 * 3, 80 * 3), Image.NEAREST).save(os.path.join(out, f'sk_{k + 1}.png'))
        x = 20 + (k % cols) * cw; y = 20 + (k // cols) * ch
        sheet.paste(im.resize((128 * Z, 80 * Z), Image.NEAREST), (x, y))
        d.rectangle([x - 1, y - 1, x + 128 * Z, y + 80 * Z], outline=(16, 19, 28))
        d.text((x, y + 80 * Z + 10), f'{talk}  ·  “{cap}”', fill=(16, 19, 28), font=F1)
        d.text((x, y + 80 * Z + 36), note, fill=(90, 90, 100), font=F2)
    sheet.save(os.path.join(out, 'polaroid-sketches.png'))
    print('ok')
