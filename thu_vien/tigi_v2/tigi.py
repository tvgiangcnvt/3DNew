"""Nhan vat chinh TIGI: dung hinh, khop xuong, bon khuon mat, cac tu the."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_toon import *
from PIL_tex import tex

R, HC = .42, Vector((0, 0, 1.555))               # ban kinh dau, tam dau
INK = '#0D0626'                                  # vien nhan vat: gan den, dam hon vien do vat
def bong(goc, dich):                             # he so nhan de mau goc thanh dung mau bong mong muon
    return tuple(min(1, b / max(a, 1e-3)) for a, b in zip(rgb(goc), rgb(dich)))
SKIN, SKIN_D = '#FFDFB2', '#FFB682'
XANH, XANH_D, XANH_L, TRANG, SAND, DO = '#04964E', '#036B45', '#3FD37F', '#FFFFFA', '#E9BE7C', '#E8483F'
TOC, TOC_D, TOC_L, TOC_S = '#743A24', '#3E150B', '#DB9271', '#4A1C10'
DEN = '#2A2935'

def ss(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

# ---------------- khuon mat: moi net la mot luoi, moi bieu cam la mot shape key ----------------
NS, NR = 32, 5
def on_head(u, v, eps):
    y = -math.sqrt(max(R * R - u * u - v * v, 1e-6)); k = (R + eps) / R
    return HC + Vector((u, y, v)) * k
def strip(cx, cy, w, U, L, rot=0):
    pts = []
    for i in range(NS + 1):
        s = -math.cos(math.pi * i / NS)
        for j in range(NR + 1):
            x, y = w * s, L(s) + (U(s) - L(s)) * j / NR
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts
def ell(cx, cy, rx, ry, rot=0):
    f = lambda s: ry * math.sqrt(max(0, 1 - s * s)); return strip(cx, cy, rx, f, lambda s: -f(s), rot)
def arc(cx, cy, w, h, t, rot=0, skew=0):          # net cong day deu (do vuong goc voi net), hai dau tron; h>0: vong len
    f = lambda q: h * (1 - q * q) + skew * q; pts = []; n = NS - 8
    for i in range(NS + 1):
        k = min(max(i - 4, 0), n) / n; q = 2 * k - 1; x, y = w * q, f(q); dx, dy = w, -2 * h * q + skew; l = math.hypot(dx, dy); dx, dy = dx / l, dy / l
        c = {0: -1, 1: -.93, 2: -.71, 3: -.38, NS - 3: .38, NS - 2: .71, NS - 1: .93, NS: 1}.get(i, 0); e = t * math.sqrt(1 - c * c)
        for m in range(NR + 1):
            o = e * (2 * m / NR - 1); a, b = x + dx * t * c - dy * o, y + dy * t * c + dx * o
            pts.append((cx + a * math.cos(rot) - b * math.sin(rot), cy + a * math.sin(rot) + b * math.cos(rot)))
    return pts
def smile(cx, cy, w, top, bot, pad=0):            # mieng mo
    return strip(cx, cy, w + pad, lambda s: top * (1 - s * s) + pad * (1 - s ** 6), lambda s: -(bot + pad) * max(0, 1 - s * s) ** .55)
def wavy(cx, cy, w, h, t):                        # mieng run nghien rang
    e = lambda s: t * max(0, 1 - s ** 8) ** .5; f = lambda s: h * math.sin(s * 7.5)
    return strip(cx, cy, w, lambda s: f(s) + e(s), lambda s: f(s) - e(s))

EX, EY = .176, -.012                              # vi tri mat
FACES = ['binh_thuong', 'vui_ve', 'ngac_nhien', 'so_hai', 'tu_hao', 'chop_mat']
def none(cx, cy): return ell(cx, cy, .001, .001)
def vmieng(cx, cy, w, dip, dep, pad=0):           # mieng cuoi to, thu nho ve phia cam
    return strip(cx, cy, w + pad, lambda s: -dip * (1 - s * s) + .010 * s + pad * max(0, 1 - s ** 8), lambda s: -(dep + pad * 1.2) * max(0, 1 - abs(s) ** 2.1) ** .9 - pad * .4 * max(0, 1 - s ** 8))
def face_shapes(e):
    d = {}
    for sd, k in ((1, 'L'), (-1, 'R')):
        x = sd * EX
        white = {'ngac_nhien': (.133, .136), 'so_hai': (.131, .131)}.get(e)
        d['VienMat' + k] = ell(x, EY, white[0] + .004, white[1] + .004) if white else arc(x, EY + .012, .086, .006, .0125) if e == 'tu_hao' else none(x, EY)
        d['LongTrang' + k] = ell(x, EY, *white) if white else none(x, EY)
        d['ConNguoi' + k] = {'binh_thuong': ell(x, EY, .054, .078), 'vui_ve': arc(x, EY - .048, .098, .082, .0140),
            'ngac_nhien': ell(x, EY + .004, .040, .050), 'so_hai': ell(x - sd * .016, EY - .008, .022, .027),
            'tu_hao': strip(x + .010, EY + .010, .056, lambda s: .006, lambda s: -.080 * math.sqrt(max(0, 1 - s * s))), 'chop_mat': arc(x, EY + .005, .072, -.024, .0135)}[e]
        g = {'binh_thuong': 1, 'ngac_nhien': .6}.get(e)
        d['DomTo' + k] = ell(x - .018 * g, EY + .033 * g, .0175 * g, .0215 * g) if g else ell(x - .008, EY - .018, .0135, .0135) if e == 'tu_hao' else none(x, EY)
        d['DomNho' + k] = ell(x + .019, EY - .034, .0085, .0105) if e == 'binh_thuong' else none(x, EY)
        bx, by = sd * .146, .228                  # long may day, den, dau trong thap hon mot chut
        d['LongMay' + k] = {'binh_thuong': arc(bx, by - .012, .104, .020, .0195, 0, sd * .004), 'vui_ve': arc(bx, by, .108, .034, .0205, 0, sd * .006),
            'ngac_nhien': arc(bx, by + .040, .100, .040, .0190, 0, sd * .002), 'so_hai': arc(bx * .95, by - .004, .100, -.010, .0195, -sd * .36),
            'tu_hao': arc(bx, by + .030, .104, .038, .0200, 0, .010) if sd > 0 else arc(bx, by - .034, .104, .004, .0200, 0, -.010),
            'chop_mat': arc(bx, by - .016, .104, .018, .0195, 0, sd * .004)}[e]
    my = -.235
    M = {'binh_thuong': (arc(0, my, .055, -.022, .0125), 0, 0, 0), 'chop_mat': (arc(0, my, .055, -.022, .0125), 0, 0, 0),
         'vui_ve': (vmieng(0, -.196, .098, .014, .160, .0125), vmieng(0, -.196, .098, .014, .160), ell(0, -.329, .043, .0185), 0),
         'ngac_nhien': (ell(0, my - .030, .050, .070), ell(0, my - .030, .038, .058), ell(0, my - .064, .024, .017), 0),
         'so_hai': (wavy(0, my - .010, .104, .009, .041), 0, 0, wavy(0, my - .010, .091, .009, .028)),
         'tu_hao': (arc(.016, my, .088, -.034, .0135, .10, .014), 0, 0, 0)}[e]
    d['MiengVien'] = M[0]
    d['MiengTrong'], d['Luoi'], d['Rang'] = [x or none(0, my) for x in M[1:]]
    for i in range(5):                            # vach giua ham rang
        x = -.060 + i * .030
        d['KeRang%d' % i] = strip(x, my - .010 + .009 * math.sin(x / .091 * 7.5 * .87), .0036, lambda s: .027, lambda s: -.027) if e == 'so_hai' else none(0, my)
    d['MoHoi'] = strip(.330, -.215, .021, lambda s: .055 * (1 - abs(s)) ** 1.3, lambda s: -.026 * math.sqrt(max(0, 1 - s * s))) if e == 'so_hai' else none(.330, -.215)
    return d
LAYER = {'VienMat': (.0025, INK), 'LongTrang': (.004, '#FFFFFF'), 'ConNguoi': (.0055, '#3A2150'), 'Dom': (.0072, '#FFFFFF'),
         'LongMay': (.006, INK), 'MiengVien': (.003, INK), 'MiengTrong': (.0042, '#A01B30'), 'Luoi': (.0055, '#FF618A'), 'Rang': (.0042, '#FFFFFF'), 'KeRang': (.0055, INK), 'MoHoi': (.004, '#4FB9EE')}

def build_face(skin):
    S = {e: face_shapes(e) for e in FACES}; obs = []
    for nm, base in S['binh_thuong'].items():
        eps, col = next(v for k, v in LAYER.items() if nm.startswith(k))
        put = lambda pts: [on_head(u, v, eps if max(p[0] for p in pts) - min(p[0] for p in pts) > .003 else -.03) for u, v in pts]
        c = NR + 1
        fs = [(i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1) for i in range(NS) for j in range(NR)]
        o = mesh('Mat_' + nm, put(base), fs, flat('Phang' + col, col), t=0, sharp=0)
        o.shape_key_add(name='Goc', from_mix=False)
        for e in FACES[1:]:
            k = o.shape_key_add(name=e, from_mix=False)
            for a, b in zip(k.data, put(S[e][nm])): a.co = b
        skin(o, 'dau'); obs.append(o)
    return obs

# ---------------- toc: tao khoi bang truong khoang cach roi "ve" soi len be mat ----------------
def toc_khoi(ham, buoc=.0105):
    """ham(X, Y, Z) -> khoang cach co dau (toa do so voi tam dau). Tra ve dinh, mat cua nua phai (x > 0)."""
    import openvdb
    ax = np.arange(-.03, .74, buoc); ay = np.arange(-.68, .70, buoc); az = np.arange(-.46, .82, buoc)
    F = ham(*np.meshgrid(ax, ay, az, indexing='ij')).astype(np.float32)
    g = openvdb.FloatGrid(background=1.); g.copyFromArray(np.clip(F, -.05, .05)); v, q = g.convertToQuads(isovalue=0.)
    return v * buoc + np.array([ax[0], ay[0], az[0]]), q
def smax(a, b, k): h = np.clip(.5 - .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def elip(X, Y, Z, c, r):
    x, y, z = (X - c[0]), (Y - c[1]), (Z - c[2]); k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def nonn(X, Y, Z, a, b, ra, rb):                  # thanh nhon tu a den b
    a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0, 1)
    return np.sqrt((X - a[0] - t * ab[0]) ** 2 + (Y - a[1] - t * ab[1]) ** 2 + (Z - a[2] - t * ab[2]) ** 2) - (ra + (rb - ra) * t)
def toc_tren(X, Y, Z):
    d = elip(X, Y, Z, (.165, .02, .12), (.425, .50, .545))
    d = smin(d, nonn(X, Y, Z, (.47, -.12, .33), (.592, -.10, .268), .080, .024), .06)      # duoi toc vuot ra ngoai
    mep = np.interp(X, [0, .10, .20, .26, .33, .42, .52, .62], [.41, .475, .37, .285, .205, .145, .165, .225])
    day = np.where(Y < .05, mep, mep - .55 * (Y - .05))                                   # mep duoi cua mang toc
    d = smax(d, (day - Z) * .75, .05)
    tr = np.interp(X, [0, .10, .155, .22, .40], [.41, .475, .43, .30, .13])                # khoang ho truoc tran
    ho = np.maximum((Z - tr) * .7, Y + .02); d = smax(d, -ho, .03)
    return smax(d, .003 - X, .05)                                                          # ranh re giua
def toc_duoi(X, Y, Z):
    d = elip(X, Y, Z, (0, .05, .06), (.572, .50, .50)); day = np.interp(Y, [-.2, -.02, .12, .5], [.06, .0, -.14, -.27])
    d = smax(d, day - Z, .05); d = smax(d, -.17 - Y + .25 * np.clip(Z - .2, 0, 1), .08)
    return np.maximum(d, -.002 - X)
SOI = [  # net tren toc, toa do diem anh cua hinh mau (nua trai); (mau, be rong, cac diem)
    ('S', 30, [(186, 372), (285, 305), (352, 232), (436, 178)]), ('L', 24, [(182, 408), (262, 392), (345, 325), (405, 235), (486, 160)]),
    ('L', 17, [(236, 318), (318, 226), (405, 160), (488, 126)]), ('S', 15, [(470, 130), (555, 110), (648, 132)]), ('S', 15, [(560, 182), (610, 178), (652, 214)]),
    ('S', 20, [(205, 466), (300, 474), (366, 420), (402, 350)]), ('S', 17, [(190, 420), (262, 428), (322, 398), (344, 362)]), ('S', 17, [(236, 498), (330, 500), (400, 470), (446, 412)]),
    ('L', 14, [(452, 296), (470, 252), (516, 218)]), ('L', 36, [(410, 276), (430, 252), (452, 228)])]
def ve_soi(skin, tr):
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([Vector(v) for v in tr[0]], [tuple(int(i) for i in q) for q in tr[1]])
    col = {'S': flat('PhangTocToi', TOC_S), 'L': flat('PhangTocSang', TOC_L)}
    px = lambda x, y: ((660 - x) / 804, (632 - y) / 804)
    for c, w, P in SOI + [('S', 30, [(662, 150), (661, 205), (660, 285)])]:
        path = smooth_path([(*px(x, y), 0) for x, y in P], 26); vs, ok = [], []
        for i, p in enumerate(path):
            t = i / 25; d = (path[min(i + 1, 25)] - path[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0))
            ww = w / 804 / 2 * (math.sin(math.pi * t) ** .75 if w != 36 else math.sqrt(max(0, 1 - (2 * t - 1) ** 2))) + .0006
            for j in range(5):
                q = p + n * ww * (j / 2 - 1); h = bv.ray_cast(Vector((max(q.x, .003), -2, q.y)), Vector((0, 1, 0)))
                ok.append(h[0] is not None and h[0].y < .30); vs.append((h[0] + h[1] * .006 if h[1].y < 0 else h[0] - h[1] * .006) if h[0] else Vector((0, 0, 0)))
        fs = [f for i in range(25) for j in range(4) for f in [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5)] if all(ok[k] for k in f)]
        for sd in (1, -1): skin(mesh('TocSoi', [HC + Vector((v.x * sd, v.y, v.z)) for v in vs], fs, col[c], t=0, sharp=0), 'dau')

# ---------------- khop xuong ----------------
JO = {}
def joints():
    for sd, k in ((1, 'L'), (-1, 'R')):
        d = Vector((sd * .20, 0, -1)).normalized(); s = Vector((sd * .225, 0, 1.085))
        JO['vai' + k], JO['khuyu' + k] = s, s + d * .245; JO['co_tay' + k] = s + d * .475; JO['tay_d' + k] = d
        JO['hong' + k], JO['goi' + k], JO['mat_ca' + k] = Vector((sd * .105, 0, .60)), Vector((sd * .108, 0, .345)), Vector((sd * .112, 0, .115))
def armature():
    ad = bpy.data.armatures.new('Tigi_Xuong'); o = bpy.data.objects.new('Tigi', ad); COLL[0].objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    def b(n, h, t, par=None, con=False):
        x = ad.edit_bones.new(n); x.head, x.tail = h, t
        if par: x.parent = ad.edit_bones[par]; x.use_connect = con
    b('goc', (0, 0, 0), (0, .25, 0)); b('hong', (0, 0, .60), (0, 0, .80), 'goc'); b('than', (0, 0, .80), (0, 0, 1.13), 'hong', True); b('dau', (0, 0, 1.15), (0, 0, 1.95), 'than')
    for k in 'LR':
        d = JO['tay_d' + k]; w = JO['co_tay' + k]
        b('bap_tay.' + k, JO['vai' + k], JO['khuyu' + k], 'than'); b('cang_tay.' + k, JO['khuyu' + k], w, 'bap_tay.' + k, True)
        b('ban_tay.' + k, w, w + d * .09, 'cang_tay.' + k, True); b('ngon.' + k, w + d * .105, w + d * .19, 'ban_tay.' + k)
        b('dui.' + k, JO['hong' + k], JO['goi' + k], 'hong'); b('cang_chan.' + k, JO['goi' + k], JO['mat_ca' + k], 'dui.' + k, True)
        b('ban_chan.' + k, JO['mat_ca' + k], JO['mat_ca' + k] + Vector((0, -.17, -.06)), 'cang_chan.' + k, True)
    bpy.ops.object.mode_set(mode='OBJECT'); o.show_in_front = True
    for p in o.pose.bones: p.rotation_mode = 'QUATERNION'
    return o

def build():
    collection('Tigi'); MUC[0] = INK; joints(); arm = armature()
    def skin(o, w):
        """w: ten xuong, hoac ham(diem)->{xuong: trong so}"""
        for v in o.data.vertices:
            for b, x in ({w: 1} if isinstance(w, str) else w(v.co)).items():
                if x > 0: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], x, 'REPLACE')
        m = o.modifiers.new('Khop', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True
        o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = arm; return o
    T = T_CHAR
    sk = toon('T_Da', SKIN, kind='skin', shade=bong(SKIN, SKIN_D)); skb = toon('T_DaTay', SKIN, kind='char', shade=bong(SKIN, SKIN_D))
    cloth = lambda n, c, d: toon('T_' + n, c, kind='char', shade=bong(c, d))
    hair = toon('T_Toc', TOC, kind='skin', shade=bong(TOC, '#5A2817')); hair2 = toon('T_TocDuoi', TOC_D, kind='skin', shade=(.8, .75, .75)); den = cloth('Gong', DEN, '#16151F')
    trang, do, sand = cloth('Trang', TRANG, '#D5CDE6'), cloth('Giay', DO, '#A82B45'), cloth('Quan', SAND, '#C08F66'); xanh, xanhd = cloth('Ao', XANH, XANH_D), cloth('AoDam', XANH_D, '#02503A')

    # --- dau ---
    skin(ball('Dau', HC, R, sk, t=T * 1.15, n=64), 'dau'); build_face(skin)
    for sd in (1, -1):
        skin(ball('Tai', HC + Vector((sd * .440, .02, -.095)), (.072, .050, .108), sk, t=T), 'dau'); skin(ball('TaiTrong', HC + Vector((sd * .452, -.018, -.095)), (.036, .022, .068), flat('PhangTai', SKIN_D), t=0), 'dau')
    # --- toc bo luoi 5:5: hai mang phong o tren, toc sat mau dam o hai ben va sau gay ---
    tren = toc_khoi(toc_tren); duoi = toc_khoi(toc_duoi)
    for (v, q), m, nm in ((tren, hair, 'TocTren'), (duoi, hair2, 'TocDuoi')):
        for sd in (1, -1):
            skin(mesh(nm, [HC + Vector((x * sd, y, z)) for x, y, z in v], [tuple(int(i) for i in (f if sd > 0 else f[::-1])) for f in q], m, t=T if nm == 'TocTren' else T * .9, sharp=0), 'dau')
    # vien dam noi toc gap tran: lop muc mong om sat da dau, loe ra khoi mep toc
    vt = lambda X, Y, Z: np.maximum(np.minimum(toc_tren(X, Y, Z), toc_duoi(X, Y, Z)) - .019, np.sqrt(X * X + Y * Y + Z * Z) - R - .011)
    v, q = toc_khoi(vt)
    for sd in (1, -1): skin(mesh('TocVien', [HC + Vector((x * sd, y, z)) for x, y, z in v], [tuple(int(i) for i in f) for f in q], flat('Phang' + INK, INK), t=0, sharp=0), 'dau')
    ve_soi(skin, tren)
    # --- kinh tron to ---
    gr, yaw = .152, math.radians(17)
    for sd in (1, -1):
        c = HC + Vector((sd * EX, -.428, EY)); ex = Vector((math.cos(yaw), sd * math.sin(yaw), 0))
        ring = [c + ex * (gr * math.cos(a)) + Vector((0, 0, gr * 1.0 * math.sin(a))) for a in [2 * math.pi * i / 48 for i in range(48)]]
        skin(tube('GongKinh', ring, .0135, den, n=10, closed=True, t=T * .45), 'dau')
        o = c + ex * (sd * (gr + .012))
        skin(tube('BanLe', [o, o + Vector((sd * .055, .035, 0))], .0215, den, n=12, steps=4, t=T * .45), 'dau')
        skin(tube('BanLeSang', [o + Vector((sd * .008, -.021, 0)), o + Vector((sd * .040, 0, 0))], .0065, flat('PhangTrang', '#FFFFFF'), n=6, steps=2, t=0), 'dau')
        skin(tube('CangKinh', [o + Vector((sd * .05, .03, 0)), HC + Vector((sd * .432, -.16, EY + .01)), HC + Vector((sd * .462, .02, EY + .01))], .0115, den, n=8, t=T * .45), 'dau')
        n_ = Vector((sd * math.sin(yaw), -math.cos(yaw), 0))
        gl = [c + ex * (gr * math.cos(a)) + Vector((0, 0, gr * math.sin(a))) + n_ * .0125 for a in np.linspace(math.radians(40), math.radians(140), 16)]
        skin(tube('LoeKinh', gl, lambda s: .0045 * math.sin(math.pi * (.05 + .9 * s)), flat('PhangXam', '#8C8B99'), n=6, t=0), 'dau')
    skin(tube('CauKinh', [HC + Vector((-.030, -.468, EY + .012)), HC + Vector((0, -.478, EY + .026)), HC + Vector((.030, -.468, EY + .012))], .0125, den, n=8, t=T * .5), 'dau')

    # --- than ---
    skin(lathe('Co', [(.085, 0), (.085, .12)], (0, 0, 1.08), skb, t=T), 'than')
    def tw(p): x = ss((p.z - .70) / .2); return {'hong': 1 - x, 'than': x}
    prof = [(.150, .600), (.196, .612), (.206, .65), (.209, .72), (.210, .80), (.213, .90), (.214, .99), (.205, 1.06), (.180, 1.115), (.140, 1.15), (.095, 1.165)]
    skin(lathe('AoThan', smooth_prof(prof), (0, 0, 0), toon('T_AoThan', img=tex('ao'), kind='char', shade=bong(XANH, XANH_D)), n=48, t=T, sharp=0, sy=.76), tw)
    skin(lathe('GauAo', [(.188, .575), (.206, .583), (.211, .61), (.206, .637), (.19, .645)], (0, 0, 0), toon('T_Gau', img=tex('gau'), kind='char', shade=bong(XANH, XANH_D)), n=48, t=T, sharp=0, sy=.77), 'hong')
    # co ao khoac: vong sau gay va hai ve ao gap ra truoc nguc
    sau = [(.150 * math.sin(a), .125 * -math.cos(a) + .012, 1.150 + .030 * ss((abs(a) - .7) / 1.2)) for a in np.linspace(math.radians(48), math.radians(312), 31)]
    skin(tube('CoSau', sau, .040, xanh, n=14, steps=31, t=T * .8, up=lambda p: Vector((p.x, p.y, 0)).normalized(), flat_=.42), 'than')
    rz = lambda z: np.interp(z, [q[1] for q in prof], [q[0] for q in prof])
    for sd in (1, -1):
        vs, fs = [], []; n, m = 18, 6
        for i in range(n + 1):
            t = i / n; z = 1.158 - .300 * t; a = .074 + .022 * (1 - t) ** 2; b = a + .002 + .088 * math.sin(math.pi * min(1, .34 + .66 * t)) ** .9
            for j in range(m + 1):
                u = a + (b - a) * j / m; rr = max(rz(z), .135) + .004; y = -.76 * math.sqrt(max(rr * rr - u * u, .0004)) - .020 - .010 * math.sin(math.pi * j / m)
                vs.append((sd * u, y, z))
        for i in range(n):
            for j in range(m): k_ = i * (m + 1) + j; f = (k_, k_ + 1, k_ + m + 2, k_ + m + 1); fs.append(f[::-1] if sd > 0 else f)
        o = mesh('VeAo', vs, fs, xanh, t=0, sharp=0); mo = o.modifiers.new('Day', 'SOLIDIFY'); mo.thickness = .012; mo.offset = 0; outline(o, T * .75, INK); skin(o, 'than')
    skin(lathe('Hong', [(.10, .50), (.17, .53), (.188, .59), (.18, .64)], (0, 0, 0), sand, n=40, t=T, sharp=0, sy=.74), 'hong')

    for sd, k in ((1, 'L'), (-1, 'R')):
        s, e, w, d = JO['vai' + k], JO['khuyu' + k], JO['co_tay' + k], JO['tay_d' + k]
        def aw(p, s=s, d=d, k=k): x = ss(((p - s).dot(d) - .150) / .19); return {'bap_tay.' + k: 1 - x, 'cang_tay.' + k: x}
        skin(tube('TayAo', [s, w - d * .02], lambda x: .083 - .015 * x, toon('T_TayAo', img=tex('tayao'), kind='char', shade=bong(XANH, XANH_D)), n=28, steps=30, t=T), aw)
        skin(tube('CoTay', [w - d * .030, w + d * .004], .0775, xanhd, n=24, steps=6, t=T * .8), 'cang_tay.' + k)
        # ban tay: long ban tay phang theo truc x, ngon cai huong ra truoc
        side = Vector((0, 1, 0))
        skin(ball('LongTay', w + d * .078, (.048, .074, .072), skb, t=T * .8), 'ban_tay.' + k)
        for i, y in enumerate((-.052, .008, .066)):
            a = w + d * (.146 if i == 1 else .134) + side * y; b_ = a + d * (.088 if i == 1 else .072) + side * (y - .008) * .62
            skin(tube('Ngon', [a, b_], .0285, skb, n=14, steps=8, t=T * .8), 'ngon.' + k)
        a = w + d * .052 - side * .070
        skin(tube('NgonCai', [a, a - side * .036 + d * .022, a - side * .056 + d * .074], .0300, skb, n=14, t=T * .8), 'ban_tay.' + k)
        # chan
        h, g, m = JO['hong' + k], JO['goi' + k], JO['mat_ca' + k]
        def lw(p, g=g, k=k): x = ss((g.z + .07 - p.z) / .14); return {'dui.' + k: 1 - x, 'cang_chan.' + k: x}
        skin(tube('OngQuan', [h - Vector((0, 0, .02)), m + Vector((0, 0, .055))], lambda x: .096 - .008 * x, sand, n=28, steps=30, t=T), lw)
        skin(tube('LaiQuan', [m + Vector((0, 0, .055)), m + Vector((0, 0, .085))], .098, cloth('Lai', '#F7DDA8', '#CFA57E'), n=28, steps=6, t=T * .8, flat_=.98, round_=False), 'cang_chan.' + k)
        skin(tube('CoChan', [m - Vector((0, 0, .03)), m + Vector((0, 0, .06))], .055, trang, n=16, t=T * .8), 'cang_chan.' + k)
        fc = lambda y, z: Vector((m.x + sd * .008, y, z))
        skin(tube('Giay', [fc(.045, .062), fc(-.03, .068), fc(-.125, .055)], lambda x: .070 + .012 * math.sin(math.pi * x), do, n=24, t=T, up=lambda p: Vector((0, 0, 1)), flat_=.82), 'ban_chan.' + k)
        skin(tube('De', [fc(.05, .018), fc(-.04, .018), fc(-.135, .018)], lambda x: .078 + .010 * math.sin(math.pi * x), trang, n=24, t=T * .8, up=lambda p: Vector((0, 0, 1)), flat_=.24), 'ban_chan.' + k)
        for i in range(2):
            y = -.075 - i * .034
            skin(tube('DayGiay', [fc(y, .062) + Vector((x, 0, z)) for x, z in ((-.04, .052 - i * .004), (0, .068 - i * .005), (.04, .052 - i * .004))], .0085, trang, n=8, t=T * .35), 'ban_chan.' + k)
    MUC[0] = '#27095F'; return arm

def smooth_prof(p, n=30):
    return [(v.x, v.z) for v in smooth_path([(r, 0, z) for r, z in p], n)]

# ---------------- dieu khien ----------------
def parts(arm): return [o for o in arm.children_recursive if o.type == 'MESH']
def set_face(arm, name, frame=None):
    """name: binh_thuong, vui_ve, ngac_nhien, so_hai, tu_hao, chop_mat. frame: dat keyframe neu can."""
    for o in parts(arm):
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]:
                k.value = 1. if k.name == name else 0.
                if frame is not None: k.keyframe_insert('value', frame=frame)

def aim(arm, bone, d, twist=0):
    """Chi mot xuong ve huong d (he truc cua nhan vat); twist: xoay quanh truc xuong (do)."""
    pb = arm.pose.bones[bone]; bpy.context.view_layer.update()
    rest = pb.bone.matrix_local; v = pb.bone.tail_local - pb.bone.head_local; d = Vector(d).normalized()
    # xoay ngan nhat so voi tu the hien tai cua xuong cha
    par = pb.parent.matrix @ pb.parent.bone.matrix_local.inverted() if pb.parent else Matrix()
    cur = (par @ rest).to_3x3().normalized(); ax = cur @ Vector((0, 1, 0))
    q = Matrix.Rotation(math.radians(twist), 3, d) @ ax.rotation_difference(d).to_matrix() @ cur
    M = q.to_4x4(); M.translation = pb.head; pb.matrix = M; bpy.context.view_layer.update()

POSES = {   # huong: +x la ben trai cua Tigi, -y la phia truoc, +z la len
    'dung': dict(tay=[((.24, -.02, -1), (.10, -.22, -1), None)] * 2),
    'vay_tay': dict(R=((-.80, -.10, -.22), (-.42, -.20, .95), -70), L=((.34, .02, -1), (.10, -.40, -1), 62), than=(-.05, 0, 1), dau=(.07, -.02, 1), chan=True, ngon=0),
    'ngac_nhien': dict(tay=[((.72, -.12, -.52), (.34, -.30, .95), 80)] * 2, than=(0, .05, 1), dau=(0, .04, 1), ngon=0),
    'so_hai': dict(tay=[((.52, -.42, -.80), (-.12, -.66, .62), 50)] * 2, than=(0, -.10, 1), dau=(.05, .05, 1), ngon=55, chan='kep'),
    'tu_hao': dict(tay=[((.86, .10, -.62), (-.80, -.20, -.50), 0)] * 2, than=(0, .07, 1), dau=(-.05, .10, 1), ngon=25),
}
def set_pose(arm, name):
    for p in arm.pose.bones: p.matrix_basis = Matrix()
    P = POSES[name]
    if 'than' in P: aim(arm, 'than', P['than'])
    if 'dau' in P: aim(arm, 'dau', P['dau'])
    for i, (sd, k) in enumerate(((1, 'L'), (-1, 'R'))):
        a, b, tw = P[k] if k in P else tuple(P['tay'][i])
        f = (lambda v: v) if k in P else (lambda v: (v[0] * sd, v[1], v[2]))
        aim(arm, 'bap_tay.' + k, f(a)); aim(arm, 'cang_tay.' + k, f(b))
        if tw: aim(arm, 'ban_tay.' + k, f(b), tw * (sd if k not in P else 1))
        c = P.get('ngon', 12)
        if c: arm.pose.bones['ngon.' + k].rotation_quaternion = Matrix.Rotation(math.radians(-c * sd), 3, 'Z').to_quaternion()
    if P.get('chan') is True:
        aim(arm, 'dui.L', (.16, -.10, -1)); aim(arm, 'cang_chan.L', (.10, .10, -1)); aim(arm, 'ban_chan.L', (.35, -1, -.35)); aim(arm, 'ban_chan.R', (-.18, -1, -.35))
    if P.get('chan') == 'kep':
        for sd, k in ((1, 'L'), (-1, 'R')):
            aim(arm, 'dui.' + k, (-sd * .02, -.30, -1)); aim(arm, 'cang_chan.' + k, (sd * .05, .32, -1)); aim(arm, 'ban_chan.' + k, (-sd * .12, -1, -.35))
    bpy.context.view_layer.update()
