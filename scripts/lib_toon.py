"""Bo cong cu hoat hinh: vat lieu 2 tong, vien toi, cac khoi co ban. Dung chung cho moi video.
Khong dung den that: bong duoc tinh ngay trong vat lieu bang node Raycast nen render nhanh bang CPU."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

INK = '#27095F'
KEY = Vector((.42, -.68, .72)).normalized()      # den chinh (truoc, ben phai, tren cao)
SUN = Vector((-.27, .80, .62)).normalized()      # nang ngoai cua so
T_CHAR, T_ROOM = .021, .0055                     # do day vien
COLL = [None]
MUC = [INK]                                      # mau vien dang dung (nhan vat dung mau rieng)

def rgb(h):
    if not isinstance(h, str): return tuple(h)[:3]
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    COLL[0] = c; return c

# ---------------- vat lieu ----------------
class NT:
    def __init__(s, nt): s.nt = nt
    def n(s, kind, ins=None, **p):
        x = s.nt.nodes.new('ShaderNode' + kind)
        for k, v in p.items(): setattr(x, k, v)
        for k, v in (ins or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x
    def m(s, op, a, b=0, c=0): return s.n('Math', {0: a, 1: b, 2: c}, operation=op).outputs[0]
    def v(s, op, a, b=(0, 0, 0)): return s.n('VectorMath', {0: a, 1: b}, operation=op)
    def scale(s, a, k): return s.n('VectorMath', {0: a, 'Scale': k}, operation='SCALE').outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode)
        i = [q for q in x.inputs if q.type == 'RGBA']
        for sock, val in ((x.inputs[0], f), (i[0], a), (i[1], b)):
            if isinstance(val, bpy.types.NodeSocket): s.nt.links.new(val, sock)
            else: sock.default_value = val
        return next(o for o in x.outputs if o.type == 'RGBA')
    def ramp(s, x, lo, hi): return s.n('MapRange', {'Value': x, 'From Min': lo, 'From Max': hi}, interpolation_type='SMOOTHSTEP').outputs[0]

def light_group():
    """Huong den nam o mot cho duy nhat: sua trong nhom node 'AnhSang' la ca phim doi theo."""
    g = bpy.data.node_groups.get('AnhSang')
    if g: return g
    g = bpy.data.node_groups.new('AnhSang', 'ShaderNodeTree'); q = NT(g)
    out = g.nodes.new('NodeGroupOutput')
    for nm, d in (('Key', KEY), ('Sun', SUN)):
        g.interface.new_socket(nm, in_out='OUTPUT', socket_type='NodeSocketVector')
        c = q.n('CombineXYZ', {0: d.x, 1: d.y, 2: d.z}); c.name = nm
        g.links.new(c.outputs[0], out.inputs[nm])
    return g

def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, NT(m.node_tree)

def finish(q, col):
    q.n('OutputMaterial', {0: q.n('Emission', {0: col}).outputs[0]})

def flat(name, col):
    m = bpy.data.materials.get(name)
    if m: return m
    m, q = new_mat(name); finish(q, (*rgb(col), 1)); return m

def ink(col=INK):
    name = 'Vien' + str(col)
    m = bpy.data.materials.get(name)
    if m: return m
    m, q = new_mat(name)
    g = q.n('NewGeometry')
    mx = q.n('MixShader', {0: g.outputs['Backfacing'], 1: q.n('Emission', {0: (*rgb(col), 1)}).outputs[0], 2: q.n('BsdfTransparent').outputs[0]})
    q.n('OutputMaterial', {0: mx.outputs[0]}); return m

def toon(name, col=None, img=None, kind='room', shade='#A78DD2', base=None, alpha=False):
    """kind: 'char' = 2 tong sac canh; 'skin' = nhu char, khong nhan bong do; 'room' = mem, co bong khe va nang."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, q = new_mat(name)
    if img:
        im = bpy.data.images.load(img, check_existing=True); im.pack()
        t = q.n('TexImage', {0: q.n('TexCoord').outputs['UV']}); t.image = im; c = t.outputs[0]
    elif base: c = base(q)
    else: c = (*rgb(col), 1)
    g = q.n('NewGeometry'); P, N = g.outputs['Position'], g.outputs['Normal']
    L = q.n('Group'); L.node_tree = light_group()
    key, sun = L.outputs['Key'], L.outputs['Sun']
    ndl = q.v('DOT_PRODUCT', N, key).outputs['Value']
    rnd = q.v('SUBTRACT', q.n('TexWhiteNoise', {0: q.scale(P, 7919.)}, noise_dimensions='3D').outputs['Color'], (.5, .5, .5)).outputs[0]
    off = q.v('ADD', P, q.scale(N, .030 if kind != 'room' else .011)).outputs[0]
    def hit(d, spread, length):
        dd = q.v('NORMALIZE', q.v('ADD', d, q.scale(rnd, spread)).outputs[0]).outputs[0]
        return q.n('Raycast', {'Position': off, 'Direction': dd, 'Length': length}).outputs['Is Hit']
    sh = (*rgb(shade), 1)
    if kind in ('char', 'skin'):
        k = q.ramp(ndl, -.02, .03) if kind == 'char' else q.ramp(ndl, -.05, .0)
        if kind == 'char': k = q.m('MULTIPLY', k, q.m('SUBTRACT', 1, hit(key, .02, 1.2)))
        finish(q, q.mix(k, q.mix(1, c, sh, 'MULTIPLY'), c))
    else:
        k = q.m('ADD', q.m('MULTIPLY', q.ramp(ndl, -.25, .75), .8), .2)
        lit = q.m('SUBTRACT', 1, q.m('MULTIPLY', hit(key, .085, 3.4), .95)); k = q.m('MULTIPLY', k, lit)
        col1 = q.mix(k, q.mix(1, c, sh, 'MULTIPLY'), c)
        d = q.v('ADD', N, q.scale(q.v('NORMALIZE', rnd).outputs[0], .97)).outputs[0]
        ao = q.n('Raycast', {'Position': off, 'Direction': q.v('NORMALIZE', d).outputs[0], 'Length': .55}).outputs['Is Hit']
        col2 = q.mix(q.m('MULTIPLY', ao, .55), col1, q.mix(1, col1, (*rgb('#8A6FA8'), 1), 'MULTIPLY'))
        s = q.m('MULTIPLY', q.ramp(q.v('DOT_PRODUCT', N, sun).outputs['Value'], .05, .3), q.m('SUBTRACT', 1, hit(sun, .03, 5.)))
        warm = q.mix(1, col2, (*[x * 1.0 for x in (1.65, 1.42, 1.08)], 1), 'MULTIPLY')
        finish(q, q.mix(q.m('MULTIPLY', s, lit), col2, warm))    # cho bi vat che thi nang khong de mat bong
    return m

