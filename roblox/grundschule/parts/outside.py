"""PART OUT: grounds, school garden, roof greenhouse, facade vines, secret rooms, items."""
import kit as K, math, random
from mathutils import Vector, Matrix
PI = math.pi; C = K.C; G = -.5                       # G = top of the grass
sin, cos = math.sin, math.cos
LEAF = (C['leafA'], C['leafB'], C['leafC'])
FLOW = (0xFF6FAE, 0xFFC52E, 0xE8483F, 0xB57BFF, 0xFF9A3C)
SKIN = 0xEFC49A
def glass(): return K.mat(0xBFEFFF, .08, alpha=.24)
def glow(c, e=3.): return K.mat(c, .4, emit=e)

# ---------------------------------------------------------------- mesh helpers
def lathe(p, prof, loc, m, rot=(0,0,0), scale=None, seg=16):
    """Surface of revolution around Z. prof = [(r,z)..]; going up = normals outside, going down = inside."""
    i = p._m(m); rings = []; new = []
    for r, z in prof:
        ring = [p.bm.verts.new((0,0,z))] if r < 1e-5 else [p.bm.verts.new((cos(a*2*PI/seg)*r, sin(a*2*PI/seg)*r, z)) for a in range(seg)]
        rings.append(ring); new += ring
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j+1) % seg
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: p.bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1: p.bm.faces.new((a[j], a[k], b[0]))
            else: p.bm.faces.new((a[j], a[k], b[k], b[j]))
    return p._fin(new, m, loc, rot, scale, True)

def prism(p, pts, depth, loc, m, rot=(0,0,0)):
    """Polygon in the XZ plane (counter-clockwise seen from the south), pushed out along Y, centred."""
    a = [p.bm.verts.new((x, -depth/2, z)) for x, z in pts]; b = [p.bm.verts.new((x, depth/2, z)) for x, z in pts]; n = len(pts)
    p.bm.faces.new(a); p.bm.faces.new(b[::-1])
    for j in range(n): p.bm.faces.new((a[j], b[j], b[(j+1)%n], a[(j+1)%n]))
    return p._fin(a+b, m, loc, rot)

def ring(p, r, t, loc, m, rot=(0,0,0), n=16, seg=6, scale=(1,1,1)):
    M = Matrix.Translation(loc) @ K._rot(rot) @ Matrix.Diagonal((*scale,1))
    return p.tube([M @ Vector((cos(k/n*2*PI)*r, sin(k/n*2*PI)*r, 0)) for k in range(n+1)], t, m, seg)

def rod(p, a, b, t, m):
    """Square bar from a to b."""
    a, b = Vector(a), Vector(b); d = b-a
    return p.box((t, t, d.length), (a+b)/2, m, tuple(d.to_track_quat('Z','Y').to_euler()), .03)

def flower(p, loc, col, h=1.2, r=.3, tilt=0):
    x, y, z = loc
    p.tube([(x,y,z), (x+tilt*.4,y,z+h*.5), (x+tilt,y,z+h)], .05, C['leafA'], 5)
    for k in range(5):
        a = k/5*2*PI; p.sphere(r*.62, (x+tilt+cos(a)*r*.75, y+sin(a)*r*.75, z+h), col, (1,1,.4), seg=6)
    p.sphere(r*.45, (x+tilt, y, z+h+.06), C['gold'], seg=6)
    p.leaf((x,y,z+h*.3), r*.8, C['leafB'], loc[0]*3, .5)

def bigleaves(p, loc, n, size, rnd, pitch=(.25,.9)):
    for k in range(n):
        p.leaf(loc, size*rnd.uniform(.75,1.15), rnd.choice(LEAF), k/n*2*PI+rnd.uniform(-.25,.25), rnd.uniform(*pitch))

# ---------------------------------------------------------------- items (front = -Y, origin = grip)
IT = {}
def items():
    IT.clear(); F = (PI/2,0,0); W = C['white']
    p = K.Piece('ITEM_FoamBlaster')                 # orange / blue / yellow
    p.box((.5,.62,1.35), (0,.06,-.05), 0x2B6FE0, (.22,0,0), .1); p.box((.78,2.7,.95), (0,-.55,1.02), 0xFF7A1F, bevel=.12)
    p.box((.84,.9,.3), (0,.1,1.02), 0xFFD23A, bevel=.06); p.box((.3,.12,.42), (0,-.55,.38), 0xFFD23A, bevel=.04)
    ring(p, .36, .07, (0,-.48,.42), 0x2B6FE0, (0,PI/2,0), 10, 5)
    p.cyl(.4,.4,1.1, (0,-1.35,.42), 0x2B6FE0, F, 12); p.cyl(.34,.34,.9, (0,-2.3,1.1), 0xFFD23A, F, 12); p.cyl(.44,.44,.28, (0,-2.8,1.1), 0xFF3F7F, F, 12)
    for k in range(4): p.cyl(.11,.11,.5, (0,-1.45+k*.42,1.7), 0x45D06A, seg=8); p.sphere(.13, (0,-1.45+k*.42,1.97), 0xFF7A1F, seg=6)
    p.box((.5,.7,.6), (0,1.05,1), 0x2B6FE0, bevel=.1); IT['Foam'] = p
    p = K.Piece('ITEM_WaterBlaster')                # green, blue tank
    p.box((.46,.6,1.35), (0,.06,-.05), 0xFFD84A, (.22,0,0), .1); p.box((.74,2.9,.8), (0,-.6,.98), 0x4FE08A, bevel=.14)
    p.sphere(.78, (0,-.35,1.9), K.mat(0x6FD0FF,.08,alpha=.55), (.85,1.25,.85), seg=14); p.sphere(.62, (0,-.35,1.76), K.mat(0x2FA5F5,.2), (.85,1.25,.7), seg=12)
    p.cyl(.2,.2,.24, (0,-.35,2.62), 0xFF5FA0, seg=10); p.box((.86,.6,.24), (0,-1.4,.95), W, bevel=.05)
    p.cyl(.32,.18,1, (0,-2.5,1), 0xFFD84A, F, 12); p.cyl(.24,.24,.22, (0,-3.05,1), 0xFF5FA0, F, 12)
    p.cyl(.3,.3,.9, (0,-1.5,.42), 0xFF5FA0, F, 12); p.box((.26,.12,.4), (0,-.5,.4), 0xFF5FA0, bevel=.04); ring(p, .34, .07, (0,-.45,.42), 0x4FE08A, (0,PI/2,0), 10, 5); IT['Water'] = p
    p = K.Piece('ITEM_GumBlaster')                  # purple tube, pink gum globe
    p.box((.46,.6,1.35), (0,.06,-.05), 0x4A35B0, (.22,0,0), .1); p.cyl(.56,.56,2.5, (0,-.55,1.12), 0xA94BEB, F, 14)
    p.sphere(.56, (0,.7,1.12), 0xFF6FB8, (1,.45,1), seg=12); ring(p, .57, .09, (0,-.1,1.12), 0xFFD84A, F, 14, 6)
    lathe(p, [(.5,0),(.55,.3),(.95,.85)], (0,-1.7,1.12), 0xFFA8DC, F, seg=16); lathe(p, [(.86,.85),(.46,.3),(0,.2)], (0,-1.7,1.12), 0xC23F8A, F, seg=16); ring(p, .9, .09, (0,-2.55,1.12), 0xFF6FB8, F, 16, 6)
    p.cyl(.42,.5,.3, (0,-.45,1.72), 0xFFD84A, seg=12); p.sphere(.82, (0,-.45,2.45), K.mat(0xFFC2E4,.06,alpha=.35), seg=14)
    for k,(x,y,z) in enumerate(((0,0,-.45),(.36,.1,-.3),(-.34,.2,-.3),(.1,-.4,-.25),(-.2,-.25,.05),(.26,.25,.1),(-.05,.35,.12),(.15,-.1,.35))): p.sphere(.23, (x,-.45+y,2.45+z), (0xFF5FA0,0x5FD0FF,0xFFD84A,0x7BE86A)[k%4], seg=8)
    p.box((.26,.12,.4), (0,-.5,.42), 0xFFD84A, bevel=.04); IT['Gum'] = p
    p = K.Piece('ITEM_BananaPeel'); Y = K.mat(0xFFD83A,.45)     # origin = stub, floor is .95 below
    p.cyl(.3,.16,.7, (0,0,.1), Y, seg=8); p.cyl(.13,.1,.18, (0,0,.5), 0x6B4A1F, seg=8); p.sphere(.36, (0,0,-.25), Y, seg=8)
    for k in range(4):
        a = k*PI/2+.4; c, s = cos(a), sin(a)
        p.curve([(c*.1,s*.1,-.2),(c*.6,s*.6,-.25),(c*1.15,s*1.15,-.65),(c*1.75,s*1.75,-.88)], .3, Y, 4, seg=7, r_end=.07)
        p.curve([(c*.2,s*.2,-.05),(c*.62,s*.62,-.12),(c*1.15,s*1.15,-.52),(c*1.6,s*1.6,-.8)], .2, 0xFFF3C4, 4, seg=6, r_end=.05)
    IT['Banana'] = p
    p = K.Piece('ITEM_Skateboard')                  # origin = deck centre, wheels .75 below
    p.box((1.35,3.2,.16), (0,0,0), 0x35C3F0, bevel=.05); p.box((1.2,3.1,.05), (0,0,.1), 0x2A2F3C, bevel=0)
    for s in (-1,1):
        p.box((1.3,.95,.16), (0,s*1.98,.17), 0x35C3F0, (s*.4,0,0), .05); p.box((1.15,.85,.05), (0,s*1.95,.27), 0x2A2F3C, (s*.4,0,0), 0)
        p.box((.4,.4,.35), (0,s*1.15,-.22), C['metal']); p.cyl(.08,.08,1.4, (0,s*1.15,-.42), C['metal'], (0,PI/2,0), 6)
        for x in (-.62,.62): p.cyl(.32,.32,.32, (x,s*1.15,-.43), 0xFF5FA0, (0,PI/2,0), 12); p.cyl(.13,.13,.36, (x,s*1.15,-.43), C['white'], (0,PI/2,0), 8)
    p.box((.2,2.6,.02), (-.25,0,.135), 0xFFD84A, bevel=0); p.box((.2,2.6,.02), (.25,0,.135), 0xFF5FA0, bevel=0); IT['Skate'] = p
    p = K.Piece('ITEM_TurboLeafBlower'); Y = K.mat(0xFFC52E,.35)          # origin = top handle
    p.cyl(.17,.17,1.3, (0,0,0), 0x23262E, F, 10)
    for s in (-1,1): p.box((.3,.26,.85), (0,s*.68,-.32), 0x23262E, bevel=.06)
    p.box((1.35,2.1,1.5), (0,0,-1.38), Y, bevel=.24); p.box((1.4,.28,1.2), (0,.5,-1.38), 0xE8483F, bevel=.06)
    for s in (-1,1):
        p.cyl(.52,.52,.14, (s*.68,-.15,-1.38), 0x23262E, (0,PI/2,0), 14)
        for k in range(3): p.box((.08,.82,.1), (s*.76,-.15,-1.38), 0x8A93A0, (k*PI/3,0,0), 0)
    p.cyl(.44,.36,2.2, (0,-2.05,-1.38), 0x3A3F4C, F, 14)
    for y in (-1.4,-1.8,-2.2): ring(p, .43, .06, (0,y,-1.38), 0x8A93A0, F, 12, 5)
    lathe(p, [(.36,0),(.42,.2),(.8,.75)], (0,-3.1,-1.38), 0xFF5A4A, F); lathe(p, [(.72,.75),(.32,.2),(0,.15)], (0,-3.1,-1.38), 0x7A1F2A, F); ring(p, .76, .08, (0,-3.85,-1.38), 0xFF8A6A, F, 16, 6)
    p.cyl(.36,.36,.5, (0,1.2,-1.25), 0xE8483F, F, 12); p.text('TURBO', .42, (0,1.06,-1.9), 0x23262E, (PI/2,0,PI), .04, 1.0); IT['Blower'] = p
    p = K.Piece('ITEM_WeedSpray')                   # origin = bottle neck
    lathe(p, [(0,-2.1),(.62,-2.1),(.7,-1.95),(.7,-.9),(.3,-.35),(.26,.25)], (0,0,0), 0x5FE06A, seg=14); p.cyl(.33,.33,.3, (0,0,.25), C['white'], seg=12)
    p.box((.42,1.1,.42), (0,-.2,.6), 0xFF5A4A, bevel=.08); p.cyl(.14,.12,.25, (0,-.85,.62), 0xFFD84A, F, 8); p.box((.2,.14,.6), (0,-.48,.2), 0xFF5A4A, (-.3,0,0), .04)
    p.box((1.06,.1,.95), (0,-.68,-1.45), C['white'], bevel=.03); p.text('WEED', .3, (0,-.75,-1.2), 0x1F6A33, depth=.03); p.text('OFF!', .3, (0,-.75,-1.5), 0xE8483F, depth=.03)
    IT['Spray'] = p
    p = K.Piece('ITEM_Key'); Y = K.mat(C['gold'],.25,.5,.25)              # origin = key ring, points to -Y
    ring(p, .55, .16, (0,0,0), Y, (0,PI/2,0), 14, 7); p.cyl(.15,.15,2, (0,-1.6,0), Y, F, 10); ring(p, .16, .09, (0,-.75,0), Y, F, 10, 5)
    p.box((.22,.24,.62), (0,-2.4,-.35), Y, bevel=.03); p.box((.22,.24,.45), (0,-1.98,-.28), Y, bevel=.03); p.sphere(.24, (0,0,.62), 0xFF5FA0, seg=8); IT['Key'] = p
    # chests: origin = floor centre, 3.6 x 2.4 x 2.7; lid = child with its origin in the hinge
    for kind, wood, tr, gem in (('Common',0xA8703A,K.mat(0xAEB6C2,.35,.4),0xF6F5EE), ('Rare',0x9A5B30,K.mat(0x2FA5F5,.35,.2),0x6FE0FF), ('Epic',0x7A3F9E,K.mat(0xD06BFF,.35,.2),0xFF7AD0), ('Legendary',0xC2541F,K.mat(C['gold'],.25,.4,.35),0x7BFFD0)):
        b = K.Piece('ITEM_Chest_'+kind); L, D, H = 3.4, 2.2, 1.5
        b.box((L,D,.2), (0,0,.16), wood, bevel=.04)
        for s in (-1,1): b.box((L,.2,H-.1), (0,s*(D/2-.1),H/2+.05), wood, bevel=.04); b.box((.2,D-.4,H-.1), (s*(L/2-.1),0,H/2+.05), wood, bevel=.04)
        for s in (-1,1):
            b.box((L+.2,.14,.2), (0,s*(D/2+.03),.1), tr, bevel=.03); b.box((L+.2,.14,.18), (0,s*(D/2+.03),H-.09), tr, bevel=.03)
            b.box((.14,D+.1,.2), (s*(L/2+.03),0,.1), tr, bevel=.03); b.box((.14,D+.1,.18), (s*(L/2+.03),0,H-.09), tr, bevel=.03)
            for x in (-1.25,1.25): b.box((.34,.12,H-.3), (x,s*(D/2+.03),H/2), tr, bevel=.03)
        rnd = random.Random(3)
        for k in range(26): b.cyl(.2,.2,.07, (rnd.uniform(-1.3,1.3), rnd.uniform(-.7,.7), 1.12+rnd.uniform(0,.12)), K.mat(C['gold'],.25,.5,.25), (rnd.uniform(-.5,.5),rnd.uniform(-.5,.5),0), 8)
        b.box((L-.45,D-.45,.8), (0,0,.68), K.mat(C['gold'],.25,.5,.25), bevel=0)
        for k,x in enumerate((-.8,.1,.9)): b.sphere(.24, (x,.1-.25*k%.5,1.25), glow((0xFF5FA0,0x5FD0FF,0x7BE86A)[k],.6), seg=6)
        n = 9; R = D/2
        def arc(r0, r1): return [(cos(k/n*PI)*r0, sin(k/n*PI)*r0*.95) for k in range(n+1)] + [(cos(k/n*PI)*r1, sin(k/n*PI)*r1*.95) for k in range(n,-1,-1)]
        l = K.Piece('ITEM_Chest_%s_Lid' % kind); lo = (0,-R,0); q = (0,0,PI/2)
        prism(l, arc(R, R-.2), L, lo, wood, q)
        for s in (-1,1): prism(l, arc(R-.1, 0)[:n+1], .2, (s*(L/2-.1),-R,0), wood, q)
        for x in (-1.25,0,1.25): prism(l, arc(R+.09, R-.05), .34, (x,-R,0), tr, q)
        for s in (-1,1): prism(l, arc(R+.09, R-.05), .16, (s*(L/2),-R,0), tr, q)
        l.box((L+.2,.14,.18), (0,-2*R-.03,.09), tr, bevel=.03)
        l.box((.7,.2,.8), (0,-2*R-.12,-.08), tr, bevel=.06); l.sphere(.2, (0,-2*R-.22,.08), glow(gem,1.2), (1,.5,1), seg=8); l.box((.1,.06,.2), (0,-2*R-.23,-.28), C['dark'], bevel=0)
        if kind == 'Legendary':
            pts = [(cos(PI/2+k*PI/5)*(.5 if k%2==0 else .22), sin(PI/2+k*PI/5)*(.5 if k%2==0 else .22)) for k in range(10)]
            prism(l, pts, .16, (0,-R,R*.95+.5), glow(0xFFE27A,1.5))
        IT['Chest_'+kind] = (b, l)

