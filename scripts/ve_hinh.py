"""Chay bang python thuong (co Pillow): python scripts/ve_hinh.py"""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter
from PIL_tex import tex, D
os.makedirs(D, exist_ok=True); S = 2
def new(w, h, c): im = Image.new('RGB', (w * S, h * S), c); return im, ImageDraw.Draw(im)
def P(pts): return [(x * S, y * S) for x, y in pts]
def save(im, n): im.resize((im.width // S, im.height // S), Image.LANCZOS).save(tex(n))
def mix(a, b, t):
    f = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return tuple(round(x + (y - x) * t) for x, y in zip(f(a), f(b)))
def ell(d, x, y, rx, ry, **k): d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], **k)
def claw(d, x, y, w, h, bend, col):               # mot vach soc ho: nhon hai dau
    L = [(x + bend * math.sin(math.pi * t) + w / 2 * math.sin(math.pi * t) ** .8, y + h * t) for t in [i / 24 for i in range(25)]]
    Rr = [(x + bend * math.sin(math.pi * t) - w / 2 * math.sin(math.pi * t) ** .8, y + h * t) for t in [i / 24 for i in range(25)]]
    d.polygon(P(L + Rr[::-1]), fill=col)
def stripe_h(d, x0, x1, y, w, bend, col, blunt=False):
    n = 24; f = lambda t: math.sin(math.pi * t) ** .8 if not blunt else (1 - t) ** .7
    A = [(x0 + (x1 - x0) * i / n, y + bend * math.sin(math.pi * i / n) - w / 2 * f(i / n)) for i in range(n + 1)]
    B = [(x0 + (x1 - x0) * i / n, y + bend * math.sin(math.pi * i / n) + w / 2 * f(i / n)) for i in range(n + 1)]
    d.polygon(P(A + B[::-1]), fill=col)
TEAL, DTEAL, LTEAL, CREAM, AMB = '#0FA79A', '#0A8C86', '#3CC6B4', '#FFF0D0', '#FF9A1F'
# than ao: u = goc quanh than (0 = +x, .75 = phia truoc), v tu duoi len. Ao khoac xanh mo, ao thun trang ben trong
G, GD, GL, MUC = '#04964E', '#036B45', '#3FD37F', '#0D0626'
im, d = new(2048, 1024, G); fx = 1536
for sd in (1, -1):
    d.polygon(P([(fx + sd * 190, 1024), (fx + sd * 150, 560), (fx + sd * 128, 560), (fx + sd * 128, 1024)]), fill=GD)
    claw(d, fx + sd * 225, 600, 24, 330, 0, GL); claw(d, fx + sd * 330, 330, 20, 260, 6 * sd, MUC)
    stripe_h(d, fx + sd * 420, fx + sd * 250, 905, 13, -18, GD)
    d.rounded_rectangle([(fx + sd * 300 - 62) * S, 742 * S, (fx + sd * 300 + 62) * S, 754 * S], 6 * S, fill=MUC)
d.rectangle([(fx - 122) * S, 0, (fx + 122) * S, 1024 * S], fill='#FFFFFA')
for x in (fx - 122, fx + 122): d.rectangle([(x - 8) * S, 0, (x + 8) * S, 1024 * S], fill=MUC)
ell(d, fx, 20, 116, 212, fill=MUC); ell(d, fx, 20, 104, 200, fill='#FFDFB2')
stripe_h(d, fx - 70, fx + 30, 900, 9, -14, '#CFC6E0'); stripe_h(d, fx + 80, fx - 10, 800, 8, -12, '#CFC6E0')
save(im, 'ao')
im, d = new(2048, 128, GD)
for i in range(64): d.rectangle([(i * 32 + 13) * S, 0, (i * 32 + 17) * S, 128 * S], fill='#024F38')
d.rectangle([(fx - 122) * S, 0, (fx + 122) * S, 128 * S], fill='#FFFFFA')
for x in (fx - 122, fx + 122): d.rectangle([(x - 8) * S, 0, (x + 8) * S, 128 * S], fill=MUC)
save(im, 'gau')
im, d = new(1024, 1024, G)                       # tay ao: vet sang doc canh tay
for x in (40, 296, 552, 808): claw(d, x, 120, 46, 640, 8, GL)
for x, y in ((180, 520), (700, 470)): stripe_h(d, x, x + 170, y, 13, 14, MUC)
save(im, 'tayao')
# giay dan tuong: sao choi, hanh tinh, sao nho, cung tong mo chin
W0, W1 = '#FFD9A0', '#F6C382'
im, d = new(1024, 1024, W0); random.seed(4)
def star(x, y, r, c, k=.45, n=5, a0=-90): d.polygon(P([(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(a0 + 180 / n * i)), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(a0 + 180 / n * i))) for i in range(2 * n)]), fill=c)
def planet(x, y, r):
    ell(d, x, y, r, r, fill=W1); d.arc([(x - r * 1.7) * S, (y - r * .55) * S, (x + r * 1.7) * S, (y + r * .55) * S], -20, 200, fill=W1, width=8 * S); d.arc([(x - r * .8) * S, (y - r * .8) * S, (x + r * .8) * S, (y + r * .8) * S], 200, 280, fill=W0, width=6 * S)