def vien_cham(m, cao=.022, dai=.0085, gioi_han=.2, col='#0D0626'):
    """Ve them net vien quanh vat dang om lay thanh tron (truc z cua vat): vien thuong bi thanh che mat o cho cham.
    Tu diem tren go nhich ve phia may quay, ban tia ngan (dai = nua do day vien) doc thanh: cham ngon tay hay lop vien cua no thi to muc."""
    q = NT(m.node_tree); em = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); cu = em.inputs[0].links[0].from_socket
    g = q.n('NewGeometry'); P = q.v('ADD', g.outputs['Position'], q.scale(g.outputs['Incoming'], cao)).outputs[0]; k = None
    for z in (1, -1):
        d = q.n('VectorTransform', {0: (0, 0, z)}, vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD').outputs[0]; d = q.v('NORMALIZE', d).outputs[0]
        r = q.n('Raycast', {'Position': P, 'Direction': d, 'Length': dai}); t = r.outputs['Is Hit']
        k = t if k is None else q.m('MAXIMUM', k, t)
    z = q.n('SeparateXYZ', {0: q.n('TexCoord').outputs['Object']}).outputs[2]; k = q.m('MULTIPLY', k, q.m('LESS_THAN', q.m('ABSOLUTE', z), gioi_han))
    m.node_tree.links.new(q.mix(k, cu, (*rgb(col), 1)), em.inputs[0])

def wood(name, a, b, axis=0, k=9):
    """Van go ve tay: soc mem keo dai theo truc cho truoc."""
    def base(q):
        sc = [k, k, k]; sc[axis] = .6
        p = q.v('MULTIPLY', q.n('TexCoord').outputs['Object'], tuple(sc)).outputs[0]
        n = q.n('TexNoise', {'Vector': p, 'Scale': 1.6, 'Detail': 2, 'Distortion': .5}).outputs[0]
        return q.mix(q.ramp(n, .42, .60), (*rgb(a), 1), (*rgb(b), 1))
    return toon(name, base=base)

# ---------------- khoi hinh ----------------
def mesh(name, verts, faces, mat, uv=None, t=T_ROOM, sharp=.7, inkcol=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if uv:
        l = me.uv_layers.new()
        for p in me.polygons:
            for li, u in zip(p.loop_indices, uv[p.index] if isinstance(uv[0][0], (tuple, list)) else [uv[v] for v in p.vertices]): l.data[li].uv = u
    o = bpy.data.objects.new(name, me); COLL[0].objects.link(o)
    me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if sharp: me.set_sharp_from_angle(angle=sharp)
    if t: outline(o, t, inkcol or MUC[0])
    return o

def outline(o, t, col=INK):
    o.data.materials.append(ink(col))
    s = o.modifiers.new('Vien', 'SOLIDIFY'); s.thickness = t; s.offset = 1; s.use_flip_normals = True
    s.use_rim = False; s.material_offset = 1; s.use_quality_normals = True
    return o

def _xf(verts, loc, rot):
    M = Matrix.Translation(loc) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4()
    return [M @ Vector(v) for v in verts]

def box(name, c, s, mat, bevel=.012, rot=(0, 0, 0), t=T_ROOM, seg=2):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bevel:
        bv = min(bevel, min(s) * .45)
        bmesh.ops.bevel(b, geom=b.edges[:], offset=bv, segments=seg, profile=.5, affect='EDGES')
    b.verts.index_update(); vs = [v.co.copy() for v in b.verts]; fs = [[v.index for v in f.verts] for f in b.faces]; b.free()
    return mesh(name, _xf(vs, c, rot), fs, mat, t=t)

def lathe(name, prof, loc, mat, n=32, rot=(0, 0, 0), t=T_ROOM, sharp=.7, sx=1, sy=1):
    """prof: danh sach (ban kinh, cao) tu duoi len."""
    vs, fs, uv = [], [], []
    for j, (r, z) in enumerate(prof):
        for i in range(n):
            a = 2 * math.pi * i / n; vs.append((max(r, 1e-4) * math.cos(a) * sx, max(r, 1e-4) * math.sin(a) * sy, z)); uv.append((i / n, j / (len(prof) - 1)))
    for j in range(len(prof) - 1):
        for i in range(n):
            k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple((len(prof) - 1) * n + i for i in range(n)))
    return mesh(name, _xf(vs, loc, rot), fs, mat, uv=uv, t=t, sharp=sharp)

def ball(name, c, r, mat, t=T_ROOM, n=28, rot=(0, 0, 0)):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    m = max(16, n // 2); prof = [(math.sin(math.pi * j / m), -math.cos(math.pi * j / m)) for j in range(m + 1)]
    vs, fs = [], []
    for a, z in prof[1:-1]:
        for i in range(n):
            w = 2 * math.pi * i / n; vs.append((a * math.cos(w) * r[0], a * math.sin(w) * r[1], z * r[2]))
    m = len(prof) - 2; lo, hi = len(vs), len(vs) + 1; vs += [(0, 0, -r[2]), (0, 0, r[2])]
    for j in range(m - 1):
        for i in range(n):
            k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    for i in range(n):
        k = (i + 1) % n; fs.append((lo, k, i)); fs.append((hi, (m - 1) * n + i, (m - 1) * n + k))
    return mesh(name, _xf(vs, c, rot), fs, mat, t=t, sharp=0)

def smooth_path(pts, n):
    """Catmull-Rom qua cac diem."""
    p = [Vector(x) for x in pts]
    if len(p) == 2: return [p[0].lerp(p[1], i / (n - 1)) for i in range(n)]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(n):
        u = i / (n - 1) * (len(p) - 3); k = min(int(u), len(p) - 4); f = u - k; a, b, c, d = p[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return out

def tube(name, pts, rad, mat, n=16, steps=None, t=T_ROOM, up=None, flat_=1., closed=False, round_=True):
    """Ong theo duong cong. rad: so hoac ham(0..1). up: ham(diem)->huong 'day'; flat_: ty le day/rong."""
    path = smooth_path(pts, steps or max(2, len(pts) * 8)) if not closed else [Vector(p) for p in pts]
    R = rad if callable(rad) else (lambda s: rad)
    S = [i / (len(path) - (0 if closed else 1)) for i in range(len(path))]
    if round_ and not closed:                      # dau ong bo tron
        d0, d1 = (path[1] - path[0]).normalized(), (path[-1] - path[-2]).normalized(); r0, r1 = R(0), R(1)
        A = [(math.pi / 2 * (1 - k / 5)) for k in range(5)]
        path = [path[0] - d0 * r0 * math.sin(a) for a in A] + path + [path[-1] + d1 * r1 * math.sin(a) for a in A[::-1]]
        rr = [r0 * math.cos(a) for a in A] + [R(s) for s in S] + [r1 * math.cos(a) for a in A[::-1]]
        S = [0] * 5 + S + [1] * 5
    else: rr = [R(s) for s in S]
    vs, uv, fs = [], [], []; m = len(path); ref = None
    for i, p in enumerate(path):
        d = ((path[(i + 1) % m] - path[i - 1]) if closed else (path[min(i + 1, m - 1)] - path[max(i - 1, 0)])).normalized()
        if up: ref = up(p)
        elif ref is None: ref = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))
        e = (ref - d * ref.dot(d)).normalized(); f = d.cross(e); ref = e
        for j in range(n):
            a = 2 * math.pi * j / n
            vs.append(p + e * (math.cos(a) * max(rr[i], 1e-4) * flat_) + f * (math.sin(a) * max(rr[i], 1e-4))); uv.append((j / n, S[i]))
    for i in range(m if closed else m - 1):
        for j in range(n):
            k = (j + 1) % n; q = (i + 1) % m
            fs.append((i * n + j, i * n + k, q * n + k, q * n + j))
    if not closed: fs += [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    fuv = []
    for f in fs:                                   # tranh keo dan texture o duong noi
        us = [uv[v] for v in f]
        if len(f) == 4 and max(u for u, _ in us) - min(u for u, _ in us) > .5: us = [(u + 1 if u < .5 else u, w) for u, w in us]
        fuv.append(us)
    o = mesh(name, vs, fs, mat, uv=fuv, t=t, sharp=0); return o

def picture(name, img, c, w, h, normal='-y', t=0, mat=None):
    """Tam phang dan anh; normal: '-y' (tuong sau), '+x' (tuong trai), '+z' (san)."""
    X, Y = {'-y': ((1, 0, 0), (0, 0, 1)), '+x': ((0, 1, 0), (0, 0, 1)), '+z': ((1, 0, 0), (0, 1, 0))}[normal]
    X, Y, c = Vector(X), Vector(Y), Vector(c)
    vs = [c - X * w / 2 - Y * h / 2, c + X * w / 2 - Y * h / 2, c + X * w / 2 + Y * h / 2, c - X * w / 2 + Y * h / 2]
    return mesh(name, vs, [(0, 1, 2, 3)], mat or toon('Anh_' + name, img=img), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], t=t)

# ---------------- render ----------------
def setup(w=1920, h=1080, samples=32):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = False
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.denoising_input_passes = 'RGB'
    c.max_bounces = 0; c.transparent_max_bounces = 48; r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = 'PNG'; r.fps = 24
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    if not s.world: s.world = bpy.data.worlds.new('Nen')

def camera(loc, target, lens=35):
    s = bpy.context.scene
    c = bpy.data.objects.get('MayQuay') or bpy.data.objects.new('MayQuay', bpy.data.cameras.new('MayQuay'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.data.lens = lens; c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c; return c