def put(key, loc, rz=0, name=None, scale=1): return IT[key].place(loc, rz, scale, name)
def chest(kind, loc, rz=0, name=None, opened=0.):
    b, l = IT['Chest_'+kind]; o = b.place(loc, rz, 1, name); d = l.place((0,1.1,1.5), 0, 1, (name or 'ITEM_Chest_'+kind)+'_Lid')
    d.parent = o; d.rotation_euler = (-opened,0,0); return o

def build_items():
    K.coll('OUT_ITEMS'); items(); x0, y, step = -60, -200, 9
    ped = K.Piece('ITEMS_Pedestal'); ped.cyl(2.7,2.4,1.2, (0,0,.6), 0x4A35A0, seg=20); ring(ped, 2.35, .1, (0,0,1.22), glow(0xB9A0FF,1.5), n=20)
    fl = K.Piece('ITEMS_Floor'); fl.box((step*11+10,16,.5), (step*5,0,-.25), 0x3A2F7A, bevel=.1); fl.place((x0,y,0))
    rows = [('Foam','FOAM BLASTER',1.96),('Water','WATER BLASTER',1.96),('Gum','GUM BLASTER',1.96),('Banana','BANANA PEEL',2.22),('Skate','SKATEBOARD',2.02),('Blower','TURBO LEAF BLOWER',3.6),('Spray','WEED SPRAY',3.36),('Key','KEY',2.3),
            ('Chest_Common','COMMON',1.27),('Chest_Rare','RARE',1.27),('Chest_Epic','EPIC',1.27),('Chest_Legendary','LEGENDARY',1.27)]
    for k,(key,lab,z) in enumerate(rows):
        x = x0+k*step; ped.place((x,y,0))
        s = K.Piece('ITEMS_Label_'+key); s.sign(lab, 6.4, 1.1, (0,0,.75), 0x20242C, C['white'], (PI/2-.35,0,0), C['gold']); s.box((5,.3,.5),(0,.35,.25),0x20242C); s.place((x,y-4.6,0))
        if key.startswith('Chest'): chest(key[6:], (x,y,z))
        else: put(key, (x,y,z))

# ---------------------------------------------------------------- 1 grounds
def tree(name, seed, fruit=None, infected=False):
    r = random.Random(seed); p = K.Piece(name); g = [0x4FA03A,0x5DB545,0x6BC552] if not infected else [0x3F8A5E,0x52A060,0x66B24C]
    p.cyl(1.35,.95,9, (0,0,4.4), 0x8A5230, seg=10)
    for k in range(4): a = k*PI/2+.5; p.curve([(cos(a)*.7,sin(a)*.7,1.2),(cos(a)*1.5,sin(a)*1.5,.4),(cos(a)*2.4,sin(a)*2.4,-.2)], .42, 0x8A5230, 3, seg=6, r_end=.2)
    blobs = [(0,0,13,5)]+[(cos(a)*3.8,sin(a)*3.8,11+r.uniform(-.6,.9),3.7+r.uniform(-.4,.5)) for a in [k/5*2*PI+r.uniform(-.3,.3) for k in range(5)]]+[(.6,.3,17,3.5)]
    for k,(x,y,z,s) in enumerate(blobs): p.sphere(s, (x,y,z), g[k%3], (1,1,.88), seg=14)
    if fruit:
        for k in range(16):
            x,y,z,s = blobs[1+k%5]; a = math.atan2(y,x)+r.uniform(-.8,.8); e = r.uniform(-.4,.6); p.sphere(.42, (x+cos(a)*cos(e)*s, y+sin(a)*cos(e)*s, z+sin(e)*s*.88), fruit, seg=7)
    if infected:
        p.tube([(cos(t*.5)*(1.55-t*.012), sin(t*.5)*(1.55-t*.012), .2+t*.3) for t in range(28)], .24, C['leafA'], 6)
        for k in range(6): a = k*1.1; p.leaf((cos(a)*1.4,sin(a)*1.4,1.4+k*1.1), .8, C['leafB'], a, .3)
    return p

def bus():
    p = K.Piece('BUS'); Y = K.mat(0xFFB81F,.35); D = 0x20242C; g = K.mat(0x23405E,.12)
    p.box((25,8.4,8.6), (3.5,0,5.9), Y, bevel=.5); p.box((6,7.6,4), (-11.6,0,3.6), Y, bevel=.5); p.box((31,8.0,.8), (.6,0,1.4), D, bevel=.1); p.box((22,7,.35), (3.5,0,10.3), C['white'], bevel=.12)
    for s in (-1,1):
        for z in (2.7,4.4): p.box((24.4,.12,.28), (3.6,s*4.22,z), D, bevel=0)
        for k in range(6 if s < 0 else 5): p.box((2.7,.14,2.6), (13.2-k*3.6,s*4.2,7), D, bevel=.05); p.box((2.4,.2,2.3), (13.2-k*3.6,s*4.2,7), g, bevel=.05)
        p.text('SCHOOL BUS', 1.25, (4,s*4.24,9.35), D, (PI/2,0,0 if s<0 else PI), .08); p.text('RIDGEMOOR ELEMENTARY', .72, (4,s*4.24,3.55), D, (PI/2,0,0 if s<0 else PI), .08)
        for x in (-10.8,10.5):
            p.cyl(2.0,2.0,.3, (x,s*4.0,1.6), D, (PI/2,0,0), 18); p.cyl(1.6,1.6,1.2, (x,s*3.85,1.6), 0x15171C, (PI/2,0,0), 18); p.cyl(.8,.8,1.3, (x,s*3.85,1.6), 0xC9D0DA, (PI/2,0,0), 12)
        p.cyl(.55,.55,.3, (-14.6,s*2.6,3.6), glow(0xFFF3C0,2), (0,PI/2,0), 12); p.box((.25,.7,.5), (16,s*3.2,3.4), glow(0xE8332F,1.5), bevel=.05)
        p.box((.25,1.2,2.2), (-9.8,s*5,6.6), D, bevel=.08); rod(p, (-9.4,s*4.1,6.6), (-9.8,s*5,6.6), .15, D)
        for x in (-8.7,15.7): p.sphere(.36, (x,s*2.6,10.2), glow(0xFF5A3A,1.5), (1,1,.7), seg=8)
    p.box((.2,7,2.9), (-9.05,0,7.4), g, bevel=.05); p.box((.24,.2,3), (-9.08,0,7.4), D, bevel=0); p.box((.2,5.6,2.4), (16.0,0,7.2), g, bevel=.05)
    p.box((.35,4.4,1.7), (-14.55,0,3.6), D, bevel=.05)
    for z in (3.1,3.6,4.1): p.box((.42,4.2,.16), (-14.56,0,z), 0xC9D0DA, bevel=0)
    p.box((.6,8.6,.8), (-15,0,1.7), D, bevel=.15); p.box((.6,8.6,.8), (16.3,0,1.7), D, bevel=.15); p.text('SCHOOL BUS', 1.0, (-9.05,0,9.45), D, (PI/2,0,-PI/2), .08)
    p.box((2.5,.2,6), (-6.6,4.2,5.1), D, bevel=.05)
    for x in (-7.2,-6): p.box((.95,.26,5.4), (x,4.2,5.1), g, bevel=.05)
    p.sign('STOP', 1.5, 1.2, (-4.2,-4.5,5.6), 0xD8332B, C['white'])
    return p