def comet(x, y):
    star(x, y, 34, W1)
    for i in range(3): d.line(P([(x + 30 + i * 6, y - 26 + i * 20), (x + 108 - abs(i - 1) * 24, y - 82 + i * 22)]), fill=W1, width=9 * S)
def moon(x, y, r): ell(d, x, y, r, r, fill=W1); ell(d, x + r * .45, y - r * .25, r * .85, r * .85, fill=W0)
planet(200, 210, 46); comet(660, 260); moon(420, 520, 48); planet(860, 640, 40); comet(180, 830); moon(700, 880, 40)
for x, y in ((420, 170), (900, 120), (90, 480), (640, 560), (300, 680), (930, 900), (470, 930), (800, 420)): star(x, y, 17, W1, .4, 4)
save(im, 'tuong')
# san go: tung tam van
im, d = new(2048, 2048, '#C9824A'); random.seed(8)
for r in range(12):
    x = -random.randint(0, 500); y = r * 171
    while x < 2048:
        w = random.randint(480, 820); c = random.choice(['#D9935A', '#D08A50', '#E09C62', '#C87F48', '#DB9A64'])
        d.rectangle([x * S, y * S, (x + w) * S, (y + 171) * S], fill=c)
        for _ in range(5): yy = y + random.randint(18, 150); a = x + random.randint(10, w - 160); stripe_h(d, a, a + random.randint(90, 260), yy, 7, random.randint(-5, 5), mix(c, '#9A5530', .28))
        d.rectangle([x * S, y * S, (x + w) * S, (y + 171) * S], outline='#8A4A32', width=5 * S); x += w
save(im, 'san')
# canh ngoai cua so: khu pho nha ong luc sang som, dieu giay
im, d = new(1400, 1400, '#fff')
for y in range(1400 * S): d.line([(0, y), (1400 * S, y)], fill=mix('#56BDF0', '#FFE9C2', min(1, y / S / 950)))
ell(d, 1010, 330, 95, 95, fill='#FFF6C8')
for x, y, k in ((250, 260, 1.), (840, 520, .8), (560, 150, .6)):
    for a, b, r in ((0, 0, 60), (65, -28, 70), (135, 0, 58), (65, 18, 60)): ell(d, x + a * k, y + b * k, r * k * 1.25, r * k * .8, fill='#FFFFFF')
d.polygon(P([(0, 860), (180, 720), (380, 800), (600, 670), (860, 790), (1080, 700), (1400, 820), (1400, 1400), (0, 1400)]), fill='#8CCBC0')
random.seed(3); x = -20
for i, c in enumerate(['#FFC94D', '#F59E8B', '#7FC8F0', '#FFF1D8', '#A7D98B', '#F28C52', '#C9A6EA', '#FFD98A', '#7FD3C3']):
    w = random.randint(140, 185); h = random.randint(430, 660); y = 1400 - h
    d.rectangle([x * S, y * S, (x + w) * S, 1400 * S], fill=c, outline='#5B3F86', width=5 * S)
    if i % 2: d.polygon(P([(x - 12, y), (x + w / 2, y - 75), (x + w + 12, y)]), fill='#D9583F', outline='#5B3F86', width=5 * S)
    else: d.rectangle([(x + 20) * S, (y - 48) * S, (x + 75) * S, y * S], fill='#5FA8D8', outline='#5B3F86', width=4 * S)
    for fl in range(4):
        yy = y + 45 + fl * 145
        for q in (.28, .72): d.rounded_rectangle([(x + w * q - 23) * S, yy * S, (x + w * q + 23) * S, (yy + 66) * S], 8 * S, fill='#4D7FB8', outline='#5B3F86', width=4 * S)
        d.rectangle([(x + 12) * S, (yy + 84) * S, (x + w - 12) * S, (yy + 98) * S], fill='#FFFFFF', outline='#5B3F86', width=3 * S)
        for b in range(3): ell(d, x + 30 + b * (w - 60) / 2, yy + 78, 15, 12, fill='#4DA85A')
    x += w
