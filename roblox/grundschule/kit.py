"""Shared building kit. 1 Blender unit = 1 Roblox stud. Z up, south = -Y, east = +X."""
import bpy, bmesh, math, random, sys, os
from mathutils import Matrix, Vector, Euler
PI = math.pi
ROOT = os.path.dirname(os.path.abspath(__file__))
_coll = None

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='cycles')
    _mats.clear()

def coll(name, parent=None):
    """Make/activate a collection; all new objects go there."""
    global _coll
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    _coll = c
    return c

_mats = {}
def _lin(v): return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
def mat(hexcol, rough=.6, metal=0., emit=0., alpha=1.):
    """hexcol int like 0xC23B3B. Cached, shared by all parts."""
    k = (hexcol, round(rough,2), round(metal,2), round(emit,2), round(alpha,2))
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('M_%06X_r%d_m%d_e%d_a%d' % (hexcol, rough*100, metal*100, emit*100, alpha*100))
    col = tuple(_lin(((hexcol >> s) & 255)/255) for s in (16, 8, 0)) + (1,)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    if b is None:
        b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); o = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = col[:3] + (alpha,)
    _mats[k] = m
    return m

def _rot(r): return Euler(r, 'XYZ').to_matrix().to_4x4()

class Piece:
    """One mesh object with several materials. Build in local coords (origin = floor centre), then .place()."""
    def __init__(s, name): s.name, s.bm, s.slots, s.me = name, bmesh.new(), [], None
    def _m(s, m):
        if isinstance(m, int): m = mat(m)
        if m not in s.slots: s.slots.append(m)
        return s.slots.index(m)
    def _fin(s, geom, m, loc, rot, scale=None, smooth=False):
        i = s._m(m); vs = [g for g in geom if isinstance(g, bmesh.types.BMVert)]
        M = Matrix.Translation(loc) @ _rot(rot)
        if scale: M = M @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.transform(s.bm, matrix=M, verts=vs)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = i
            f.smooth = bool(smooth) and (smooth != 'side' or len(f.verts) == 4)
        return s
    def box(s, size, loc, m, rot=(0,0,0), bevel=.06):
        """size (x,y,z), loc = CENTRE of the box."""
        g = bmesh.ops.create_cube(s.bm, size=1)['verts']
        bmesh.ops.transform(s.bm, matrix=Matrix.Diagonal((*size, 1)), verts=g)
        b = min(bevel, min(size)*.3)
        if b > .015:
            es = list({e for v in g for e in v.link_edges})
            r = bmesh.ops.bevel(s.bm, geom=es, offset=b, segments=1, affect='EDGES', profile=.5)
            g = list({v for f in r['faces'] for v in f.verts} | {v for v in g if v.is_valid})
            g = list({v for v0 in g for f in v0.link_faces for v in f.verts})
        return s._fin(g, m, loc, rot)
    def cyl(s, r1, r2, h, loc, m, rot=(0,0,0), seg=16):
        """r1 bottom, r2 top radius, axis Z, loc = centre."""
        g = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=max(r1,1e-4), radius2=max(r2,1e-4), depth=h)['verts']
        return s._fin(g, m, loc, rot, smooth='side')
    def sphere(s, r, loc, m, scale=(1,1,1), rot=(0,0,0), seg=14):
        g = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=max(6, seg*2//3), radius=r)['verts']
        return s._fin(g, m, loc, rot, scale, True)
    def tube(s, pts, r, m, seg=7, r_end=None):
        """Tube along points (vines, pipes)."""
        P = [Vector(p) for p in pts]; i = s._m(m); rings = []
        for k, p in enumerate(P):
            d = (P[min(k+1, len(P)-1)] - P[max(k-1, 0)]).normalized()
            q = d.to_track_quat('Z', 'Y') if k == 0 else pd.rotation_difference(d) @ q; pd = d; rr = r if r_end is None else r + (r_end-r)*k/(len(P)-1)
            rings.append([s.bm.verts.new(p + q @ Vector((math.cos(a*2*PI/seg)*rr, math.sin(a*2*PI/seg)*rr, 0))) for a in range(seg)])
        fs = [s.bm.faces.new((a[j], a[(j+1) % seg], b[(j+1) % seg], b[j])) for a, b in zip(rings, rings[1:]) for j in range(seg)]
        fs += [s.bm.faces.new(rings[0][::-1]), s.bm.faces.new(rings[-1])]
        for f in fs: f.material_index = i; f.smooth = len(f.verts) == 4
        return s
    def curve(s, pts, r, m, n=6, **k):
        """Smooth (Catmull-Rom) tube through points."""
        P = [Vector(p) for p in pts]; P = [P[0]*2-P[1]] + P + [P[-1]*2-P[-2]]; out = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
            for j in range(n):
                t = j/n; out.append(.5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
        return s.tube(out + [P[-2]], r, m, **k)
    def leaf(s, loc, size, m, yaw=0, pitch=.4):
        """Flat leaf starting at loc, pointing away along yaw."""
        M = _rot((0, 0, yaw)) @ _rot((0, -pitch, 0)); off = M @ Vector((size*.9, 0, 0)); e = M.to_euler()
        return s.sphere(1, Vector(loc)+off, m, (size, size*.42, size*.07), tuple(e), 8)
    def text(s, txt, size, loc, m, rot=(PI/2,0,0), depth=.05, width=None):
        """Raised text, centred. Default rot faces SOUTH (-Y). rot=(PI/2,0,PI) north, (PI/2,0,PI/2) east, (PI/2,0,-PI/2) west."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = depth/2; cu.resolution_u = 2
        o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        if width and len(me.vertices):
            w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
            if w > width: me.transform(Matrix.Scale(width/w, 4))
        old = set(s.bm.verts); s.bm.from_mesh(me); g = [v for v in s.bm.verts if v not in old]
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(cu)
        return s._fin(g, m, loc, rot)
    def sign(s, lines, w, h, loc, bg, fg, rot=(PI/2,0,0), border=None):
        """Board with text lines. loc = centre of the board, same rot convention as text()."""
        if isinstance(lines, str): lines = [lines]
        M = Matrix.Translation(loc) @ _rot(rot); e = rot
        if border is not None: s.box((w+.4, h+.4, .16), loc, border, rot, .03)
        s.box((w, h, .22), M @ Vector((0,0,.03)), bg, rot, .03)
        for i, l in enumerate(lines):
            s.text(l, h/len(lines)*.72, M @ Vector((0, h/2 - h*(i+.5)/len(lines), .17)), fg, e, .05, w*.9)
        return s
    def place(s, loc=(0,0,0), rz=0, scale=1, name=None):
        """Finish the mesh (first call) and put an instance at loc. Call again for linked copies."""
        if s.me is None:
            s.me = bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(s.me); s.bm.free()
            for m in s.slots: s.me.materials.append(m)
        o = bpy.data.objects.new(name or s.name, s.me); (_coll or bpy.context.scene.collection).objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, rz) if not isinstance(rz, tuple) else rz; o.scale = (scale,)*3 if not isinstance(scale, tuple) else scale
        return o

def marker(name, loc, kind='PLAIN_AXES', size=1.5):
    """Empty used later by the game scripts (SPAWN_..., LOOT_..., DOOR_...)."""
    e = bpy.data.objects.new(name, None); e.empty_display_type = kind; e.empty_display_size = size; e.location = loc
    (_coll or bpy.context.scene.collection).objects.link(e); return e

def light(loc, power=600, color=(1,.92,.8), radius=1.5, name='LIGHT'):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); o.location = loc; (_coll or bpy.context.scene.collection).objects.link(o); return o

# ---------- shared style ----------
C = dict(red=0xC23B3B, blue=0x3577B5, green=0x3F9B52, yellow=0xF0B23A, orange=0xE07A3F, purple=0x8A5FD0, pink=0xFF6FAE, wood=0xA8743F, woodD=0x6B4226, woodL=0xD2A566,
         metal=0x8A93A0, dark=0x20242C, white=0xF6F5EE, cream=0xF0D9A4, leafA=0x4D8A2A, leafB=0x6FBF38, leafC=0x3F7A26, brick=0xA5503C, stone=0xE9DDC2, gold=0xFFC52E, glow=0xD9FF7A)

def zombie(name, loc, rz=0, scale=1, shirt=0x3F86D8, pants=0x33415C, hair=0x3A2A1C, flower=0xFF6FAE, jacket=None, tie=None, glasses=False, arms=1.35, skin=0x93BF66, skirt=None):
    """Blocky friendly zombie facing SOUTH (-Y), feet at loc. Placeholder for the Roblox rig. 5.4 studs tall."""
    p = Piece(name); sk = skin
    for x in (-.5, .5): p.box((.96,1,1.9), (x,0,1.05), pants, bevel=.12); p.box((1,1.25,.45), (x,-.1,.22), 0x15120F, bevel=.1)
    p.box((2,1,2), (0,0,3), shirt, bevel=.12)
    if skirt: p.box((2.2,1.25,1), (0,0,1.75), skirt, bevel=.15)
    if jacket:
        for x in (-.68,.68): p.box((.7,1.1,2.04), (x,0,3), jacket, bevel=.1)
    if tie: p.box((.34,.1,1.3), (0,-.55,3.15), tie, bevel=.03); p.box((.28,.14,.24), (0,-.55,3.85), tie, bevel=.03)
    for x in (-1.5, 1.5):
        a = arms if x < 0 else arms+.15; dy, dz = -math.sin(a), -math.cos(a)
        p.box((1,1,2), (x, dy*.75, 3.75+dz*.75), sk, (-a,0,0), .14); p.box((1.06,1.06,1.1), (x, dy*.28, 3.75+dz*.28), jacket or shirt, (-a,0,0), .14)
    p.box((1.4,1.4,1.4), (0,0,4.75), sk, bevel=.12)
    p.box((1.52,1.52,.45), (0,.02,5.38), hair, bevel=.12); p.box((1.5,.4,1), (0,.6,4.98), hair, bevel=.1)
    for x, r in ((-.32,.24),(.32,.18)): p.sphere(r, (x,-.68,4.9), C['white'], (1,.35,1)); p.sphere(r*.42, (x+.03,-.77,4.88), 0x1A2010, (1,.4,1))
    for x, t in ((-.32,-.25),(.32,.2)): p.box((.5,.1,.1), (x,-.74,5.18), 0x33491F, (0,-t,0), .02)
    p.box((.7,.06,.3), (0,-.71,4.4), 0x3A1F2A, bevel=.02)
    for x in (-.18,.16): p.box((.13,.06,.13), (x,-.74,4.49), 0xFBF6DC, bevel=.01)
    if glasses:
        for x in (-.32,.32):
            for k in range(12):
                a = k/12*2*PI; p.box((.16,.07,.07), (x+math.cos(a)*.29,-.8,4.9+math.sin(a)*.29), 0x111111, (0,-a+PI/2,0), 0)
    p.tube([(0,0,5.5),(.05,0,5.9),(0,-.05,6.3)], .06, C['leafA'])
    for k in range(6):
        a = k/6*2*PI; p.sphere(.24, (math.cos(a)*.28,-.12,6.36+math.sin(a)*.28), flower, (1,.35,.7), (0,-a,0), 8)
    p.sphere(.17, (0,-.18,6.36), mat(C['gold'], emit=.6), seg=8)
    p.leaf((0,0,5.85), .24, C['leafB'], .3); p.leaf((0,0,5.85), .24, C['leafB'], PI-.3)
    p.tube([(math.cos(t*.55)*1.08, math.sin(t*.55)*.6, 3.9-t*.085) for t in range(24)], .055, C['leafA'], 5)
    return p.place(loc, rz, scale)

# ---------- preview render ----------
def render(path, cam, look, lens=28, res=(960,600), samples=24, hide=(), sky=(.35,.45,.75), sky_power=.5, sun=2.0, clip=None):
    """Quick Cycles render. hide = collection names to hide."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 4; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '1'))
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = sc.world or bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background')
    if bg is None:
        bg = w.node_tree.nodes.new('ShaderNodeBackground'); o = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], o.inputs[0])
    bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = sky_power
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('PREVIEW_cam', cd); sc.collection.objects.link(co); cd.lens = lens; cd.clip_end = 2000
    if clip: cd.clip_start = clip
    co.location = cam; co.rotation_euler = (Vector(look)-Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = sun; sl.angle = .05; so = bpy.data.objects.new('PREVIEW_sun', sl); so.rotation_euler = (.75, -.35, 0); sc.collection.objects.link(so)
    hid = [bpy.data.collections[h] for h in hide if h in bpy.data.collections]
    for c in hid: c.hide_render = True
    bpy.ops.render.render(write_still=True)
    for c in hid: c.hide_render = False
    bpy.data.objects.remove(co); bpy.data.objects.remove(so)

def tris(obj):
    obj.data.calc_loop_triangles(); return len(obj.data.loop_triangles)

def report(limit=15000):
    seen = {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.name not in seen: seen[o.data.name] = tris(o)
    big = {k: v for k, v in seen.items() if v > limit}
    print('objects', len([o for o in bpy.data.objects if o.type == 'MESH']), 'unique meshes', len(seen), 'tris(unique)', sum(seen.values()), 'TOO BIG:', big)