def fence_rail():
    p = K.Piece('FENCE_Rail'); m = 0x2F6B4A
    p.box((.6,.6,4.6), (0,0,2.3), m); p.sphere(.42, (0,0,4.7), C['gold'], seg=8)
    for z in (.9,3.7): p.box((10,.24,.3), (5,0,z), m, bevel=0)
    for k in range(1,8): p.box((.2,.2,3.8), (k*1.25,0,2.4), m, bevel=0)
    return p

def lamp():
    p = K.Piece('LAMP'); m = 0x2B3548
    p.cyl(.8,.6,.8, (0,0,.4), m, seg=10); p.cyl(.28,.22,11, (0,0,6), m, seg=8); p.cyl(.9,1.1,.3, (0,0,11.5), m, seg=8); p.cyl(.6,.9,1.7, (0,0,12.5), glow(0xFFE7A8,4), seg=8); p.cyl(1.25,.2,.8, (0,0,13.7), m, seg=8); return p

def bench():
    p = K.Piece('BENCH')
    for k in range(3): p.box((6,.55,.25), (0,-.7+k*.65,1.6), C['wood']); 
    for z in (2.4,3.1): p.box((6,.2,.5), (0,1.0,z), C['wood'], (.12,0,0))
    for x in (-2.3,2.3): p.box((.35,1.9,.3), (x,0,1.35), 0x2B3548); p.box((.35,.3,1.4), (x,-.7,.7), 0x2B3548); p.box((.35,.3,3.4), (x,1.18,1.7), 0x2B3548)
    return p

def bush(seed, fl=None):
    r = random.Random(seed); p = K.Piece('BUSH_%d' % seed)
    for k in range(5): p.sphere(r.uniform(1.4,2), ((k-2)*1.35, r.uniform(-.4,.4), r.uniform(.9,1.4)), (0x4E9A38,0x5DB545,0x3F8A34)[k%3], (1,1,.9), seg=10)
    if fl:
        for k in range(12): x = r.uniform(-3,3); p.sphere(.26, (x,-1.45-r.uniform(0,.25),r.uniform(.8,2.0)), fl, (1,.6,1), seg=6)
    return p

def tuft(seed, fl=None):
    r = random.Random(seed); p = K.Piece('TUFT_%d' % seed)
    for k in range(6): a = k/6*2*PI; p.cyl(.13,.01,r.uniform(.8,1.3), (cos(a)*.25,sin(a)*.25,.4), (0x6BB544,0x5AA03A)[k%2], (sin(a)*-.35,cos(a)*.35,0), 4)
    if fl: flower(p, (0,0,0), fl, 1.3, .32)
    return p

def playground():
    R, B, Y, Gc = 0xE8483F, 0x2F8FE8, 0xFFC52E, 0x4FC46A; F = (PI/2,0,0)
    pad = K.Piece('PLAY_Pad'); pad.box((60,56,.2), (0,0,0), 0xD9A05A, bevel=.05)
    for s in (-1,1): pad.box((61,.6,.5), (0,s*28.2,.05), C['woodD']); pad.box((.6,56,.5), (s*30.2,0,.05), C['woodD'])
    pad.place((110,-42,G)); g = G+.1
    p = K.Piece('PLAY_TowerSlide')
    for x in (-3,3):
        for y in (-3,3): p.box((.6,.6,12), (x,y,6), R)
    p.box((6.6,6.6,.5), (0,0,6), Y); p.cyl(5.6,.2,3.6, (0,0,13.7), B, (0,0,PI/4), 4)
    for z in (7.6,8.8): p.box((.3,6,.3), (-3,0,z), B); p.box((6,.3,.3), (0,3,z), B)
    p.box((6,.3,2.2), (0,3,7.4), Gc); p.box((.3,6,2.2), (-3,0,7.4), Gc)
    for x in (-1.2,1.2): rod(p, (x,-6.3,0), (x,-3.2,6.4), .35, B)                 # ladder south
    for k in range(1,6): t = k/6; p.box((2.3,.5,.25), (0,-6.3+3.1*t,6.4*t), Y)
    a = math.atan2(5.2,9); 
    p.box((10.5,2.8,.25), (7.7,0,3.65), Y, (0,a,0)); p.box((2.8,2.8,.25), (13.2,0,.92), Y)
    for s in (-1,1): p.box((10.6,.3,1), (7.8,s*1.4,3.95), R, (0,a,0)); p.box((2.9,.3,1), (13.2,s*1.4,1.05), R)
    p.box((.3,2.4,.8), (13.8,0,.4), R)
    p.place((94,-28,g))
    p = K.Piece('PLAY_Swings')
    p.cyl(.32,.32,16, (0,0,10), R, (0,PI/2,0), 10)
    for x in (-7.6,7.6):
        for y in (-3.4,3.4): p.tube([(x,y,0),(x,0,10)], .32, B, 8)
        p.box((.3,4.2,.3), (x,0,4), Y)
    for x in (-3.4,3.4):
        for s in (-1,1): p.cyl(.08,.08,7.8, (x+s*.95,0,6), C['metal'], seg=5)
        p.box((2.4,1.2,.3), (x,0,2.1), Y)
    p.place((124,-24,g))
    p = K.Piece('PLAY_SeeSaw'); p.box((1.6,2,1.7), (0,0,.85), B); p.box((13,1.3,.35), (0,0,2.05), Y, (0,.24,0))
    for s in (-1,1): p.box((1.4,1.5,.3), (s*5.6,0,2.35-s*1.36), R, (0,.24,0)); p.cyl(.12,.12,1.5, (s*4.4,0,3-s*1.07), R, F, 6); p.cyl(.1,.1,.9, (s*4.4,0,2.6-s*1.07), R, seg=6)
    p.place((92,-54,g), .3)
    p = K.Piece('PLAY_Carousel'); p.cyl(4.6,4.6,.5, (0,0,.65), R, seg=24); p.cyl(1,1.2,.5, (0,0,.25), C['metal'], seg=12); p.cyl(3.2,3.2,.08, (0,0,.93), Y, seg=24); p.cyl(.35,.35,3, (0,0,2.2), B, seg=8); p.sphere(.6, (0,0,3.8), Y, seg=10)
    for k in range(6): a = k/6*2*PI; c,s = cos(a),sin(a); p.curve([(c*.3,s*.3,3.2),(c*2.5,s*2.5,3.3),(c*4,s*4,2.6),(c*4.2,s*4.2,.8)], .15, B, 3, seg=6)
    p.place((112,-46,g))
    p = K.Piece('PLAY_SandBox')
    for s in (-1,1): p.box((11,.9,1.1), (0,s*5,.55), C['wood']); p.box((.9,9.2,1.1), (s*5,0,.55), C['wood'])
    p.box((9.4,9.4,.6), (0,0,.35), 0xF3DC9A, bevel=0)
    for x,y in ((-1.4,1),(1.4,1),(-1.4,3.4),(1.4,3.4)): p.cyl(.8,.65,1.7, (x,y,1.4), 0xE8C878, seg=10); p.cyl(.75,.05,.8, (x,y,2.65), 0xE8C878, seg=10)
    p.box((2.4,2.2,1.1), (0,2.2,1.1), 0xE8C878); p.cyl(.5,.7,1, (2.6,-2.4,1.15), B, seg=10); ring(p, .68, .06, (2.6,-2.4,1.75), Y, F, 10, 4); p.box((.4,1.5,.15), (-2.4,-2.6,.75), R, (0,0,.6))
    p.place((130,-56,g))
    sg = K.Piece('PLAY_Sign'); sg.cyl(.3,.3,7, (0,.25,3.5), C['wood'], seg=8); sg.sign(['PLAYGROUND','NO BITING!'], 8, 3, (0,0,6), 0x2F8FE8, C['white'], border=C['gold']); sg.place((86,-68,g))

def court():
    p = K.Piece('COURT'); W = C['white']; p.box((50,30,.2), (0,0,0), 0xC2603F, bevel=.04); z = .12
    for s in (-1,1): p.box((48,.3,.06), (0,s*14,z), W, bevel=0); p.box((.3,28,.06), (s*24,0,z), W, bevel=0); p.box((9,10,.05), (s*19.5,0,z), 0x2F6FB8, bevel=0)
    p.box((.3,28,.06), (0,0,z), W, bevel=0); ring(p, 4, .12, (0,0,z), W, n=24, seg=4); p.place((108,28,G))
    h = K.Piece('COURT_Hoop'); h.box((1.2,1.2,.8), (0,2.4,.4), C['dark']); h.cyl(.35,.3,10, (0,2.4,5), C['metal'], seg=8); h.box((.35,2.6,.35), (0,1.2,9.6), C['metal']); h.box((6,.3,4), (0,0,10), W); h.box((2.2,.1,1.6), (0,-.17,9.6), 0xE8483F); h.box((1.8,.12,1.2), (0,-.18,9.6), W, bevel=0)
    ring(h, .95, .1, (0,-1.2,8.6), 0xFF7A1F, n=14); lathe(h, [(.55,-1.4),(.93,0)], (0,-1.2,8.6), K.mat(0xFFFFFF,.6,alpha=.5), seg=10)
    h.place((132.2,28,G), -PI/2); h.place((83.8,28,G), PI/2)
    b = K.Piece('COURT_Ball'); b.sphere(.75, (0,0,.75), 0xE8752A, seg=12); ring(b, .755, .03, (0,0,.75), C['dark'], n=16, seg=4); ring(b, .755, .03, (0,0,.75), C['dark'], F0, 16, 4); b.place((100,22,G+.1))
F0 = (PI/2,0,0)

