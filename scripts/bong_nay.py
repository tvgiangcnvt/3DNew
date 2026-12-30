"""Bong cao su do roi xuong san go va nay 3 lan. 5 giay, 24 fps, 1280x720.
Chay: blender -b --factory-startup -P bong_nay.py -- <thu_muc_ra> <samples> <khung,khung | all> <day_du | vung>
"""
import bpy, sys, math, time
from mathutils import Vector

out, samples, which, mode = sys.argv[sys.argv.index("--") + 1:]
FPS, N, R = 24, 120, 0.35

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
S = bpy.context.scene

# ---------- vat lieu ----------
def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

def node(nt, kind, inputs=None, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items(): n.inputs[k].default_value = v
    return n

def plain(name, col, rough):
    m, _, b = material(name)
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    return m

def wood():
    m, nt, b = material("SanGo")
    L = nt.links.new
    tc = node(nt, 'ShaderNodeTexCoord')
    # moi o gach = mot tam van; mau xam ngau nhien rieng cho tung tam
    br = node(nt, 'ShaderNodeTexBrick', {'Color1': (0, 0, 0, 1), 'Color2': (1, 1, 1, 1), 'Mortar': (.5, .5, .5, 1),
              'Scale': 1, 'Mortar Size': .004, 'Mortar Smooth': .3, 'Brick Width': 2.6, 'Row Height': .3}, offset=0)
    # xe dich ngau nhien tung hang van de cac moi noi khong thang hang
    sx = node(nt, 'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs[0])
    row = node(nt, 'ShaderNodeMath', {1: .3}, operation='DIVIDE'); L(sx.outputs['Y'], row.inputs[0])
    fl = node(nt, 'ShaderNodeMath', operation='FLOOR'); L(row.outputs[0], fl.inputs[0])
    wn = node(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='1D'); L(fl.outputs[0], wn.inputs['W'])
    sh = node(nt, 'ShaderNodeMath', {1: 2.6}, operation='MULTIPLY_ADD')
    L(wn.outputs['Value'], sh.inputs[0]); L(sx.outputs['X'], sh.inputs[2])
    cb = node(nt, 'ShaderNodeCombineXYZ')
    L(sh.outputs[0], cb.inputs[0]); L(sx.outputs['Y'], cb.inputs[1])
    L(cb.outputs[0], br.inputs['Vector'])
    # van go: nhieu keo dai theo chieu tam van, lech ngau nhien tung tam
    sc = node(nt, 'ShaderNodeVectorMath', {1: (.7, 9, 1)}, operation='MULTIPLY')
    L(tc.outputs['Object'], sc.inputs[0])
    off = node(nt, 'ShaderNodeVectorMath', {1: (17, 31, 23)}, operation='MULTIPLY')
    L(br.outputs['Color'], off.inputs[0])
    add = node(nt, 'ShaderNodeVectorMath', operation='ADD')
    L(sc.outputs[0], add.inputs[0]); L(off.outputs[0], add.inputs[1])
    gr = node(nt, 'ShaderNodeTexNoise', {'Scale': 2.2, 'Detail': 7, 'Roughness': .62, 'Distortion': .6})
    L(add.outputs[0], gr.inputs['Vector'])
    ramp = node(nt, 'ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .3, (.17, .075, .03, 1)
    e[1].position, e[1].color = .7, (.46, .25, .115, 1)
    L(gr.outputs[0], ramp.inputs[0])
    tone = node(nt, 'ShaderNodeMapRange', {'To Min': .78, 'To Max': 1.15})
    L(br.outputs['Color'], tone.inputs['Value'])
    hsv = node(nt, 'ShaderNodeHueSaturation')
    L(ramp.outputs[0], hsv.inputs['Color']); L(tone.outputs[0], hsv.inputs['Value'])
    gap = node(nt, 'ShaderNodeMix', data_type='RGBA')
    ci = [i for i in gap.inputs if i.type == 'RGBA']
    ci[1].default_value = (.035, .016, .008, 1)
    L(br.outputs['Fac'], gap.inputs[0]); L(hsv.outputs[0], ci[0])
    L(next(o for o in gap.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    rg = node(nt, 'ShaderNodeMapRange', {'To Min': .48, 'To Max': .34})
    L(gr.outputs[0], rg.inputs['Value']); L(rg.outputs[0], b.inputs['Roughness'])
    b1 = node(nt, 'ShaderNodeBump', {'Strength': .08, 'Distance': .01})
    L(gr.outputs[0], b1.inputs['Height'])
    b2 = node(nt, 'ShaderNodeBump', {'Strength': .6, 'Distance': .006}, invert=True)
    L(br.outputs['Fac'], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal'])
    L(b2.outputs[0], b.inputs['Normal'])
    return m

def rubber():
    m, nt, b = material("CaoSuDo")
    L = nt.links.new
    b.inputs['Roughness'].default_value = .38
    # duong gan do sam quanh bong: giup nhin thay bong dang xoay
    tc = node(nt, 'ShaderNodeTexCoord'); sp = node(nt, 'ShaderNodeSeparateXYZ')
    L(tc.outputs['Object'], sp.inputs[0])
    ab = node(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L(sp.outputs['X'], ab.inputs[0])
    mr = node(nt, 'ShaderNodeMapRange', {'From Min': .012, 'From Max': .018})
    L(ab.outputs[0], mr.inputs['Value'])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA')
    ci = [i for i in mx.inputs if i.type == 'RGBA']
    ci[0].default_value = (.22, .006, .006, 1); ci[1].default_value = (.68, .018, .014, 1)
    L(mr.outputs[0], mx.inputs[0])
    L(next(o for o in mx.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    bp = node(nt, 'ShaderNodeBump', {'Strength': .5, 'Distance': .01})
    L(mr.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m

# ---------- canh ----------
def box(name, loc, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, scale=True)
    o.data.materials.append(mat); return o

box("San", (0, 0, -.05), (24, 14, .1), wood())
box("Tuong", (0, 3.6, 4), (24, .1, 8), plain("Tuong", (.50, .56, .55), .9))
skirt = box("Len", (0, 3.52, .14), (24, .06, .28), plain("Len", (.8, .78, .74), .5))
bv = skirt.modifiers.new("Bo", 'BEVEL'); bv.width = .015; bv.segments = 3

root = bpy.data.objects.new("BongGoc", None); S.collection.objects.link(root)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R)
ball = bpy.context.object; ball.name = "Bong"; ball.parent = root
bpy.ops.object.shade_smooth(); ball.data.materials.append(rubber())

# ---------- chuyen dong ----------
H = 2.05                                # do cao tha bong (day bong toi san)
START = 7
HITS = [26, 52, 70, 83]                 # khung cham san: 3 lan nay roi nam yen
G = 2 * H / (HITS[0] - START) ** 2      # trong luc theo khung^2
SQUASH = {26: .82, 52: .88, 70: .93, 83: .97}
X0, VX = -1.55, .030

def height(f):
    if f <= START: return H, 0
    if f <= HITS[0]: return H - G * (f - START) ** 2 / 2, G * (f - START)
    for a, b in zip(HITS, HITS[1:]):
        if f <= b:
            t, T = f - a, b - a
            return G * t * (T - t) / 2, abs(G * (T / 2 - t))
    return 0, 0

def travel(f):
    if f <= START: return X0
    if f <= HITS[-1]: return X0 + VX * (f - START)
    k = 11.0                            # lan cham dan roi dung
    return X0 + VX * (HITS[-1] - START) + VX * k * (1 - math.exp(-(f - HITS[-1]) / k))

vmax = G * (HITS[0] - START)
for f in range(1, N + 1):
    h, v = height(f)
    if f in SQUASH: sz = SQUASH[f]
    elif f > HITS[-1]:
        t = f - HITS[-1]; sz = 1 - .03 * math.exp(-t / 3) * math.cos(t * 1.3)
    else: sz = 1 + .10 * (v / vmax) ** 2
    sx = 1 / math.sqrt(sz)
    x = travel(f)
    root.location = (x, 0, h + R * sz); root.scale = (sx, sx, sz)
    ball.rotation_euler = (0, (x - X0) / R + .5, .35)
    root.keyframe_insert('location', frame=f); root.keyframe_insert('scale', frame=f)
    ball.keyframe_insert('rotation_euler', frame=f)

# ---------- anh sang, may quay ----------
def aim(o, p): o.rotation_euler = (Vector(p) - o.location).to_track_quat('-Z', 'Y').to_euler()
def area(name, loc, target, size, power, col):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); o.location = loc; S.collection.objects.link(o); aim(o, target)
area("DenChinh", (-3.4, -2.6, 5.2), (0, 0, .4), 1.3, 620, (1, .88, .72))
area("DenPhu", (5, -4, 3), (0, 0, .8), 4, 55, (.78, .88, 1))
w = bpy.data.worlds.new("Nen"); S.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.75, .85, 1, 1); bg.inputs[1].default_value = .22

cam = bpy.data.objects.new("MayQuay", bpy.data.cameras.new("MayQuay")); S.collection.objects.link(cam)
cam.data.lens = 42; cam.location = (0, -7.4, 1.9); aim(cam, (0, 0, 1.2)); S.camera = cam

# ---------- render ----------
r = S.render
r.engine = 'CYCLES'; c = S.cycles
c.device = 'CPU'; c.samples = int(samples); c.use_adaptive_sampling = True; c.adaptive_threshold = .03
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4
c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'
c.caustics_reflective = c.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .35
r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
r.fps = FPS; S.frame_start, S.frame_end = 1, N
r.image_settings.file_format = 'PNG'
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'

frames = list(range(1, N + 1)) if which == 'all' else [int(x) for x in which.split(',')]
if which == 'all': bpy.ops.wm.save_as_mainfile(filepath=out + "/../bong_nay.blend")

def shoot(path):
    r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t

if mode == 'day_du':                    # render tron khung hinh
    for f in frames:
        S.frame_set(f); print(f"KHUNG {f} {shoot(f'{out}/{f:04d}.png'):.2f}s", flush=True)
    sys.exit(0)

# mode 'vung': may quay dung yen -> render nen 1 lan, moi khung chi render vung co bong + bong do
import numpy as np, os
from bpy_extras.object_utils import world_to_camera_view as project
W, HH = r.resolution_x, r.resolution_y

def load(path):
    im = bpy.data.images.load(path); a = np.empty(W * HH * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im); return a.reshape(HH, W, 4)
def save(a, path):
    im = bpy.data.images.new("tam", W, HH); im.pixels.foreach_set(a.astype(np.float32).ravel())
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

sphere = [Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
          for a in np.linspace(0, 2 * math.pi, 12, endpoint=False) for b in (-1.2, -.6, 0, .6, 1.2)]
key, fill = bpy.data.objects["DenChinh"], bpy.data.objects["DenPhu"]
def region():
    c0 = root.location.copy(); pts = []
    kl = [key.location + key.rotation_euler.to_matrix() @ Vector((.65 * math.cos(a), .65 * math.sin(a), 0))
          for a in (0, 1.57, 3.14, 4.71)] + [fill.location]
    for d in sphere:
        q = c0 + d * R * 1.2
        pts += [q, Vector((q.x, q.y, -max(q.z, 0)))]          # bong + hinh phan chieu tren san
        for l in kl:                                          # bong do tren san / tuong
            v = q - l
            if v.z >= -1e-3: continue
            h = l + v * (-l.z / v.z)
            if h.y > 3.5: h = l + v * ((3.5 - l.y) / v.y)
            pts.append(h)
    uv = [project(S, cam, p) for p in pts]
    xs, ys = [u.x * W for u in uv], [u.y * HH for u in uv]
    P = 48
    return (max(0, int(min(xs)) - P), min(W, int(max(xs)) + P), max(0, int(min(ys)) - P), min(HH, int(max(ys)) + P))

def feather(n, a, b, w=40):             # mep mem de khong lo duong ghep
    i = np.arange(n); m = np.ones(n)
    if a > 0: m = np.minimum(m, (i - a) / w)
    if b < n: m = np.minimum(m, (b - 1 - i) / w)
    return np.clip(m, 0, 1)

ball.hide_render = True; S.frame_set(1)
plate_path = out + "/nen.png"; print(f"NEN {shoot(plate_path):.1f}s", flush=True)
plate = load(plate_path); ball.hide_render = False
r.use_border = True; r.use_crop_to_border = False
total = []
for f in frames:
    if which == 'all' and 1 < f < START:    # bong dang dung yen: dung lai khung 1
        import shutil; shutil.copy(f"{out}/0001.png", f"{out}/{f:04d}.png"); continue
    S.frame_set(f); x0, x1, y0, y1 = region()
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, y0 / HH, y1 / HH
    path = f"{out}/{f:04d}.png"; t = shoot(path); total.append(t)
    m = (feather(HH, y0, y1)[:, None] * feather(W, x0, x1)[None, :])[..., None]
    a = load(path) * m + plate * (1 - m); a[..., 3] = 1
    save(a, path)
    print(f"KHUNG {f} {t:.2f}s vung {(x1-x0)*(y1-y0)/(W*HH):.0%}", flush=True)
print(f"TRUNG_BINH {sum(total)/len(total):.2f}s tong {sum(total):.0f}s")
