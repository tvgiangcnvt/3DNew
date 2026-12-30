"""Dien xuat: chuyen tu the co da, doi net mat qua mot cai chop mat, nhun nguoi. Dung lai cho moi video."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tigi import *
from mathutils import Quaternion
CHAM = {'bap_tay': 0, 'cang_tay': 1, 'ban_tay': 2, 'ngon': 3, 'dau': 1}     # tung khuc cham hon nhau vai khung cho mem

def chup(arm, name):
    """Doc goc xoay moi xuong cua mot tu the. Chan lay tu the dung de ban chan khong truot."""
    set_pose(arm, name); q = {b.name: b.rotation_quaternion.copy() for b in arm.pose.bones}; return q
def tron(a, b, e):
    """Xoay tu a den b; e co the vuot 1 mot chut (vuot da)."""
    d = a.inverted() @ b
    if d.w < 0: d.negate()
    ax, g = d.to_axis_angle(); return a @ Quaternion(ax, g * e)
def vuot(t, c=1.3): t = max(0, min(1, t)); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def noi(keys, f):
    """Noi muot giua cac moc (khung, gia tri)."""
    if f <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b: return x + (y - x) * ss((f - a) / (b - a))
    return keys[-1][1]
def tu_the(P, TL, f, bone):
    """TL: [(khung bat dau, ten tu the, so khung chuyen)]"""
    d = CHAM.get(bone.split('.')[0], 0); q = P[TL[0][1]][bone]
    for f0, n, dur in TL[1:]:
        if f - d >= f0: q = tron(q, P[n][bone], vuot((f - d - f0) / dur))
    return q
def net_mat(FL, f):
    """FL: [(khung, ten)]; doi mat = 2 khung nham lai, 2 khung mo ra. Tra ve {ten: gia tri}."""
    cur = FL[0][1]; w = {cur: 1.}
    for f0, n in FL[1:]:
        t = f - f0
        if t < 0: break
        w = {cur: .4, 'chop_mat': .6} if t == 0 else {'chop_mat': 1.} if t == 1 else {'chop_mat': .35, n: .65} if t == 2 else {n: 1.}
        cur = n
    return w
def dat_mat(arm, w, f):
    for o in parts(arm):
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value = w.get(k.name, 0.); k.keyframe_insert('value', frame=f)

# ---------------- noi: mat theo net mat, mieng theo khau hinh ----------------
def la_mieng(o): return any(o.name.startswith('Mat_' + n) for n in ('Mieng', 'Luoi', 'Rang', 'KeRang'))
def dat_mat_noi(arm, w, m, noi_, f):
    """w: net mat; m: khau hinh cua khung nay; noi_: 1 = mieng theo loi thoai, 0 = mieng theo net mat."""
    for o in parts(arm):
        if not o.data.shape_keys: continue
        for k in o.data.shape_keys.key_blocks[1:]:
            k.value = w.get(k.name, 0.) * (1 - noi_) + m.get(k.name, 0.) * noi_ if la_mieng(o) else w.get(k.name, 0.); k.keyframe_insert('value', frame=f)

# ---------------- quay ban that: may dung yen, nen render mot lan, moi khung chi render vung nhan vat ----------------
def quay(S, out, vung, khungs, ten='Tigi', W=1600, H=900):
    import time; X0, X1, Y0, Y1 = vung; os.makedirs(out, exist_ok=True)
    def load(p):
        im = bpy.data.images.load(p); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)
    def save(a, p):
        im = bpy.data.images.new('tam', W, H); im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    def mep(n, a, b, w=30):
        i = np.arange(n); m = np.ones(n)
        if a > 0: m = np.minimum(m, (i - a) / w)
        if b < n: m = np.minimum(m, (b - 1 - i) / w)
        return np.clip(m, 0, 1)
    def shoot(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
    T = bpy.data.collections[ten]; T.hide_render = True; shoot(out + '/nen.png'); nen = load(out + '/nen.png'); T.hide_render = False
    r = S.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = X0 / W, X1 / W, Y0 / H, Y1 / H
    m = (mep(H, Y0, Y1)[:, None] * mep(W, X0, X1)[None, :])[..., None]
    for f in khungs:
        p = f'{out}/{f:04d}.png'; t = time.time(); S.frame_set(f); shoot(p); a = load(p) * m + nen * (1 - m); a[..., 3] = 1; save(a, p); print('KHUNG', f, round(time.time() - t, 1), flush=True)

# ---------------- chuyen dong mem: moi xuong la mot lo xo duoi theo tu the dich ----------------
# (toc do, do ham): vai nhanh hon cang tay, cang tay nhanh hon ban tay, ngon tay cuoi cung
LO_XO = {'hong': (.42, .9), 'than': (.40, .8), 'dau': (.40, .78), 'bap_tay': (.40, .82), 'cang_tay': (.36, .74), 'ban_tay': (.36, .70), 'cai': (.44, .66), 'ngon1': (.46, .66), 'ngon2': (.42, .66), 'ngon3': (.38, .66)}
class LoXo:
    """Khoi dong cham, vuot da nhe, roi moi dung; doi dich giua chung cung khong giat."""
    def __init__(s, P, dau): s.q = {k: v.copy() for k, v in P[dau].items()}; s.w = {k: Vector() for k in s.q}
    def buoc(s, dich, n=6):
        """dich: {xuong: quaternion}; tien mot khung, chia n buoc nho."""
        for k, d in dich.items():
            o, z = LO_XO.get(k.split('.')[0].rstrip('b'), (.45, .9))
            if k.split('.')[0].endswith('b'): o *= .88                     # dot dau ngon cham hon dot goc
            for _ in range(n):
                e = s.q[k].inverted() @ d
                if e.w < 0: e.negate()
                ax, g = e.to_axis_angle(); s.w[k] += (ax * (g * o * o) - s.w[k] * (2 * z * o)) / n
                v = s.w[k] / n
                if v.length > 1e-9: s.q[k] = (s.q[k] @ Quaternion(v.normalized(), v.length)).normalized()
        return s.q
def dich_tu_the(P, TL, f):
    """Dich doi dan trong 7 khung (khong doi dot ngot) de lo xo khoi dong em."""
    i = max(i for i, t in enumerate(TL) if t[0] <= f); b = P[TL[i][1]]
    if i == 0: return b
    a, e = P[TL[i - 1][1]], ss((f - TL[i][0] + 1) / 7); return {k: tron(a[k], b[k], e) for k in b}
def ngon_tre(arm, F, dat, luc=1.):
    """Goi sau khi da dat keyframe cho tay: do toc do ban tay roi be co tay, ngon tay nguoc chieu chuyen dong."""
    S = bpy.context.scene; V = {}
    for f in F:
        S.frame_set(f)
        for k in 'LR':
            M = arm.matrix_world @ arm.pose.bones['ban_tay.' + k].matrix; V[f, k] = (M @ Vector((0, .1, 0)), M.to_3x3().normalized())
    F = list(F)
    for k in 'LR':
        sd = 1 if k == 'L' else -1; B = arm.data.bones['ban_tay.' + k].matrix_local.to_3x3().normalized().transposed()
        d = Vector((sd * .20, 0, -1)).normalized(); long_ = d.cross(Vector((0, 1, 0))); long_ = long_ if long_.x * sd < 0 else -long_; ngang = Vector((0, -1, 0))
        a = b = 0.; xa = xb = 0.
        for i, f in enumerate(F):
            v = (V[F[min(i + 1, len(F) - 1)], k][0] - V[F[max(i - 1, 0)], k][0]) / 2; l = V[f, k][1].transposed() @ v      # van toc trong he ban tay
            ta, tb = max(-32, min(32, -l.dot(B @ long_) * 520 * luc)), max(-13, min(13, -l.dot(B @ ngang) * 190 * luc))
            xa += .30 * (ta - a) - .22 * xa; a += xa; xb += .30 * (tb - b) - .22 * xb; b += xb                             # tre va rung nhe roi tat
            for n in ('cai', 'ngon1', 'ngon2', 'ngon3'):
                h = {'cai': .35, 'ngon1': .85, 'ngon2': 1., 'ngon3': 1.15}[n]
                for m, c, x in ((n, a * .45 * h, b * h), (n + 'b', a * .75 * h, 0)):
                    pb = arm.pose.bones[m + '.' + k]; q0 = dat[f][m + '.' + k]; gap_ngon(arm, k, n, a * .45 * h, a * .75 * h, b * h) if m == n else None
                    pb.rotation_quaternion = pb.rotation_quaternion @ q0; pb.keyframe_insert('rotation_quaternion', frame=f)
