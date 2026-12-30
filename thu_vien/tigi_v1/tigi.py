"""Nhan vat chinh TIGI: dung hinh, khop xuong, bon khuon mat, cac tu the."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_toon import *
from PIL_tex import tex

R, HC = .42, Vector((0, 0, 1.555))               # ban kinh dau, tam dau
SKIN, SKIN_SH = '#FFF6EA', '#E3CDEB'
TEAL, CREAM, SAND, CORAL, AMBER, HAIR = '#0FA79A', '#FFF0D0', '#E9BE7C', '#F2583E', '#FF9A1F', '#4B3672'

def ss(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

# ---------------- khuon mat: moi net la mot luoi, moi bieu cam la mot shape key ----------------
NS, NR = 20, 5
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
def arc(cx, cy, w, h, t, rot=0, skew=0):          # net cong day deu, dau tron; h>0: vong len
    f = lambda s: h * (1 - s * s) + skew * s; e = lambda s: t * max(0, 1 - abs(s) ** 6) ** .5
    return strip(cx, cy, w, lambda s: f(s) + e(s), lambda s: f(s) - e(s), rot)
def smile(cx, cy, w, top, bot, pad=0):            # mieng mo
    return strip(cx, cy, w + pad, lambda s: top * (1 - s * s) + pad * (1 - s ** 6), lambda s: -(bot + pad) * max(0, 1 - s * s) ** .55)
def wavy(cx, cy, w, h, t):                        # mieng run nghien rang
    e = lambda s: t * max(0, 1 - s ** 8) ** .5; f = lambda s: h * math.sin(s * 7.5)
    return strip(cx, cy, w, lambda s: f(s) + e(s), lambda s: f(s) - e(s))

EX, EY = .150, -.035                              # vi tri mat
FACES = ['binh_thuong', 'vui_ve', 'ngac_nhien', 'so_hai', 'tu_hao', 'chop_mat']
def none(cx, cy): return ell(cx, cy, .001, .001)
def face_shapes(e):
    d = {}
    for sd, k in ((1, 'L'), (-1, 'R')):
        x = sd * EX
        white = {'ngac_nhien': (.120, .124), 'so_hai': (.118, .118)}.get(e)
        d['VienMat' + k] = ell(x, EY, white[0] + .004, white[1] + .004) if white else none(x, EY)
        d['LongTrang' + k] = ell(x, EY, *white) if white else none(x, EY)
        d['ConNguoi' + k] = {'binh_thuong': ell(x, EY, .050, .074), 'vui_ve': ell(x, EY, .056, .082),
            'ngac_nhien': ell(x, EY + .004, .036, .046), 'so_hai': ell(x - sd * .014, EY - .008, .020, .025),
            'tu_hao': arc(x, EY - .022, .070, .046, .0125), 'chop_mat': arc(x, EY + .005, .060, -.02, .012)}[e]
        g = {'binh_thuong': 1, 'vui_ve': 1.15, 'ngac_nhien': .55}.get(e)
        d['DomTo' + k] = ell(x - .017 * (g or 1), EY + .032 * (g or 1) ** 1.2, .0165 * g, .0205 * g) if g else none(x, EY)
        d['DomNho' + k] = ell(x + .018 * g, EY - .032 * g, .008 * g, .010 * g) if g and e != 'ngac_nhien' else none(x, EY)
        by = .165
        d['LongMay' + k] = {'binh_thuong': arc(x, by, .072, .016, .0145, -sd * .06), 'vui_ve': arc(x, by + .022, .074, .032, .0145, -sd * .08),
            'ngac_nhien': arc(x, by + .050, .070, .040, .0140, -sd * .05), 'so_hai': arc(x * .96, by + .010, .072, -.012, .0145, -sd * .42),
            'tu_hao': arc(x, by + .032, .074, .030, .0150, .10) if sd > 0 else arc(x, by - .004, .074, .008, .0150, .10),
            'chop_mat': arc(x, by - .004, .072, .014, .0145, -sd * .06)}[e]
        bl = {'vui_ve': 1.15, 'tu_hao': 1.1, 'binh_thuong': .9, 'chop_mat': .9}.get(e)
        d['MaHong' + k] = ell(sd * .262, -.172, .040 * bl, .021 * bl) if bl else none(sd * .262, -.172)
    my = -.225
    M = {'binh_thuong': (arc(0, my, .045, -.018, .0105), 0, 0, 0), 'chop_mat': (arc(0, my, .045, -.018, .0105), 0, 0, 0),
         'vui_ve': (smile(0, my + .022, .092, -.016, .100, .010), smile(0, my + .022, .092, -.016, .100), ell(0, my - .058, .050, .026), 0),
         'ngac_nhien': (ell(0, my - .022, .043, .060), ell(0, my - .022, .033, .050), ell(0, my - .050, .022, .016), 0),
         'so_hai': (wavy(0, my - .005, .094, .0085, .036), 0, 0, wavy(0, my - .005, .082, .0085, .0245)),
         'tu_hao': (arc(.012, my + .004, .078, -.030, .0115, .10, .012), 0, 0, 0)}[e]
    d['MiengVien'] = M[0]
    d['MiengTrong'], d['Luoi'], d['Rang'] = [x or none(0, my) for x in M[1:]]
    for i in range(5):                            # vach giua ham rang
        x = -.054 + i * .027
        d['KeRang%d' % i] = strip(x, my - .005 + .0085 * math.sin(x / .082 * 7.5 * .87), .0032, lambda s: .024, lambda s: -.024) if e == 'so_hai' else none(0, my)
    d['MoHoi'] = strip(.312, -.190, .024, lambda s: .062 * (1 - abs(s)) ** 1.3 + .0, lambda s: -.028 * math.sqrt(max(0, 1 - s * s))) if e == 'so_hai' else none(.312, -.190)
    return d
LAYER = {'MaHong': (.0015, '#FFC2A8'), 'VienMat': (.0025, INK), 'LongTrang': (.004, '#FFFFFF'), 'ConNguoi': (.0055, INK), 'Dom': (.0072, '#FFFFFF'),
         'LongMay': (.006, HAIR), 'MiengVien': (.003, INK), 'MiengTrong': (.0042, '#8E1F4F'), 'Luoi': (.0055, '#FF7C7C'), 'Rang': (.0042, '#FFFFFF'), 'KeRang': (.0055, INK), 'MoHoi': (.004, '#6CC9F2')}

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
    collection('Tigi'); joints(); arm = armature()
    def skin(o, w):
        """w: ten xuong, hoac ham(diem)->{xuong: trong so}"""
        for v in o.data.vertices:
            for b, x in ({w: 1} if isinstance(w, str) else w(v.co)).items():
                if x > 0: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], x, 'REPLACE')
        m = o.modifiers.new('Khop', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True
        o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = arm; return o
    T = T_CHAR
    sk = toon('T_Da', SKIN, kind='skin', shade=SKIN_SH); skb = toon('T_DaTay', SKIN, kind='char', shade=SKIN_SH)
    cloth = lambda n, c, sh='#A894D8': toon('T_' + n, c, kind='char', shade=sh)
    hair = toon('T_Toc', HAIR, kind='skin', shade='#8C7CB8'); amber = cloth('Gong', AMBER, '#E08A78')
    cream, coral, sand = cloth('Kem', CREAM, '#D8C0DC'), cloth('Giay', CORAL, '#C08AB8'), cloth('Quan', SAND, '#C9A0C0')
    teal = cloth('Ao', TEAL)

    # --- dau ---
    skin(ball('Dau', HC, R, sk, t=T * 1.15, n=64), 'dau'); build_face(skin)
    for sd in (1, -1):
        skin(ball('Tai', HC + Vector((sd * .425, .03, -.05)), (.042, .055, .075), sk, t=T), 'dau')
    # --- toc bo luoi 5:5: hai nua rieng, duong re ngoi la vien giua hai nua ---
    def sph(lon, lat, r): a, b = math.radians(lon), math.radians(lat); return HC + Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * r
    for sd in (1, -1):
        NP, NTT = 40, 16; vs, fs = [], []
        def low(ph):                              # mep duoi cua mang toc theo goc quanh dau
            pts = [(0, 68), (30, 50), (60, 28), (80, 8), (102, 0), (128, -18), (180, -26)]
            for (a, x), (b, y) in zip(pts, pts[1:]):
                if ph <= b: f = ss((ph - a) / (b - a)); return x + (y - x) * f
        for i in range(NP + 1):
            ph = 180 * i / NP; lo = low(ph) + (5 * abs(math.sin(math.radians(ph * 5))) if ph > 95 else 0)
            for j in range(NTT + 1):
                la = 90 + (lo - 90) * j / NTT; thick = .070 * math.sin(math.pi * min(1, .18 + .82 * (1 - j / NTT)) / 1.25) ** .6 if j < NTT else .012
                p = sph(sd * ph, la, R + thick); p = HC + (p - HC) * (1 - .055 * max(0, 1 - abs(p.x) / .05)); p.x = sd * max(sd * p.x, .0008); vs.append(p)
        for i in range(NP):
            for j in range(NTT):
                q = (i * (NTT + 1) + j, i * (NTT + 1) + j + 1, (i + 1) * (NTT + 1) + j + 1, (i + 1) * (NTT + 1) + j)
                fs.append(q if sd > 0 else q[::-1])
        skin(mesh('TocNen', vs, fs, hair, t=T * .8, sharp=0), 'dau')
        locks = [([(2, 89), (50, 78), (92, 48), (110, 14), (117, -6), (130, -13)], .115, .052),
                 ([(1, 81), (28, 71), (58, 47), (80, 18), (88, 0), (101, -7)], .108, .066),
                 ([(1, 70), (21, 60), (43, 42), (60, 22), (67, 9), (80, 3)], .088, .074)]
        for n, (P, w, h) in enumerate(locks):
            pts = [sph(sd * lo, la, R + h * (.75 if i == 0 else 1) + (.050 if i == len(P) - 1 else .012 if i == len(P) - 2 else 0)) for i, (lo, la) in enumerate(P)]
            f = lambda s, w=w: w * (.50 + .50 * ss(s / .35)) * (1 - ss((s - .62) / .42) * .90)
            skin(tube('TocLon%d' % n, pts, f, hair, n=20, steps=40, t=T * .8, up=lambda p: (p - HC).normalized(), flat_=.42), 'dau')
            for v in COLL[0].objects[-1].data.vertices: v.co.x = sd * max(sd * v.co.x, .0008)
            path = smooth_path(pts, 60)
            def net(off, a, b, dz=.002):              # net ve nam sat mat lon toc; off: lech ngang -1..1
                out = []
                for i in range(a, b, 2):
                    p = path[i]; r_ = (p - HC).normalized(); t_ = (path[i + 1] - path[i - 1]).normalized(); w_ = f(i / 59)
                    out.append(p + t_.cross(r_) * w_ * off + r_ * (w_ * .42 * math.sqrt(1 - off * off) + dz))
                return out
            for off, a, b in ((-.50, 10, 50), (.12, 22, 54), (.55, 14, 44)):
                skin(tube('TocNet', net(off * sd, a, b), lambda s: .0048 * math.sin(math.pi * (.06 + .90 * s)) ** .7, flat('Phang' + INK, INK), n=6, steps=26, t=0), 'dau')
            skin(tube('TocSang', net(-.18 * sd, 9, 34), lambda s: .0135 * math.sin(math.pi * (.08 + .84 * s)), flat('PhangTocSang', '#8F74CC'), n=8, steps=24, t=0, flat_=.3, up=lambda p: (p - HC).normalized()), 'dau')
    skin(tube('DuongRe', [HC + Vector((0, -math.cos(a), math.sin(a))) * (R + (.030 if a < 1.18 else .054)) for a in np.linspace(math.radians(63), math.radians(150), 16)], .0066, flat('Phang' + INK, INK), n=8, t=0), 'dau')
    # --- kinh tron to ---
    gr, yaw = .142, math.radians(17)
    for sd in (1, -1):
        c = HC + Vector((sd * .160, -.432, EY + .003)); ex = Vector((math.cos(yaw), sd * math.sin(yaw), 0))
        ring = [c + ex * (gr * math.cos(a)) + Vector((0, 0, gr * 1.0 * math.sin(a))) for a in [2 * math.pi * i / 48 for i in range(48)]]
        skin(tube('GongKinh', ring, .0125, amber, n=10, closed=True, t=T * .5), 'dau')
        o = c + ex * (sd * gr)
        skin(tube('CangKinh', [o, HC + Vector((sd * .405, -.20, EY + .02)), HC + Vector((sd * .452, .02, EY + .02))], .0095, amber, n=8, t=T * .5), 'dau')
        n_ = Vector((sd * math.sin(yaw), -math.cos(yaw), 0))
        gl = [c + ex * (.105 * math.cos(a)) + Vector((0, 0, .105 * math.sin(a))) + n_ * .001 for a in np.linspace(math.radians(118), math.radians(158), 8)]
        skin(tube('LoeKinh', gl, .0065, flat('PhangTrang', '#FFFFFF'), n=6, t=0), 'dau')
    skin(tube('CauKinh', [HC + Vector((-.024, -.474, EY + .03)), HC + Vector((0, -.484, EY + .045)), HC + Vector((.024, -.474, EY + .03))], .0105, amber, n=8, t=T * .5), 'dau')

    # --- than ---
    skin(lathe('Co', [(.085, 0), (.085, .12)], (0, 0, 1.08), skb, t=T), 'than')
    def tw(p): x = ss((p.z - .70) / .2); return {'hong': 1 - x, 'than': x}
    prof = [(.150, .600), (.196, .612), (.206, .65), (.209, .72), (.210, .80), (.213, .90), (.214, .99), (.205, 1.06), (.180, 1.115), (.140, 1.15), (.095, 1.165)]
    skin(lathe('AoThan', smooth_prof(prof), (0, 0, 0), toon('T_AoThan', img=tex('ao'), kind='char', shade='#A894D8'), n=48, t=T, sharp=0, sy=.76), tw)
    skin(lathe('GauAo', [(.188, .575), (.206, .583), (.211, .61), (.206, .637), (.19, .645)], (0, 0, 0), toon('T_Gau', img=tex('gau'), kind='char', shade='#A894D8'), n=48, t=T, sharp=0, sy=.77), 'hong')
    skin(tube('CoAo', [(.108 * math.cos(a), .092 * math.sin(a), 1.150) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], .026, cream, n=12, closed=True, t=T * .8), 'than')
    skin(lathe('Hong', [(.10, .50), (.17, .53), (.188, .59), (.18, .64)], (0, 0, 0), sand, n=40, t=T, sharp=0, sy=.74), 'hong')

    for sd, k in ((1, 'L'), (-1, 'R')):
        s, e, w, d = JO['vai' + k], JO['khuyu' + k], JO['co_tay' + k], JO['tay_d' + k]
        def aw(p, s=s, d=d, k=k): x = ss(((p - s).dot(d) - .150) / .19); return {'bap_tay.' + k: 1 - x, 'cang_tay.' + k: x}
        skin(tube('TayAo', [s, w - d * .02], lambda x: .083 - .015 * x, toon('T_TayAo', img=tex('tayao'), kind='char', shade='#A894D8'), n=28, steps=30, t=T), aw)
        skin(tube('CoTay', [w - d * .030, w + d * .004], .0775, cream, n=24, steps=6, t=T * .8), 'cang_tay.' + k)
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
        skin(tube('LaiQuan', [m + Vector((0, 0, .055)), m + Vector((0, 0, .085))], .098, cloth('Lai', '#F7DDA8', '#D0AACB'), n=28, steps=6, t=T * .8, flat_=.98, round_=False), 'cang_chan.' + k)
        skin(tube('CoChan', [m - Vector((0, 0, .03)), m + Vector((0, 0, .06))], .055, cream, n=16, t=T * .8), 'cang_chan.' + k)
        fc = lambda y, z: Vector((m.x + sd * .008, y, z))
        skin(tube('Giay', [fc(.045, .062), fc(-.03, .068), fc(-.125, .055)], lambda x: .070 + .012 * math.sin(math.pi * x), coral, n=24, t=T, up=lambda p: Vector((0, 0, 1)), flat_=.82), 'ban_chan.' + k)
        skin(tube('De', [fc(.05, .018), fc(-.04, .018), fc(-.135, .018)], lambda x: .078 + .010 * math.sin(math.pi * x), cream, n=24, t=T * .8, up=lambda p: Vector((0, 0, 1)), flat_=.24), 'ban_chan.' + k)
        for i in range(2):
            y = -.075 - i * .034
            skin(tube('DayGiay', [fc(y, .062) + Vector((x, 0, z)) for x, z in ((-.04, .052 - i * .004), (0, .068 - i * .005), (.04, .052 - i * .004))], .0085, cream, n=8, t=T * .35), 'ban_chan.' + k)
    return arm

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
