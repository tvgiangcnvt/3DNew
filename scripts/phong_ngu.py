"""Phong ngu cua TIGI. build() dung ca phong vao collection 'PhongNgu'. Phong mo phia truoc de dat may quay."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_toon import *
from PIL_tex import tex
import random
XL, YB, HT, WA = -2.9, 2.4, 9.0, 1.02            # tuong trai, tuong sau, chieu cao, op chan tuong
WX0, WX1, WZ0, WZ1 = -1.72, -.22, 1.24, 2.72      # o cua so

def c(name, col): return toon('P_' + name, col)
def quad(name, vs, uv, mat, t=0): return mesh(name, vs, [(0, 1, 2, 3)], mat, uv=uv, t=t)
def wall_back(x0, x1, z0, z1, mat, k, y=YB): quad('TuongSau', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(x0 / k, z0 / k), (x1 / k, z0 / k), (x1 / k, z1 / k), (x0 / k, z1 / k)], mat)
def frame(name, img, cx, cz, w, h, mat, side='back', y=None):
    b = .055
    if side == 'back':
        box(name + '_khung', (cx, YB - .025, cz), (w + 2 * b, .05, h + 2 * b), mat); picture(name, tex(img), (cx, YB - .056, cz), w, h, '-y', t=.004)
    else:
        box(name + '_khung', (XL + .025, cx, cz), (.05, w + 2 * b, h + 2 * b), mat); picture(name, tex(img), (XL + .056, cx, cz), w, h, '+x', t=.004)
def books(x, y, z, n, cols, along='x', maxh=.30, depth=.2):
    """Hang sach dung: tra ve vi tri ket thuc."""
    for i in range(n):
        w, h = random.uniform(.035, .062), random.uniform(maxh * .72, maxh); col = random.choice(cols)
        cc = (x + w / 2, y, z + h / 2) if along == 'x' else (x, y + w / 2, z + h / 2)
        box('Sach', cc, (w, depth, h) if along == 'x' else (depth, w, h), c('Sach' + col, col), .006, t=.004)
        f = (0, -1) if along == 'x' else (1, 0)     # vach trang tren gay sach
        bc = Vector(cc) + Vector((f[0], f[1], 0)) * (depth / 2 + .001) + Vector((0, 0, h * .2))
        box('GaySach', bc, (w * .7, .004, .03) if along == 'x' else (.004, w * .7, .03), c('Kem', '#FFF3DA'), 0, t=0)
        if along == 'x': x += w + .003
        else: y += w + .003
    return x if along == 'x' else y
def leaf(name, base, d, L, w, mat, droop=.5):
    """La cong: mot dai nhon, gap o giua."""
    d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); vs, fs = [], []; n = 8
    for i in range(n + 1):
        t = i / n; p = Vector(base) + d * L * t - Vector((0, 0, droop * L * t * t)); ww = w * math.sin(math.pi * min(1, .12 + t * .88)) ** .8
        vs += [p - s * ww, p - Vector((0, 0, ww * .35)), p + s * ww]
    for i in range(n):
        for j in (0, 1): a = i * 3 + j; fs.append((a, a + 1, a + 4, a + 3))
    o = mesh(name, vs, fs, mat, t=0, sharp=0)
    m = o.modifiers.new('Day', 'SOLIDIFY'); m.thickness = .008; m.offset = 0; outline(o, .0045); return o

def build():
    random.seed(11); collection('PhongNgu')
    honey = wood('P_GoMat', '#E0A05C', '#D18F4C', 0); honeyV = wood('P_GoMatDoc', '#E0A05C', '#D18F4C', 2); red = wood('P_GoDo', '#B9653F', '#A65636', 0); redV = wood('P_GoDoDoc', '#B9653F', '#A65636', 2)
    white, cream = c('Trang', '#FFF6E6'), c('Kem', '#FFF3DA')
    teal, coral, amber, blue, vio, green, navy = c('Ngoc', '#23B5A6'), c('SanHo', '#F2694E'), c('HoPhach', '#FFB02E'), c('Lam', '#4F8FE6'), c('Tim', '#9A7BD8'), c('La', '#4DAA5B'), c('Cham', '#3C3F94')
    BC = ['#F2694E', '#FFB02E', '#23B5A6', '#4F8FE6', '#9A7BD8', '#F59EB0', '#7CC46B', '#3C3F94', '#FFE0A0']
    # --- vo phong ---
    k = 2.2; quad('San', [(XL, -6, 0), (5, -6, 0), (5, YB, 0), (XL, YB, 0)], [(XL / 2.6, -6 / 2.6), (5 / 2.6, -6 / 2.6), (5 / 2.6, YB / 2.6), (XL / 2.6, YB / 2.6)], toon('P_San', img=tex('san'), shade='#A07FC8'))
    wp, op = toon('P_Tuong', img=tex('tuong'), shade='#C79CC8'), toon('P_Op', img=tex('op'))
    wall_back(XL, 5, 0, WA, op, 1.02); wall_back(XL, WX0, WA, HT, wp, k); wall_back(WX1, 5, WA, HT, wp, k); wall_back(WX0, WX1, WA, WZ0, wp, k); wall_back(WX0, WX1, WZ1, HT, wp, k)
    quad('TuongTraiOp', [(XL, -6, 0), (XL, YB, 0), (XL, YB, WA), (XL, -6, WA)], [(-6 / 1.02, 0), (YB / 1.02, 0), (YB / 1.02, 1), (-6 / 1.02, 1)], op)
    quad('TuongTrai', [(XL, -6, WA), (XL, YB, WA), (XL, YB, HT), (XL, -6, HT)], [(-6 / k + .3, WA / k), (YB / k + .3, WA / k), (YB / k + .3, HT / k), (-6 / k + .3, HT / k)], wp)
    for z, h, d in ((WA, .07, .05), (.07, .14, .04)):
        box('NepSau', ((XL + 5) / 2, YB - d / 2, z), (5 - XL, d, h), white); box('NepTrai', (XL + d / 2, (YB - 6) / 2, z), (d, YB + 6, h), white)
    # --- cua so, rem ---
    cx, cz, ww, wh = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2, WX1 - WX0, WZ1 - WZ0
    vm, q = new_mat('P_NgoaiTroi'); im = bpy.data.images.load(tex('ngoai')); im.pack(); t = q.n('TexImage', {0: q.n('TexCoord').outputs['UV']}); t.image = im; finish(q, t.outputs[0])
    picture('CanhNgoai', None, (-2.55, 7.0, 2.0), 5.4, 5.4, '-y', mat=vm)
    for x in (WX0, WX1): box('KhungDoc', (x, YB - .01, cz), (.09, .16, wh + .09), white)
    for z in (WZ0, WZ1): box('KhungNgang', (cx, YB - .01, z), (ww + .09, .16, .09), white)
    box('BauCua', (cx, YB - .10, WZ0 - .06), (ww + .30, .26, .05), white)
    box('SongDoc', (cx, YB, cz), (.05, .06, wh), white, .006); box('SongNgang', (cx, YB, cz + .22), (ww, .06, .045), white, .006)
    tube('ThanhRem', [(WX0 - .42, YB - .17, WZ1 + .20), (WX1 + .42, YB - .17, WZ1 + .20)], .022, red, n=10)
    for x in (WX0 - .45, WX1 + .45): ball('DauRem', (x, YB - .17, WZ1 + .20), .045, amber)
    for sd, a in ((-1, WX0), (1, WX1)):
        vs, fs, n, m = [], [], 48, 14
        for j in range(m + 1):
            t = j / m; z = WZ1 + .19 - t * 1.72; pinch = 1 - .42 * math.exp(-((t - .62) / .17) ** 2)
            for i in range(n + 1):
                u = i / n; w = .46 * pinch; x = a + sd * (.36 - w * (1 - u)) ; vs.append((x, YB - .17 + .035 * math.sin(u * math.pi * 9) * (.5 + .5 * pinch), z))
        for j in range(m):
            for i in range(n): b = j * (n + 1) + i; fs.append((b, b + 1, b + n + 2, b + n + 1))
        o = mesh('Rem', vs, fs, coral, t=0, sharp=0); mo = o.modifiers.new('Day', 'SOLIDIFY'); mo.thickness = .012; mo.offset = 0; outline(o, .006)
        box('DayRem', (a + sd * .24, YB - .17, WZ1 + .19 - .62 * 1.72), (.31, .11, .06), amber, .02)
    # --- ban hoc duoi cua so ---
    bx, by, bh = -1.02, 1.95, .80
    box('MatBan', (bx, by, bh), (1.75, .74, .06), honey, .02)
    for sx in (-1, 1): box('ChanBan', (bx + sx * .80, by - .28, bh / 2), (.075, .075, bh), honeyV); box('ChanBanS', (bx + sx * .80, by + .28, bh / 2), (.075, .075, bh), honeyV)
    box('NganKeo', (bx + .48, by - .02, bh - .13), (.60, .64, .2), honey); box('MatKeo', (bx + .48, by - .35, bh - .13), (.54, .03, .15), cream); ball('NumKeo', (bx + .48, by - .385, bh - .13), .024, coral)
    zt = bh + .03
    box('MayTinh', (bx + .02, by - .06, zt + .012), (.46, .31, .022), c('Bac', '#C9D2EA')); box('BanPhim', (bx + .02, by - .04, zt + .025), (.39, .16, .006), navy, 0, t=0)
    box('ManHinh', (bx + .02, by + .13, zt + .17), (.46, .022, .30), c('Bac', '#C9D2EA'), rot=(-.18, 0, 0)); box('HinhMan', (bx + .02, by + .115, zt + .17), (.41, .004, .25), flat('P_Man', '#8FE3F0'), 0, rot=(-.18, 0, 0), t=0)
    lathe('CocBut', [(.045, 0), (.05, .12), (.04, .12), (.04, .03)], (bx + .50, by + .12, zt), teal)
    for i, cc in enumerate((coral, amber, blue, green)): tube('But', [(bx + .48 + i * .015, by + .11 + .01 * (i % 2), zt + .04), (bx + .445 + i * .04, by + .12, zt + .23 + .015 * (i % 3))], .0085, cc, n=6, steps=2, t=.003)
    lathe('CocSua', [(.045, 0), (.052, .02), (.052, .11), (.043, .11), (.043, .05)], (bx + .42, by - .20, zt), coral); tube('QuaiCoc', [(bx + .47, by - .2, zt + .09), (bx + .51, by - .2, zt + .075), (bx + .505, by - .2, zt + .035), (bx + .47, by - .2, zt + .025)], .010, coral, n=8, t=.004)
    lathe('DeDen', [(.10, 0), (.10, .02), (.03, .035)], (bx - .58, by + .08, zt), amber); tube('CanDen', [(bx - .58, by + .08, zt + .03), (bx - .70, by + .08, zt + .26), (bx - .50, by + .02, zt + .46)], .013, amber, n=8, steps=3)
    lathe('ChaoDen', [(.025, .10), (.05, .08), (.115, -.05), (.10, -.05), (.04, .06)], (bx - .45, by - .02, zt + .43), amber, rot=(.25, -.55, 0))
    for i, (cc, a) in enumerate(((blue, .1), (cream, -.12), (coral, .2))): box('VoBan', (bx - .36, by - .16, zt + .018 + i * .034), (.27, .20, .030), cc, .006, rot=(0, 0, a))
    # qua dia cau
    g = Vector((bx + .73, by + .08, zt)); lathe('DeCau', [(.075, 0), (.07, .02), (.018, .03), (.018, .08)], g, red); ball('QuaCau', g + Vector((0, 0, .20)), .118, blue)
    for a, b_, r1, r2 in ((-1.9, .3, .055, .04), (-1.1, -.2, .045, .06), (-1.5, .85, .05, .03)): p = Vector((math.cos(a) * math.cos(b_), math.sin(a) * math.cos(b_), math.sin(b_))); ball('LucDia', g + Vector((0, 0, .20)) + p * .108, (r1, .022, r2), green, t=0, rot=(0, 0, a + math.pi / 2))
    tube('VongCau', [g + Vector((0, .0, .335)), g + Vector((.10, 0, .30)), g + Vector((.14, 0, .20)), g + Vector((.10, 0, .10)), g + Vector((0, 0, .062))], .009, amber, n=8, t=.004)
    # --- ghe ---
    gx, gy = -.95, 1.28
    box('MatGhe', (gx, gy, .50), (.50, .46, .055), teal, .02, rot=(0, 0, .25))
    R = Matrix.Rotation(.25, 3, 'Z')
    def gp(x, y, z): v = R @ Vector((x, y, 0)); return Vector((gx + v.x, gy + v.y, z))
    for x in (-.20, .20):
        tube('ChanGheS', [gp(x, .18, .48), gp(x * 1.1, .21, .02)], .024, red, n=8, steps=2); tube('ChanGheT', [gp(x, -.19, 1.02), gp(x, -.18, .5), gp(x * 1.1, -.22, .02)], .024, red, n=8, steps=6)
    for z in (.72, .90): box('LungGhe', gp(0, -.19, z), (.42, .035, .10), teal, .015, rot=(0, 0, .25))
    # --- giuong ---
    x0, x1, y0, y1 = 1.42, 3.85, 1.28, 2.34; my = (y0 + y1) / 2; mx = (x0 + x1) / 2
    box('ThanhGiuong', (mx, y0, .33), (x1 - x0, .07, .24), honey, .02); box('DuoiGiuong', (x0, my, .42), (.08, y1 - y0 + .06, .62), honeyV, .03); box('DauGiuong', (x1, my, .62), (.09, y1 - y0 + .06, 1.08), honeyV, .04)
    for x in (x0, x1): 
        for y in (y0, y1): lathe('TruGiuong', [(.05, 0), (.05, .80 if x == x0 else 1.2)], (x, y, 0), honeyV, n=16); ball('QuaTru', (x, y, .83 if x == x0 else 1.24), .062, coral)
    box('Nem', (mx, my, .50), (x1 - x0 - .08, y1 - y0 - .06, .24), white, .06, seg=4)
    # chan phu: tam luoi gon, ru mep truoc
    vs, uv, fs = [], [], []; n, m = 40, 26; bx0, bx1 = x0 + .05, x0 + 1.62
    for i in range(n + 1):
        for j in range(m + 1):
            x = bx0 + (bx1 - bx0) * i / n; s = j / m * 1.52; top = .655 + .014 * math.sin(x * 7 + s * 5) + .010 * math.sin(s * 11)
            if s < .98: y, z = y1 - .04 - s, top
            else: a = min(1, (s - .98) / .10); y, z = y1 - .04 - .98 - .075 * math.sin(a * math.pi / 2) - .012 * math.sin(x * 13) * a, top - .06 * (1 - math.cos(a * math.pi / 2)) - max(0, s - 1.08)
            vs.append((x, y, z)); uv.append((i / n * 1.05, j / m))
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; fs.append((a, a + 1, a + m + 2, a + m + 1))
    o = mesh('Chan', vs, fs, toon('P_Chan', img=tex('chan')), uv=uv, t=0, sharp=0); mo = o.modifiers.new('Day', 'SOLIDIFY'); mo.thickness = .035; mo.offset = 0; outline(o, .007)
    tube('MepChan', [(bx1, y1 - .06, .685), (bx1, my, .69), (bx1, y0 + .02, .68), (bx1, y0 - .06, .60), (bx1, y0 - .065, .22)], .045, cream, n=12, steps=30)
    ball('Goi1', (3.42, my + .20, .76), (.26, .34, .15), cream, rot=(0, -.45, 0)); ball('Goi2', (3.20, my - .16, .73), (.21, .27, .12), amber, rot=(0, -.5, .15))
    # tho bong ngoi tren giuong
    tb = Vector((2.72, my - .10, .70)); pk = c('Hong', '#F7A9BC')
    ball('ThoThan', tb + Vector((0, 0, .10)), (.10, .09, .115), pk); ball('ThoBung', tb + Vector((0, -.055, .09)), (.06, .045, .07), cream, t=0); ball('ThoDau', tb + Vector((0, -.01, .27)), (.095, .085, .085), pk)
    for sd in (-1, 1): tube('ThoTai', [tb + Vector((sd * .045, 0, .33)), tb + Vector((sd * .07, .01, .43)), tb + Vector((sd * (.09 if sd > 0 else .15), -.01, .50 if sd > 0 else .42))], .028, pk, n=10); ball('ThoMat', tb + Vector((sd * .035, -.088, .285)), .013, flat('Phang' + INK, INK), t=0); ball('ThoChan', tb + Vector((sd * .07, -.09, .03)), (.04, .06, .035), pk)
    # --- ke tren giuong ---
    kz = 1.98; box('KeTuong', (2.55, YB - .15, kz), (1.95, .30, .05), red, .012)
    for x in (1.80, 3.30): box('KeDo', (x, YB - .04, kz - .13), (.045, .06, .24), red); tube('KeCheo', [(x, YB - .05, kz - .22), (x, YB - .24, kz - .03)], .016, red, n=8, steps=2)
    kt = kz + .025; e = books(1.63, YB - .15, kt, 6, BC, maxh=.32)
    box('SachNghieng', (e + .062, YB - .15, kt + .135), (.045, .2, .27), c('Sach#FFB02E', '#FFB02E'), .006, rot=(0, -.30, 0), t=.004)
    # robot thiec
    rx = 2.32; box('RbThan', (rx, YB - .15, kt + .15), (.15, .11, .15), blue, .015); box('RbDau', (rx, YB - .15, kt + .29), (.13, .10, .10), amber, .015); tube('RbAng', [(rx, YB - .15, kt + .34), (rx, YB - .15, kt + .39)], .006, navy, n=6, steps=2, t=.003); ball('RbBong', (rx, YB - .15, kt + .40), .017, coral, t=.004)
    for sd in (-1, 1): ball('RbMat', (rx + sd * .03, YB - .202, kt + .295), .017, white, t=.004); box('RbChan', (rx + sd * .04, YB - .15, kt + .035), (.05, .08, .07), navy, .008); tube('RbTay', [(rx + sd * .08, YB - .15, kt + .20), (rx + sd * .125, YB - .17, kt + .12)], .017, amber, n=8, steps=2, t=.004)
    # chau xuong rong
    px = 2.60; lathe('ChauXR', [(.05, 0), (.068, .10), (.075, .10), (.075, .125), (.05, .125)], (px, YB - .15, kt), coral); ball('XR', (px, YB - .15, kt + .20), (.055, .055, .10), green); tube('XRTay', [(px + .04, YB - .15, kt + .18), (px + .10, YB - .15, kt + .19), (px + .105, YB - .15, kt + .27)], .022, green, n=10); ball('XRHoa', (px, YB - .15, kt + .305), .026, c('Hong', '#F7A9BC'), t=.004)
    # cup ngoi sao
    ux = 2.90; box('CupDe', (ux, YB - .15, kt + .03), (.13, .10, .06), navy, .008); lathe('CupThan', [(.03, 0), (.014, .03), (.014, .07), (.05, .10), (.07, .19), (.06, .19), (.03, .11)], (ux, YB - .15, kt + .06), amber)
    for sd in (-1, 1): tube('CupQuai', [(ux + sd * .06, YB - .15, kt + .235), (ux + sd * .105, YB - .15, kt + .22), (ux + sd * .09, YB - .15, kt + .17), (ux + sd * .045, YB - .15, kt + .16)], .008, amber, n=6, t=.004)
    # dong ho bao thuc
    ax_ = 3.20; lathe('DHThan', [(.095, 0), (.10, .02), (.10, .06), (.085, .07)], (ax_, YB - .12, kt + .125), teal, rot=(math.pi / 2, 0, 0)); lathe('DHMat', [(.075, 0), (.075, .004)], (ax_, YB - .191, kt + .125), white, rot=(math.pi / 2, 0, 0), t=0)
    for (x, z) in ((.0, .05), (.035, -.01)): tube('Kim', [(ax_, YB - .199, kt + .125), (ax_ + x, YB - .199, kt + .125 + z)], .005, flat('Phang' + INK, INK), n=6, steps=2, t=0)
    for sd in (-1, 1): ball('Chuong', (ax_ + sd * .055, YB - .15, kt + .235), (.04, .035, .03), amber); tube('ChanDH', [(ax_ + sd * .05, YB - .15, kt + .05), (ax_ + sd * .075, YB - .15, kt + .005)], .010, amber, n=6, steps=2, t=.004)
    # --- tranh, day den, co ---
    frame('Tranh1', 't1', 1.22, 2.72, .42, .56, honeyV); frame('Tranh2', 't2', 2.55, 2.78, .84, .63, white); frame('Tranh3', 't3', 1.72, 1.98, .62, .62, coral, side='left')
    den = [(XL + .05, YB - .05, 3.42)] + [(XL + .05 + i * 1.25, YB - .05, 3.42) for i in range(1, 6)]; cc = [flat('P_Den' + x, x) for x in ('#FFE27A', '#FF8E7A', '#7FE3D2', '#FFC0D6', '#9FC4FF')]; q_ = 0
    for a, b_ in zip(den, den[1:]):
        L = [Vector(a).lerp(Vector(b_), t) - Vector((0, 0, .22 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 13)]; tube('DayDen', L, .008, navy, n=6, steps=13, t=0)
        for p in L[1:-1:2]: ball('BongDen', p - Vector((0, .01, .055)), (.032, .032, .045), cc[q_ % 5], t=.005); box('ChuoiDen', p - Vector((0, .01, .012)), (.026, .026, .028), navy, .004, t=0); q_ += 1
    # --- tu sach tuong trai ---
    sy0, sy1, sh, dp = .02, 1.18, 2.05, .36; sx = XL + dp / 2 + .01; ym = (sy0 + sy1) / 2
    box('TuLung', (XL + .02, ym, sh / 2), (.03, sy1 - sy0, sh), c('Lot', '#B4734A')); 
    for y in (sy0, sy1): box('TuCanh', (sx, y, sh / 2), (dp, .05, sh), honeyV)
    lv = [.06, .56, 1.04, 1.50, sh]
    for z in lv: box('TuDot', (sx + .005, ym, z), (dp + .02, sy1 - sy0 + .05, .045), honeyV)
    e = books(sx + .03, sy0 + .05, lv[1] + .023, 9, BC, 'y', .36, .24); ball('BongNho', (sx + .05, e + .18, lv[1] + .12), .10, amber); 
    e = books(sx + .03, sy0 + .36, lv[2] + .023, 11, BC, 'y', .36, .24); lathe('LoBi', [(.075, 0), (.085, .02), (.085, .16), (.055, .19), (.055, .215), (.062, .22), (.062, .25)], (sx + .06, sy0 + .19, lv[2] + .023), c('Lo', '#A9E4E6'))
    for i in range(6): ball('Bi', (sx + .143 - .01 * (i % 2), sy0 + .14 + .034 * (i % 4), lv[2] + .06 + .035 * (i // 3)), .019, [coral, amber, vio, green][i % 4], t=.003)
    books(sx + .03, sy0 + .05, lv[3] + .023, 6, BC, 'y', .38, .24); box('HopQua', (sx + .05, sy0 + .66, lv[3] + .13), (.2, .24, .21), vio, .01); box('NoHop', (sx + .05, sy0 + .66, lv[3] + .13), (.206, .05, .216), cream, 0, t=0)
    lathe('XeHoiCu', [(.05, 0), (.06, .03), (.04, .2), (.055, .28), (.04, .28)], (sx + .06, sy0 + .97, lv[3] + .023), coral)
    for i, cc_ in enumerate((teal, coral)): box('Thung', (sx + .04, sy0 + .30 + i * .56, lv[0] + .20), (.27, .48, .34), cc_, .02); box('Nhan', (sx + .178, sy0 + .30 + i * .56, lv[0] + .22), (.004, .18, .10), cream, 0, t=.004)
    # tren noc tu: thuyen buom do choi
    sp = Vector((sx + .02, ym - .08, sh + .03)); 
    vs = []; prof = [(-.26, .02), (-.18, .07), (0, .085), (.18, .06), (.28, .0)]
    for y, w in prof: vs += [(sp.x - w, sp.y + y, sp.z + .13), (sp.x + w, sp.y + y, sp.z + .13), (sp.x + w * .5, sp.y + y * .75, sp.z + .01), (sp.x - w * .5, sp.y + y * .75, sp.z + .01)]
    fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(4) for j in range(4)] + [(3, 2, 1, 0), (16, 17, 18, 19)]; mesh('Thuyen', vs, fs, red)
    tube('CotBuom', [sp + Vector((0, 0, .12)), sp + Vector((0, 0, .62))], .010, honeyV, n=8, steps=2); 
    for s_, a in ((cream, [(0, .02, .19), (0, .25, .19), (0, .02, .58)]), (amber, [(0, -.02, .19), (0, -.02, .50), (0, -.21, .19)])):
        o = mesh('Buom', [sp + Vector(v) for v in a], [(0, 1, 2)], s_, t=0); mo = o.modifiers.new('Day', 'SOLIDIFY'); mo.thickness = .012; mo.offset = 0; outline(o, .006)
    # --- cay la to ---
    pl = Vector((-2.35, -.42, 0)); lathe('ChauCay', [(.16, 0), (.215, .36), (.235, .36), (.235, .43), (.19, .43), (.18, .38)], pl, teal, n=36); lathe('Dat', [(.19, .385), (.19, .39)], pl, c('Dat', '#7A4A38'), t=0)
    for i in range(11): a = i * 2.4; leaf('La', pl + Vector((.05 * math.cos(a), .05 * math.sin(a), .38)), (math.cos(a) * (.35 + .05 * (i % 4)), math.sin(a) * (.35 + .05 * (i % 4)), 1), .72 + .07 * (i % 5), .075, green if i % 2 else c('LaNhat', '#7CC860'), .32 + .05 * (i % 3))
    # --- san: tham, bong, dep, ba lo, chong sach ---
    rg = Vector((.70, -.35, .006)); n = 72; vs = [rg] + [rg + Vector((1.45 * math.cos(2 * math.pi * i / n), 1.45 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    mesh('Tham', vs, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], toon('P_Tham', img=tex('tham')), uv=[(.5, .5)] + [(.5 + .5 * math.cos(2 * math.pi * i / n), .5 + .5 * math.sin(2 * math.pi * i / n)) for i in range(n)], t=0)
    tube('VienTham', [rg + Vector((1.45 * math.cos(a), 1.45 * math.sin(a), .008)) for a in np.linspace(0, 2 * math.pi, 73)[:-1]], .022, cream, n=8, closed=True)
    bp = Vector((-.98, -.55, .17)); ball('Bong', bp, .17, coral); 
    for ry in (.6, -.9): tube('SocBong', [bp + Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(.5, 3, 'X') @ Vector((.172 * math.cos(a), .172 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], .012, cream, n=6, closed=True, t=0)
    for i, (x, y, a) in enumerate(((1.55, .72, .3), (1.80, .82, -.15))):
        box('DepDe', (x, y, .025), (.13, .27, .035), amber, .016, rot=(0, 0, a), seg=3); tube('DepQuai', [Vector((x, y, 0)) + Matrix.Rotation(a, 3, 'Z') @ Vector(v) for v in ((-.062, -.05, .04), (-.04, -.06, .095), (.04, -.06, .095), (.062, -.05, .04))], .024, blue, n=8, t=.005)
    kb = Vector((2.62, .98, 0)); box('BaLo', kb + Vector((0, 0, .25)), (.38, .22, .46), vio, .09, rot=(-.12, 0, .12), seg=5); box('BaLoTui', kb + Vector((.02, -.135, .17)), (.27, .09, .20), amber, .035, rot=(-.12, 0, .12), seg=4); tube('BaLoQuai', [kb + Vector((-.05, .04, .46)), kb + Vector((0, .05, .55)), kb + Vector((.06, .04, .46))], .014, navy, n=8); box('BaLoKhoa', kb + Vector((.012, -.115, .33)), (.26, .012, .018), cream, .004, rot=(-.12, 0, .12), t=.003)
    for i, (cc_, a, w) in enumerate(((blue, .2, .36), (cream, .05, .33), (coral, .35, .34), (teal, .1, .30))): box('ChongSach', (-1.72, .18, .035 + i * .062), (w, .25, .058), cc_, .010, rot=(0, 0, a))
    lathe('SaoCoc', [(.05, 0), (.05, .1), (.042, .1), (.042, .04)], (-1.72, .18, .25), amber)
    # tu dau giuong nho canh giuong: den ngu
    nb = Vector((.92, 2.10, 0)); box('TuNho', nb + Vector((0, 0, .30)), (.50, .44, .56), redV, .02); 
    for z in (.18, .43): box('TuNhoKeo', nb + Vector((0, -.225, z)), (.40, .03, .19), cream, .01); ball('TuNhoNum', nb + Vector((0, -.255, z)), .022, teal)
    lathe('DenNguDe', [(.08, 0), (.085, .02), (.045, .06), (.06, .12), (.02, .17), (.015, .22)], nb + Vector((-.06, .02, .58)), teal); lathe('DenNguChao', [(.145, 0), (.085, .19), (.078, .19), (.138, 0)], nb + Vector((-.06, .02, .76)), c('Chao', '#FFE08A'))
    box('TuNhoSach', nb + Vector((.14, -.08, .598)), (.17, .22, .032), coral, .006, rot=(0, 0, -.2))
