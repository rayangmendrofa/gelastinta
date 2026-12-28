"""Second set of sketches: the GelasTinta character replacing the four stickman polaroids,
and new Personal Take polaroids for Talks 14 to 18. Portrait 96 x 120 to fit a polaroid."""
from PIL import Image, ImageDraw, ImageFont
import math, os, random
import sketch
from sketch import S, INK, frame, wall, window, crisp_text
def T(): return sketch.T

W, H = 96, 120
CREAM = (250, 250, 246)


def room(fy=92):
    s = S((233, 226, 211), W, H); wall(s, fy=fy); return s


def table(s, x, y, w, h=None):
    h = h or (H - y)
    s.box(x, y, w, h, (98, 64, 48)); s.r(x + 1, y + 1, w - 2, 2, (128, 86, 62))


def laptop(s, x, y, w=30, screen=(20, 24, 40)):
    s.box(x, y, w, 20, (70, 74, 86)); s.r(x + 2, y + 2, w - 4, 16, screen)
    s.box(x - 3, y + 19, w + 6, 3, (150, 154, 166))


def fly(s, x, y):
    s.r(x, y, 2, 2, INK); s.p(x - 1, y - 1, (190, 220, 240)); s.p(x + 2, y - 1, (190, 220, 240)); s.p(x - 2, y - 2, (190, 220, 240)); s.p(x + 3, y - 2, (190, 220, 240))


def note(s, x, y, c):
    s.r(x, y, 3, 2, c); s.r(x + 2, y - 6, 1, 7, c); s.r(x + 3, y - 6, 2, 1, c)


# ── replacements for the stickmen ─────────────────────────────────────────
def fly_brain():                                   # Talk 08, "Feeding a fly brain sugar"
    s = room()
    s.put(frame('labcoat'), 6, 38)
    table(s, 0, 80, 96)
    laptop(s, 52, 60, 34)
    random.seed(4 + T() % 3)
    for _ in range(46):
        x = 56 + random.random() * 26; y = 64 + random.random() * 12
        s.p(int(x), int(y), random.choice([(242, 193, 78), (91, 120, 240), (120, 200, 255)]))
    s.r(67, 68, 4, 3, INK); s.p(66, 67, (200, 220, 240)); s.p(71, 67, (200, 220, 240))   # the fly on screen
    s.box(40, 74, 8, 6, CREAM); s.r(41, 76, 6, 1, (170, 170, 180))                      # sugar note
    a = T() * math.pi / 6
    fly(s, int(36 + 8 * math.cos(a)), int(26 + 4 * math.sin(a))); fly(s, int(36 - 8 * math.cos(a)), int(26 - 4 * math.sin(a)))
    return s.im


def hand_signs():                                  # Talk 12, "Practising my hand signs"
    s = room()
    s.put(frame('happy', 3), 2, 50)
    table(s, 56, 82, 40)
    laptop(s, 60, 62, 30, screen=(36, 44, 70))
    s.box(70, 64, 10, 10, (240, 200, 170)); s.r(72, 66, 6, 3, INK)                     # him on the webcam
    s.r(75, 61, 2, 1, (255, 80, 80))                                                     # webcam light
    for i, x in enumerate(range(34, 58, 4)):
        s.p(x, 58 - (i % 2) * 2, (122, 98, 200))
    for x, y, c in ((10, 30, (122, 98, 200)), (46, 22, (122, 98, 200)), (70, 38, (226, 70, 58))):
        note(s, x, 14 + (y - 14 - T()) % 30, c)
    return s.im


def fortune_teller():                              # Talk 11, "Snap, and snap back"
    s = S((252, 240, 234), W, H); wall(s, c2=(246, 230, 222), fy=92)
    f = frame('inspect', 3).copy()
    d = ImageDraw.Draw(f); d.rectangle([28, 20, 36, 30], fill=(0, 0, 0, 0))            # drop the beaker
    s.put(f, 0, 38)
    cx, cy = 32, 58                                                                      # paper fortune teller in his hand
    s.d.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=CREAM, outline=INK)
    s.l((cx - 6, cy), (cx + 6, cy), INK); s.l((cx, cy - 6), (cx, cy + 6), INK)
    s.p(cx - 3, cy - 3, (226, 70, 58)); s.p(cx + 3, cy + 3, (43, 68, 200))
    if T() % 4 < 2:
        for k in range(3):
            s.p(cx + 9 + k, cy - 8 + k, (226, 110, 80))                                 # snap lines
        s.p(cx + 9, cy - 4, (226, 110, 80)); s.p(cx + 10, cy - 4, (226, 110, 80))
    # 3D printer printing a little fortune teller
    s.box(52, 52, 40, 40, (240, 240, 244)); s.r(53, 53, 38, 3, (60, 60, 70))
    s.box(56, 58, 32, 30, (255, 255, 255))
    nx = (0, 2, 4, 2, 0, -2, -4, -2)[T() % 8]
    s.r(66 + nx, 60, 12, 3, (90, 90, 100)); s.r(71 + nx, 63, 2, 3, (60, 60, 70))
    for y in range(66, 74, 2):
        s.p(72 + nx, y, (226, 70, 58))
    s.d.polygon([(66, 82), (72, 74), (78, 82)], fill=(206, 96, 60), outline=INK)
    s.r(60, 82, 24, 2, (150, 150, 160))
    s.r(54, 88, 6, 2, (110, 220, 120))                                                   # status light
    return s.im


