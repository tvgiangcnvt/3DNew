"""Phim 01: Tigi vay tay, giat minh, tu hao. 156 khung, 24 fps.
blender -b --factory-startup -P scripts/phim_01_vay_tay.py -- nhap | kiemtra | that"""
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
from dien import *
mode = sys.argv[-1]; OUT = os.path.join(ROOT, 'phim', '01_vay_tay'); S = bpy.context.scene; N = 156
for f, c in (('tigi', 'Tigi'), ('phong_ngu', 'PhongNgu')):
    with bpy.data.libraries.load(os.path.join(ROOT, 'thu_vien', f + '.blend')) as (a, b): b.collections = [c]
    S.collection.children.link(bpy.data.collections[c])
arm = bpy.data.objects['Tigi']; GOC = Vector((.85, -.55, 0)); arm.location = GOC; arm.rotation_euler = (0, 0, .10)

# ---------------- kich ban ----------------
POSES['vay_a'] = dict(POSES['vay_tay'], R=((-.82, -.12, -.10), (-.80, -.22, .85), -70)); POSES['vay_b'] = dict(POSES['vay_tay'], R=((-.80, -.12, -.20), (-.12, -.22, 1), -70))
POSES['ra_ngoai'] = dict(POSES['tu_hao'], tay=[((.95, -.10, -.35), (.45, -.55, -.75), 20)] * 2)      # khuyu dua ra ngoai truoc, de tay khong xuyen qua ao
P = {n: chup(arm, n) for n in ('dung', 'ra_ngoai', 'vay_a', 'vay_b', 'vay_tay', 'ngac_nhien', 'tu_hao')}
for n in P:
    for k in P[n]:
        if k.split('.')[0] in ('dui', 'cang_chan', 'ban_chan'): P[n][k] = P['dung'][k]
TU_THE = [(0, 'dung', 1), (19, 'vay_tay', 10), (76, 'ngac_nhien', 6), (105, 'ra_ngoai', 7), (111, 'tu_hao', 9)]
MAT = [(0, 'binh_thuong'), (8, 'binh_thuong'), (18, 'vui_ve'), (74, 'ngac_nhien'), (105, 'tu_hao'), (134, 'tu_hao')]
CO = [(0, 1), (13, 1), (18, .945), (22, 1.045), (27, .99), (32, 1), (70, 1), (74, .92), (78, 1.075), (84, 1.02), (87, .92), (91, 1.03), (96, 1), (101, 1), (106, .955), (112, 1.035), (118, 1), (156, 1)]   # nhun nguoi
NHAY = lambda f: .20 * max(0, 1 - ((f - 81) / 5.5) ** 2)
def khung(f):
    vay = noi([(24, 0), (30, 1), (66, 1), (73, 0)], f); song = math.sin(2 * math.pi * (f - 27) / 11)
    for b in arm.pose.bones:
        q = tu_the(P, TU_THE, f, b.name)
        if b.name in ('bap_tay.R', 'cang_tay.R', 'ban_tay.R') and vay > 0:
            tre = {'bap_tay.R': 0, 'cang_tay.R': 1, 'ban_tay.R': 2.5}[b.name]; s_ = math.sin(2 * math.pi * (f - tre - 27) / 11) * .5 + .5
            q = tron(q, tron(P['vay_a'][b.name], P['vay_b'][b.name], s_), vay)
        if b.name == 'dau':
            g = .05 * vay * song + .035 * math.sin(f / 9) * noi([(0, 1), (16, 1), (22, 0)], f)
            gat = noi([(116, 0), (122, .09), (128, 0), (134, .07), (140, 0)], f)
            q = q @ Quaternion((0, 0, 1), g) @ Quaternion((1, 0, 0), gat)
        if b.name == 'than': q = q @ Quaternion((0, 0, 1), -.03 * vay * song)
        b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
    z = noi(CO, f) + .006 * math.sin(f / 7); arm.scale = (z ** -.5, z ** -.5, z); arm.location = GOC + Vector((0, 0, NHAY(f)))
    arm.keyframe_insert('scale', frame=f); arm.keyframe_insert('location', frame=f); dat_mat(arm, net_mat(MAT, f), f)
for f in range(1, N + 1): khung(f)

setup(1600, 900, 18); S.frame_start, S.frame_end = 1, N; camera((1.55, -6.1, 1.75), (-.02, .8, 1.22), 35)
def shoot(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
if mode == 'nhap':
    S.render.resolution_percentage = 30; S.cycles.samples = 5
    S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = .38, .80, .04, .92
    for f in range(105, 121): S.frame_set(f); shoot(f'{OUT}/nhap/{f:04d}.png')
    sys.exit(0)
# ---------------- ban that: may dung yen -> nen render mot lan, moi khung chi render vung nhan vat ----------------
W, H = 1600, 900; X0, X1, Y0, Y1 = 500, 1290, 0, 800
def load(p):
    im = bpy.data.images.load(p); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)
def save(a, p):
    im = bpy.data.images.new('tam', W, H); im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def mep(n, a, b, w=30):
    i = np.arange(n); m = np.ones(n)
    if a > 0: m = np.minimum(m, (i - a) / w)
    if b < n: m = np.minimum(m, (b - 1 - i) / w)
    return np.clip(m, 0, 1)
D = OUT + ('/nhap' if mode == 'kiemtra' else '/khung')
if mode == 'kiemtra': S.frame_set(82); shoot(D + '/day_du.png')
else: bpy.ops.wm.save_as_mainfile(filepath=OUT + '/phim_01.blend')
T = bpy.data.collections['Tigi']; T.hide_render = True; shoot(D + '/nen.png'); nen = load(D + '/nen.png'); T.hide_render = False
r = S.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = X0 / W, X1 / W, Y0 / H, Y1 / H
m = (mep(H, Y0, Y1)[:, None] * mep(W, X0, X1)[None, :])[..., None]
for f in ([82] if mode == 'kiemtra' else range(1, N + 1)):
    p = f'{D}/{f:04d}.png'; t = time.time(); S.frame_set(f); shoot(p); a = load(p) * m + nen * (1 - m); a[..., 3] = 1; save(a, p); print('KHUNG', f, round(time.time() - t, 1), flush=True)
