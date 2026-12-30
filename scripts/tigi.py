"""Nhan vat chinh TIGI: dung hinh, khop xuong, bon khuon mat, cac tu the."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_toon import *
from PIL_tex import tex

R, HC = .42, Vector((0, 0, 1.600))               # ban kinh dau, tam dau
INK = '#0D0626'                                  # vien nhan vat: gan den, dam hon vien do vat
def bong(goc, dich):                             # he so nhan de mau goc thanh dung mau bong mong muon
    return tuple(min(1, b / max(a, 1e-3)) for a, b in zip(rgb(goc), rgb(dich)))
SKIN, SKIN_D = '#FFDFB2', '#FFB682'
XANH, XANH_D, XANH_L, TRANG, SAND, DO = '#04964E', '#036B45', '#3FD37F', '#FFFFFA', '#E9BE7C', '#E8483F'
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

EX, EY = .172, -.048                              # vi tri mat
FACES = ['binh_thuong', 'vui_ve', 'ngac_nhien', 'so_hai', 'tu_hao', 'chop_mat']
def none(cx, cy): return ell(cx, cy, .001, .001)
def vmieng(cx, cy, w, dip, dep, pad=0):           # mieng cuoi to, thu nho ve phia cam
    return strip(cx, cy, w + pad, lambda s: -dip * (1 - s * s) + .004 * s + pad * max(0, 1 - s ** 8), lambda s: -(dep + pad * 1.2) * max(0, 1 - abs(s) ** 2.3) ** .72 - pad * .4 * max(0, 1 - s ** 8))
def face_shapes(e):
    d = {}
    for sd, k in ((1, 'L'), (-1, 'R')):
        x = sd * EX
        white = {'ngac_nhien': (.133, .136), 'so_hai': (.131, .131)}.get(e)
        d['VienMat' + k] = ell(x, EY, white[0] + .004, white[1] + .004) if white else arc(x, EY + .012, .086, .006, .0125) if e == 'tu_hao' else none(x, EY)
        d['LongTrang' + k] = ell(x, EY, *white) if white else none(x, EY)
        d['ConNguoi' + k] = {'binh_thuong': ell(x, EY, .054, .078), 'vui_ve': arc(x, EY - .028, .098, .074, .0140),
            'ngac_nhien': ell(x, EY + .004, .040, .050), 'so_hai': ell(x - sd * .016, EY - .008, .022, .027),
            'tu_hao': strip(x + .010, EY + .010, .056, lambda s: .006, lambda s: -.080 * math.sqrt(max(0, 1 - s * s))), 'chop_mat': arc(x, EY + .005, .072, -.024, .0135)}[e]
        g = {'binh_thuong': 1, 'ngac_nhien': .6}.get(e)
        d['DomTo' + k] = ell(x - .018 * g, EY + .033 * g, .0175 * g, .0215 * g) if g else ell(x - .008, EY - .018, .0135, .0135) if e == 'tu_hao' else none(x, EY)
        d['DomNho' + k] = ell(x + .019, EY - .034, .0085, .0105) if e == 'binh_thuong' else none(x, EY)
        bx, by = sd * .162, .160                  # long may day, den, dau trong thap hon mot chut
        d['LongMay' + k] = {'binh_thuong': arc(bx, by - .012, .104, .020, .0195, 0, sd * .004), 'vui_ve': arc(bx, by, .100, .036, .0205, 0, -sd * .005),
            'ngac_nhien': arc(bx, by + .062, .098, .044, .0190, 0, sd * .002), 'so_hai': arc(bx * .95, by + .026, .100, -.010, .0195, -sd * .36),
            'tu_hao': arc(bx, by + .038, .102, .040, .0200, 0, .010) if sd > 0 else arc(bx, by + .002, .102, .006, .0200, 0, -.008),
            'chop_mat': arc(bx, by - .016, .104, .018, .0195, 0, sd * .004)}[e]
    my = -.235
    M = {'binh_thuong': (arc(0, my, .055, -.022, .0125), 0, 0, 0), 'chop_mat': (arc(0, my, .055, -.022, .0125), 0, 0, 0),
         'vui_ve': (vmieng(0, -.212, .092, .012, .146, .0125), vmieng(0, -.212, .092, .012, .146), strip(0, -.212, .066, lambda s: -.075 - .0175 * s * s, lambda s: -.146 * (1 - abs(s * .717) ** 2.3) ** .72), 0),
         'ngac_nhien': (ell(0, my - .030, .050, .070), ell(0, my - .030, .038, .058), ell(0, my - .064, .024, .017), 0),
         'so_hai': (wavy(0, my - .010, .104, .009, .041), 0, 0, wavy(0, my - .010, .091, .009, .028)),
         'tu_hao': (arc(.016, my, .088, -.034, .0135, .10, .014), 0, 0, 0)}[e]
    d['MiengVien'] = M[0]
    d['MiengTrong'], d['Luoi'], d['Rang'] = [x or none(0, my) for x in M[1:]]
    for i in range(5):                            # vach giua ham rang
        x = -.060 + i * .030
        d['KeRang%d' % i] = strip(x, my - .010 + .009 * math.sin(x / .091 * 7.5 * .87), .0036, lambda s: .027, lambda s: -.027) if e == 'so_hai' else none(0, my)
    d['MoHoi'] = strip(.272, .215, .021, lambda s: .055 * (1 - abs(s)) ** 1.3, lambda s: -.026 * math.sqrt(max(0, 1 - s * s))) if e == 'so_hai' else none(.272, .215)
    return d
LAYER = {'VienMat': (.0025, INK), 'LongTrang': (.004, '#FFFFFF'), 'ConNguoi': (.0055, '#1F0F38'), 'Dom': (.0072, '#FFFFFF'),
         'LongMay': (.006, INK), 'MiengVien': (.009, INK), 'MiengTrong': (.0102, '#8E122D'), 'Luoi': (.0115, '#FF7890'), 'Rang': (.0102, '#FFFFFF'), 'KeRang': (.0115, INK), 'MoHoi': (.004, '#4FB9EE')}

# khau hinh khi noi: chi doi mieng, mat van giu cam xuc. (nua rong, tren, duoi, do vuong, luoi, rang)
NOI = {'m_a': (.076, .012, .116, 2.4, 1, 1), 'm_e': (.088, .010, .062, 2.6, 0, 1), 'm_o': (.046, .014, .078, 2.0, 1, 0), 'm_u': (.029, .004, .042, 2.0, 0, 0)}
def noi_shapes(e):
    w, t, b, k, l, r = NOI[e]; my = -.238; g = lambda s, p=0: max(0, 1 - abs(s) ** k) ** (1 / k)
    o = lambda p: strip(0, my, w + p, lambda s: (t + p) * g(s), lambda s: -(b + p) * g(s))
    return {'MiengVien': o(.0125), 'MiengTrong': o(0),
            'Luoi': strip(0, my, w * .66, lambda s: -b * (.66 + .16 * s * s), lambda s: -b * .985 * g(s * .66)) if l else None,
            'Rang': strip(0, my, w * .74, lambda s: t * g(s * .74), lambda s: -.010 - .004 * (1 - s ** 4)) if r else None}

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
        if nm in ('MiengVien', 'MiengTrong', 'Luoi', 'Rang'):
            # khi ngam, long mieng nam ngay duoi net mieng de mo ra la thay lien
            an = [on_head(u, v, .0086) for u, v in none(0, -.257)]
            if nm != 'MiengVien':                 # khi ngam: mot soi manh nam doc theo net mieng, nen mo he van giu vien moi mong deu
                r_ = {'MiengTrong': 1, 'Luoi': .62, 'Rang': .70}[nm]; an0 = [on_head(u, v, .0086) for u, v in arc(0, -.235, .055 * r_, -.022 * r_ * r_, .0006)]
                an0 = [p - Vector((0, 0, .022 * (1 - r_ * r_))) for p in an0]
                for q in (o.data.vertices, o.data.shape_keys.key_blocks['Goc'].data, o.data.shape_keys.key_blocks['chop_mat'].data):
                    for a, b in zip(q, an0): a.co = b
            for e in NOI:
                k = o.shape_key_add(name=e, from_mix=False); pts = noi_shapes(e)[nm]
                for a, b in zip(k.data, [on_head(u, v, .0115 if nm == 'Rang' else eps) for u, v in pts] if pts else an): a.co = b     # lop mieng noi cao .009 de khong chim vao da khi mo nua chung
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
        b('ban_tay.' + k, w, w + d * .09, 'cang_tay.' + k, True)
        for n, (p, q, r) in ngon_diem(k).items(): b(n + '.' + k, p, q, 'ban_tay.' + k); b(n + 'b.' + k, q, r, n + '.' + k, True)
        b('dui.' + k, JO['hong' + k], JO['goi' + k], 'hong'); b('cang_chan.' + k, JO['goi' + k], JO['mat_ca' + k], 'dui.' + k, True)
        b('ban_chan.' + k, JO['mat_ca' + k], JO['mat_ca' + k] + Vector((0, -.17, -.06)), 'cang_chan.' + k, True)
    bpy.ops.object.mode_set(mode='OBJECT'); o.show_in_front = True
    for p in o.pose.bones: p.rotation_mode = 'QUATERNION'
    return o

# ---------------- ban tay: mot khoi lien, ba ngon va ngon cai, moi ngon hai dot ----------------
def ngon_diem(k):
    """Goc, giua, dau cua tung ngon o tu the nghi. Ngon 1 (tro) ve phia truoc, ngon cai o truoc cung."""
    w, d, y = JO['co_tay' + k], JO['tay_d' + k], Vector((0, 1, 0)); D = {}
    for n, (b, s0, a, l1, l2) in enumerate(((.122, -.050, -17, .046, .046), (.132, .006, 0, .052, .050), (.118, .060, 17, .040, .040)), 1):
        e = d * math.cos(math.radians(a)) + y * math.sin(math.radians(a)); p = w + d * b + y * s0; D['ngon%d' % n] = (p, p + e * l1, p + e * (l1 + l2))
    e, g = (d * math.cos(math.radians(a)) - y * math.sin(math.radians(a)) for a in (58, 34)); p = w + d * .052 - y * .046; q = p + e * .050; D['cai'] = (p, q, q + g * .046)
    return D
def ban_tay(k, sd, mat, T, skin):
    w, d = JO['co_tay' + k], JO['tay_d' + k]; D = ngon_diem(k); y = Vector((0, 1, 0)); tam = []
    tam.append(ball('tam', w + d * .080, (.043, .076, .068), mat, t=0, n=32)); tam.append(tube('tam', [w - d * .01, w + d * .06], .047, mat, n=24, t=0))
    for n, (a, b, c) in D.items():
        r = .0315 if n == 'cai' else .0290; e = (b - a).normalized()
        tam.append(tube('tam', [a - e * .030, a, b, c], lambda s, r=r: r * (1.04 - .10 * s), mat, n=20, steps=20, t=0))
    # tron cac khoi thanh mot luoi lien, lam min cho noi
    b = bmesh.new()
    for o in tam: b.from_mesh(o.data); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('tam'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('tam', me); COLL[0].objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0048; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 7
    bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = ev.to_mesh()
    vs, fs = [v.co.copy() for v in q.vertices], [tuple(p.vertices) for p in q.polygons]; ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    def nang(p):
        def xa(a, c): t = max(0, min(1, (p - a).dot(c - a) / (c - a).length_squared)); return (p - a - (c - a) * t).length
        n = min(D, key=lambda n: min(xa(D[n][0], D[n][1]), xa(D[n][1], D[n][2]))); a, g, c = D[n]
        e1, e2 = (g - a).normalized(), (c - g).normalized(); x = ss(((p - a).dot(e1) + .016) / .032); z = ss(((p - g).dot(e2) + .016) / .032)
        return {'ban_tay.' + k: 1 - x, n + '.' + k: x * (1 - z), n + 'b.' + k: x * z}
    return skin(mesh('BanTay', vs, fs, mat, t=T * .8, sharp=0), nang)

# (gap dot goc, gap dot dau, xoe ngang) theo do; am = uon nguoc ra sau
NGON = {'tha': dict(cai=(8, 14, 0), ngon1=(12, 18, 4), ngon2=(18, 24, 0), ngon3=(25, 28, -4)),      # buong tay tu nhien
        'xoe': dict(cai=(-6, -4, 12), ngon1=(-4, 2, 7), ngon2=(-6, 2, 0), ngon3=(-3, 5, -9)),       # hao hung, giat minh
        'vay': dict(cai=(0, 6, 8), ngon1=(1, 6, 2), ngon2=(4, 9, 0), ngon3=(8, 12, -3)),
        'khum': dict(cai=(8, 12, 4), ngon1=(10, 18, 4), ngon2=(13, 20, 0), ngon3=(17, 24, -4)),   # khum tay ben mieng, ben tai
        'sap': dict(cai=(-4, 4, 16), ngon1=(6, 14, 3), ngon2=(6, 16, 0), ngon3=(8, 18, -4)),         # mo tay, sap nam
        'cam': dict(cai=(34, 50, -8), ngon1=(50, 66, 0), ngon2=(50, 66, 0), ngon3=(50, 66, 0)),     # nam quanh thanh tron
        'chi': dict(cai=(38, 40, -8), ngon1=(-2, 2, 0), ngon2=(78, 92, 0), ngon3=(82, 92, 0)),
        'nam': dict(cai=(18, 24, -4), ngon1=(58, 72, 0), ngon2=(60, 74, 0), ngon3=(62, 74, 0))}
def gap_ngon(arm, k, n, a, b, x):
    """Gap ngon tay n cua tay k: a, b la do gap hai dot, x la do xoe (duong: ve phia ngon cai)."""
    sd = 1 if k == 'L' else -1; d = Vector((sd * .20, 0, -1)).normalized(); long_ = d.cross(Vector((0, 1, 0))); long_ = long_ if long_.x * sd < 0 else -long_
    for ten, g, xo in ((n, a, x), (n + 'b', b, 0)):
        pb = arm.pose.bones[ten + '.' + k]; M = pb.bone.matrix_local.to_3x3().normalized(); e = M @ Vector((0, 1, 0))
        q = Matrix.Rotation(math.radians(g), 3, e.cross(long_).normalized()) @ Matrix.Rotation(math.radians(xo), 3, d.cross(Vector((0, -1, 0))).normalized())
        pb.rotation_quaternion = (M.transposed() @ q @ M).to_quaternion()
def dat_ban_tay(arm, k, ngon, cai):
    """Dat huong ban tay truc tiep: ngon = huong cac ngon chi toi, cai = huong phia ngon cai (he truc nhan vat)."""
    bpy.context.view_layer.update(); sd = 1 if k == 'L' else -1; d = Vector((sd * .20, 0, -1)).normalized(); y = Vector((0, -1, 0))
    n = Vector(ngon).normalized(); c = Vector(cai); c = (c - n * c.dot(n)).normalized()
    A = Matrix((d, y, d.cross(y))).transposed(); B = Matrix((n, c, n.cross(c))).transposed(); pb = arm.pose.bones['ban_tay.' + k]
    M = (B @ A.transposed() @ pb.bone.matrix_local.to_3x3()).to_4x4(); M.translation = pb.head; pb.matrix = M; bpy.context.view_layer.update()
def diem_cam(k, r):
    """Cho nam mot thanh tron ban kinh r, o tu the nghi: (tam, huong ve phia ngon cai)."""
    sd = 1 if k == 'L' else -1; w, d = JO['co_tay' + k], JO['tay_d' + k]; long_ = d.cross(Vector((0, 1, 0))); long_ = long_ if long_.x * sd < 0 else -long_
    return w + d * .116 + long_ * (.040 + r), Vector((0, -1, 0))
def dat_ngon(arm, k, ten):
    for n, v in NGON[ten].items(): gap_ngon(arm, k, n, *v)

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
    sk = toon('T_Da', SKIN, kind='skin', shade=bong(SKIN, SKIN_D)); skb = toon('T_DaCo', SKIN, kind='char', shade=bong(SKIN, SKIN_D)); skh = toon('T_DaTay', SKIN, kind='skin', shade=bong(SKIN, SKIN_D))
    cloth = lambda n, c, d: toon('T_' + n, c, kind='char', shade=bong(c, d))
    den = cloth('Gong', DEN, '#16151F')
    trang, do, sand = cloth('Trang', TRANG, '#D5CDE6'), cloth('Giay', DO, '#A82B45'), cloth('Quan', SAND, '#C08F66'); xanh, xanhd = cloth('Ao', XANH, XANH_D), cloth('AoDam', XANH_D, '#02503A')

    # --- dau ---
    skin(ball('Dau', HC, R, sk, t=T * 1.15, n=96), 'dau'); build_face(skin)
    for sd in (1, -1):
        skin(ball('Tai', HC + Vector((sd * .440, -.03, -.105)), (.072, .050, .108), sk, t=T), 'dau'); skin(ball('TaiTrong', HC + Vector((sd * .452, -.068, -.105)), (.036, .022, .068), flat('PhangTai', SKIN_D), t=0), 'dau')
    # vien cam: chom cau mau muc duoi day dau, de cam tach khoi co
    rc = R + T * 1.15; cam = [(rc * math.sin(a), -rc * math.cos(a)) for a in np.linspace(.01, math.radians(24), 8)]
    skin(lathe('VienCam', cam + [(cam[-1][0] * .9, cam[-1][1] + .004)], HC, flat('Phang' + INK, INK), n=48, t=0, sharp=0), 'dau')
    # --- dau troc: vet bong trang phia tren ben trai khung hinh ---
    c_ = NR + 1; fs = [(i * c_ + j, (i + 1) * c_ + j, (i + 1) * c_ + j + 1, i * c_ + j + 1) for i in range(NS) for j in range(NR)]
    for pts in (arc(-.174, .322, .066, .012, .0190, math.radians(29)), ell(-.279, .243, .0185, .0185)):
        skin(mesh('BongDau', [on_head(u, v, .003) for u, v in pts], fs, flat('PhangTrang', '#FFFFFF'), t=0, sharp=0), 'dau')
    # --- kinh tron to ---
    gr, yaw = .152, math.radians(17)
    for sd in (1, -1):
        c = HC + Vector((sd * EX, -.428, EY)); ex = Vector((math.cos(yaw), sd * math.sin(yaw), 0))
        ring = [c + ex * (gr * math.cos(a)) + Vector((0, 0, gr * 1.0 * math.sin(a))) for a in [2 * math.pi * i / 48 for i in range(48)]]
        skin(tube('GongKinh', ring, .0118, den, n=10, closed=True, t=T * .45), 'dau')
        o = c + ex * (sd * (gr + .012))
        skin(tube('BanLe', [o, o + Vector((sd * .055, .035, 0))], .0215, den, n=12, steps=4, t=T * .45), 'dau')
        skin(tube('BanLeSang', [o + Vector((sd * .008, -.021, 0)), o + Vector((sd * .040, 0, 0))], .0065, flat('PhangTrang', '#FFFFFF'), n=6, steps=2, t=0), 'dau')
        skin(tube('CangKinh', [o + Vector((sd * .05, .03, 0)), HC + Vector((sd * .412, -.17, EY)), HC + Vector((sd * .418, -.09, EY))], .0115, den, n=8, t=T * .45), 'dau')
        n_ = Vector((sd * math.sin(yaw), -math.cos(yaw), 0))
        gl = [c + ex * (gr * math.cos(a)) + Vector((0, 0, gr * math.sin(a))) + n_ * .0125 for a in np.linspace(math.radians(40), math.radians(140), 16)]
        skin(tube('LoeKinh', gl, lambda s: .0045 * math.sin(math.pi * (.05 + .9 * s)), flat('PhangXam', '#8C8B99'), n=6, t=0), 'dau')
    skin(tube('CauKinh', [HC + Vector((-.030, -.468, EY + .012)), HC + Vector((0, -.478, EY + .026)), HC + Vector((.030, -.468, EY + .012))], .0125, den, n=8, t=T * .5), 'dau')

    # --- than ---
    skin(lathe('Co', [(.085, 0), (.085, .12)], (0, 0, 1.08), skb, t=T), 'than')
    def tw(p): x = ss((p.z - .70) / .2); return {'hong': 1 - x, 'than': x}
    prof = [(.150, .600), (.196, .612), (.206, .65), (.209, .72), (.210, .80), (.213, .90), (.214, .99), (.205, 1.06), (.180, 1.115), (.140, 1.15), (.095, 1.165)]
    skin(lathe('AoThan', smooth_prof(prof), (0, 0, 0), toon('T_AoThan', img=tex('ao'), kind='char', shade=(.60, .50, .62)), n=48, t=T, sharp=0, sy=.76), tw)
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
        def aw(p, s=s, d=d, k=k): x = ss(((p - s).dot(d) - .105) / .28); return {'bap_tay.' + k: 1 - x, 'cang_tay.' + k: x}
        skin(tube('TayAo', [s, w - d * .02], lambda x: .083 - .015 * x, toon('T_TayAo', img=tex('tayao'), kind='char', shade=bong(XANH, XANH_D)), n=28, steps=30, t=T), aw)
        skin(tube('CoTay', [w - d * .030, w + d * .004], .0775, xanhd, n=24, steps=6, t=T * .8), 'cang_tay.' + k)
        ban_tay(k, sd, skh, T, skin)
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
    'dung': dict(tay=[((.26, -.02, -1), (.12, -.26, -1), 58)] * 2),
    'vay_tay': dict(R=((-.80, -.10, -.22), (-.42, -.20, .95), -70), L=((.34, .02, -1), (.10, -.40, -1), 62), than=(-.05, 0, 1), dau=(.07, -.02, 1), chan=True, R_ngon='vay'),
    'ngac_nhien': dict(tay=[((.72, -.12, -.52), (.34, -.30, .95), 80)] * 2, than=(0, .05, 1), dau=(0, .04, 1), ngon='xoe'),
    'so_hai': dict(tay=[((.52, -.42, -.80), (-.12, -.66, .62), 50)] * 2, than=(0, -.10, 1), dau=(.05, .05, 1), ngon='khum', chan='kep'),
    'tu_hao': dict(tay=[((.86, .10, -.62), (-.74, -.34, -.50), 0)] * 2, than=(0, .07, 1), dau=(-.05, .10, 1), ngon='nam'),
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
        if k + '_tay' in P: dat_ban_tay(arm, k, *P[k + '_tay'])
        dat_ngon(arm, k, P.get(k + '_ngon', P.get('ngon', 'tha')))
    if P.get('chan') is True:
        aim(arm, 'dui.L', (.16, -.10, -1)); aim(arm, 'cang_chan.L', (.10, .10, -1)); aim(arm, 'ban_chan.L', (.35, -1, -.35)); aim(arm, 'ban_chan.R', (-.18, -1, -.35))
    if P.get('chan') == 'kep':
        for sd, k in ((1, 'L'), (-1, 'R')):
            aim(arm, 'dui.' + k, (-sd * .02, -.30, -1)); aim(arm, 'cang_chan.' + k, (sd * .05, .32, -1)); aim(arm, 'ban_chan.' + k, (-sd * .12, -1, -.35))
    bpy.context.view_layer.update()