def noise():                                       # Talk 13, "Filter it, or keep it?"
    s = room()
    s.put(frame('thinking', 5), 0, 50)
    s.box(46, 40, 46, 34, (252, 252, 250))
    s.r(62, 74, 2, 18, INK); s.r(76, 74, 2, 18, INK); s.r(56, 90, 28, 2, INK)
    random.seed(9 + T())
    y = 50
    for x in range(49, 89):
        y2 = 50 + random.randint(-4, 4)
        s.l((x, y), (x + 1, y2), (204, 70, 90)); y = y2
    for x in range(49, 89):
        s.p(x, int(64 + 4 * math.sin((x - 49) / 6)), (40, 56, 120))
    s.r(68, 56, 1, 4, INK); s.p(67, 58, INK); s.p(69, 58, INK)
    s.box(10, 100, 9, 9, CREAM); s.p(12, 102, INK); s.p(14, 104, INK); s.p(16, 106, INK)   # the die
    return s.im


# ── new Personal Take polaroids ───────────────────────────────────────────
def voyager_wave():                                # Talk 14, waving goodnight to Voyager
    s = S((14, 18, 44), W, H)
    random.seed(2)
    for i in range(40):
        x, y, br = random.randrange(W), random.randrange(70), random.random() > .3
        s.p(x, y, (220, 224, 255) if br and (i + T()) % 7 else (110, 120, 170))
    s.d.ellipse([70, 8, 82, 20], fill=(250, 236, 180)); s.d.ellipse([74, 6, 86, 18], fill=(14, 18, 44))   # crescent
    # Voyager: dish, body and a long boom
    s.d.ellipse([20, 16, 30, 22], fill=(230, 230, 236), outline=INK); s.r(24, 22, 3, 3, (200, 170, 90))
    s.l((26, 23), (40, 28), (200, 200, 210)); s.l((22, 23), (14, 30), (200, 200, 210))
    for k in range(4):
        if (k + T()) % 4 == 0 or (k + T()) % 4 == 1:
            s.p(31 + 3 * k, 12 + k, (120, 140, 220))                                     # signal dots
    # Indonesian roof and the character on a balcony
    s.d.polygon([(0, 96), (48, 80), (96, 96)], fill=(178, 78, 52), outline=INK)
    for y in range(86, 96, 3):
        half = (y - 80) * 3
        s.l((48 - half + 2, y), (48 + half - 2, y), (150, 60, 40))
    s.r(0, 96, 96, 24, (233, 226, 211)); s.r(0, 96, 96, 1, INK)
    s.r(0, 108, 96, 2, (110, 68, 50))
    s.put(frame('hwave', 3), 30, 52)
    return s.im


def riemann_check():                               # Talk 15, checked but not understood
    s = room()
    # the paper stack that runs off the top
    for y in range(0, 82, 3):
        s.box(66, y, 24, 4, CREAM if y % 6 else (240, 236, 224))
    s.put(frame('thinking', 6), -2, 42)
    table(s, 0, 82, 96)
    laptop(s, 36, 62, 26, screen=(30, 36, 50))
    s.l((43, 72), (46, 75), (110, 220, 120)); s.l((46, 75), (53, 67), (110, 220, 120)); s.l((46, 76), (53, 68), (110, 220, 120))
    if T() % 6 < 4:
        s.r(80, 8, 2, 5, (242, 193, 78)); s.r(80, 15, 2, 2, (242, 193, 78))          # "?"
    return s.im


def roadster_jump():                               # Talk 16, more impressed than expected
    s = room()
    s.put(frame('eureka', 6), 0, 52)
    table(s, 30, 84, 66)
    s.d.polygon([(40, 84), (58, 84), (58, 76)], fill=(200, 160, 110), outline=INK)    # ramp
    u = (T() % 12) / 11                                                                  # toy car flies off the ramp
    cx = int(56 + 26 * u); cy = int(70 - 22 * u * (1 - u) * 4 + 8 * u)
    s.box(cx, cy, 16, 7, (226, 70, 58)); s.r(cx + 2, cy - 2, 9, 3, (180, 210, 230))
    s.d.ellipse([cx + 1, cy + 5, cx + 5, cy + 9], fill=INK); s.d.ellipse([cx + 11, cy + 5, cx + 15, cy + 9], fill=INK)
    for k in range(3):
        s.p(cx + 2 + 5 * k, cy + 12 + k % 2, (230, 234, 240)); s.p(cx + 3 + 5 * k, cy + 14, (230, 234, 240))
    s.box(82, 76, 12, 8, CREAM); s.r(84, 78, 8, 1, (170, 170, 180)); s.r(84, 80, 6, 1, (170, 170, 180))  # notebook
    return s.im