d.polygon(P([(470, 400), (545, 330), (590, 420), (520, 500)]), fill='#F2583E', outline='#5B3F86', width=5 * S)
d.line(P([(470, 400), (590, 420)]), fill='#5B3F86', width=4 * S); d.line(P([(545, 330), (520, 500), (560, 560), (505, 620), (560, 690)]), fill='#5B3F86', width=4 * S)
save(im, 'ngoai')
# tham tron: mat troi soc
im, d = new(1024, 1024, '#5A6FC4'); 
for r, c in ((512, '#FFF0D0'), (470, '#6C7FD8'), (330, '#FFF0D0'), (300, '#FFB547')): ell(d, 512, 512, r, r, fill=c)
for i in range(16):
    a = math.radians(i * 22.5); q = [(512 + r * math.cos(a + o), 512 + r * math.sin(a + o)) for r, o in ((350, -.09), (450, 0), (350, .09))]; d.polygon(P(q), fill='#FFF0D0')
ell(d, 512, 512, 215, 215, outline='#F28C3A', width=16 * S); ell(d, 512, 512, 120, 120, fill='#F28C3A')
save(im, 'tham')
# chan: o vuong va la
im, d = new(1024, 1024, '#5B79D6')
for i in range(6):
    for j in range(6):
        x, y = i * 171, j * 171; c = [['#5B79D6', '#FFE2A6'], ['#F58B6C', '#5B79D6']][j % 2][i % 2]
        d.rectangle([x * S, y * S, (x + 171) * S, (y + 171) * S], fill=c, outline='#3E4FA6', width=4 * S)
        star(x + 85, y + 85, 34, '#FFF6E0' if c != '#FFE2A6' else '#F5A94A', .5, 5)
save(im, 'chan')
# ba buc tranh tu ve
def frame(n, w, h, bg): 
    global im, d; im, d = new(w, h, bg)
frame('t1', 600, 800, '#2E3F8F')                 # ten lua but chi
for x, y in ((90, 120), (480, 90), (520, 330), (80, 420), (330, 60), (150, 260), (500, 560)): star(x, y, 16, '#FFE9A8', .4, 4)
ell(d, 470, 200, 60, 60, fill='#F7D77C'); ell(d, 300, 860, 420, 200, fill='#F28C6A')
d.polygon(P([(240, 300), (300, 170), (360, 300)]), fill='#FFE2B8'); d.polygon(P([(278, 218), (300, 170), (322, 218)]), fill='#F2583E')
d.rectangle([240 * S, 300 * S, 360 * S, 540 * S], fill='#FFB52E'); d.rectangle([280 * S, 300 * S, 320 * S, 540 * S], fill='#FFCB63'); d.rectangle([240 * S, 540 * S, 360 * S, 575 * S], fill='#C9D3E6'); d.rounded_rectangle([240 * S, 575 * S, 360 * S, 625 * S], 16 * S, fill='#F58B9C')
d.polygon(P([(255, 640), (345, 640), (300, 740)]), fill='#FFE9A8'); save(im, 't1')
frame('t2', 800, 600, '#BFE8EE')                 # ban do dao kho bau
def blob(cx, cy, r, c, k, ph): d.polygon(P([(cx + r * 1.35 * (1 + k * math.sin(3 * a + ph) + k * .6 * math.sin(5 * a)) * math.cos(a), cy + r * (1 + k * math.sin(3 * a + ph)) * math.sin(a)) for a in [i * math.pi / 60 for i in range(120)]]), fill=c)
blob(400, 310, 185, '#8AD0DA', .12, 1); blob(400, 310, 165, '#FFE3A0', .12, 1); blob(380, 290, 100, '#8CC97A', .16, 2)
for x, y in ((330, 270), (380, 240), (430, 290)): d.polygon(P([(x - 32, y + 40), (x, y - 30), (x + 32, y + 40)]), fill='#A88BC8'); d.polygon(P([(x - 12, y - 4), (x, y - 30), (x + 12, y - 4)]), fill='#fff')
for i in range(7): ell(d, 300 + i * 36, 400 - 22 * math.sin(i), 8, 6, fill='#D9583F')
for s_ in (1, -1): d.line(P([(545, 360 - 20 * s_), (585, 360 + 20 * s_)]), fill='#D9583F', width=12 * S)
save(im, 't2')
frame('t3', 600, 600, '#FFD0B8')                 # khinh khi cau
ell(d, 300, 640, 380, 170, fill='#7CC0A0')
ell(d, 300, 240, 150, 160, fill='#F2583E')
for rx in (100, 45): ell(d, 300, 240, rx, 160, fill='#FFF0D0' if rx == 100 else '#F2583E')
d.polygon(P([(230, 370), (370, 370), (330, 430), (270, 430)]), fill='#FFB52E'); d.rounded_rectangle([265 * S, 445 * S, 335 * S, 500 * S], 10 * S, fill='#A8683C'); save(im, 't3')
# op chan tuong
im, d = new(1024, 512, '#8FA4E4')
for i in range(8):
    x = i * 128; d.rectangle([x * S, 0, (x + 7) * S, 512 * S], fill='#6277C0'); d.rectangle([(x + 7) * S, 0, (x + 15) * S, 512 * S], fill='#A9BAF0')
save(im, 'op')