def build_ground():
    K.coll('OUT_GROUND'); r = random.Random(11); grass = 0x74B04A
    # four plates around the building, plus a deep plate below it
    for n,x0,x1,y0,y1 in (('S',-210,210,-160,-40.5),('N',-210,210,40.5,160),('W',-210,-60.5,-40.5,40.5),('E',60.5,210,-40.5,40.5)):
        p = K.Piece('GROUND_'+n); p.box((x1-x0,y1-y0,3), ((x0+x1)/2,(y0+y1)/2,G-1.5), grass, bevel=0); p.place()
    p = K.Piece('GROUND_Under'); p.box((121,81,1.5), (0,0,-2.75), 0x7A5230, bevel=0); p.place()
    # street, side walks
    p = K.Piece('STREET'); y = -101
    p.box((420,26,.1), (0,y,G+.05), 0x3A3D46, bevel=0)
    for s in (-1,1): p.box((420,.8,.45), (0,y+s*13.4,G+.2), 0xC9C4B8, bevel=.05); p.box((420,.35,.04), (0,y+s*11.8,G+.12), C['white'], bevel=0)
    for k in range(-20,21):
        if abs(k*10) > 9: p.box((5,.5,.04), (k*10,y,G+.12), 0xFFC52E, bevel=0)
    for k in range(-5,6): p.box((1.0,9,.04), (k*1.6,y+6.2,G+.13), C['white'], bevel=0); p.box((1.0,9,.04), (k*1.6,y-6.2,G+.13), C['white'], bevel=0)
    p.text('SCHOOL', 5, (-34,y+6,G+.13), C['white'], (0,0,PI/2*0), .03); p.place()
    p = K.Piece('PATHS'); p.box((31,16,.16), (0,-48.7,G+.08), 0xC9BFA8, bevel=.05); st = (0xD8CFBC,0xCFC5B0,0xE0D8C6)
    p.box((420,6,.24), (0,-84.2,G+.12), 0xCFC5B0, bevel=.04)
    for k in range(10): p.box((12,4.0,.2), (0,-79.2+k*4.03,G+.1), st[k%3], bevel=.06)
    for k in range(6): p.box((8,3.7,.18), (-100,-42-k*3.75,G+.09), st[k%3], bevel=.06)
    for k in range(22): p.box((4.2,6,.16), (-93.8+k*4.23+.1,-61,G+.08), st[(k+1)%3], bevel=.06)
    for k in range(17): p.box((4.2,6,.16), (8.2+k*4.23,-61,G+.08), st[(k+2)%3], bevel=.06)
    p.place()
    bus().place((42,-94,G+.1))
    f = fence_rail()
    for k in range(14): f.place((-150+k*10,-80,G)); f.place((10+k*10,-80,G))
    for k in range(19): f.place((-150,-80+k*10,G), PI/2); f.place((150,-80+k*10,G), PI/2)
    for k in range(30): f.place((-150+k*10,110,G))
    p = K.Piece('GATE_Pillar'); p.box((2.2,2.2,6.4), (0,0,3.2), C['brick'], bevel=.1); p.box((2.8,2.8,.6), (0,0,6.6), C['stone']); p.sphere(1, (0,0,7.7), C['stone'], seg=12)
    p.place((-9,-80,G)); p.place((9,-80,G)); 
    s = K.Piece('SCHOOL_Sign')
    for x in (-5.4,5.4): s.box((1.4,1.4,6.6), (x,0,3.3), C['brick']); s.box((1.8,1.8,.4), (x,0,6.8), C['stone'])
    s.sign(['RIDGEMOOR ELEMENTARY','WHERE EVERYTHING GROWS!'], 9.4, 3.6, (0,-.2,4.2), 0x24437F, C['white'], border=C['stone']); s.box((9.4,1,1.4), (0,0,.7), C['brick']); s.place((24,-73,G))
    s = K.Piece('STREET_SignSlow'); s.cyl(.15,.15,8, (0,.2,4), C['metal'], seg=8); s.sign(['SLOW','ZOMBIE','CROSSING'], 3.2, 3.4, (0,0,7), 0xFFC52E, C['dark'], border=C['dark']); s.place((-17,-83,G+.2)); 
    s = K.Piece('BUSSTOP'); s.cyl(.15,.15,8, (0,.2,4), C['metal'], seg=8); s.sign(['BUS','STOP'], 2.6, 2.4, (0,0,7.4), 0x2F6FB8, C['white'], border=C['white']); s.place((22,-83,G+.2))
    rk = K.Piece('BIKERACK'); 
    for k in range(5): rk.curve([(k*1.8,-1.2,0),(k*1.8,-1.2,2.2),(k*1.8,0,3),(k*1.8,1.2,2.2),(k*1.8,1.2,0)], .14, 0x2F8FE8, 4, seg=6)
    rk.place((-26,-68,G))
    b = bench(); b.place((-12,-68,G), PI/2); b.place((12,-68,G), -PI/2); b.place((84,-62+53,G), 0); b.place((144.5,-42,G), -PI/2)
    lp = lamp()
    for k,(x,y) in enumerate(((-9,-66),(9,-66),(-60,-79),(66,-79),(-120,-79),(120,-79),(-66,-56),(66,-56),(76,8),(0,60))):
        lp.place((x,y,G)); K.light((x,y,G+10.6), 1200, (1,.85,.55), 1, 'LIGHT_outside_%d' % (k+1))
    T = [tree('TREE_A',1), tree('TREE_B',2,0xE8332F), tree('TREE_C',3,0xD07BFF,True), tree('TREE_D',4,0xFFC52E)]
    pos = [(-40,-70),(48,-70),(-78,-72),(-140,-66),(-140,-20),(-141,30),(-138,62),(-108,64),(-84,96),(-58,66),(-30,92),(-6,72),(26,66),(54,90),(76,58),(100,78),(138,66),(138,96),(-120,96),(4,98),
           (142,-2),(70,-30),(-64,-126),(-20,-132),(30,-128),(80,-134),(130,-126),(-116,-132),(-170,-126),(178,-130),(-180,-50),(-176,20),(-182,90),(182,-46),(178,30),(184,100),(-60,136),(20,138),(100,136),(-140,140)]
    for k,(x,y) in enumerate(pos): T[(k*7+k//3)%4].place((x,y,G), r.uniform(0,6.28), r.uniform(.9,1.25))
    B = [bush(1), bush(2,0xFF6FAE), bush(3,0xFFE27A)]
    for k,(x,y,rz) in enumerate(((-46,-44,0),(-26,-44,0),(28,-44,0),(40,-44,0),(52,-44,0),(-52,44.5,PI),(-36,44.5,PI),(-10,44.5,PI),(12,44.5,PI),(32,44.5,PI),(50,44.5,PI),(64.5,-20,PI/2),(64.5,-4,PI/2),(64.5,14,PI/2),(64.5,30,PI/2),(-20,-76.5,0),(-32,-76.5,0),(-52,-76.5,0),(34,-76.5,0),(56,-76.5,0),(-9,-46,PI/2),(-44,-76.5,0))):
        if abs(x) < 11 and y == -46: continue
        B[k%3].place((x,y,G), rz, r.uniform(.85,1.05))
    TF = [tuft(1), tuft(2), tuft(3,0xFFFFFF), tuft(4,0xFFC52E), tuft(5,0xFF6FAE)]; n = 0
    while n < 150:
        x, y = r.uniform(-146,146), r.uniform(-78,106)
        if abs(x) < 72 and -58 < y < 50 or -134 < x < -66 and -44 < y < 44 or 78 < x < 142 and -72 < y < 46 or abs(y+61) < 5 and abs(x) < 106 or abs(x) < 9 and y < 0 or abs(x+100) < 6 and y < -38 or abs(x-24) < 8 and abs(y+73) < 3: continue
        TF[n%5].place((x,y,G), r.uniform(0,6), r.uniform(.9,1.4)); n += 1
    playground(); court()
    for k,(x,y) in enumerate(((-30,-56),(30,-54),(104,-20),(-80,-56),(70,40),(-50,60))): K.marker('SPAWN_Zombie_outside_%d' % (k+1), (x,y,G))
    K.marker('SPAWN_Players_street', (0,-74,G+.2)); K.marker('LOOT_outside_1', (130,-56,G+1)); K.marker('LOOT_outside_2', (32,-88,G)); K.marker('LOOT_outside_3', (-22,-68,G))
    K.coll('OUT_CHARS'); K.zombie('OUT_Zombie_play', (104,-20,G+.1), .4, 1, 0xFFC52E, flower=0xB57BFF); K.zombie('OUT_Zombie_lawn', (-30,-54,G), -.5, 1, 0xE8483F, hair=0xC9762F, flower=0xFFC52E); K.zombie('OUT_Zombie_street', (31,-56,G), .5, 1, 0x4FC46A, skirt=0x8A5FD0)

# ---------------------------------------------------------------- 2 garden
def bed(kind, L=15, W=7):
    r = random.Random(kind); p = K.Piece('BED_'+kind); w = 0xB5713A
    for s in (-1,1): p.box((L,.5,1.5), (0,s*(W/2-.25),.75), w); p.box((.5,W-1,1.5), (s*(L/2-.25),0,.75), w)
    for x in (-1,1):
        for y in (-1,1): p.box((.8,.8,1.8), (x*(L/2-.3),y*(W/2-.3),.9), C['woodD'])
    p.box((L-.9,W-.9,1.1), (0,0,.6), 0x4A2F20, bevel=0); z = 1.15
    grid = [(x,y) for x in range(-6,7,2) for y in (-2,0,2)]
    for k,(x,y) in enumerate(grid):
        x += r.uniform(-.2,.2)
        if kind == 'carrots':
            p.cyl(.36,.42,.5, (x,y,z+.12), 0xFF7A1F, seg=8)
            for a in range(3): p.leaf((x,y,z+.35), .5, C['leafB'], a*2.1, 1.1)
        elif kind == 'pumpkins' and k%4 == 0:
            for a in range(5): p.sphere(.8, (x+cos(a*1.257)*.4,y+sin(a*1.257)*.4,z+.62), 0xF0802A, (.8,.8,.85), seg=8)
            p.cyl(.18,.12,.6, (x,y,z+1.45), C['leafC'], seg=6); p.leaf((x+.6,y+.4,z+.1), .8, C['leafA'], r.uniform(0,6), .3)
        elif kind == 'cabbage' and k%2 == 0:
            p.sphere(.62, (x,y,z+.5), 0xA8E07A, seg=8)
            for a in range(6): p.leaf((x,y,z+.05), .62, (0x6FBF50,0x8FD468)[a%2], a*1.05, .5)
        elif kind == 'tomatoes' and k%2 == 0:
            p.cyl(.08,.08,3.4, (x,y,z+1.6), C['woodL'], seg=5)
            for a in range(5): p.leaf((x,y,z+.4+a*.5), .55, LEAF[a%3], a*2.4, .2); p.sphere(.32, (x+cos(a*2.4+1)*.42,y+sin(a*2.4+1)*.42,z+.7+a*.45), 0xE8332F, seg=7)
        elif kind == 'flowers' and k%6 != 4: flower(p, (x,y,z), FLOW[k%5], r.uniform(1,1.8), .42)
        elif kind == 'sunflowers' and k%3 == 1:
            h = r.uniform(4.2,5.4); p.tube([(x,y,z),(x+.1,y,z+h*.5),(x,y-.1,z+h)], .13, C['leafA'], 6)
            for a in range(10): t = a*2*PI/10; p.sphere(.42, (x+cos(t)*.85,y-.3,z+h+sin(t)*.85), 0xFFC52E, (1,.25,.5), (0,-t,0), 6)
            p.sphere(.62, (x,y-.35,z+h), 0x6B4226, (1,.4,1), seg=10)
            for a in range(4): p.leaf((x,y,z+.8+a*.6), .7, C['leafB'], a*1.9, .4)
    sg = {'carrots':'CARROTS','pumpkins':'PUMPKINS','cabbage':'CABBAGE','tomatoes':'TOMATOES','flowers':'FLOWERS','sunflowers':'SUNFLOWERS'}[kind]
    p.sign(sg, 3.4, .8, (0,-W/2-.1,.85), C['cream'], 0x4A2F20)
    return p

def glasshouse(name, L, W, hw, hr, step=4, base=1.5, door=5, basecol=None, frame=0xF6F5EE):
    """Glass house, ridge along X, door opening in the south wall (door>0) - origin floor centre."""
    p = K.Piece(name); f = frame; g = glass(); bc = basecol or C['wood']; hx, hy = L/2, W/2; door_z = 8
    def wall(a, b, d0=0):
        a, b = Vector(a), Vector(b); d = b-a; n = max(1, round(d.length/step)); ang = math.atan2(d.y, d.x)
        for k in range(n):                                       # the next wall sets the corner post
            q = a+d*k/n
            if d0 and abs(q.x) < d0/2: continue
            p.box((.4,.4,hw), (q.x,q.y,hw/2), f, (0,0,ang), .05)
        segs = [(a,b)] if not d0 else [(a, Vector((-d0/2,a.y,0))), (Vector((d0/2,a.y,0)), b)]
        for u,v in segs:
            c = (u+v)/2; l = (v-u).length
            p.box((l,.5,base), (c.x,c.y,base/2), bc, (0,0,ang), .05); p.box((l,.12,hw-base-.2), (c.x,c.y,(hw+base)/2), g, (0,0,ang), 0); p.box((l,.28,.28), (c.x,c.y,(hw+base)/2), f, (0,0,ang), 0)
            if d0: p.box((.5,.5,hw), ((-d0/2 if u is a else d0/2),a.y,hw/2), f, bevel=.05)
        p.box((d.length+.4,.45,.45), ((a.x+b.x)/2,(a.y+b.y)/2,hw), f, (0,0,ang), .05)
        if d0 and hw > door_z+.5: p.box((d0,.12,hw-door_z), (0,a.y,(hw+door_z)/2), g, bevel=0); p.box((d0,.4,.4), (0,a.y,door_z), f)
    wall((-hx,-hy,0),(hx,-hy,0),door); wall((hx,-hy,0),(hx,hy,0)); wall((hx,hy,0),(-hx,hy,0)); wall((-hx,hy,0),(-hx,-hy,0))
    sl = math.hypot(hy, hr); a = math.atan2(hr, hy); n = round(L/step)
    for s in (-1,1):
        p.box((L,sl,.12), (0,s*hy/2,hw+hr/2), g, (-s*a,0,0), 0); p.box((L,.3,.3), (0,s*hy/2,hw+hr/2), f, (-s*a,0,0), 0)
        for k in range(n+1): p.box((.35,sl,.35), (-hx+L*k/n,s*hy/2,hw+hr/2), f, (-s*a,0,0), .04)
        prism(p, [(-hy,0),(hy,0),(0,hr)], .12, (s*hx,0,hw), g, (0,0,PI/2)); p.box((.3,.3,hr), (s*hx,0,hw+hr/2), f, bevel=0)
    p.box((L+.5,.6,.5), (0,0,hw+hr), f)
    return p

def pot(p, x, y, z, rnd, s=1., fl=True):
    lathe(p, [(0,0),(.45*s,0),(.62*s,.9*s),(.72*s,.9*s),(.72*s,1.1*s),(.55*s,1.1*s),(.5*s,.95*s),(0,.95*s)], (x,y,z), 0xD0673A, seg=10)
    for k in range(5): p.leaf((x,y,z+.95*s), .55*s, rnd.choice(LEAF), k*1.26, rnd.uniform(.4,1.1))
    if fl: flower(p, (x,y,z+.95*s), rnd.choice(FLOW), 1.0*s, .3*s)

HR = 2.5
def plant_heads():
    up = K.Piece('STORY_PlantHead'); lo = K.Piece('STORY_PlantHead_Jaw'); gr, lip, inn = K.mat(0x55A62F,.4), 0x9BE04A, K.mat(0xD8285A,.35)
    n = 7; q = [k/n*PI/2 for k in range(n+1)]; c = (0,-HR,0); S = (1,1.12,1)
    # upper jaw: hinge = origin, mouth plane z=0, front = -Y
    lathe(up, [(cos(a)*HR, sin(a)*HR*.8) for a in q[:-1]]+[(0,HR*.8)], c, gr, scale=S, seg=20)
    lathe(up, [(0,HR*.62)]+[(cos(a)*HR*.88, sin(a)*HR*.62) for a in q[:-1]][::-1], c, inn, scale=S, seg=20)
    lathe(lo, [(0,-HR*.62)]+[(cos(a)*HR, -sin(a)*HR*.62) for a in q[:-1]][::-1], c, gr, scale=S, seg=20)
    lathe(lo, [(cos(a)*HR*.88, -sin(a)*HR*.46) for a in q[:-1]]+[(0,-HR*.46)], c, inn, scale=S, seg=20)
    for p, s in ((up,1),(lo,-1)):
        ring(p, HR*.95, .2, c, lip, n=22, scale=S)
        for k in range(13):
            a = -PI/2+(k-6)*.36+(.18 if s < 0 else 0); 
            if s < 0 and k == 12: continue
            big = 1.25 if k in (4,8) else 1.
            p.cyl(.001 if s > 0 else .27*big, .27*big if s > 0 else .001, .85*big, (cos(a)*HR*.93, -HR+sin(a)*HR*.93*1.12, -s*.4*big), 0xFFF8E2, seg=7)
    lo.sphere(1, (0,-HR*1.1,-.75), 0xFF7FA8, (1.2,1.75,.4), (.08,0,0), 12)                       # tongue
    for s in (-1,1):                                                                             # eyes on top
        up.sphere(.82, (s*.95,-HR*1.12,HR*.86), 0xFFFFFF, seg=12); up.sphere(.42, (s*.86,-HR*1.12-.62,HR*.9), 0x1A2010, (1,.5,1), seg=10); up.sphere(.13, (s*.86-.12,-HR*1.12-.82,HR*.9+.16), 0xFFFFFF, seg=6)
        up.box((1.5,.36,.3), (s*.98,-HR*1.12-.5,HR*1.18), C['leafC'], (0,s*.28,0), .08)
    for x,y,z,s in ((1.5,-1.6,1.1,.36),(-1.6,-1.8,1.05,.4),(0,-1.2,1.85,.42),(-.9,-.75,1.25,.3),(1,-.7,1.2,.28)): up.sphere(s, (x,y,z), 0xB56BE8, (1,1,.6), seg=8)
    for k in range(9): a = k/9*2*PI; up.sphere(1, (cos(a)*1.55,.25,sin(a)*1.55), (0xFF6FAE,0xFF9ACB)[k%2], (1.25,.2,.62), (.0,-a,0), 8)   # petal collar
    up.sphere(.95, (0,.6,.05), gr, seg=12)
    return up, lo

def head(up, lo, name, loc, rot, opened, scale, parent):
    o = up.place(loc, rot, scale, name); j = lo.place((0,0,-.1), (opened,0,0), 1, name+'_Jaw'); j.parent = o; o.parent = parent; return o

def teacher(name, loc, rz, scale):
    p = K.Piece(name); br = 0x8A5A34
    for x in (-.5,.5): p.box((.96,1,1.9), (x,0,1.05), 0x46547A, bevel=.12); p.box((1,1.25,.45), (x,-.1,.22), 0x15120F, bevel=.1)
    p.box((2,1,2), (0,0,3), C['white'], bevel=.12)
    for x in (-.68,.68): p.box((.7,1.1,2.04), (x,0,3), br, bevel=.1)
    p.box((1.9,.2,2.04), (0,.47,3), br, bevel=.05)
    p.box((.34,.1,1.3), (0,-.55,3.15), 0xC2332B, bevel=.03); p.box((.28,.14,.24), (0,-.55,3.85), 0xC2332B, bevel=.03)
    for x, a in ((-1.5,-.35),(1.5,1.5)):                                       # +x arm reaches out to the plant
        dy, dz = -sin(a), -cos(a); p.box((1,1,2), (x,dy*.75,3.75+dz*.75), SKIN, (-a,0,0), .14); p.box((1.06,1.06,1.2), (x,dy*.28,3.75+dz*.28), br, (-a,0,0), .14)
    p.box((1.4,1.4,1.4), (0,0,4.75), SKIN, bevel=.12); p.box((1.52,1.52,.45), (0,.02,5.38), 0x4A3020, bevel=.12); p.box((1.5,.4,1), (0,.6,4.98), 0x4A3020, bevel=.1)
    for x in (-.4,0,.4): p.box((.34,.8,.34), (x,-.2,5.68), 0x4A3020, (0,x*.4,0), .08)
    for x in (-.32,.32): p.sphere(.12, (x,-.7,4.88), 0x20180F, (1,.4,1.3), seg=8); ring(p, .28, .05, (x,-.78,4.88), 0x15120F, F0, 12, 5)
    p.box((.14,.08,.08), (0,-.78,4.9), 0x15120F, bevel=0); p.sphere(.13, (0,-.7,4.42), 0x5A2A22, (1,.4,1.35), seg=8)
    for x in (-.32,.32): p.box((.36,.08,.09), (x,-.73,5.24), 0x4A3020, (0,x*.5,0), 0)
    return p.place(loc, rz, scale)

def build_garden():
    K.coll('OUT_GARDEN'); r = random.Random(5); W = K.mat(C['white'],.5)
    f = K.Piece('GARDEN_Picket'); f.box((.55,.55,4), (0,0,2), W); f.cyl(.45,.02,.45, (0,0,4.2), W, (0,0,PI/4), 4)
    for z in (1.1,2.7): f.box((5,.2,.35), (2.5,.12,z), W, bevel=0)
    for k in range(4): prism(f, [(-.3,.25),(.3,.25),(.3,3.2),(0,3.65),(-.3,3.2)], .16, (1+k,-.05,0), W)
    for k in range(12):
        if k not in (5,6): f.place((-130+k*5,-40,G))
        f.place((-70-k*5,40,G), PI)
    for k in range(16): f.place((-70,-40+k*5,G), PI/2); f.place((-130,40-k*5,G), -PI/2)
    p = K.Piece('GARDEN_GateArch'); gr = C['wood']
    for x in (-5,5): p.box((.9,.9,11), (x,0,5.5), gr); p.box((1.3,1.3,.4), (x,0,.2), C['woodD'])
    p.box((12.4,.7,.7), (0,0,11), gr); p.sign('SCHOOL GARDEN', 9.6, 2, (0,-.2,9.55), 0x6B4226, 0xFFF0C8, border=0x8FD468); p.sign('BE NICE TO THE PLANTS', 9.6, 2, (0,.2,9.55), 0x6B4226, 0xFFF0C8, (PI/2,0,PI), 0x8FD468)
    for x in (-5,5): p.tube([(x+cos(t*.6)*.72,sin(t*.6)*.72,t*.32) for t in range(34)], .14, C['leafA'], 5)
    for k in range(26): x = -6+k*.48; p.leaf((x,r.uniform(-.3,.3),11.3), r.uniform(.4,.65), LEAF[k%3], r.uniform(0,6), r.uniform(.1,.9))
    for k in range(7): p.sphere(.35, (-5.4+k*1.8,-.45,11.45), FLOW[k%5], (1,.7,1), seg=7)
    p.place((-100,-40,G))
    g = K.Piece('GARDEN_GateWing')                                                 # opened inwards, hinge = origin
    for z in (1,2.8): g.box((4.1,.25,.35), (2.1,.12,z), W, bevel=0)
    for k in range(5): prism(g, [(-.3,.25),(.3,.25),(.3,3.2),(0,3.65),(-.3,3.2)], .16, (.45+k*.82,-.05,0), W)
    g.place((-104.4,-39.4,G), PI/2-.15); g.place((-95.6,-39.4,G), PI/2+.15)
    for (kind,x,y) in (('carrots',-118,-28),('tomatoes',-118,-15),('cabbage',-118,-2),('pumpkins',-82,-28),('flowers',-82,-15),('sunflowers',-82,-2)): bed(kind).place((x,y,G))
    p = K.Piece('GARDEN_Path'); 
    for k in range(8): p.cyl(1.9,1.9,.16, ((-1)**k*.9,-35+k*4.4,.08), (0xD8CFBC,0xC9BFA8)[k%2], seg=9)
    p.place((-100,0,G))
    # greenhouse shed (north west)
    gh = glasshouse('GARDEN_Greenhouse', 18, 12, 9, 4, 4.5, 2, 5); gh.box((17.6,11.6,.2), (0,0,.1), 0xC9A878, bevel=0); gh.place((-118,29,G))
    p = K.Piece('GARDEN_GreenhouseTables')
    for x in (-6.4,6.4):
        p.box((3.4,9,.35), (x,0,3), C['woodL'])
        for y in (-4,4): p.box((3,.35,2.9), (x,y,1.45), C['woodD'])
        for k in range(4): pot(p, x, -3.3+k*2.2, 3.15, r, .95, k%2 == 0)
    p.box((5.6,2.2,.35), (0,4.2,3), C['woodL']); 
    for x in (-2.4,2.4): p.box((.35,2,2.9), (x,4.2,1.45), C['woodD'])
    pot(p, -1.4, 4.2, 3.15, r, 1.1); pot(p, 1.4, 4.2, 3.15, r, 1.1); p.place((-118,29,G+.2)); K.light((-118,29,8), 700, (1,.95,.75), 1, 'LIGHT_garden_2')
    # compost + tools (north east)
    p = K.Piece('GARDEN_Compost')
    for z in (.5,1.4,2.3,3.2):
        for s in (-1,1): p.box((6,.3,.7), (0,s*2.85,z), C['wood']) if s > 0 or z < 2 else None; p.box((.3,5.4,.7), (s*2.85,0,z), C['wood'])
    for x in (-2.85,2.85):
        for y in (-2.85,2.85): p.box((.6,.6,3.9), (x,y,1.95), C['woodD'])
    p.sphere(1, (0,.2,1.0), 0x5A3A22, (2.6,2.5,1.7), seg=12)
    for k in range(12): a, d = r.uniform(0,6.28), r.uniform(.3,1.9); p.leaf((cos(a)*d,.2+sin(a)*d,1.0+1.7*math.sqrt(1-(d/2.7)**2)), .45, r.choice((0xD98A3A,0x8FB84A,0xB5653A)), r.uniform(0,6), .1)
    p.sphere(.4, (.6,-1,2.65), 0xE8483F, seg=8); p.sign('COMPOST (YUM)', 4.6, .9, (0,-3.05,1.0), C['cream'], 0x4A2F20); p.place((-77,33,G))
    p = K.Piece('GARDEN_ToolRack')
    for x in (-4,4): p.box((.5,.5,6), (x,0,3), C['woodD'])
    for z in (2,5): p.box((8.6,.3,.7), (0,0,z), C['wood'])
    for x,c,k in ((-2.9,0xE8483F,0),(-.9,0x2F8FE8,1),(1.1,0x4FC46A,2),(3,0xFFC52E,3)):
        p.cyl(.15,.15,6, (x,-.38,3.5), C['woodL'], seg=6); p.box((.9,.22,.25), (x,-.38,6.5), c)
        if k == 0: p.box((1.1,.2,1.4), (x,-.4,.75), C['metal'], bevel=.08)
        elif k == 1:
            p.box((1.6,.2,.25), (x,-.4,.95), C['metal'])
            for d in range(4): p.box((.12,.15,.8), (x-.66+d*.44,-.4,.5), C['metal'], bevel=0)
        elif k == 2: p.box((1.4,.22,.7), (x,-.45,.5), C['metal'], bevel=.08)
        else: 
            for d in range(-3,4): rod(p, (x,-.38,1.5), (x+d*.28,-.38,.1), .1, 0x4FC46A)
    p.place((-90,37.6,G))
    p = K.Piece('GARDEN_Wheelbarrow'); prism(p, [(-1.6,0),(1.6,0),(2.4,1.6),(-2.2,1.6)], 2.6, (0,0,1.3), 0xE8483F); p.box((4,2.2,.2), (.1,0,2.95), 0x5A3A22, bevel=0); p.cyl(.95,.95,.45, (-2.3,0,.95), 0x20242C, F0, 14)
    for s in (-1,1): rod(p, (-2.4,s*.45,1), (4.6,s*1.1,2.2), .22, C['woodL']); p.box((.22,.22,1.5), (1.4,s*.9,.75), C['metal'])
    for k in range(3): flower(p, (-1+k*1.1,(-1)**k*.4,3.0), FLOW[k], .9, .34)
    p.place((-85,12,G), 2.4)
    def can(p):
        b = K.mat(0x2F86E8,.35); lathe(p, [(0,0),(1.05,0),(1.0,1.9),(.75,2.1),(.6,2.1)], (0,0,0), b, seg=14); p.cyl(.66,.66,.1, (0,0,2.05), 0x7FD0FF, seg=12)
        p.tube([(0,-.9,.6),(0,-1.7,1.3),(0,-2.4,2.4)], .22, b, 8, .16); p.cyl(.2,.5,.35, (0,-2.5,2.55), 0xFFC52E, (.55,0,0), 10); p.curve([(0,.6,2.05),(0,1.1,2.9),(0,1.7,2.2),(0,1.0,.8)], .15, b, 4, seg=6)
    p = K.Piece('GARDEN_WateringCan'); can(p); p.place((-107.5,3.4,G), .8, 1.1)
    p = K.Piece('GARDEN_Scarecrow'); p.box((.4,.4,6), (0,0,3), C['woodD']); p.box((6,.4,.4), (0,0,5), C['woodD']); p.box((2.2,1.1,2.4), (0,0,4.2), 0xC2543B, bevel=.15); p.box((4.4,1,.9), (0,0,5), 0xC2543B, bevel=.12)
    p.box((1.5,1.5,1.5), (0,0,6.5), 0xE8C878, bevel=.15); p.cyl(1.6,1.6,.2, (0,0,7.3), 0xD9A03A, seg=14); p.cyl(.9,.6,1.1, (0,0,7.9), 0xD9A03A, seg=12)
    for x in (-.35,.35): p.sphere(.17, (x,-.76,6.7), 0x20180F, (1,.5,1), seg=7); p.sphere(.4, (x*7.3,0,5), 0xF3D77A, seg=6)
    p.box((.8,.08,.14), (0,-.77,6.2), 0x20180F, bevel=0); p.place((-118,4,G))
    p = K.Piece('GARDEN_SignPlant'); p.box((.5,.5,5), (0,.3,2.5), C['woodD']); p.sign(['NEW PLANT!','DO NOT PET'], 6, 2.6, (0,0,4.6), 0x8A5A2B, 0xFFF0C8, border=C['woodD']); p.place((-88.5,8,G), .35)
    for k,(x,y) in enumerate(((-73,20),(-73,12),(-127.4,14),(-127.4,8),(-104,37.5),(-97.5,37.5))): bush(20+k%2, FLOW[k%5]).place((x,y,G), PI/2 if k < 4 else 0, .62)
    # ---- the plant
    P = Vector((-100,17,G)); p = K.Piece('STORY_Plant'); gr = K.mat(0x5DB52F,.4)
    for s in (-1,1): p.box((17,.8,2), (0,s*7.1,1), 0xB5713A, bevel=.1); p.box((.8,13.4,2), (s*8.1,0,1), 0xB5713A, bevel=.1)
    for x in (-8.1,8.1):
        for y in (-7.1,7.1): p.box((1.2,1.2,2.5), (x,y,1.25), C['woodD'])
    p.box((15.6,13.6,1.6), (0,0,.85), 0x4A2F20, bevel=0); p.sphere(1, (0,0,1.4), 0x5A3A26, (5,4.4,1.3), seg=14)
    bigleaves(p, (0,0,2.2), 11, 3.3, r, (.12,.4)); bigleaves(p, (0,.3,2.4), 8, 2.5, r, (.5,.9))
    H = {'STORY_PlantHead': ((2.6,-6.2,7.4), (.1,0,.0), .62, 1.0), 'STORY_PlantHead2': ((-5.8,1.2,16.4), (-.12,0,-.25), .7, 1.25), 'STORY_PlantHead3': ((6.2,2.6,10.2), (0,0,.55), .4, .8)}
    p.curve([(1.2,-.8,1.6),(3.4,.6,5.5),(4.0,-1.2,9.6),(3.0,-4.4,9.8),(2.6,-6.1,7.5)], 1.0, gr, 7, seg=10, r_end=.7)
    p.curve([(-1,.6,1.6),(-2.4,1.8,5.5),(-2,3.2,10.4),(-4.4,3.6,14.6),(-5.8,1.3,16.4)], 1.15, gr, 7, seg=10, r_end=.8)
    p.curve([(1.4,1.6,1.6),(3.6,3.4,4.4),(4.6,4.6,8),(6.0,4.4,10.4),(6.2,2.7,10.2)], .8, gr, 6, seg=9, r_end=.55)
    for x,y,z,a in ((3.9,.4,6.5,.3),(-2.6,1.9,6.5,2.8),(-2.0,3.2,10,1.6),(4.7,4.6,7.6,1.0)): p.leaf((x,y,z), 1.3, C['leafB'], a, .35)
    for k in range(9): a = k*.7+.2; p.sphere(.5, (cos(a)*r.uniform(4.8,6),sin(a)*r.uniform(4.2,5.6),1.85), (0xE8483F,0xFFC52E,0xFF9ACB)[k%3], seg=9)
    for s, e in (((-6,-5.4,1.5),(-1)),((6.4,-5,1.5),(1))): p.curve([s,(s[0]+e*1.6,s[1]-1.2,2.7),(s[0]+e*2.6,s[1]-1.6,1.2),(s[0]+e*3.4,s[1]-2,.25),(s[0]+e*5,s[1]-1.4,.2)], .34, gr, 5, seg=7, r_end=.1)
    body = p.place(P); up, lo = plant_heads()
    for n,(l,ro,op,sc) in H.items(): head(up, lo, n, l, ro, op, sc, body)
    # teacher: the +x arm becomes -x after turning north; scale 1.3 -> arm 1.95 from the centre
    tx = P.x+2.6+1.95; ty = 1.7
    teacher('STORY_TeacherModel', (tx,ty,G), PI, 1.3); K.marker('STORY_Teacher', (tx,ty,G), 'ARROWS', 2)
    K.marker('STORY_Bite', (P.x+2.6,ty+2.3,G+4.9)); K.marker('STORY_Camera', (-84,-14,8)); K.marker('LOOT_garden_1', (-77,28.5,G)); K.marker('LOOT_garden_2', (-118,27,G+.2)); K.marker('KEY_garden_1', (-107.5,3.4,G+2))
    K.light((-100,6,13), 1500, (.85,1,.6), 1.5, 'LIGHT_garden_1'); K.light((-100,-26,12), 1200, (1,.9,.7), 1.5, 'LIGHT_garden_3')
    ff = K.Piece('GARDEN_Fireflies')
    for k in range(26): ff.sphere(.13, (r.uniform(-26,26),r.uniform(-34,34),r.uniform(3,12)), glow(C['glow'],5), seg=5)
    ff.place((-100,0,G))

# ---------------------------------------------------------------- 3 roof garden + facade
def build_roof():
    K.coll('OUT_ROOFGARDEN'); r = random.Random(8); z = 48
    # door on the east side: build the house with the ridge along X, use a south door turned to face south
    g = glasshouse('ROOF_Greenhouse', 36, 28, 10, 5, 6, 1.6, 7, 0xE4DCC8); g.box((35.4,27.4,.12), (0,0,.06), 0x9A8A6A, bevel=0); g.place((-12,0,z))
    for k,(x,y,rz) in enumerate(((-24.5,10.6,0),(-10,10.6,0),(-27.2,-1,PI/2),(3.2,2,PI/2),(-24,-10.6,0))):
        p = K.Piece('ROOF_Planter_%d' % (k+1)); L = 11
        for s in (-1,1): p.box((L,.4,1.8), (0,s*1.7,.9), 0x3FA0A8); p.box((.4,3.2,1.8), (s*(L/2-.2),0,.9), 0x3FA0A8)
        p.box((L-.6,3.2,1.4), (0,0,.75), 0x4A2F20, bevel=0)
        for j in range(4):
            x0 = -3.9+j*2.6; bigleaves(p, (x0,0,1.4), 6, r.uniform(.9,1.3), r, (.4,1.2))
            if (j+k)%2: flower(p, (x0,0,1.4), FLOW[(j+k)%5], r.uniform(2.5,4), .6)
            else: p.curve([(x0,0,1.4),(x0+.4,.2,3.5),(x0-.3,-.2,5.5+r.random())], .22, C['leafA'], 4, seg=6); bigleaves(p, (x0-.3,-.2,5.6), 6, 1.0, r, (-.3,.6))
        p.place((x,y,z+.1), rz)
    p = K.Piece('ROOF_CenterPlant'); lathe(p, [(0,0),(2.2,0),(2.9,2.2),(3.2,2.2),(3.2,2.7),(2.7,2.7),(2.6,2.3),(0,2.3)], (0,0,0), 0x8A5FD0, seg=16)
    p.curve([(0,0,2.2),(.7,.4,5),(-.4,.2,8),(.1,0,10.6)], .7, C['leafA'], 6, seg=9, r_end=.4); bigleaves(p, (0,0,2.5), 9, 2.2, r, (.25,.8)); bigleaves(p, (0,0,10.4), 9, 2.0, r, (-.35,.35))
    for k in range(8): a = k/8*2*PI; p.sphere(.8, (cos(a)*1.1,sin(a)*1.1,11.2), 0xFF6FAE, (1.2,.6,.3), (0,-.35,a), 8)
    p.sphere(.8, (0,0,11.3), glow(C['gold'],1), seg=10); p.place((-12,0,z+.1))
    p = K.Piece('ROOF_Bench'); p.box((5,1.7,.35), (0,0,1.6), C['woodL']); [p.box((.4,1.5,1.5), (x,0,.75), C['woodD']) for x in (-2,2)]; p.place((-3,-11.4,z+.1))
    p = K.Piece('ROOF_VinesOut')                                          # creeping out of the ridge and down the glass
    for x0,s in ((-12,-1),(-4,-1),(5,1),(12,-1),(-9,1)):
        pts = [(x0,0,15.4),(x0+1,s*4,14.2),(x0-1,s*9,12.4),(x0+.6,s*14.4,10.4),(x0-.4,s*14.8,6),(x0+.5,s*14.7,1.2)]
        p.curve(pts, .38, C['leafA'], 5, seg=6, r_end=.15)
        for a,b in zip(pts,pts[1:]):
            for t in (.2,.6): q = Vector(a).lerp(Vector(b),t); p.leaf(q, r.uniform(.8,1.2), r.choice(LEAF), r.uniform(0,6), .35)
    p.place((-12,0,z)); K.light((-20,0,z+9), 1300, (.85,1,.7), 1.5, 'LIGHT_roof_1'); K.light((-2,0,z+9), 1300, (1,.85,.95), 1.5, 'LIGHT_roof_2')
    K.marker('LOOT_roof_1', (-3,-11.4,z+2)); K.marker('CHEST_roof_1', (2.4,-10.6,z+.1)); chest('Rare', (2.4,-10.6,z+.12), -PI/2, 'CHESTMODEL_roof_1'); K.marker('SPAWN_Zombie_roof_1', (-18,-5,z+.1))

def facade_vine(name, seed, height, r0, sway, leaves, size, start=0., flowers=6):
    """Climbs a wall; wall face = local y 0, outside = -y, base = z 0 (grass)."""
    r = random.Random(seed); p = K.Piece(name); n = max(5, int(height/2)); ph = r.uniform(0,6)
    
    def out(z):                                                    # wall 0, storey cornices 1.1, roof cornice 1.4
        b = 0
        for zc, w, d in ((15.2,1.2,1.1),(31.2,1.2,1.1),(48.7,2.9,1.45)): b = max(b, d*min(1,max(0,1-(abs(z-zc)-w)/1.6)))
        return b
    def path(t): z = start+height*t; return Vector((sin(t*7*height/50+ph)*sway*(1-.3*t), -r0*(1-.55*t)-.15-out(z+G), z))
    pts = [path(k/n) for k in range(n+1)]
    if start < .1: pts = [Vector((pts[0].x+r.choice((-3,3)),-3.6,-.3)), Vector((pts[0].x+.6,-2.4,.5))] + pts[0:1] + pts[1:]; pts[2].z = 2
    p.curve(pts, r0, C['leafA'], 3, seg=9, r_end=r0*.45)
    if r0 > .6:                                                    # second thinner strand twisting round
        p.curve([path(k/(2*n))+Vector((sin(k*1.5)*r0*1.25, -abs(cos(k*1.5))*r0*.8, 0)) for k in range(2*n+1)], r0*.42, C['leafB'], 2, seg=6, r_end=.12)
    for k in range(leaves):
        t = (k+.5)/leaves; q = path(t); s = -1 if k%2 else 1; a = r.uniform(-.7,.5); sz = size*r.uniform(.75,1.2)*(1-.3*t)
        c = q + Vector((s*cos(a)*(sz*.8+r0*.6), -r0*.7-r.uniform(0,.3), sin(a)*sz*.8))
        p.sphere(1, c, r.choice(LEAF), (sz,sz*.09,sz*.62), (r.uniform(-.45,.1),(-a if s > 0 else a+PI*0),r.uniform(-.3,.3)), 6)
    for k in range(flowers):
        q = path((k+.7)/flowers*.95)+Vector((r.uniform(-1,1)*r0,-r0*1.3-.2,0)); c = FLOW[k%5]
        for j in range(5): b = j*2*PI/5; p.sphere(size*.3, q+Vector((cos(b)*size*.3,0,sin(b)*size*.3)), c, (1,.4,1), seg=5)
        p.sphere(size*.2, q+Vector((0,-size*.13,0)), C['gold'], seg=6)
    return p

def build_facade():
    K.coll('OUT_FACADEVINES'); Y = -40.5
    S = [(-57.6,52.4,1.25,1.0,40,2.1,0),(58.2,52.4,1.0,.8,36,1.8,0),(-18,30,.55,.8,26,1.3,0),(42,40,.6,.7,30,1.35,0),(-42,14,.45,.6,14,1.1,0),(30,13,.45,.6,14,1.1,0),(-30,17,.4,.7,16,1.1,31),(18,20,.4,.7,18,1.1,28)]
    for k,(x,h,r0,sw,n,sz,z0) in enumerate(S): facade_vine('VINE_South_%d' % (k+1), 40+k, h, r0, sw, n, sz, z0).place((x,Y,G))
    Wt = [(-30,52.4,1.3,2.4,44,2.3,0),(-8,38,.9,2.2,36,1.9,0),(8,52.4,1.1,2.6,42,2.1,0),(27,30,.7,2,28,1.6,0),(-20,22,.6,1.6,20,1.5,0),(35,44,.8,1.3,34,1.7,0)]
    for k,(y,h,r0,sw,n,sz,z0) in enumerate(Wt): facade_vine('VINE_West_%d' % (k+1), 70+k, h, r0, sw, n, sz, z0).place((-60.5,y,G), -PI/2)

# ---------------------------------------------------------------- 4 secret rooms
SR = {}
def secret_pieces():
    r = random.Random(21); SR.clear(); W = C['white']; pu = 0x5B3FA8
    p = K.Piece('SEC_Rack'); p.box((12.4,.3,6.4), (0,-.15,0), 0x3E2A80, bevel=.08); p.box((11.8,.2,5.8), (0,-.3,0), 0x7A5BD0, bevel=.05)
    for x,t in ((-4,'FOAM'),(0,'WATER'),(4,'GUM')):
        p.sign(t, 2.7, .75, (x,-.45,-2.3), C['gold'], 0x33205A)
        for d in (-.55,.55): p.box((.16,1.0,.16), (x+d,-.8,-.2), W, bevel=.03)
    for x in (-5.8,5.8):
        for z in (-2.8,2.8): p.sphere(.17, (x,-.42,z), C['gold'], seg=6)
    SR['rack'] = p
    p = K.Piece('SEC_Crate'); p.box((2.8,2.8,2.6), (0,0,1.3), 0x2F7A55, bevel=.12); p.box((2.92,2.92,.34), (0,0,1.4), C['gold'], bevel=.04); p.box((.34,2.92,2.7), (0,0,1.32), 0x3F9A6C, bevel=.04); SR['crate'] = p
    p = K.Piece('SEC_CrateWood'); p.box((2.7,2.7,2.7), (0,0,1.35), C['woodL'], bevel=.05)
    for s in (-1,1):
        for t in (.2,2.5): p.box((2.85,.16,.4), (0,s*1.36,t), C['wood']); p.box((.16,2.85,.4), (s*1.36,0,t), C['wood'])
        rod(p, (-1.1,s*1.38,.4), (1.1,s*1.38,2.3), .3, C['wood'])
    SR['crateW'] = p
    p = K.Piece('SEC_Shelf'); L = 7                                                 # back = y 0, front -y
    p.box((L,.2,7.6), (0,-.1,3.8), C['woodD']); 
    for x in (-L/2+.15,L/2-.15): p.box((.3,1.8,7.6), (x,-.9,3.8), C['wood'])
    for z in (.2,2.1,4.0,5.9,7.5): p.box((L,1.8,.25), (0,-.9,z), C['wood'])
    for i,z in enumerate((.33,2.23,4.13)):
        x = -3.1
        while x < 2.7:
            w, h = r.uniform(.3,.5), r.uniform(1.05,1.5)
            if r.random() < .82: p.box((w-.03,1.1,h), (x+w/2,-.95,z+h/2), r.choice((0xE8483F,0x2F8FE8,0x4FC46A,0xFFC52E,0x8A5FD0,0xFF7A1F)), bevel=.03)
            x += w
    for x,c in ((-2.4,0x7BE86A),(-1,0xFF7AD0),(.5,0x5FD0FF),(2,0xFFD84A)): p.cyl(.42,.42,.9, (x,-.9,6.5), K.mat(c,.1,emit=.6), seg=10); p.cyl(.3,.3,.2, (x,-.9,7.03), C['woodL'], seg=8)
    SR['shelf'] = p
    for nm, c1, c2 in (('rugStar',0xFF5FA8,0xFFD84A),('rugMoon',0x2F6FD8,0xBFE8FF),('rugLeaf',0x2FA56A,0xD9FF7A)):
        p = K.Piece('SEC_'+nm)
        if nm == 'rugStar': p.box((8,11,.14), (0,0,.07), c1, bevel=.04); p.box((7,10,.04), (0,0,.15), 0xFF9ACB, bevel=0); prism(p, [(cos(PI/2+k*PI/5)*(2.6 if k%2==0 else 1.1), sin(PI/2+k*PI/5)*(2.6 if k%2==0 else 1.1)) for k in range(10)], .05, (0,0,.19), c2, (-PI/2,0,0))
        else:
            p.cyl(4.6,4.6,.14, (0,0,.07), c1, seg=28); p.cyl(4,4,.05, (0,0,.15), c2, seg=28); p.cyl(3.4,3.4,.05, (0,0,.18), c1, seg=28)
            p.text('?' if nm == 'rugMoon' else 'SSSH!', 5 if nm == 'rugMoon' else 1.9, (0,0,.21), c2, (0,0,0), .04)
        SR[nm] = p
    for nm, c in (('beanP',0xFF6FAE),('beanB',0x35B0F0),('beanY',0xFFB52E)):
        p = K.Piece('SEC_'+nm); p.sphere(1.7, (0,0,.95), c, (1,1.05,.58), seg=14); p.sphere(1.25, (0,.75,1.65), c, (1.05,.6,.85), (-.35,0,0), 12); SR[nm] = p
    def string(L, seed):
        p = K.Piece('SEC_Lights_%d' % L); n = max(2,round(L/4)); pts = []
        for k in range(n*4+1): t = k/4; x = -L/2+t*L/n; f = t%1; pts.append((x,-.22,-1.1*4*f*(1-f)))
        p.tube(pts, .06, C['dark'], 5)
        for k,q in enumerate(pts):
            if k%4 == 0: p.box((.2,.25,.2), (q[0],-.13,q[2]), C['metal'], bevel=0)
            if k%2 == 1 or k%4 == 2: p.sphere(.24, (q[0],q[1],q[2]-.28), glow((0xFFD84A,0xFF7AC0,0x7FE0FF,0x9BFF7A)[k%4 if k%4 != 2 else (k//4)%4],4), seg=7)
        return p
    SR['str15'] = string(14,1); SR['str30'] = string(28,2)
    p = K.Piece('SEC_Table'); p.box((6.4,3.6,.35), (0,0,3), C['woodL'])
    for x in (-2.8,2.8):
        for y in (-1.4,1.4): p.box((.45,.45,2.9), (x,y,1.45), C['wood'])
    p.box((4.6,2.7,.05), (0,0,3.2), C['cream'], bevel=0)
    for (x,y,w,h,c) in ((-1.4,.6,1.3,.8,0x8FD468),(.2,.6,1.3,.8,0x7FC0F0),(1.6,.6,.9,.8,0xFFC52E),(-1.2,-.7,1.7,.8,0xFF9ACB),(1,-.7,2.1,.8,0xB9A0FF)): p.box((w,h,.05), (x,y,3.24), c, bevel=0)
    p.text('X', .7, (1.6,.6,3.28), 0xD8332B, (0,0,0), .04); p.cyl(.4,.34,.8, (-2.75,-1.2,3.58), 0x2F8FE8, seg=10)
    SR['map'] = p
    p = K.Piece('SEC_Lantern'); p.cyl(.6,.6,.25, (0,0,.13), C['dark'], seg=10); p.cyl(.5,.5,1, (0,0,.75), glow(0xFFD98A,5), seg=10); p.cyl(.65,.3,.4, (0,0,1.45), C['dark'], seg=10); ring(p, .4, .06, (0,0,1.75), C['dark'], F0, 10, 5); SR['lantern'] = p
    p = K.Piece('SEC_Bed'); p.box((4.2,8.4,.9), (0,0,.45), C['wood']); p.box((3.9,8,.8), (0,0,1.2), W, bevel=.2); p.box((4.1,5.4,.35), (0,-1.3,1.6), 0x3FA0E8, bevel=.12); p.box((3,1.6,.6), (0,2.9,1.8), 0xFFE27A, bevel=.2)
    for k in range(4): p.sphere(.35, (-1.3+k*.85,-3+(k%2)*2.6,1.76), 0xFFD84A, (1,1,.2), seg=6)
    SR['bed'] = p
    p = K.Piece('SEC_Pipes')
    for k,(z,c) in enumerate(((11.6,0x3FC0A0),(12.6,0xFF9A3C))):
        p.cyl(.38,.38,14.6, (0,-.6,z), c, (0,PI/2,0), 10)
        for x in (-6,-1,4): p.cyl(.52,.52,.5, (x+k,-.6,z), 0xD9D0F0, (0,PI/2,0), 10); p.box((.25,.55,.25), (x+k,-.25,z), C['metal'], bevel=0)
    SR['pipes'] = p
    p = K.Piece('SEC_Monitors'); p.box((8,2.4,.35), (0,-1.3,3), 0x3E2A80)
    for x in (-3.6,3.6): p.box((.5,2.2,2.9), (x,-1.3,1.45), 0x5B3FA8)
    for x,z,c,t in ((-2.5,4.5,0x4FE08A,'HALL'),(0,4.5,0x5FD0FF,'GYM?'),(2.5,4.5,0xFF9ACB,'BOSS'),(-1.25,6.6,0xFFD84A,'CAFE'),(1.25,6.6,0xB9A0FF,'ROOF')): p.box((2.4,.7,2), (x,-.55,z), C['dark'], bevel=.08); p.box((2.05,.1,1.62), (x,-.93,z), glow(c,1.3), bevel=0); p.text(t, .7, (x,-1.0,z), 0x20143F, depth=.03, width=1.8)
    p.box((.5,.4,.4), (0,-.5,3.35), C['dark']); p.box((3,.9,.18), (0,-1.9,3.27), W, bevel=.05)
    for k in range(3): p.box((2.6,.18,.08), (0,-2.15+k*.25,3.39), 0xB9A0FF, bevel=0)
    SR['monitors'] = p
    p = K.Piece('SEC_Workbench'); p.box((7,2.6,.4), (0,-1.4,3), C['woodL']); p.box((6.6,2.3,.3), (0,-1.4,.9), C['wood']); p.box((7,.25,2.6), (0,-.13,4.5), 0x3E2A80)
    for x in (-3.2,3.2): p.box((.5,2.4,2.8), (x,-1.4,1.4), C['woodD'])
    for x,c in ((-2.6,0xE8483F),(-1.6,0x4FC46A),(1.8,0xFFC52E),(2.7,0x2F8FE8)): p.box((.3,.15,1.2), (x,-.33,4.4), C['metal'], bevel=.03); p.box((.38,.22,.7), (x,-.35,5.1), c, bevel=.05)
    p.box((1.4,.9,.7), (2.4,-1.3,3.55), 0xE8483F); p.box((.9,.12,.12), (2.4,-1.3,4.1), C['dark'], bevel=0); SR['bench'] = p
    p = K.Piece('SEC_Armchair'); c = 0xE0506A; p.box((3.6,3.2,1.2), (0,0,.9), c, bevel=.2); p.box((3.6,1,3.4), (0,1.4,2.4), c, bevel=.3); p.box((2.2,2.4,.5), (0,-.3,1.7), 0xFF8AA0, bevel=.15)
    for x in (-1.6,1.6): p.box((.8,3.2,1.9), (x,-.1,1.6), c, bevel=.25)
    for x in (-1.4,1.4):
        for y in (-1.2,1.2): p.cyl(.2,.2,.4, (x,y,.2), C['woodD'], seg=6)
    SR['chair'] = p

def poster(name, lines, w, h, bg, fg, loc, rz, border=0xFFC52E):
    """Wall board; loc on the wall face, front looks to -y before turning."""
    p = K.Piece(name); p.sign(lines, w, h, (0,-.1,0), bg, fg, border=border); return p.place(loc, rz)

def rack(room, loc, rz):
    """Rack board with the three toy blasters; loc = point on the wall face, front -> -y before turning."""
    SR['rack'].place(loc, rz, 1, 'SEC_Rack_'+room); M = Matrix.Translation(loc) @ Matrix.Rotation(rz,4,'Z')
    for key,x in (('Foam',-4.6),('Water',-.8),('Gum',3.4)): put(key, M @ Vector((x,-.85,-.75)), rz+PI/2, 'RACK_%s_%s' % (key,room), .95)

def build_secrets():
    secret_pieces()
    def common(n, x0, x1, y0, y1, z, L1, L2):
        cx, cy = (x0+x1)/2, (y0+y1)/2; k = 'secret%d' % n
        SR['str15'].place((cx,y0+.5,z+12.6), PI, 1, 'SEC_LightsS_'+k); n != 1 and SR['str15'].place((cx,y1-.5,z+12.6), 0, 1, 'SEC_LightsN_'+k); SR['str30'].place((x1-.5,cy,z+12.6), -PI/2, 1, 'SEC_LightsE_'+k)
        K.light((cx,cy-8,z+11), 1100, L1, 1.5, 'LIGHT_%s_1' % k); K.light((cx,cy+8,z+11), 1000, L2, 1.5, 'LIGHT_%s_2' % k)
    # the shell paints walls and floor; wall face = border +-.5, floor furniture keeps .6 because of the skirting
    # ---- 1: camp behind the wc (x 20..36, y 8..40, opening west y 34)
    K.coll('OUT_SECRET1'); z = 0; common(1, 20, 36, 8, 40, z, (.85,.7,1), (1,.8,.6))
    rack('secret1', (28,8.5,z+6.8), PI); chest('Rare', (28,10.6,z), PI, 'CHESTMODEL_secret1_1'); K.marker('CHEST_secret1_1', (28,10.6,z))
    SR['rugStar'].place((28,20,z)); SR['crate'].place((22.4,10.4,z)); SR['crateW'].place((33.9,10.4,z)); SR['crate'].place((33.9,13.6,z)); SR['shelf'].place((35.4,18.5,z), -PI/2)
    SR['bed'].place((33.1,34.6,z)); SR['beanB'].place((22.8,25.4,z), PI/2); SR['beanP'].place((33,26,z), -PI/2); SR['lantern'].place((22.4,10.4,z+2.72)); SR['pipes'].place((28,39.5,z))
    poster('SEC_Poster1', ['TOP SECRET','KIDS ONLY'], 6, 3, 0xFFC52E, 0x33205A, (24.5,39.5,z+8), 0, 0xFF6FAE); poster('SEC_Poster1b', ['NO ZOMBIES','ALLOWED'], 5.4, 2.8, 0xE8483F, C['white'], (20.5,20,z+8), PI/2, C['white'])
    put('Skate', (22.0,16.2,z+.75), 0, 'SECITEM_Skateboard_secret1'); put('Spray', (34.4,10.4,z+2.78+2.1), .3, 'SECITEM_WeedSpray_secret1')
    K.marker('LOOT_secret1_1', (34,18.5,z)); K.marker('LOOT_secret1_2', (22.4,10.4,z)); K.marker('LOOT_secret1_3', (33.1,34.6,z))
    # ---- 2: map room behind the library shelf (x -16..0, y -40..-8, opening west y -24)
    K.coll('OUT_SECRET2'); z = 16; common(2, -16, 0, -40, -8, z, (.75,.75,1), (1,.75,.95))
    rack('secret2', (-.5,-24,z+6.8), -PI/2); chest('Epic', (-2.4,-24,z), -PI/2, 'CHESTMODEL_secret2_1'); K.marker('CHEST_secret2_1', (-2.4,-24,z))
    SR['rugMoon'].place((-8.4,-24,z), -PI/2); SR['map'].place((-7.2,-34.6,z)); SR['lantern'].place((-5.0,-33.6,z+3.18)); SR['chair'].place((-7.2,-38.0+.2,z), PI); SR['shelf'].place((-15.4,-34.4,z), PI/2); SR['shelf'].place((-10.6,-8.6,z)); SR['shelf'].place((-15.4,-14.4,z), PI/2)
    SR['beanY'].place((-3.4,-16.4,z), -PI/2-.4); SR['crateW'].place((-2.6,-10.6,z)); SR['crateW'].place((-2.2,-31,z), .15); SR['crate'].place((-2.3,-37.6,z))
    poster('SEC_Poster2', ['ESCAPE PLAN:','1. RUN  2. SNACK','3. RUN AGAIN'], 6.4, 3.6, C['cream'], 0x33205A, (-.5,-35,z+8.4), -PI/2, 0x8A5FD0); poster('SEC_Poster2b', ['SSSH!','SECRET CLUB'], 5.4, 2.8, 0x2F8FE8, C['white'], (-3.8,-8.5,z+7.6), 0, C['white'])
    put('Banana', (-2.6,-10.6,z+2.78+.95), 0, 'SECITEM_BananaPeel_secret2'); put('Key', (-8.4,-35.4,z+3.42+.0), (0,PI/2,.8), 'SECITEM_Key_secret2'); K.marker('KEY_secret2_1', (-8.4,-35.4,z+3.4))
    K.marker('LOOT_secret2_1', (-14,-34.4,z)); K.marker('LOOT_secret2_2', (-10.6,-10,z)); K.marker('LOOT_secret2_3', (-2.3,-37.6,z))
    # ---- 3: agent lab behind the archive (x 4..20, y 8..40, opening west y 34)
    K.coll('OUT_SECRET3'); z = 32; common(3, 4, 20, 8, 40, z, (.8,.65,1), (.7,1,.75))
    rack('secret3', (12,8.5,z+7), PI); chest('Legendary', (12,11,z+.5), PI, 'CHESTMODEL_secret3_1'); K.marker('CHEST_secret3_1', (12,11,z+.5))
    p = K.Piece('SEC_Podium'); p.box((5.4,3.8,.5), (0,0,.25), 0x3E2A80, bevel=.1); p.box((5.5,3.9,.12), (0,0,.3), glow(C['gold'],2), bevel=0); p.place((12,11,z))
    SR['rugLeaf'].place((12,20,z)); SR['monitors'].place((19.4,20,z), -PI/2); SR['beanP'].place((15,20,z), -PI/2); SR['bench'].place((19.4,34,z), -PI/2)
    put('Blower', (17.7,34.9,z+3.2+2.13), -PI/2, 'SECITEM_TurboLeafBlower_secret3', 1); put('Spray', (17.6,32.2,z+3.2+2.1), 0, 'SECITEM_WeedSpray_secret3'); SR['shelf'].place((12.6,39.4,z)); SR['crate'].place((6.3,10.4,z)); SR['crate'].place((6.3,13.5,z), .1); SR['crateW'].place((17.9,10.4,z)); SR['crateW'].place((17.9,27.4,z), .1); SR['lantern'].place((17.9,10.4,z+2.72)); SR['beanB'].place((6.8,24.6,z), PI/2)
    poster('SEC_Poster3', ['BOSS WEAKNESS:','LEAF BLOWERS!'], 6.4, 3, 0x4FC46A, 0x20143F, (4.5,19,z+8), PI/2, C['gold'])
    r = random.Random(4); p = K.Piece('SEC_VineCreep')                              # infection reaches the top floor
    for x0 in (-4.6,5.6):
        pts = [(x0,-.5,14.7),(x0+.8,-.6,12.2),(x0-.5,-.55,10),(x0+.3,-.6,7.9 if x0 < 0 else 9)]; p.curve(pts, .3, C['leafA'], 5, seg=6, r_end=.1)
        for q in pts:
            for s in (0,PI): p.leaf((q[0],-.65,q[2]), .6, r.choice(LEAF), s+r.uniform(-.3,0) if s else -r.uniform(0,.3), .2)
        flower(p, (pts[-1][0],-.8,pts[-1][2]-.2), 0xFF6FAE, .4, .35)
    p.place((12,39.5,z)); K.marker('LOOT_secret3_1', (18,20,z)); K.marker('LOOT_secret3_2', (18,34,z)); K.marker('LOOT_secret3_3', (12.6,38,z))

def build():
    build_items(); build_ground(); build_garden(); build_roof(); build_facade(); build_secrets()