def crowd_count():                                 # Talk 17, counting to 18 in a crowd
    s = S((236, 180, 128), W, H)
    random.seed(17)
    ox = round(1.5 * math.cos(T() * math.pi / 6)); oy = round(1.0 * math.sin(T() * math.pi / 6))
    def head(x, y, shirt):
        x += ox; y += oy
        s.d.ellipse([x - 7, y + 6, x + 7, y + 16], fill=shirt, outline=INK)
        s.d.ellipse([x - 5, y - 4, x + 5, y + 6], fill=(60, 44, 40), outline=INK)
        s.r(x - 4, y + 5, 8, 2, (204, 18, 54))
    for row, y in enumerate((30, 44, 58)):
        for x in range(-4 + row * 6, 104, 15):
            head(x + random.randint(-2, 2), y + random.randint(-2, 2), CREAM)
    s.put(frame('hsurprised', 3), 30, 58)
    for row, y in enumerate((96, 108)):
        for x in range(2 + row * 7, 100, 16):
            if not 34 < x < 58:
                head(x, y, CREAM)
    s.box(62, 6, 30, 18, CREAM)                                                      # thought bubble
    s.p(60, 26, CREAM); s.p(57, 30, CREAM)
    crisp_text(s, (66, 9), "18 s", INK)
    return s.im


def farm_wfc():                                    # Talk 18, WFC planting GH-1's fields
    s = room()
    s.put(frame('hoodie'), 4, 46)
    table(s, 0, 82, 96)
    s.box(36, 44, 54, 38, (60, 64, 76))                                              # monitor
    gx, gy = 39, 47
    random.seed(18)
    tiles = [(110, 170, 80), (96, 150, 70), (170, 120, 70), (120, 190, 230)]
    for j in range(8):
        for i in range(12):
            x, y = gx + i * 4, gy + j * 4
            if i + j * .4 < 2 + T() * .9:
                c = tiles[3] if (i in (2, 3) and j > 4) else tiles[(i // 3 + j // 3) % 3]
                s.r(x, y, 4, 4, c)
                if c == tiles[2]:
                    s.p(x + 1, y + 1, (130, 90, 50))
            else:
                g = 150 + random.randint(-12, 12); s.r(x, y, 4, 4, (g, g, g + 6))
    s.r(60, 82, 8, 2, INK)
    s.box(82, 84, 8, 6, CREAM); s.r(83, 85, 6, 2, (150, 98, 52))                        # mug
    return s.im


SKETCHES = [
    ('08 · Fly brain', 'Feeding a fly brain sugar', 'replaces the stickman at the laptop', fly_brain),
    ('12 · Practice makes plastic', 'Practising my hand signs', 'replaces the stickman with hand signs', hand_signs),
    ('11 · Origami robot', 'Snap, and snap back', 'replaces the stickman with the fortune teller', fortune_teller),
    ('13 · Skin effect', 'Filter it, or keep it?', 'replaces the stickman at the noisy screen', noise),
    ('14 · Voyager', 'Selamat malam, Voyager', 'new, for the Personal Take', voyager_wave),
    ('15 · Riemann', 'Checked, not yet understood', 'new, for the Personal Take', riemann_check),
    ('16 · Flying Roadster', 'Came to debunk, left impressed', 'new, for the Personal Take', roadster_jump),
    ('17 · Crowds', 'Counting to 18', 'new, for the Personal Take', crowd_count),
    ('18 · WaveFunctionCollapse', 'Could it plant my fields?', 'new, for the Personal Take', farm_wfc),
]

if __name__ == '__main__':
    out = os.path.dirname(os.path.abspath(__file__))
    Z, cols = 3, 3
    cw, ch = W * Z + 60, H * Z + 84
    rows = (len(SKETCHES) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols + 20, ch * rows + 20), (251, 249, 246))
    d = ImageDraw.Draw(sheet)
    F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    for k, (talk, cap, note_, fn) in enumerate(SKETCHES):
        im = fn().convert('RGB')
        x = 20 + (k % cols) * cw; y = 20 + (k // cols) * ch
        sheet.paste(im.resize((W * Z, H * Z), Image.NEAREST), (x, y))
        d.rectangle([x - 1, y - 1, x + W * Z, y + H * Z], outline=(16, 19, 28))
        d.text((x, y + H * Z + 8), talk, fill=(16, 19, 28), font=F1)
        d.text((x, y + H * Z + 30), f'“{cap}”', fill=(16, 19, 28), font=F2)
        d.text((x, y + H * Z + 48), note_, fill=(110, 110, 120), font=F2)
    sheet.save(os.path.join(out, 'character-sketches-2.png'))
    print('ok')
