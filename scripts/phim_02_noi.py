"""Phim 02: Tigi noi mot cau. blender -b --factory-startup -P scripts/phim_02_noi.py -- nhap [khung,khung] | that"""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
from dien import *
arg = sys.argv[sys.argv.index('--') + 1:]; OUT = os.path.join(ROOT, 'phim', '02_noi'); S = bpy.context.scene
J = json.load(open(OUT + '/mieng.json', encoding='utf8')); N, MIENG = J['N'], J['mieng']
for f, c in (('tigi', 'Tigi'), ('phong_ngu', 'PhongNgu')):
    with bpy.data.libraries.load(os.path.join(ROOT, 'thu_vien', f + '.blend')) as (a, b): b.collections = [c]
    S.collection.children.link(bpy.data.collections[c])
arm = bpy.data.objects['Tigi']; GOC = Vector((.85, -.55, 0)); arm.location = GOC; arm.rotation_euler = (0, 0, .10)
# ---------------- kich ban: 13-33 chao, 48-67 bi mat, 76-90 hay lam luon, 105-125 muon nghe khong nao ----------------
POSES['vay_a'] = dict(POSES['vay_tay'], R=((-.82, -.12, -.10), (-.78, -.22, .85), -70)); POSES['vay_b'] = dict(POSES['vay_tay'], R=((-.80, -.12, -.20), (-.08, -.22, 1), -70))
POSES['bi_mat'] = dict(R=((-.86, -.36, -.72), (-.06, -.36, .94), -74), L=((.30, .02, -1), (.10, -.35, -1), 60), than=(.02, -.13, 1), dau=(.05, -.10, 1), R_ngon='khum')
POSES['hay_lam'] = dict(tay=[((.90, -.22, -.38), (.72, -.34, .62), 80)] * 2, than=(0, .04, 1), dau=(0, .03, 1), ngon='xoe')
POSES['nghe'] = dict(R=((-.30, .02, -1), (-.10, -.35, -1), -60), L=((.94, -.22, -.10), (.16, -.20, 1), 60), than=(-.05, -.05, 1), dau=(-.13, -.03, 1), L_ngon='khum')
POSES['cho'] = dict(tay=[((.80, -.20, -.55), (.62, -.42, .66), 80)] * 2, than=(0, .04, 1), dau=(.03, .03, 1), ngon='xoe')
TEN = ('dung', 'vay_a', 'vay_b', 'vay_tay', 'bi_mat', 'hay_lam', 'nghe', 'cho'); P = {n: chup(arm, n) for n in TEN}
for n in P:
    for k in P[n]:
        if k.split('.')[0] in ('dui', 'cang_chan', 'ban_chan'): P[n][k] = P['dung'][k]
TU_THE = [(0, 'dung'), (4, 'vay_tay'), (37, 'bi_mat'), (67, 'hay_lam'), (95, 'nghe'), (123, 'cho')]
MAT = [(0, 'binh_thuong'), (8, 'vui_ve'), (42, 'tu_hao'), (72, 'ngac_nhien'), (99, 'binh_thuong'), (126, 'vui_ve')]
CO = [(0, 1), (5, 1), (9, .96), (13, 1.03), (18, 1), (39, 1), (43, .97), (49, 1), (69, 1), (73, .95), (77, 1.045), (83, 1), (97, 1), (101, .965), (106, 1.02), (111, 1), (123, 1), (127, .95), (131, 1.04), (137, 1), (153, 1)]
manh = [sum(m.values()) for m in MIENG]; manh = np.convolve(np.pad(manh, 3, 'edge'), np.ones(7) / 7, 'valid')    # nhip gat dau theo do to cua loi
LX = LoXo(P, 'dung'); dat = {}
for f in range(1, N + 1):
    vay = noi([(11, 0), (21, 1), (32, 1), (41, 0)], f); Q = LX.buoc(dich_tu_the(P, TU_THE, f)); dat[f] = {}
    for b in arm.pose.bones:
        q = Q[b.name].copy()
        if b.name in ('bap_tay.R', 'cang_tay.R', 'ban_tay.R') and vay > 0:
            tre = {'bap_tay.R': 0, 'cang_tay.R': .7, 'ban_tay.R': 1.3}[b.name]; s_ = math.sin(2 * math.pi * (f - tre - 13) / 11.5) * .5 + .5
            q = tron(q, tron(P['vay_a'][b.name], P['vay_b'][b.name], s_), vay)
        if b.name == 'dau': q = q @ Quaternion((1, 0, 0), .10 * manh[f - 1]) @ Quaternion((0, 0, 1), .025 * math.sin(f / 8))
        if b.name == 'than': q = q @ Quaternion((1, 0, 0), .03 * manh[f - 1])
        dat[f][b.name] = q.copy(); b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
    z = noi(CO, f) + .005 * math.sin(f / 7); arm.scale = (z ** -.5, z ** -.5, z); arm.keyframe_insert('scale', frame=f)
    dat_mat_noi(arm, net_mat(MAT, f), MIENG[f - 1], noi([(126, 1), (129, 0)], f), f)
ngon_tre(arm, range(1, N + 1), dat)
setup(1600, 900, 18); S.frame_start, S.frame_end = 1, N; camera((1.30, -4.75, 1.62), (.76, 0, 1.30), 43)
if arg[0] == 'nhap':
    S.render.resolution_percentage = int(arg[2]) if len(arg) > 2 else 25; S.cycles.samples = 5
    for f in map(int, arg[1].split(',')) if len(arg) > 1 else range(2, N, 4): S.frame_set(f); S.render.filepath = f'{OUT}/nhap/{f:04d}.png'; bpy.ops.render.render(write_still=True)
elif arg[0] == 'do':                             # do do giat: goc lon nhat ban tay quay va quang duong lon nhat trong mot khung
    for k in 'LR':
        p = []
        for f in range(1, N + 1): S.frame_set(f); p.append((arm.matrix_world @ arm.pose.bones['ngon2b.' + k].tail).copy())
        v = [(p[i + 1] - p[i]).length for i in range(N - 1)]; a = [(p[i + 1] - 2 * p[i] + p[i - 1]).length for i in range(1, N - 1)]
        print('DO', k, 'quang duong lon nhat/khung %.3f (khung %d), thay doi toc do lon nhat %.3f (khung %d)' % (max(v), v.index(max(v)) + 1, max(a), a.index(max(a)) + 2))
        g = []
        for f in range(1, N + 1):
            S.frame_set(f); b = arm.pose.bones; t = lambda n: (b[n + '.' + k].matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
            g.append([math.degrees(t('ban_tay').angle(t(n))) for n in ('ngon1b', 'ngon2b', 'ngon3b')])
        g = np.array(g); d = np.diff(g, axis=0)
        print('NGON', k, 'luc vay (21-33) goc ngon dao dong %.1f do; ca canh: doi goc lon nhat %.1f do/khung, tong quang lac %.0f do' % (np.ptp(g[20:33], axis=0).max(), np.abs(d).max(), np.abs(d).sum(0).max()))
elif arg[0] == 'mieng':                          # soi mieng co lon
    S.cycles.samples = 6; r = S.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .33, .69, .32, .90
    for f in map(int, arg[1].split(',')): S.frame_set(f); r.filepath = f'{OUT}/nhap/mieng/{f:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/phim_02.blend'); a, b = map(int, arg[1].split('-')) if len(arg) > 1 else (1, N); quay(S, OUT + '/khung', (230, 1330, 0, 900), range(a, b + 1))
