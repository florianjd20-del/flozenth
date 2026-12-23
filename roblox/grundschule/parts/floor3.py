"""F3: furniture + decoration of the third floor rooms (z=32). Not walls/corridor/stairs/secret room."""
import bpy, bmesh, math, random
import kit as K
from kit import PI, C, Piece
from mathutils import Matrix, Vector
Z = 32
R = dict(teachers=(-60,-24,8,40), archive=(-24,4,8,40), store3=(20,36,8,40), class3a=(-60,-32,-40,-8),
         wild=(-32,8,-40,-8), ante=(8,28,-40,-8), principal=(28,60,-40,-8))
LEAF = (C['leafA'], C['leafB'], C['leafC'])
RZ = dict(N=0, S=PI, E=-PI/2, W=PI/2)          # local -Y looks into the room
PAPER = 0xF6F5EE

# ---------- placing ----------
def put(p, x, y, rz=0, z=0, s=1, name=None): return p.place((x, y, Z+z), rz, s, name)
def onwall(p, room, side, t, z=0, s=1, gap=.02, name=None):
    """Put a piece whose back is local y=0 against the wall face of a room; t = coordinate along the wall."""
    x0, x1, y0, y1 = R[room]
    if 'WallVine' in p.name:                                  # keep the leaves inside the room
        if p.me is None: p.place((0,0,0)); bpy.data.objects.remove(bpy.data.objects[p.name])
        a, b = min(v.co.x for v in p.me.vertices), max(v.co.x for v in p.me.vertices)
        if side in 'SE': a, b = -b, -a
        lo, hi = (x0, x1) if side in 'NS' else (y0, y1); t = min(max(t, lo+.45-a), hi-.45-b)
    x, y = dict(N=(t, y1-.5-gap), S=(t, y0+.5+gap), E=(x1-.5-gap, t), W=(x0+.5+gap, t))[side]
    return put(p, x, y, RZ[side], z, s, name)
def mk(kind, room, n, x, y, z=0): return K.marker('%s_%s_%d' % (kind, room, n), (x, y, Z+z))
def lights(room, pts, power=1200, color=(1,.92,.8)):
    for i, (x, y) in enumerate(pts): K.light((x, y, Z+12), power, color, 1.5, 'LIGHT_%s_%d' % (room, i+1))

# ---------- plants ----------
def glowmat(c=0xD9FF7A, e=2.5): return K.mat(c, emit=e)
def blossom(p, loc, r, col, face='up', core=None, n=6):
    """Flower head. face up or front (-Y)."""
    x, y, z = loc
    for k in range(n):
        a = k/n*2*PI
        if face == 'up': p.sphere(r*.55, (x+math.cos(a)*r*.62, y+math.sin(a)*r*.62, z), col, (1,.7,.3), (0,-.3,a), 6)
        else: p.sphere(r*.55, (x+math.cos(a)*r*.62, y, z+math.sin(a)*r*.62), col, (1,.3,.7), (0,-a,0), 6)
    o = (0,0,r*.12) if face == 'up' else (0,-r*.16,0)
    p.sphere(r*.38, (x+o[0], y+o[1], z+o[2]), core or K.mat(C['gold'], emit=1.2), seg=8)
def stemflower(p, x, y, h, col, r, rng, z0=0):
    dx, dy = rng.uniform(-.25,.25), rng.uniform(-.25,.25)
    p.tube([(x,y,z0), (x+dx*.3,y+dy*.3,z0+h*.5), (x+dx,y+dy,z0+h)], .08, C['leafA'], 5)
    p.leaf((x+dx*.2,y+dy*.2,z0+h*.4), .35, C['leafB'], rng.uniform(0,6.28), .5)
    blossom(p, (x+dx,y+dy,z0+h), r, col)
def lf(p, loc, size, m, yaw=0, pitch=.4):
    """Chunkier, wider leaf than K.leaf (concept picture 14)."""
    M = K._rot((0,0,yaw)) @ K._rot((0,-pitch,0)); return p.sphere(1, Vector(loc)+M @ Vector((size*.85,0,0)), m, (size,size*.62,size*.17), tuple(M.to_euler()), 8)
def wallvine(name, h, seed, w=.7, flowers=2, thick=.24):
    """Climbing vine, back at y=0, from floor to height h."""
    rng = random.Random(seed); p = Piece(name); f = rng.uniform(0,6); n = 7
    path = lambda t: (math.sin(f+t*5)*w + (t-.5)*w*.6, -.34, .02+t*h)
    p.curve([path(i/n) for i in range(n+1)], thick, C['leafC'], 3, seg=6, r_end=thick*.6)
    m = int(h*2)
    for i in range(m):
        x, y, z = path((i+.4)/m); yaw = -PI/2 + (1 if i % 2 else -1)*rng.uniform(.35,1.15)
        lf(p, (x,y-.12,z), rng.uniform(.55,.9), LEAF[rng.randrange(3)], yaw, rng.uniform(-.7,.7))
    for i in range(flowers):
        x, y, z = path((i+.7)/(flowers+.3)); blossom(p, (x,y-.62,z), .55, (C['pink'],0xFFD95E,0xE98BFF)[i % 3], 'front')
    return p
def hang(name, h, seed):
    """Vine hanging from z=0 downwards with a glowing bulb flower."""
    rng = random.Random(seed); p = Piece(name); a = rng.uniform(0,6)
    path = lambda t: (math.sin(a+t*4)*.3*t, math.cos(a+t*3)*.3*t, -t*h)
    p.curve([path(i/4) for i in range(5)], .13, C['leafC'], 3, seg=5, r_end=.07)
    m = int(h*1.8)
    for i in range(m): lf(p, path((i+.3)/m), rng.uniform(.35,.58), LEAF[i % 3], i*2.4, rng.uniform(-.5,.3))
    x, y, z = path(1); p.sphere(.32, (x,y,z-.2), glowmat(), (1,1,1.25), seg=8)
    for k in range(4): p.leaf((x,y,z+.05), .3, C['pink'], k*PI/2, -.9)
    return p
def swag(name, L, sag, seed, thick=.22):
    """Garland along X, centred, ends at z=0."""
    rng = random.Random(seed); p = Piece(name)
    path = lambda t: ((t-.5)*L, math.sin(t*9+seed)*.35, -sag*(1-(2*t-1)**2) + math.sin(t*14)*.12)
    p.curve([path(i/10) for i in range(11)], thick, C['leafC'], 3, seg=6)
    m = int(L*1.6)
    for i in range(m): lf(p, path((i+.5)/m), rng.uniform(.5,.85), LEAF[rng.randrange(3)], rng.uniform(0,6.28), rng.uniform(-.8,.4))
    for i in range(int(L/4)):
        x, y, z = path((i+.5)/int(L/4)); p.sphere(.24, (x,y,z-.35), glowmat((0xD9FF7A,0xFFC4E4,0xFFE58A)[i % 3]), seg=8)
    return p
def bush(name, seed, r=1.4, n=16, yaw=(0,2*PI), fl=2, glow=1):
    rng = random.Random(seed); p = Piece(name)
    for i in range(n):
        a = yaw[0]+(yaw[1]-yaw[0])*((i*.618) % 1); s = r/1.9*rng.uniform(.75,1.1)
        p.leaf((math.cos(a)*.12, math.sin(a)*.12, .06), s, LEAF[i % 3], a, .22+1.05*((i*.37) % 1))
    for i in range(fl):
        a = yaw[0]+(yaw[1]-yaw[0])*(i+.5)/fl; stemflower(p, math.cos(a)*r*.35, math.sin(a)*r*.35, r*rng.uniform(.8,1.1), (C['pink'],0xFFD95E,0x7FD4FF)[(i+seed) % 3], .42, rng)
    for i in range(glow):
        a = yaw[0]+(yaw[1]-yaw[0])*(i+.8)/(glow+.6); x, y = math.cos(a)*r*.55, math.sin(a)*r*.55
        p.cyl(.1,.07,.5,(x,y,.25),0xEFE6CF,seg=6); p.sphere(.3,(x,y,.52),glowmat(0x9CF5FF),(1,1,.6),seg=8)
    return p
def creeper(name, L, seed, amp=1.):
    """Flat floor vine along X, max .5 high: does not block the way."""
    rng = random.Random(seed); p = Piece(name); f = rng.uniform(0,6)
    path = lambda t: ((t-.5)*L, math.sin(f+t*6)*amp, .12)
    p.curve([path(i/8) for i in range(9)], .17, C['leafC'], 3, seg=6, r_end=.07)
    m = int(L*1.5)
    for i in range(m):
        x, y, z = path((i+.5)/m); p.leaf((x,y,.14), rng.uniform(.35,.6), LEAF[i % 3], (1 if i % 2 else -1)*rng.uniform(.8,2.2), .12)
    for t in (.3,.75): blossom(p, (path(t)[0],path(t)[1],.36), .4, C['pink'] if t < .5 else 0xFFD95E)
    return p
def moss(name, r, seed):
    rng = random.Random(seed); p = Piece(name)
    for i in range(5): p.sphere(r*rng.uniform(.35,.65), (rng.uniform(-.6,.6)*r, rng.uniform(-.6,.6)*r, 0), (0x6FA340,0x7DB04A,0x659939)[i % 3], (1,.8,.09/r), (0,0,rng.uniform(0,3)), 16)
    return p

class Kit3: pass
V = Kit3()
def make_plants():
    V.wv = [wallvine('F3_WallVine%d' % i, 14.4, 40+i, flowers=i % 3+1) for i in range(4)]
    V.wvs = [wallvine('F3_WallVineShort%d' % i, 7.5, 50+i, .5, 1, .18) for i in range(2)]
    V.hang = [hang('F3_HangVine%d' % i, h, 60+i) for i, h in enumerate((2.6,3.8,5))]
    V.corner = [bush('F3_CornerBush%d' % i, 70+i, 2.6, 16, (.2,PI/2-.2), 2, 1) for i in range(2)]
    V.wallb = [bush('F3_WallBush%d' % i, 80+i, 1.8, 14, (-PI+.25,-.25), 2, 1) for i in range(2)]
    V.bush = [bush('F3_Bush%d' % i, 90+i, 1.6, 16) for i in range(2)]
    V.creep = [creeper('F3_Creeper%d' % i, 9, 100+i) for i in range(3)]
    V.moss = [moss('F3_Moss%d' % i, 2.6, 110+i) for i in range(2)]
    V.swag = {}
CR = dict(SW=0, SE=PI/2, NE=PI, NW=-PI/2)
def corner(room, c, i=0, s=1.):
    x0, x1, y0, y1 = R[room]; put(V.corner[i], x0+.6 if 'W' in c else x1-.6, y0+.6 if 'S' in c else y1-.6, CR[c], 0, s)
def swagx(room, y, z=14.2, sag=2.2, rot=False):
    x0, x1, y0, y1 = R[room]; L = (y1-y0 if rot else x1-x0)-1.3; k = (round(L), sag)
    if k not in V.swag: V.swag[k] = swag('F3_Swag%d' % k[0], L, sag, k[0])
    put(V.swag[k], y if rot else (x0+x1)/2, (y0+y1)/2 if rot else y, PI/2 if rot else 0, z)

# ---------- furniture ----------
def chair(name, col):
    p = Piece(name)
    for x in (-.65,.65):
        for y in (-.65,.65): p.box((.2,.2,1.5), (x,y,.75), C['metal'], bevel=.04)
        p.box((.2,.2,1.9), (x,.75,2.4), C['metal'], bevel=.04)
    p.box((1.7,1.7,.25), (0,0,1.6), col); p.box((1.7,.25,1.3), (0,.66,2.9), col); return p
def table(name, w, d, h, top=C['wood'], leg=C['woodD'], t=.35):
    p = Piece(name); p.box((w,d,t), (0,0,h-t/2), top)
    for x in (-1,1):
        for y in (-1,1): p.box((.4,.4,h-t), (x*(w/2-.45),y*(d/2-.45),(h-t)/2), leg, bevel=.05)
    return p
def sofa(name, w, col, dark):
    """Back at y=0, faces -Y."""
    p = Piece(name); p.box((w,3,.9), (0,-1.6,.75), dark); p.box((w,.9,2.6), (0,-.5,2.1), col, bevel=.2)
    for x in (-1,1): p.box((.8,3.1,1.7), (x*(w/2-.4),-1.6,1.25), col, bevel=.2)
    n = 2 if w < 7 else 3; cw = (w-1.7)/n
    for i in range(n): p.box((cw-.08,2.1,.6), (-(w-1.7)/2+cw*(i+.5),-2,1.45), col, bevel=.18)
    for x in (-1,1):
        for y in (-.4,-2.8): p.cyl(.18,.14,.3, (x*(w/2-.4),y,.15), C['woodD'], seg=8)
    return p
BOOK = [C[k] for k in ('red','blue','green','yellow','orange','purple')]
def books(p, x0, x1, y, z, rng, h=1.2, d=1.0):
    x = x0
    while x < x1-.3:
        w = rng.choice((.26,.34,.42)); hh = h*rng.uniform(.72,1)
        if rng.random() < .1: x += .5; continue
        p.box((w-.03,d,hh), (x+w/2,y,z+hh/2), rng.choice(BOOK), bevel=.03); x += w
def bookshelf(name, w, h, seed, wood=C['wood'], back=C['woodD']):
    rng = random.Random(seed); p = Piece(name); d = 1.7
    p.box((w,.2,h), (0,-.1,h/2), back, bevel=.02)
    for x in (-1,1): p.box((.35,d,h), (x*(w/2-.175),-d/2,h/2), wood)
    p.box((w+.3,d+.2,.45), (0,-d/2-.02,h-.1), wood); p.box((w-.6,d-.1,.4), (0,-d/2,.2), wood)
    n = int((h-.6)/1.75); s = (h-.75)/n
    for i in range(n):
        z = .4+i*s
        if i: p.box((w-.7,d-.15,.2), (0,-d/2,z-.1), wood, bevel=.03)
        books(p, -w/2+.4, w/2-.4, -.85, z, rng, s-.45)
    return p
def cabinet(name, col, dark, open_=None, plant=False):
    """Filing cabinet 2 x 2.3 x 6.6, back at y=+1.15 (centred)."""
    p = Piece(name); p.box((2,2.3,6.6), (0,0,3.3), col, bevel=.07)
    for i in range(4):
        z = .85+i*1.6; o = 1.3 if i == open_ else 0
        if o:
            p.box((1.7,1.3,.1), (0,-1.7,z-.6), dark, bevel=.02)
            for x in (-.82,.82): p.box((.08,1.3,1.0), (x,-1.7,z-.15), dark, bevel=.02)
            for k in range(4): p.box((1.5,.08,1.1), (0,-1.35-k*.28,z), (PAPER,0xF0D9A4)[k % 2], (.08*(k-1),0,0), .02)
        p.box((1.76,.14,1.42), (0,-1.2-o,z), col, bevel=.04)
        p.box((.8,.05,.32), (0,-1.29-o,z+.3), PAPER, bevel=.01); p.box((.6,.16,.14), (0,-1.33-o,z-.12), dark, bevel=.03)
    if plant:
        rng = random.Random(3)
        for k in range(7): p.leaf((0,0,6.6), rng.uniform(.5,.75), LEAF[k % 3], k*.9, .25+.5*(k % 2))
        stemflower(p, 0, 0, 1.1, C['pink'], .45, rng, 6.6)
    return p
def carton(name, s=2., label=None, col=0xD2A566):
    p = Piece(name); p.box((s,s*.9,s*.8), (0,0,s*.4), col, bevel=.05); p.box((s*.22,s*.92,.04), (0,0,s*.8), 0xEBD3A0, bevel=0); p.box((s*.22,.04,s*.3), (0,-s*.455,s*.65), 0xEBD3A0, bevel=0)
    if label: p.text(label, s*.24, (0,-s*.47,s*.3), 0x5B3A1C, width=s*.85)
    return p
def chest(name='F3_Chest'):
    p = Piece(name); p.box((2.6,1.7,1.1), (0,0,.55), C['purple'], bevel=.08); p.cyl(.86,.86,2.6, (0,0,1.1), 0x9D74E0, (0,PI/2,0), 14)
    for x in (-1.05,0,1.05): p.cyl(.92,.92,.24, (x,0,1.1), C['gold'], (0,PI/2,0), 14); p.box((.24,1.8,1.12), (x,0,.56), C['gold'], bevel=.03)
    p.box((.6,.2,.7), (0,-.94,1.05), C['gold']); p.sphere(.13, (0,-1.05,1.05), C['dark'], seg=8); return p
def wardrobe(name, col, dark, label=None):
    """Hiding locker, 3 wide 2.4 deep 7.4 high, back at y=0."""
    p = Piece(name); p.box((3.2,2.4,7.4), (0,-1.2,3.7), dark)
    for x in (-.77,.77):
        p.box((1.46,.16,6.8), (x,-2.45,3.75), col)
        for k in range(4): p.box((.9,.05,.13), (x,-2.55,6.3-k*.32), C['dark'], bevel=0)
        p.box((.14,.2,.9), (x*.22,-2.6,3.6), C['gold'], bevel=.04)
    if label: p.text(label, .42, (0,-2.56,5), PAPER, width=2.7)
    return p
def note(name, digit, col=0xFFE66B, wall=False):
    """Code note: upright paper (wall, back y=0) or lying flat."""
    p = Piece(name)
    if wall:
        p.box((1.3,.06,1.6), (0,-.04,0), col, (0,.06,0), .01); p.text(str(digit), 1.25, (0,-.08,-.12), 0xC23030, (PI/2,-.06,0)); p.cyl(.12,.12,.12, (0,-.1,.68), C['red'], (PI/2,0,0), 8)
        p.text('CODE', .28, (0,-.08,.5), C['dark'], width=.9)
    else:
        p.box((1.3,1.6,.05), (0,0,.03), col, bevel=.01); p.text(str(digit), 1.2, (0,-.12,.07), 0xC23030, (0,0,0)); p.text('CODE', .28, (0,.6,.07), C['dark'], (0,0,0), width=.9)
    return p
def poster(name, lines, w, h, bg, fg, border=PAPER):
    p = Piece(name); p.sign(lines, w, h, (0,-.12,0), bg, fg, border=border); return p
def lamp(name):
    p = Piece(name); p.cyl(.5,.45,.15, (0,0,.08), C['gold'], seg=12); p.cyl(.08,.08,1.3, (0,0,.75), C['gold'], seg=8); p.cyl(.75,.4,.7, (0,0,1.6), K.mat(0xFFF0C0, emit=1.8), seg=12); return p
def pot(name, seed, r=.9, tall=2.6, col=C['orange']):
    """Potted friendly jungle plant."""
    rng = random.Random(seed); p = Piece(name); p.cyl(r*.72,r,1.3, (0,0,.65), col, seg=14); p.cyl(r*1.12,r*1.12,.28, (0,0,1.35), col, seg=14); p.cyl(r*.95,r*.95,.06, (0,0,1.5), 0x4A3220, seg=14)
    for i in range(13):
        a = i*2.4; p.leaf((math.cos(a)*.15,math.sin(a)*.15,1.45), tall/2.3*rng.uniform(.75,1), LEAF[i % 3], a, .45+.85*((i*.37) % 1))
    stemflower(p, 0, 0, tall*.95, (C['pink'],0xFFD95E)[seed % 2], .55, rng, 1.4); return p
def mug(name, col):
    p = Piece(name); p.cyl(.24,.27,.55, (0,0,.28), col, seg=10); p.cyl(.2,.2,.04, (0,0,.55), 0x4A2C16, seg=10); p.box((.14,.1,.32), (.34,0,.28), col, bevel=.03); return p
def paperstack(name, n, seed):
    rng = random.Random(seed); p = Piece(name)
    for i in range(n): p.box((1.1,1.4,.16), (rng.uniform(-.07,.07),rng.uniform(-.07,.07),.08+i*.16), (PAPER,0xE8E4D4)[i % 2], (0,0,rng.uniform(-.15,.15)), .01)
    return p
def globe(name, r, base=C['woodD']):
    p = Piece(name); p.cyl(r*.75,r*.55,r*.25, (0,0,r*.125), base, seg=14); p.cyl(r*.12,r*.12,r*.6, (0,0,r*.5), C['gold'], seg=8); c = (0,0,r*1.7)
    p.sphere(r, c, 0x3F8FE0, seg=18); rng = random.Random(5)
    for i in range(9):
        a, b = i*2.4, rng.uniform(-.9,.9); d = Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))
        p.sphere(r*.42, Vector(c)+d*r*.965, 0x5DB84B, (1,.75,.13), tuple(d.to_track_quat('Z','Y').to_euler()), 8)
    p.tube([(math.cos(t*PI/12-PI/2)*r*1.12, 0, r*1.7+math.sin(t*PI/12-PI/2)*r*1.12) for t in range(13)], r*.06, C['gold'], 6); return p
def trophy(p, x, y, z, s, m):
    p.box((.6*s,.6*s,.3*s), (x,y,z+.15*s), C['dark']); p.cyl(.1*s,.1*s,.5*s, (x,y,z+.5*s), m, seg=8); p.cyl(.18*s,.45*s,.8*s, (x,y,z+1.1*s), m, seg=12)
    for q in (-1,1): p.tube([(x+q*.38*s,y,z+1.4*s),(x+q*.65*s,y,z+1.3*s),(x+q*.6*s,y,z+1.0*s),(x+q*.25*s,y,z+.85*s)], .05*s, m, 5)
GOLD = lambda: K.mat(C['gold'], .25, .85)

# ---------- rooms ----------
def r_class3a():
    K.coll('F3_class3a'); W = 'class3a'
    p = Piece('F3_Blackboard'); p.box((13,.3,6.4), (0,-.17,0), C['wood']); p.box((12.2,.12,5.6), (0,-.34,0), 0x24583A, bevel=.02)
    for i, t in enumerate(('TODAY: PHOTOSYNTHESIS', 'HOMEWORK: WATER YOUR', 'CLASSMATES')): p.text(t, .95, (0,-.42,1.6-i*1.45), PAPER, width=11)
    p.box((12.4,.6,.2), (0,-.5,-3.2), C['wood'])
    for i in range(4): p.box((.5,.14,.14), (-3+i*1.2,-.6,-3.03), (PAPER,0xFFD95E,0xFF9CC8,0x9FE0FF)[i], bevel=.03)
    onwall(p, W, 'W', -25, 7.6)
    p = table('F3_TeacherDesk', 6, 2.6, 3); p.box((5,.2,1.9), (0,-1.05,1.7), C['wood']); put(p, -54.6, -25, PI/2)
    put(chair('F3_ChairRed', C['red']), -57.3, -25, -PI/2+PI); V.chred = bpy.data.objects['F3_ChairRed']
    put(globe('F3_GlobeSmall', .55), -54.6, -27, 0, 3); put(V.stack, -54.5, -23.2, .3, 3); put(V.apple, -54.2, -24.8, 0, 3)
    d = table('F3_SchoolDesk', 3.6, 2.1, 2.7, 0xE8C48A, C['metal'], .28); d.box((3,.1,.7), (0,.9,2.1), 0xD2A566)
    cols = [chair('F3_ChairBlue', C['blue']), chair('F3_ChairGreen', C['green']), chair('F3_ChairYel', C['yellow'])]; V.chairs = cols
    bk = Piece('F3_OpenBook')
    for q in (-1,1): bk.box((.6,.9,.08), (q*.3,0,.1), PAPER, (0,-q*.18,0), .01)
    bk.box((1.3,1,.04), (0,0,.02), C['red'], bevel=0); V.book = bk
    i = 0
    for x in (-48.4,-40.2):
        for y in (-18,-26,-34):
            if (x, y) != (-40.2,-34): put(d, x, y, PI/2+PI); put(cols[i % 3], x+2.1, y+(i % 2)*.3, -PI/2); put(bk, x, y+(i % 3-1)*.8, -PI/2, 2.7)
            i += 1
    # one desk lifted and swallowed by a plant
    t = d.place((-39.9,-34.2,Z+.75), (.0,.0,-PI/2+.3)); put(V.bush[0], -39.9, -34.2, 0, 0, 1.0); put(V.bush[1], -39.9, -34.2, 1, 3.4, .8)
    p = Piece('F3_DeskLift')
    for a in range(5): p.curve([(math.cos(a*1.257)*1.7,math.sin(a*1.257)*1.3,0),(math.cos(a*1.257)*1.2,math.sin(a*1.257)*1,.6),(math.cos(a*1.257)*.4,math.sin(a*1.257)*.4,.78)], .24, C['leafC'], 3)
    p.cyl(.9,1.3,.5, (0,0,.52), C['leafA'], seg=10); put(p, -39.9, -34.2)
    p = Piece('F3_LowShelf'); p.box((8,1.5,.25), (0,-.8,3.1), C['wood']); p.box((8,1.4,.3), (0,-.8,.15), C['wood']); rng = random.Random(8)
    for x in (-3.9,-1.3,1.3,3.9): p.box((.25,1.4,2.8), (x,-.8,1.6), C['wood'])
    p.box((8,.12,2.9), (0,-.08,1.6), C['woodD'])
    for k in range(3): books(p, -3.7+k*2.6, -1.5+k*2.6, -.85, .3, rng, 2)
    V.low = p; onwall(p, W, 'S', -50.5); onwall(V.pot[0], W, 'S', -44.5, 0, .8, gap=1.0)
    onwall(V.ward, W, 'N', -36.4); onwall(V.shelf[0], W, 'N', -53.7, 0)
    for k, (t, bg, y) in enumerate((('I GROW|EVERY DAY', 0x3F9B52, -13), ('ART BY|BRAINY BEN', 0xFF9CC8, -20), ('100% ORGANIC|STUDENTS', 0xF0B23A, -26.5), ('DO NOT EAT|THE TEACHER', 0x3577B5, -33))):
        onwall(poster('F3_Poster3a_%d' % k, t.split('|'), 4, 2.6, bg, PAPER), W, 'E', y, 7+(k % 2)*.8)
    put(V.chest, -34.6, -37.6, -PI/4); onwall(note('KEY_CodeNote_3', 9, wall=True), W, 'W', -16.3, 5.6, 1.15)
    for s, t, i in (('W',-9.8,0),('W',-34.5,1),('E',-9.5,2),('E',-29.8,3),('N',-40,1),('E',-17,0)): onwall(V.wv[i], W, s, t)
    corner(W,'NE'); corner(W,'SW',1); corner(W,'NW',1,.8)
    swagx(W, -15); swagx(W, -30)
    for x, y, r, i in ((-45.5,-15.2,.3,0),(-44,-30.2,.1,1),(-52,-32,1.3,2),(-35.2,-24,PI/2,0)): put(V.creep[i], x, y, r)
    for x, y, i in ((-44.2,-22,0),(-37,-31,1),(-52,-18,1),(-50,-36,0)): put(V.moss[i], x, y, x)
    for x, y, i in ((-52,-15,1),(-44,-23,2),(-36,-20,0),(-48,-35,0),(-38,-36,1),(-56,-31,2)): put(V.hang[i], x, y, x, 15-.02)
    for s, t in (('E',-23),('E',-34),('W',-20),('W',-31)): onwall(V.wallb[int(t) % 2], W, s, t)
    lights(W, [(-52,-24),(-40,-24)], 1200, (1,.95,.75))
    mk('LOOT',W,1,-54.6,-23.4,0); mk('LOOT',W,2,-50.5,-37); mk('LOOT',W,3,-53.7,-11); mk('LOOT',W,4,-40,-31.4); mk('CHEST',W,1,-34.6,-37.6); mk('HIDE',W,1,-36.4,-10)
    mk('SPAWN_Zombie',W,1,-44,-22); mk('SPAWN_Zombie',W,2,-36,-30); mk('SPAWN_Zombie',W,3,-51.8,-34)
    K.coll('F3_CHARS'); K.zombie('F3_Z_3a_1', (-44.1,-22,Z), -PI/2+.4, 1, shirt=C['orange'], flower=0xFFD95E)
    K.zombie('F3_Z_3a_2', (-51.8,-33.4,Z), PI/2, 1, shirt=C['pink'], skirt=C['purple'], hair=0xC9803A, flower=0x7FD4FF)

def dome(p, r, M, mo, mi, seg=20, flat=.9):
    """Hollow-looking half sphere (z>=0) with an inner disc, transformed by matrix M."""
    i, j = p._m(mo), p._m(mi); n = 6; rows = []
    for k in range(n):
        a = k/n*PI/2; rows.append([p.bm.verts.new(M @ Vector((math.cos(t*2*PI/seg)*math.cos(a)*r, math.sin(t*2*PI/seg)*math.cos(a)*r, math.sin(a)*r*flat))) for t in range(seg)])
    top = p.bm.verts.new(M @ Vector((0,0,r*flat))); fl = M.determinant() < 0; F = []
    def f(vs, m, sm=True):
        q = p.bm.faces.new(vs[::-1] if fl else vs); q.material_index = m; q.smooth = sm
    for a, b in zip(rows, rows[1:]):
        for t in range(seg): f([a[t],a[(t+1) % seg],b[(t+1) % seg],b[t]], i)
    for t in range(seg): f([rows[-1][t],rows[-1][(t+1) % seg],top], i)
    lip = [p.bm.verts.new(M @ Vector((math.cos(t*2*PI/seg)*r*.86, math.sin(t*2*PI/seg)*r*.86, 0))) for t in range(seg)]
    deep = [p.bm.verts.new(M @ Vector((math.cos(t*2*PI/seg)*r*.7, math.sin(t*2*PI/seg)*r*.7, r*.4))) for t in range(seg)]
    for t in range(seg):
        u = (t+1) % seg; f([rows[0][u],rows[0][t],lip[t],lip[u]], i, False); f([lip[u],lip[t],deep[t],deep[u]], j)
    f(deep[::-1], j, False)

def giantflower():
    """Friendly snapper, mouth faces -Y, about 13.5 high."""
    p = Piece('F3_GiantSnapper'); g, g2, red = 0x5FAE35, 0x7CCB45, 0xE8356D
    p.curve([(0,.4,.6),(1.1,1.6,2.6),(.3,2.6,4.8),(0,2.2,7),(0,.9,8.6)], .85, C['leafA'], 5, seg=12, r_end=.7)
    H = Vector((0,2.0,8.3)); r = 3.1
    U = Matrix.Translation(H) @ Matrix.Rotation(-.5,4,'X') @ Matrix.Translation((0,-2.5,.15))
    Lw = Matrix.Translation(H) @ Matrix.Rotation(.34,4,'X') @ Matrix.Translation((0,-2.5,-.15)) @ Matrix.Diagonal((1,1,-1,1))
    for k in range(12):                                     # petal collar behind the head
        a = k/12*2*PI; p.sphere(1, (math.cos(a)*3.5, 1.6+.25*(k % 2), 8.6+math.sin(a)*3.3), (0xFF6FAE,0xFFA3CC)[k % 2], (1.75,.22,.95), (0,-a,0), 10)
    dome(p, r, U, g2, red); dome(p, r*.97, Lw, g, red, flat=.8)
    for k in range(13):                                     # rounded friendly teeth
        a = -PI/2 + (k-6)*.27; v = Vector((math.cos(a)*r*.93, math.sin(a)*r*.93, 0))
        q = U @ Matrix.Translation(v+Vector((0,0,-.3))); p.cyl(.1,.3,.75, q.translation, 0xFBF6DC, tuple(q.to_euler()), 8)
        if k % 2: q = Lw @ Matrix.Translation(v+Vector((0,0,-.25))); p.cyl(.3,.1,.62, q.translation, 0xFBF6DC, (.34,0,0), 8)
    q = Matrix.Translation(H) @ Matrix.Rotation(.3,4,'X'); p.sphere(1, q @ Vector((0,-3.2,.1)), 0xFF9CC0, (1.15,2.4,.3), (.3,0,0), 14)
    for x, s in ((-1.25,1.),(1.3,.82)):                      # big googly eyes
        e = U @ Vector((x,-.9,2.75)); p.sphere(s, e, C['white'], seg=14); p.sphere(s*.48, e+Vector((-.1*x,-s*.68,.1)), 0x1A2010, seg=10); p.sphere(s*.15, e+Vector((.15,-s*1.08,.35)), K.mat(0xFFFFFF, emit=1), seg=6)
        p.sphere(1, e+Vector((0,.1,s*.72)), g, (s*1.08,s*1.05,s*.45), (.25,0,0), 10)
    for x, y, z, s in ((-2.2,-1.2,1.75,.4),(2.25,-1.4,1.6,.35),(0,.6,2.75,.5),(-2.4,.8,1.6,.45),(2.3,.9,1.7,.4),(0,-2.35,1.75,.3)): p.sphere(s, U @ Vector((x,y,z)), 0xB7EB6A, (1,1,.6), seg=8)
    for q, up in ((-1,1.9),(1,.7)):                          # waving leaf arms
        P = [(q*.7,1.8,3.6),(q*2.6,1.2,3.9),(q*3.9,.3,4.6+up*.5),(q*4.4,-.6,5.2+up)]; p.curve(P, .3, C['leafA'], 4, seg=8, r_end=.2)
        for a in (-.5,0,.5): p.sphere(1, Vector(P[-1])+Vector((q*(.55+.1*a),-.15,.65))+Vector((a*1.3,0,-abs(a)*.4)), C['leafB'], (.32,.2,.95), (0,a*1.3,0), 8)
    for k in range(9):
        a = k/9*2*PI+.2; p.leaf((math.cos(a)*.9,.6+math.sin(a)*.9,1), 1.55, LEAF[k % 3], a, .45+.2*(k % 2))
    return p

def r_wild():
    K.coll('F3_wild'); W = 'wild'; cx, cy = -12, -25.5
    p = Piece('F3_SnapperPlanter')
    for k in range(22):
        a = k/22*2*PI; p.box((1.52,1,1.15), (math.cos(a)*5.3,math.sin(a)*5.3,.575), (0xB9A7CF,0xA592BF,0xC9BBDB)[k % 3], (0,0,a+PI/2), .1)
    p.cyl(5,5,.9, (0,0,.45), 0x5A3C22, seg=22); rng = random.Random(4)
    for k in range(14):
        a = k*2.4; q = 3.4+.9*(k % 2)*.8
        if k % 3: stemflower(p, math.cos(a)*q, math.sin(a)*q, rng.uniform(.9,1.6), (0xFFD95E,0x7FD4FF,0xE98BFF)[k % 3], .42, rng, .9)
        else: p.cyl(.14,.1,.7,(math.cos(a)*q,math.sin(a)*q,1.2),0xEFE6CF,seg=6); p.sphere(.45,(math.cos(a)*q,math.sin(a)*q,1.55),glowmat(0x9CF5FF),(1,1,.6),seg=10)
    put(p, cx, cy); put(giantflower(), cx, cy, PI-.12, .3, 1)
    p = Piece('F3_SnapperRoots')                              # flat roots over the ring path
    for k in range(9):
        a = k/9*2*PI+.15; L = 10.4+(k % 3)*1.2; b = a+.25*(-1)**k
        p.curve([(math.cos(a)*4.6,math.sin(a)*4.6,1.2),(math.cos(a)*5.5,math.sin(a)*5.5,1.3),(math.cos(a)*6.25,math.sin(a)*6.25,.25),(math.cos(a)*8,math.sin(a)*8,.1),(math.cos(b)*L,math.sin(b)*L,.08)], .3, C['leafA'], 4, seg=7, r_end=.1)
        for t in (7,8.6): p.leaf((math.cos(a)*t,math.sin(a)*t,.16), .6, LEAF[k % 3], a+(1.1 if t > 8 else -1.1), .12)
    put(p, cx, cy)
    def bed(name, L, seed, low):
        rng = random.Random(seed); p = Piece(name)
        for q in (-.2,-3): p.box((L,.3,1.4), (0,q,.7), C['wood'])
        for x in (-1,1): p.box((.3,3.1,1.4), (x*(L/2-.15),-1.6,.7), C['wood'])
        for x in (-1,0,1): p.box((.5,.4,1.6), (x*(L/2-.3),-3.12,.8), C['woodD'])
        p.box((L-.3,2.6,1.1), (0,-1.6,.6), 0x5A3C22, bevel=0); n = 4
        for i in range(n):
            x = -L/2+L*(i+.5)/n; big = 1.0 if low else 1.7
            for k in range(8): p.leaf((x,-1.6,1.15), big*rng.uniform(.6,.9)*(.7), LEAF[k % 3], -PI/2+(k-3.5)*.42, .35+.8*((k*.37) % 1))
            if not low:
                h = rng.uniform(3.5,6); p.curve([(x,-1.4,1.1),(x+.3,-1.2,h*.5),(x-.1,-1.6,h)], .14, C['leafA'], 3, seg=6)
                for k in range(5): p.leaf((x+.1,-1.35,1.6+k*h*.16), .55, LEAF[k % 3], -PI/2+(-1)**k*.9, .2)
                (blossom(p,(x-.1,-1.75,h),.85,(C['pink'],0xFFD95E,0xE98BFF,C['orange'])[(i+seed) % 4],'front') if i % 2 else p.sphere(.55,(x-.1,-1.6,h+.2),glowmat((0xD9FF7A,0xFFC4E4)[seed % 2]),(1,1,1.3),seg=10))
            else: stemflower(p, x+.6, -2.1, rng.uniform(1.2,1.9), (C['pink'],0xFFD95E,0x7FD4FF)[i % 3], .45, rng, 1.1)
        return p
    B = [bed('F3_BedTall%d' % i, 8.6, i, False) for i in (0,1)]; low = bed('F3_BedLow', 8.6, 5, True)
    for i, y in enumerate((-14.6,-23.9,-33.2)): onwall(B[i % 2], W, 'W', y); onwall(B[(i+1) % 2], W, 'E', y)
    for x in (-22.9,-13.4,-3.9): onwall(low, W, 'S', x)
    p = Piece('F3_Trellis')                                   # walk-through arch, opening 5 wide
    for y in (-1,1):
        for x in (-2.8,2.8): p.box((.4,.4,8.4), (x,y,4.2), C['woodL'])
        p.box((6.6,.4,.4), (0,y,8.5), C['woodL'])
    for x in (-2.8,2.8):
        for z in (1.5,3.2,4.9,6.6): p.box((.25,2,.25), (x,0,z), C['woodL'])
    for x in (-2,-1,0,1,2): p.box((.25,2.8,.25), (x,0,8.8), C['woodL'])
    rng = random.Random(12)
    for q in (-1,1):
        p.curve([(q*2.8,-1.25,0),(q*3.0,-1.3,3),(q*2.7,-1.3,6),(q*2.5,-1.2,8.7),(0,-.6,9.1)], .16, C['leafC'], 4, seg=6)
        for k in range(13): p.leaf((q*2.85,-1.3,.5+k*.62), rng.uniform(.4,.6), LEAF[k % 3], -PI/2+q*(.2+(k % 2)*1.1), .2)
    for k in range(12): p.leaf((-2.6+k*.48,-.4+(k % 3)*.4,8.95), .6, LEAF[k % 3], k*2.4, .3)
    for k in range(4): blossom(p, (-2.1+k*1.4,-1.35,8.6), .5, (C['pink'],0xFFD95E)[k % 2], 'front')
    put(p, -23, -25.5); put(p, -1, -25.5)
    p = table('F3_PottingTable', 6, 2.4, 3, C['woodL']); rng = random.Random(2)
    for i in range(4):
        x = -2.2+i*1.4; p.cyl(.32,.45,.7, (x,.2,3.35), C['orange'], seg=10)
        for k in range(5): p.leaf((x,.2,3.65), .35, LEAF[k % 3], k*1.26, .6)
    p.box((1.2,.7,.06), (.4,-.7,3.05), 0xFFE66B, bevel=.01); put(p, -22.7, -10.9, 0)
    p = Piece('F3_WateringCan'); p.cyl(.9,.8,1.4, (0,0,.7), C['blue'], seg=14); p.tube([(.7,0,.5),(1.5,0,1.1),(2,0,1.7)], .14, C['blue'], 7); p.cyl(.18,.42,.3, (2.1,0,1.82), C['yellow'], (0,.8,0), 10); p.tube([(-.75,0,1.2),(-1.4,0,1.3),(-1.4,0,.5),(-.75,0,.3)], .1, C['yellow'], 6); put(p, -18.2, -11.6, 1.3)
    p = Piece('F3_HollowLog')                                 # hiding spot: crawl/stand tube 5.4 high inside
    n = 18
    for k in range(n):
        a = k/n*2*PI
        if abs(a-1.5*PI) < .45: continue
        p.box((7,1.13,.5), (0,math.cos(a)*2.95,2.65+math.sin(a)*2.95), (0x7A5230,0x6B4226)[k % 2], (a-PI/2,0,0), .06)
        for q in (-1,1): p.box((.1,1.0,.36), (q*3.5,math.cos(a)*2.95,2.65+math.sin(a)*2.95), C['woodL'], (a-PI/2,0,0), 0)
    for k in range(8): p.leaf((-3+k*.85,(-1)**k*.6,5.7), .7, LEAF[k % 3], k*2.4, .3)
    for x in (-2,1.4): p.cyl(.16,.12,.8,(x,-.2,6.1),0xEFE6CF,seg=6); p.sphere(.6,(x,-.2,6.5),glowmat(0xFFC4E4),(1,1,.55),seg=10)
    V.log = put(p, 0.2, -13.0, .0)
    p = Piece('F3_WildSign'); p.box((.35,.35,4), (0,0,2), C['woodD']); p.sign(['PLEASE DO NOT','FEED FRED'], 4.6, 2, (0,-.25,3.7), C['woodL'], 0x4A2C16, border=C['woodD']); put(p, -17, -18, PI-.25)
    p = Piece('F3_WheelBarrow'); p.box((2,3,.25), (0,0,1.1), C['green']); 
    for x in (-1,1): p.box((.2,3.1,1.1), (x,0,1.65), C['green'], (0,x*.2,0)); p.tube([(x*.7,-1,.9),(x*.75,2,1.3),(x*.8,3,1.7)], .1, C['woodL'], 6); p.box((.2,.2,1.05), (x*.7,1.2,.52), C['metal'])
    for y in (-1.5,1.5): p.box((2,.2,1.1), (0,y,1.65), C['green'])
    p.box((1.9,2.8,.5), (0,0,1.75), 0x5A3C22); p.cyl(.6,.6,.35, (0,-2,.6), C['dark'], (0,PI/2,0), 12); p.box((.9,.12,.12), (0,-2,.6), C['metal'], bevel=0); p.box((.2,1.1,.16), (.35,-1.6,.85), C['metal']); p.box((.2,1.1,.16), (-.35,-1.6,.85), C['metal'])
    for k in range(9): p.leaf((0,.2,2), .7, LEAF[k % 3], k*.7, .4+.2*(k % 3))
    put(p, 2, -33.4, 2.6)
    st = Piece('F3_StepStone'); st.cyl(1.1,1,.12, (0,0,.06), 0xC9BBDB, seg=9)
    for k in range(16): a = k/16*2*PI; put(st, cx+math.cos(a)*8.3, cy+math.sin(a)*8.3, a)
    for x, y, i in ((-26,-19,0),(-26,-32,1),(-19,-35,0),(-5,-35,1),(1.6,-19.6,0),(-20,-15,1),(-6,-17,0),(-12,-12,1),(-1,-31,0)): put(V.moss[i], x, y, x, 0, 1.3)
    for x, y, i in ((-25.8,-34.4,0),(-26.2,-17.3,1),(2.2,-22,1),(2.4,-29.6,0)): put(V.bush[i], x, y, x, 0, .85)
    ss = {(-22,-11):1}
    for y in (-13,-20.5,-32,-37.5): swagx(W, y, 14.4, 2.2)
    rng = random.Random(9)
    for x in range(-29,8,5):
        for y in (-11,-17,-34,-38): put(V.hang[rng.randrange(3)], x+rng.uniform(-1,1), y+rng.uniform(-.5,.5), rng.uniform(0,6), 15-.02)
    for y in (-28.5,-22): put(V.hang[2], -26.7, y, y, 14.98); put(V.hang[2], 2.6, y, y, 14.98)
    for s, t, i in (('W',-10,0),('W',-19,1),('W',-28.6,2),('W',-38.4,3),('E',-10,2),('E',-19,3),('E',-28.6,0),('E',-38.4,1),('N',-29.5,1),('N',-16.8,2),('N',-26,3),('N',-5,0),('N',5.5,3)): onwall(V.wv[i], W, s, t)
    onwall(note('KEY_CodeNote_4', 2, wall=True), W, 'N', -19.3, 5.2, 1.15)
    onwall(poster('F3_PosterWild', ['ROOM 3B','NOW A JUNGLE'], 5, 2.6, 0x3F9B52, 0xFFE66B, C['woodL']), W, 'N', -22.6, 9.5)
    put(V.chest, 2.2, -37.9, PI); put(V.crate, -27, -10.7, .0)
    lights(W, [(-24,-17),(0,-17),(-24,-34),(0,-34)], 1000, (.88,1,.72)); K.light((cx, cy+6.5, Z+5), 260, (1,.6,.85), .8, 'LIGHT_wild_5')
    mk('LOOT',W,1,-22.5,-13); mk('LOOT',W,2,1.2,-31); mk('LOOT',W,3,-26.6,-12.6); mk('LOOT',W,4,-17.6,-12.2); mk('CHEST',W,1,2.2,-37.9); mk('HIDE',W,1,0.2,-13)
    mk('SPAWN_Zombie',W,1,-23,-31); mk('SPAWN_Zombie',W,2,-1,-20); mk('SPAWN_Teacher',W,1,-12,-34.3); mk('TRAP_Snapper',W,1,-12,-18)
    K.coll('F3_CHARS'); K.zombie('F3_T_Gardener', (-22,-31.4,Z), 2.2, 1.35, shirt=C['green'], jacket=C['blue'], hair=0xE07A3F, flower=0xFFD95E)
    K.zombie('F3_Z_wild_1', (-2.6,-19,Z), PI+.6, 1, shirt=C['yellow'], flower=0x7FD4FF)

def r_ante():
    K.coll('F3_ante'); W = 'ante'
    p = Piece('F3_Reception'); p.box((9,.4,3.4), (0,-1.2,1.7), C['wood']); p.box((9.4,2.9,.35), (0,0,3.5), C['woodD']); 
    for x in (-4.3,4.3): p.box((.4,2.4,3.3), (x,0,1.65), C['wood'])
    p.sign('RECEPTION (GO AWAY)', 7, 1.1, (0,-1.46,1.9), 0x23406E, 0xFFE08A, border=C['gold'])
    p.box((2,.2,1.3), (-2,.1,4.7), C['dark']); p.box((1.8,.05,1.1), (-2,-.02,4.7), K.mat(0x1B2C5E, emit=.4)); p.text('GO AWAY', .34, (-2,-.07,4.7), K.mat(0xFFA0D0, emit=1.5)); p.box((.3,.3,.4), (-2,.2,3.9), C['dark']); p.box((1,.8,.1), (-2,.2,3.72), C['dark'])
    p.sphere(.35, (.3,-.7,3.68), GOLD(), (1,1,.8)); p.sphere(.09, (.3,-.7,4), GOLD(), seg=6)
    put(p, 17.4, -32.4, PI); put(V.stack, 14.6, -32.2, .2, 3.68)
    put(V.pot[1], 10.4, -38, 0, 0, .95)
    p = Piece('F3_WaitChair'); p.box((2.2,2.1,.4), (0,-1.15,1.6), C['red'], bevel=.1); p.box((2.2,.35,2.2), (0,-.2,2.9), C['red'], bevel=.1)
    for x in (-1,1): p.box((.2,2,.2), (x*1.05,-1.1,2.35), C['dark']); p.box((.2,.2,2.4), (x*1.05,-1.95,1.2), C['dark']); p.box((.2,.2,1.5), (x*1.05,-.2,.75), C['dark'])
    for i in range(5): onwall(p, W, 'W', -14.5-i*2.9)
    onwall(poster('F3_SignWait', ['PLEASE WAIT','(FOREVER)'], 10, 3.6, PAPER, 0x3B3F6B, C['purple']), W, 'W', -20.3, 9)
    p = Piece('F3_TicketMachine'); p.box((1.3,1,4.2), (0,-.5,2.1), C['yellow'], bevel=.12); p.box((1,.06,.8), (0,-1.02,3.4), K.mat(0x1B2C5E, emit=.3)); p.text('No. 9999', .26, (0,-1.07,3.4), K.mat(0xD9FF7A, emit=1.5)); p.box((.7,.1,.12), (0,-1.02,2.6), C['dark']); p.box((.5,.5,.03), (0,-1.2,2.58), PAPER, (.35,0,0), 0); p.text('TICKETS', .24, (0,-1.03,2.1), C['dark']); onwall(p, W, 'N', 12.6)
    onwall(poster('F3_NowServing', ['NOW SERVING','No. 3'], 4.4, 2.6, 0x20242C, K.mat(0xFF7A6A, emit=1.2), C['metal']), W, 'N', 24.6, 9.6)
    onwall(V.ward, W, 'E', -10.6); 
    p = Piece('F3_WaterCooler'); p.box((1.4,1.4,2.8), (0,-.8,1.4), PAPER, bevel=.1); p.cyl(.6,.6,1.5, (0,-.8,3.65), K.mat(0x8DD8FF, .2), seg=14); p.cyl(.35,.6,.3, (0,-.8,2.9), K.mat(0x8DD8FF, .2), seg=14); p.box((.2,.25,.2), (-.25,-1.55,2.2), C['blue']); p.box((.2,.25,.2), (.25,-1.55,2.2), C['red']); onwall(p, W, 'E', -14.6)
    p = table('F3_MagTable', 3, 3, 1.4, C['woodL']); 
    for i in range(3): p.box((.9,1.2,.07), (-.7+i*.7,(-1)**i*.5,1.44+i*.012), BOOK[i], (0,0,i*.5), 0)
    put(p, 15.6, -20.3); put(V.moss[0], 15.6, -20.3, 1, 0, 1.2)
    # code panel right (north) of the principal door
    p = Piece('PUZZLE_CodePanel'); p.box((2.6,.35,3.4), (0,-.18,0), 0x3A4356, bevel=.1); p.box((2.2,.1,.8), (0,-.4,1.05), K.mat(0x16301C, emit=.3), bevel=.02); p.text('_ _ _ _', .55, (0,-.47,1.02), K.mat(0x7CFF6A, emit=2))
    for i, k in enumerate('123456789C0E'):
        x, z = (i % 3-1)*.68, .3-(i//3)*.52; p.box((.56,.16,.42), (x,-.42,z), {'C': C['red'], 'E': C['green']}.get(k, PAPER), bevel=.05); p.text({'C':'X','E':'OK'}.get(k, k), .3, (x,-.51,z), PAPER if k in 'CE' else C['dark'])
    p.box((.3,.12,.2), (0,-.4,1.58), K.mat(0xFF4A3A, emit=2.5), bevel=.03); onwall(p, W, 'E', -19.1, 4.6)
    onwall(poster('F3_PrincipalDoorSign', ['THE PRINCIPAL','KNOCK, THEN RUN'], 7, 2.4, 0x7A1F28, 0xFFE08A, C['gold']), W, 'E', -24, 12.1)
    onwall(poster('F3_CodeHint', ['FORGOT THE CODE?','4 NOTES ARE HIDDEN','ON THIS FLOOR'], 3.6, 2.2, 0xFFE66B, 0x4A2C16, C['woodD']), W, 'E', -29.95, 5.6)
    p = Piece('F3_Rug'); p.box((9,12,.08), (0,0,.04), 0x8A5FD0, bevel=.02); p.box((8,11,.02), (0,0,.085), 0xB79BE8, bevel=0); put(p, 19, -22)
    put(V.shelfS, 24.8, -39.46, PI, 0, (1,1,.84)) ; put(V.chest, 25.6, -35.6, -PI/2); put(V.pot[0], 26, -31.6, 0, 0, .8)
    for s, t, i in (('W',-10.4,1),('W',-29.8,2),('W',-36.4,0),('E',-17,3),('E',-32.8,0),('N',9.8,3),('E',-39,2)): onwall(V.wv[i], W, s, t)
    corner(W,'NW',0,.8); swagx(W, -16); swagx(W, -29); corner(W,'SE',1,.6)
    for x, y, r, i in ((17.6,-26.6,.2,0),(23,-17,1.2,1),(12.6,-30.6,.3,2)): put(V.creep[i], x, y, r, .08 if i < 2 else 0, .9)
    for x, y, i in ((12,-14,1),(22,-12,0),(12,-27,2),(24,-30,1),(15,-37,2),(21,-37,0)): put(V.hang[i], x, y, x, 14.98)
    for t in (-30.3,-12.4): onwall(V.wallb[0], W, 'W', t, 0, .9)
    lights(W, [(18,-16),(18,-31)], 1100, (1,.9,.95))
    mk('LOOT',W,1,17.4,-30); mk('LOOT',W,2,15.6,-18); mk('LOOT',W,3,24.6,-14.6); mk('CHEST',W,1,25.6,-35.6); mk('HIDE',W,1,26,-10.6); mk('HIDE',W,2,17.4,-34.5)
    mk('SPAWN_Teacher',W,1,17.4,-35.6); mk('SPAWN_Zombie',W,1,22,-17); K.marker('PUZZLE_CodePanel_Use', (25.4,-19.1,Z))
    K.coll('F3_CHARS'); K.zombie('F3_T_Secretary', (17.6,-35.9,Z), PI, 1.3, shirt=C['pink'], skirt=C['purple'], hair=0xD8D8E0, glasses=True, flower=0xFFD95E)

def r_principal():
    K.coll('F3_principal'); W = 'principal'; cx, cy = 43, -24
    p = Piece('BOSS_Carpet'); p.cyl(10,10,.1, (0,0,.05), 0xB3202C, seg=48); p.cyl(9.4,9.4,.04, (0,0,.11), 0xD2323C, seg=48); g = K.mat(C['gold'], .35, .3, .5)
    for r in (9.7,7,4.2): p.tube([(math.cos(k*PI/24)*r,math.sin(k*PI/24)*r,.12) for k in range(49)], .13, g, 5)
    for k in range(12): a = k*PI/6; p.box((.7,.7,.05), (math.cos(a)*8.3,math.sin(a)*8.3,.14), g, (0,0,a+PI/4), .01)
    put(p, cx, cy, 0, 0, (.9,.9,1))
    p = Piece('BOSS_Desk'); dw, tw = 0x6E2F22, 0x8C3B28
    for x in (-3.6,3.6): p.box((2.4,3,3.1), (x,0,1.55), dw); [p.box((2,.12,.8), (x,1.52,.65+i*.95), tw) for i in range(3)]; [p.box((.6,.12,.14), (x,1.62,.65+i*.95), GOLD()) for i in range(3)]
    p.box((5,.35,2.9), (0,-1.2,1.55), dw); p.box((10.4,3.7,.4), (0,0,3.3), tw, bevel=.1); p.box((10.5,.1,.12), (0,-1.86,3.3), GOLD(), bevel=0)
    for x in (-3.6,3.6): p.box((1.7,.1,2), (x,-1.53,1.6), tw); p.box((1.2,.08,1.5), (x,-1.58,1.6), dw)
    p.sign('PRINCIPAL', 4.4, 1, (0,-1.55,1.8), C['gold'], 0x3A1A10, border=0x3A1A10)
    p.box((3,1.4,.03), (0,.5,3.52), 0x2C5B3F, bevel=0); p.box((1,1.2,.04), (.2,.5,3.55), PAPER, (0,0,.1), 0); p.box((.7,.5,.35), (2.2,.3,3.68), C['red']); p.text('DENIED', .26, (.2,.5,3.58), C['red'], (0,0,.5))
    p.sphere(.32, (-2.2,-.4,3.8), C['red'], seg=10); p.tube([(-2.2,-.4,4.05),(-2.15,-.4,4.3)], .04, C['woodD'], 5)
    put(p, 55.2, cy, -PI/2); put(V.lamp, 55.2, cy+3.8, 0, 3.5, 1.25); put(V.stack, 55.2, cy-3.9, .2, 3.5)
    p = Piece('BOSS_Throne'); p.box((3.2,2,.5), (0,-.9,1.9), C['red'], bevel=.12); p.box((3.4,.4,6), (0,0,3.3), 0x6E2F22); p.box((2.7,.2,3.4), (0,-.22,4.2), C['red'], bevel=.1); p.box((3.4,2.1,.4), (0,-.9,1.45), 0x6E2F22)
    for x in (-1.6,1.6): p.box((.35,1.9,.35), (x,-.9,3), GOLD()); p.box((.35,.35,1.3), (x,-1.6,2.3), 0x6E2F22); p.sphere(.35, (x,0,6.6), GOLD(), seg=10); [p.box((.4,.4,1.3), (x*.9,y,.65), 0x6E2F22) for y in (-.05,-1.7)]
    put(p, 59.1, cy, -PI/2, 0, .84)
    p = Piece('BOSS_Portrait'); G = GOLD(); w, h = 6.4, 7.6
    p.box((w,.2,h), (0,-.12,0), 0x1F2F6B, bevel=0)
    for x in (-1,1): p.box((.7,.5,h+1.2), (x*w/2,-.25,0), G, bevel=.12)
    for z in (-1,1): p.box((w+1.2,.55,.7), (0,-.27,z*h/2), G, bevel=.12)
    for x in (-1,1):
        for z in (-1,1): p.sphere(.55, (x*w/2,-.4,z*h/2), G, (1,.6,1), seg=10)
    y = -.32; sk = 0x93BF66
    p.box((4.2,.3,2.6), (0,y,-2.15), C['dark']); p.box((1.2,.1,2.4), (0,y-.18,-2.2), PAPER, bevel=.02); p.box((.45,.1,1.9), (0,y-.25,-2.2), C['red'], bevel=.02); p.box((2.5,.3,2.4), (0,y,.4), sk); p.box((2.7,.36,.7), (0,y,1.75), 0x3A2A1C); p.box((.4,.34,1.1), (-1.25,y,1.2), 0x3A2A1C); p.box((.4,.34,1.1), (1.25,y,1.2), 0x3A2A1C)
    for q in (-.55,.55): p.sphere(.36, (q,y-.16,.65), PAPER, (1,.3,1), seg=10); p.sphere(.15, (q,y-.26,.62), C['dark'], (1,.4,1), seg=8); p.box((.8,.1,.16), (q,y-.2,1.15), 0x33491F, (0,q*.6,0), .02)
    p.box((1.3,.08,.5), (0,y-.16,-.35), 0x3A1F2A, bevel=.02); [p.box((.24,.08,.22), (q,y-.2,-.22), 0xFBF6DC, bevel=.01) for q in (-.3,.3)]
    p.tube([(0,y,2),(0,y,2.35)], .07, C['leafA'], 5); blossom(p, (0,y-.05,2.65), .6, 0xFF5A4A, 'front')
    p.sign('BEST PRINCIPAL (SELF-ELECTED)', 5, .7, (0,-.62,-h/2), 0x3A1A10, 0xFFE08A); onwall(p, W, 'E', cy, 10.4)
    red = [bookshelf('F3_BossShelf%d' % i, 6, 9, 21+i, 0x7A3A26, 0x3E1B12) for i in (0,1)]
    onwall(red[0], W, 'E', -14.4); onwall(red[1], W, 'E', -33.6); onwall(red[1], W, 'N', 35); onwall(red[0], W, 'N', 52.5)
    p = Piece('F3_TrophyCase'); p.box((7,1.9,.9), (0,-.95,.45), 0x7A3A26); p.box((7,.2,8), (0,-.1,4), 0x3E1B12)
    for x in (-3.4,3.4): p.box((.3,1.9,8), (x,-.95,4), 0x7A3A26)
    for z in (3.1,5.4,8): p.box((7,1.8,.22), (0,-.95,z), 0x7A3A26)
    for r_, z in enumerate((.9,3.2,5.5)):
        for i in range(4): trophy(p, -2.4+i*1.6, -1, z, 1.1-.1*(i % 2), GOLD() if (i+r_) % 3 else K.mat(0xC9D2DC, .25, .85))
    p.sign('MY TROPHIES (NOT YOURS)', 5, .7, (0,-1.92,8.0), C['gold'], 0x3A1A10); onwall(p, W, 'N', 43.8)
    onwall(V.low, W, 'S', 46.5); p = Piece('F3_TrophyRow'); [trophy(p, -2.7+i*1.8, -.8, 0, 1.15, GOLD()) for i in range(4)]; p = onwall(p, W, 'S', 46.5, 3.225, gap=.4); p.scale = (.62,.62,.62)
    onwall(sofa('F3_SofaRed', 7, 0xB3202C, 0x6E1A22), W, 'S', 37)
    p = Piece('F3_GrandClock'); p.box((2.6,1.6,1.4), (0,-.8,.7), 0x7A3A26); p.box((1.9,1.2,5), (0,-.7,3.8), 0x7A3A26); p.box((1.3,.1,3.8), (0,-1.3,3.8), 0x2A1410); p.box((2.7,1.6,2.6), (0,-.8,7.4), 0x7A3A26); p.cyl(1.05,1.05,.12, (0,-1.64,7.4), PAPER, (PI/2,0,0), 20); p.box((.12,.08,.8), (.0,-1.74,7.75), C['dark'], bevel=0); p.box((.6,.08,.12), (.25,-1.74,7.4), C['dark'], bevel=0); p.box((.1,.08,2.4), (0,-1.4,4.4), GOLD(), bevel=0); p.cyl(.45,.45,.1, (0,-1.42,3.1), GOLD(), (PI/2,0,0), 14); p.cyl(1.6,.2,.9, (0,-.8,9.1), 0x7A3A26, seg=4, rot=(0,0,PI/4)); onwall(p, W, 'W', -14.2)
    onwall(poster('F3_Rules', ['RULES','1. NO RUNNING','2. NO FUN','3. SEE RULE 2'], 5.4, 5, 0x2B2430, 0xFFE08A, C['gold']), W, 'W', -33.6, 7.4)
    # cover objects around the arena
    put(globe('F3_CoverGlobe', 1.75), 36, -13.8)
    p = Piece('F3_CoverPlinth'); p.box((3,3,.5), (0,0,.25), 0x9C8FB0, bevel=.1); p.box((2.5,2.5,1.8), (0,0,1.4), 0xB9A7CF, bevel=.1); p.box((3,3,.4), (0,0,2.5), 0x9C8FB0, bevel=.1); p.sign('ME', 1.6, .9, (0,-1.28,1.4), C['gold'], 0x3A1A10); put(p, 52, -13.2, -.3)
    gs = K.zombie('F3_GoldStatue', (52,-13.2,Z+2.7), -.3, .95, shirt=C['gold'], pants=0xE0A21C, hair=0xD08E12, skin=0xFFD766, flower=C['gold'], jacket=0xF0B23A, tie=0xD08E12, arms=.25)
    p = Piece('F3_CoverBooks'); rng = random.Random(6)
    for i in range(6): p.box((3.6-rng.uniform(0,.5),2.7,.72), (rng.uniform(-.15,.15),rng.uniform(-.1,.1),.36+i*.74), BOOK[i], (0,0,rng.uniform(-.25,.25)), .08)
    put(p, 36, -33.2, .4); 
    p = table('F3_CoverTable', 5.4, 3.4, 3, C['wood']); o = p.place((52.2,-33.6,Z+1.72), (PI/2,0,.35))
    # traps
    gl = Piece('F3_GluePuddle'); m = K.mat(0xE9FFC2, .08); rng = random.Random(1)
    for i in range(6): gl.sphere(rng.uniform(.8,1.3), (math.cos(i*1.05)*.95,math.sin(i*1.05)*.8,0), m, (1,1,.07), seg=12)
    for i in range(4): gl.sphere(.22, (math.cos(i*1.7)*.9,math.sin(i*1.7)*.8,.1), m, (1,1,.6), seg=8)
    for i, (x, y) in enumerate(((39,-18.4),(38.6,-29.8),(46.6,-30.4))): put(gl, x, y, i, .13); K.marker('TRAP_Glue_%d' % (i+1), (x,y,Z))
    gb = Piece('F3_GlueBottle'); gb.cyl(.55,.55,1.5, (0,0,.75), PAPER, seg=12); gb.cyl(.5,.18,.5, (0,0,1.75), C['orange'], seg=12); gb.text('GLUE', .4, (0,-.57,.8), C['blue']); put(gb, 33.4, -16.2, 1)
    ch = Piece('BOSS_Chandelier'); G = GOLD(); ch.cyl(.6,.8,.3, (0,0,-.15), G, seg=12)
    for k in range(6): ch.tube([(math.cos(a*PI/4)*.16,(k % 2)*math.sin(a*PI/4)*.24,-.55-k*.42+(0 if k % 2 else math.sin(a*PI/4)*.24)) for a in range(9)], .05, G, 5)
    ch.sphere(.6, (0,0,-3.2), G, seg=12); ch.tube([(math.cos(k*PI/12)*2.4,math.sin(k*PI/12)*2.4,-3.4) for k in range(25)], .16, G, 6)
    for k in range(8):
        a = k*PI/4; q = (math.cos(a),math.sin(a)); ch.tube([(q[0]*.4,q[1]*.4,-3.2),(q[0]*1.4,q[1]*1.4,-3.8),(q[0]*2.4,q[1]*2.4,-3.4)], .1, G, 5); ch.cyl(.3,.38,.16, (q[0]*2.4,q[1]*2.4,-3.2), G, seg=8); ch.cyl(.14,.14,.6, (q[0]*2.4,q[1]*2.4,-2.85), PAPER, seg=8); ch.sphere(.18, (q[0]*2.4,q[1]*2.4,-2.42), K.mat(0xFFD98A, emit=6), (1,1,1.6), seg=8); ch.sphere(.2, (q[0]*1.5,q[1]*1.5,-4.05), K.mat(0xFF8A7A, .15, emit=.6), (1,1,1.4), seg=6)
    ch.sphere(.35, (0,0,-4), K.mat(0xFF8A7A, .15, emit=.6), (1,1,1.4), seg=8)
    for k in range(10): ch.leaf((math.cos(k*.63)*2.4,math.sin(k*.63)*2.4,-3.45), .5, LEAF[k % 3], k*.63+1.2, -.4)
    put(ch, cx, cy, 0, 14.86); K.marker('TRAP_Chandelier', (cx,cy,Z))
    # infection
    for c, i in (('SW',0),('SE',1),('NE',0),('NW',1)): corner(W, c, i, 1.0)
    onwall(V.pot[1], W, 'S', 53.4, 0, .85, gap=1.1)
    for s, t, i in (('W',-9.6,0),('W',-18.4,1),('W',-29.4,2),('W',-38.6,3),('E',-9.7,2),('E',-19,3),('E',-29,0),('E',-38.6,1),('N',39.4,1),('N',48.2,2),('N',57.8,3),('S',29.3,0),('S',58.8,2)): onwall(V.wv[i], W, s, t)
    swagx(W, -11.5, 14.4, 1.8); swagx(W, -36.5, 14.4, 1.8); swagx(W, 31, 14.4, 1.8, True)
    for x, y, i in ((33,-12,0),(38,-10.5,1),(49,-10.5,0),(55,-12,1),(33,-36,1),(41,-37.5,0),(50,-37.5,1),(56,-36,0)): put(V.hang[i], x, y, x, 14.98)
    for x, y, r, i in ((31.6,-33.4,1.8,0),(44,-11.8,.0,2),(43.5,-36,.1,0)): put(V.creep[i], x, y, r)
    lights(W, [(35,-24),(50,-15),(50,-33)], 1400, (1,.74,.55)); K.light((cx,cy,Z+10.2), 500, (1,.8,.5), .8, 'LIGHT_principal_4')
    mk('LOOT',W,1,43.8,-11.4); mk('LOOT',W,2,46.5,-37); mk('LOOT',W,3,57.4,-26.8); mk('LOOT',W,4,35,-11.2); mk('LOOT',W,5,36.6,-36); K.marker('CHEST_principal_1', (43,-24,Z)); 
    K.marker('SPAWN_Boss', (48.6,cy,Z), 'ARROWS', 3); mk('SPAWN_Zombie',W,1,33.5,-29.5); mk('SPAWN_Zombie',W,2,47.5,-12.6)
    boss()

def boss():
    K.coll('F3_BOSS'); at = (48.6,-24,Z+.13); rz = -PI/2; s = 2
    b = K.zombie('BOSS_Principal', at, rz, s, shirt=PAPER, pants=0x1B1D24, hair=0x2A1C14, flower=K.mat(0xFF3B30, emit=.8), jacket=0x20222A, tie=0xD0202C, arms=1.25)
    p = Piece('BOSS_PrincipalDetails'); dk = 0x15171D
    for q in (-1,1):
        p.box((.34,.12,1.3), (q*.42,-.6,3.3), 0x2E313C, (0,q*.2,0), .03)                         # lapels
        p.box((.72,.12,.2), (q*.33,-.8,5.24), 0x24180F, (0,q*.38,0), .03)                         # angry brows
        p.box((.5,.14,.17), (q*.24,-.79,4.63), 0x2A1C14, (0,q*.28,0), .05)                        # moustache
        p.box((.3,1.42,.5), (q*.72,-.02,5.1), 0x2A1C14, bevel=.06)                                # sideburns
        p.box((1.12,.8,.16), (q*1.5,-.2,4.2), GOLD(), (.32 if q < 0 else .17,0,0), .05)                                # epaulettes
        p.box((.4,.7,.16), (q*.5,-.7,.14), dk, bevel=.04)
    for i in range(4): p.box((.34,.5,.3), (-.5+i*.33,-.25+.12*(i % 2),5.66), 0x2A1C14, (.3,(i-1.5)*.2,0), .06)
    p.box((2.06,1.06,.24), (0,0,2.06), dk, bevel=.04); p.box((.44,.12,.34), (0,-.56,2.06), GOLD(), bevel=.04)
    p.box((.62,.08,.26), (.68,-.6,3.45), GOLD(), bevel=.03); p.text('BOSS', .15, (.68,-.66,3.45), 0x3A1A10); p.box((.36,.08,.2), (-.7,-.6,3.55), C['red'], (0,.2,0), .02)
    p.tube([(.32+math.cos(k*PI/8)*.27,-.83,4.9+math.sin(k*PI/8)*.27) for k in range(17)], .035, GOLD(), 5); p.tube([(.58,-.82,4.8),(.72,-.76,4.3),(.75,-.68,3.7)], .02, GOLD(), 4)
    for q, z in ((-.55,3.0),(.55,2.7)): p.leaf((q,-.62,z), .3, C['leafB'], -PI/2+q, .2)
    d = p.place((0,0,0), 0); d.parent = b
    # golden school bell; origin = grip in his left hand (local 1.5,-1.55,3.6 at scale 2)
    p = Piece('BOSS_Bell'); G = K.mat(C['gold'], .22, .9)
    p.cyl(.3,.24,2.6, (0,0,0), C['wood'], seg=12); p.sphere(.42, (0,0,1.4), C['woodD'], seg=10); p.cyl(.42,.36,.35, (0,0,-1.35), G, seg=14); p.cyl(.36,.3,.2, (0,0,.95), G, seg=12)
    prof = [(.5,-1.5),(.95,-1.75),(1.2,-2.3),(1.35,-3.1),(1.65,-3.9),(2.15,-4.5)]
    for (r1,z1),(r2,z2) in zip(prof, prof[1:]): p.cyl(r2,r1,z1-z2, (0,0,(z1+z2)/2), G, seg=24)
    for r, z in ((2.12,-4.45),(1.36,-3.1)): p.tube([(math.cos(k*PI/12)*r,math.sin(k*PI/12)*r,z) for k in range(25)], .12, G, 6)
    p.cyl(1.9,1.9,.04, (0,0,-4.53), 0x4A2F0A, seg=24); p.sphere(.5, (0,0,-4.6), C['woodD'], seg=10)
    p.place((at[0]-3.25,at[1]-3,at[2]+7.25), (0,.5,0))

def r_teachers():
    K.coll('F3_teachers'); W = 'teachers'
    t = table('F3_LongTable', 14, 4, 3); t.box((13.4,1.2,.04), (0,0,3.01), 0xC23B3B, bevel=0); put(t, -42, 25)
    p = chair('F3_StaffChair', C['red'])
    for i in range(4): x = -47.2+i*3.5; put(p, x, 28 , .08*(i-1)); put(p, x, 22, PI+.1*(i % 2)) if i != 2 else None
    tip = p.place((-38.6,20.0,Z+.86), (PI/2,0,.6))
    for i, (x, y) in enumerate(((-47,26),(-44,24),(-40.5,26.2),(-37,24.2),(-36.3,26))): put(V.mugs[i % 4], x, y, i, 3.03)
    put(V.stack, -45.4, 26.1, .3, 3); put(V.stack, -39, 23.9, 1.4, 3); put(V.pie, -42, 25, 0, 3.03); put(V.book, -48, 24.2, .4, 3)
    put(note('KEY_CodeNote_1', 7), -38.6, 25.9, .2, 3.0)
    s = sofa('F3_SofaBlue', 8, C['blue'], 0x24507C); onwall(s, W, 'W', 30); onwall(s, W, 'N', -51, 0)
    p = table('F3_CoffeeTable', 4, 2.4, 1.5, C['woodL']); p.box((1,1.3,.08), (-.8,.1,1.55), C['pink'], (0,0,.3), 0); put(p, -52.8, 32.2, PI/2)
    p = Piece('F3_RugTeal'); p.cyl(4.2,4.2,.08, (0,0,.04), 0x2F9E94, seg=28); p.cyl(3.3,3.3,.03, (0,0,.08), 0x6FD0C2, seg=28); put(p, -52.8, 32.2, 0, -.0)
    # kitchen
    p = Piece('F3_Kitchen'); L = 11; p.box((L,2.3,2.9), (0,-1.15,1.45), 0x4FA59A); p.box((L+.2,2.5,.25), (0,-1.25,3.02), 0xF0E8D8)
    for i in range(4): p.box((L/4-.25,.12,2.2), (-L/2+L/4*(i+.5),-2.34,1.5), 0x62BDB1); p.box((.6,.14,.12), (-L/2+L/4*(i+.5),-2.44,2.3), C['metal'], bevel=.03)
    p.box((1.9,1.4,.06), (3.6,-1.2,3.16), C['metal'], bevel=.02); p.box((1.6,1.1,.04), (3.6,-1.2,3.19), 0x4C5560, bevel=0); p.tube([(3.6,-.3,3.1),(3.6,-.3,4),(3.6,-.7,4.2),(3.6,-1,3.9)], .09, C['metal'], 6)
    p.box((2.3,1.5,1.4), (-4,-.95,3.85), PAPER); p.box((1.5,.06,1), (-4.2,-1.72,3.85), C['dark'], bevel=.02); p.box((.4,.06,1), (-3.15,-1.72,3.85), 0x9FE0A8, bevel=.02)
    for i in range(3): p.box((3.2,1.3,2), (-3.6+i*3.6,-.65,9.2), 0x4FA59A); p.box((.12,.12,.6), (-2.3+i*3.6,-1.36,8.7), C['metal'], bevel=.02)
    onwall(p, W, 'E', 24)
    p = Piece('F3_CoffeeMachine'); p.box((2.2,1.7,3), (0,-.9,1.5), 0xB3202C, bevel=.12); p.box((1.7,.1,1.3), (0,-1.72,1.15), C['dark']); p.box((1.8,.7,.2), (0,-1.8,.2), C['metal']); p.cyl(.12,.1,.3, (0,-1.85,1.65), C['metal'], seg=8); p.cyl(.24,.27,.5, (0,-1.85,.55), PAPER, seg=10); p.text('COFFEE', .36, (0,-1.77,2.55), 0xFFE08A); p.text('= LIFE', .28, (0,-1.77,2.12), PAPER)
    for q in (-.6,.6): p.sphere(.11, (q,-1.8,1.98-.03), K.mat((0x7CFF6A,0xFFD95E)[q > 0], emit=2), seg=6)
    p.cyl(.75,.55,.8, (0,-.9,3.4), K.mat(0x7A4A26, .3), seg=12); p.cyl(.8,.8,.15, (0,-.9,3.85), C['dark'], seg=12); onwall(p, W, 'E', 25, 3.15, 1, .1)
    p = Piece('F3_Fridge'); p.box((3,2.6,7), (0,-1.3,3.5), 0x9FE0E8, bevel=.15); p.box((2.8,.12,4), (0,-2.62,2.3), 0xB9EDF2); p.box((2.8,.12,2.2), (0,-2.62,5.6), 0xB9EDF2); p.box((.16,.25,1.4), (-1.1,-2.78,3.4), C['metal']); p.box((.16,.25,.9), (-1.1,-2.78,5.3), C['metal']); p.sign(['NOT YOUR','SANDWICH'], 1.5, .9, (.4,-2.7,5.8), 0xFFE66B, C['dark']); onwall(p, W, 'E', 32.2)
    # corridor wall (south): pigeon holes, lockers, copier
    p = Piece('F3_PigeonHoles'); p.box((7,1.4,6.4), (0,-.7,3.7), C['wood']); p.box((7.2,1.6,.6), (0,-.8,.3), C['woodD']); rng = random.Random(4)
    for i in range(5):
        for j in range(4):
            x, z = -2.72+i*1.36, 1.6+j*1.45; p.box((1.18,.1,1.2), (x,-1.38,z), 0x3E2513, bevel=0)
            if rng.random() < .75: n = rng.randrange(1,4); [p.box((.95,.5,.1), (x,-1.42,z-.5+k*.16), rng.choice((PAPER,0xF0D9A4,0xFF9CC8)), (0,rng.uniform(-.05,.05),0), 0) for k in range(n)]
    p.sign('EXCUSE NOTES', 4.6, .7, (0,-1.5,7.0-.1), 0x23406E, 0xFFE08A); onwall(p, W, 'S', -51.5)
    onwall(V.ward, W, 'S', -57.2)
    p = Piece('F3_Copier'); p.box((3.4,2.4,3), (0,-1.3,1.5), 0xD8DCE4, bevel=.1); p.box((3.5,2.3,.35), (0,-1.3,3.2), 0x4C5560); p.box((1.2,.1,.5), (.9,-2.53,2.5), K.mat(0x7FD4FF, emit=.8)); p.box((1.2,1.2,.1), (-2.1,-1.3,2), 0x4C5560); p.box((2.4,.1,.6), (0,-2.53,1.2), 0xB3B9C4); p.box((2.4,.1,.6), (0,-2.53,.5), 0xB3B9C4)
    for i in range(3): p.box((1,1.1,.04), (-2.1,-1.3,2.08+i*.05), PAPER, (0,0,.1*i), 0)
    onwall(p, W, 'S', -34.5)
    p = Piece('F3_Shredder'); p.box((2,1.6,2.8), (0,-.8,1.4), 0x4C5560); p.box((1.4,.3,.08), (0,-.8,2.83), C['dark'], bevel=0); p.box((1.1,.04,1.3), (0,-.8,3.4), PAPER, bevel=0); p.sign(['HOMEWORK','SHREDDER'], 1.7, 1, (0,-1.62,1.9), C['red'], PAPER); [p.box((.12,.9,.03), (-.7+i*.2,-2,.03), PAPER, (0,0,(i % 3-1)*.5), 0) for i in range(8)]; onwall(p, W, 'S', -30)
    onwall(poster('F3_NoHomework', ['NO MORE','HOMEWORK!'], 12, 5, PAPER, 0xD0302C, C['red']), W, 'W', 24, 10.2)
    onwall(poster('F3_StaffRules', ['STAFF MEETING','TODAY: BRAINS','TOMORROW: ALSO BRAINS'], 6, 3.4, 0xD2A566, 0x3A2412, C['woodD']), W, 'E', 13.6, 7.4)
    onwall(poster('F3_EmployeeMonth', ['PLANT OF','THE MONTH: ME'], 4.2, 2.6, 0x3F9B52, PAPER, C['gold']), W, 'W', 13.6, 7)
    p = Piece('F3_Confiscated'); p.box((3,2.4,.2), (0,0,.1), C['woodL']); [p.box((3 if q < 2 else .2,.2 if q < 2 else 2.4,1.8), ((0,0,-1.4,1.4)[q],(-1.1,1.1,0,0)[q],.95), C['woodL']) for q in range(4)]; p.text('CONFISCATED', .5, (0,-1.24,.95), C['red'], width=2.7)
    p.box((2.6,2,.9), (0,0,.7), 0x7A5230, bevel=0); p.sphere(.7, (-.7,.2,1.6), C['red']); p.sphere(.5, (.5,-.4,1.5), C['yellow']); p.box((.7,.7,.7), (.7,.5,1.6), C['blue'], (.4,.3,.2)); p.cyl(.4,.4,.2, (0,.7,1.75), C['pink'], (.7,.2,0), 12); put(p, -26.6, 15.8, -PI/2)
    put(V.pot[0], -57.6, 36.6, 0, 0, .95) ; put(V.pot[1], -57.6, 22.6, 0, 0, .95); put(V.chest, -27.6, 37.4, -.6)
    onwall(V.low, W, 'N', -39)
    for s_, t_, i in (('W',9.8,0),('W',17.6,1),('W',34.8,2),('E',10,3),('E',18-.2,0),('E',30.2-.05,1),('E',35.6,2),('S',-47.2,2),('S',-37.4,0),('S',-26,1),('N',-58.9,3),('N',-25.2,0)): onwall(V.wv[i], W, s_, t_)
    corner(W,'SE',0,.85); corner(W,'NE',1,.7)
    swagx(W, 19); swagx(W, 31)
    for x, y, r, i in ((-42,17.4,.1,0),(-50.8,20,1.5,1),(-32.6,23,PI/2,2),(-41,33,.15,0)): put(V.creep[i], x, y, r)
    for x, y, i in ((-34,18,0),(-46,34,1),(-54,15,0)): put(V.moss[i], x, y, x)
    for x, y, i in ((-55,14,1),(-48,18,0),(-36,17,2),(-29,27,1),(-33,35,2),(-46,34,1),(-56,28,0),(-40,31,0)): put(V.hang[i], x, y, x, 14.98)
    onwall(V.wallb[1], W, 'W', 19.6); onwall(V.wallb[0], W, 'W', 11.8,0,.9)
    lights(W, [(-50,22),(-34,22),(-46,34)], 1100)
    mk('LOOT',W,1,-28,25); mk('LOOT',W,2,-51.5,11.6); mk('LOOT',W,3,-29.4,15.8); mk('LOOT',W,4,-39,36.8); mk('LOOT',W,5,-28,32.2); mk('CHEST',W,1,-27.6,37.4); mk('HIDE',W,1,-57.2,12)
    mk('SPAWN_Teacher',W,1,-42,31.5); mk('SPAWN_Teacher',W,2,-33,18.8); mk('SPAWN_Zombie',W,1,-52,18)
    K.coll('F3_CHARS'); K.zombie('F3_T_Maths', (-33.2,18.4,Z), -.5, 1.4, shirt=0xF1EDE0, jacket=0x8A5F38, tie=0xC23030, glasses=True, flower=0xFF7A4A)
    K.zombie('F3_T_Sport', (-43.5,32,Z), .4, 1.35, shirt=C['red'], pants=C['blue'], hair=0xE0B040, flower=0x7FD4FF)

def r_archive():
    K.coll('F3_archive'); W = 'archive'
    c = [cabinet('F3_CabinetA', 0x8C9A78, 0x4A5340), cabinet('F3_CabinetB', 0x7D8C86, 0x434D4A), cabinet('F3_CabinetOpen', 0x8C9A78, 0x4A5340, 2, True), cabinet('F3_CabinetPlant', 0x7D8C86, 0x434D4A, None, True), cabinet('F3_CabinetOpenLow', 0x9AA684, 0x4A5340, 1)]
    rng = random.Random(11); n = 0
    def row(x0, k, y, rz, op=()):
        for i in range(k): put(c[op[i] if isinstance(op, dict) and i in op else rng.choice((0,0,1,1,3))], x0+1+i*2.04, y, rz)
    row(-19, 9, 17.6, 0, {2:2, 7:4}); row(-23.4, 5, 24.2, PI, {1:4,3:2}); row(-6.8, 5, 24.2, 0, {2:2}); row(-19, 9, 30.6, 0, {4:2, 1:4, 7:2})
    put(c[3], -10.4, 32.85, -PI/2)
    sg = [('A - C|ALIBIS', -13, 17.6, 0), ('D - H|DOG ATE IT', -5, 17.6, 0), ('L|LATE SLIPS', -20, 24.2, PI), ('M - Q|MISSING SOCKS', -1.6, 24.2, 0), ('R - Z|REALLY SECRET', -9.4, 30.6, 0)]
    for i, (t, x, y, rz) in enumerate(sg):
        p = Piece('F3_RowSign%d' % i); p.sign(t.split('|'), 3.9, 1.5, (0,-.1,.95), 0x23406E, 0xFFE08A, border=0xFFE08A)
        for q in (-1.3,1.3): p.box((.2,.3,.5), (q,.1,.15), C['metal'], bevel=.02)
        put(p, x, y-(.9 if rz == 0 else -.9), rz, 6.6)
    # archivist desk (SW corner) and boxes (SE corner)
    d = table('F3_ArchiveDesk', 5, 2.4, 3); put(d, -19.6, 10.2, 0); put(V.lamp, -21.3, 10, 0, 3); put(V.stack, -18, 10, .2, 3); put(V.stackB, -19.6, 10.1, .1, 3); put(V.chairs[0], -19.6, 12.6-.1, 0)
    for x, y, z, r, k in ((-1.2,10,0,.1,0),(1.5,10,0,-.1,1),(.2,10,1.63,.2,2),(1.9,12.4,0,.3,0),(-22.2,34,0,.2,1),(-22.2,36.6,0,-.2,2),(-19.8,37,0,.1,0),(-22.2,35.2,1.63,.1,0)): put(V.box[k], x, y, r, z)
    p = Piece('F3_StepLadder')
    for x in (-1,1): p.box((.2,.25,5), (x,-.75,2.42), C['yellow'], (-.28,0,0), .03); p.box((.2,.2,5), (x,.75,2.42), C['metal'], (.28,0,0), .03)
    for i in range(4): p.box((2,.7,.18), (0,-1.28+i*.3,.95+i*1.1), C['yellow'])
    p.box((2.2,.9,.25), (0,0,4.85), C['red']); put(p, -4.2, 10.4, PI/2)
    p = Piece('F3_PaperCart'); [p.box((3.4,2,.2), (0,0,z), C['blue']) for z in (.8,2.4)]; [p.box((.2,.2,2.6), (x,y,1.75), C['metal'], bevel=.03) for x in (-1.6,1.6) for y in (-.9,.9)]; [p.cyl(.3,.3,.2, (x,y,.3), C['dark'], (PI/2,0,0), 10) for x in (-1.4,1.4) for y in (-.8,.8)]; rng2 = random.Random(3); books(p, -1.5, 1.5, 0, 2.5, rng2, 1.2); books(p, -1.5, 1.5, 0, .9, rng2, 1.2); put(p, -17, 37.9)
    p = Piece('F3_LoosePapers'); r2 = random.Random(6); [p.box((.8,1.05,.03), (r2.uniform(-3,3),r2.uniform(-1.4,1.4),.02+i*.004), (PAPER,0xF0D9A4)[i % 2], (0,0,r2.uniform(0,3)), 0) for i in range(11)]
    for x, y, r in ((-9,20.8,0),(-15,27.3,.2),(-5,34,.1),(-20.6,18,1.4)): put(p, x, y, r)
    p = Piece('F3_HideBox'); p.box((3.6,3.4,3.8), (0,0,1.9), 0xD2A566, bevel=.06); p.sign(['NOBODY','IN HERE'], 2.6, 1.3, (0,-1.72,2.2), 0xD2A566, 0x5B3A1C); [p.box((1.7,.06,.9), (q*.9,-1.5+.0,4.0), 0xEBD3A0, (.9,0,0), 0) for q in (-1,1)]; [p.sphere(.16, (q,-1.75,1.1), PAPER, (1,.3,1), seg=8) for q in (-.3,.3)]; [p.sphere(.07, (q,-1.8,1.1), C['dark'], (1,.4,1), seg=6) for q in (-.3,.3)]; put(p, -5.4, 37.3) 
    p = table('F3_SmallTable', 2.6, 2, 2.6, C['woodL']); put(p, -13.4, 38, 0); put(note('KEY_CodeNote_2', 3), -13.4, 37.9, .15, 2.6, 1.0)
    put(V.chest, -1.6, 38.2, .1)
    onwall(poster('F3_ArchiveQuiet', ['SHHH!','THE FILES SLEEP'], 5, 2.6, 0x3B3F6B, 0xFFE08A, C['woodL']), W, 'W', 15.2, 8.4)
    onwall(poster('F3_ArchiveArrow', ['NOTHING TO','SEE HERE'], 4.4, 2.4, PAPER, 0xD0302C, C['metal']), W, 'E', 26.9, 10)
    for s_, t_, i in (('W',12.6,0),('W',20.6,1),('W',30,2),('E',15.2,3),('E',21,0),('E',29.2,1),('S',-15,3),('S',-4.4,1),('W',39,3)): onwall(V.wv[i], W, s_, t_)
    corner(W,'SW',0,.6); 
    for i, (x, y) in enumerate(((-21,21),(1,17.2),(-10,27.5),(-3,34),(-14,33.6),(-22,27.5))): put(V.moss[i % 2], x, y, x, 0, .9)
    for x, y, r, i in ((-8,21,.05,0),(-13,27.4,.1,1),(-3.6,34.6,.1,2),(-18.8,15,.1,2),(1.2,20,PI/2,1)): put(V.creep[i], x, y, r)
    swagx(W, 14.8, 14.4, 2); swagx(W, 27.4, 14.4, 2); swagx(W, 36, 14.4, 2)
    for x, y, i in ((-21,18,1),(-14,21,2),(-4,21,1),(1.5,25,0),(-9.8,24.2,2),(-16,27.5,1),(-3,27.5,2),(0,35,0),(-14,34,1),(-10,12,0)): put(V.hang[i], x, y, x, 14.98)
    lights(W, [(-16,13),(-3,13),(-16,21),(-3,27),(-16,35),(-3,35)], 650, (.95,1,.85))
    mk('LOOT',W,1,-13.4,15); mk('LOOT',W,2,-16.4,27); mk('LOOT',W,3,-1.6,21.6); mk('LOOT',W,4,-20,12.8); mk('LOOT',W,5,-9.4,28); mk('LOOT',W,6,-16,35.6); mk('CHEST',W,1,-1.6,38.2); mk('HIDE',W,1,-5.4,37.3)
    mk('SPAWN_Teacher',W,1,-9.8,21); mk('SPAWN_Zombie',W,1,1.2,20); mk('SPAWN_Zombie',W,2,-20.6,28)
    K.coll('F3_CHARS'); K.zombie('F3_T_Archivist', (-10,22.8,Z), .5, 1.3, shirt=0x6A7F8F, jacket=0x4F5B45, hair=0xC9C9D0, glasses=True, flower=0xE98BFF)
    K.zombie('F3_Z_archive_1', (-21.4,29.2,Z), PI/2, 1, shirt=C['blue'], flower=0xFFD95E)

def r_store3():
    K.coll('F3_store3'); W = 'store3'
    rng = random.Random(33)
    def rack(name, L, h, seed):
        rng = random.Random(seed); p = Piece(name)
        for x in (-1,1):
            for y in (-.2,-2.2): p.box((.25,.25,h), (x*(L/2-.15),y,h/2), C['metal'], bevel=.03)
        for i in range(3):
            z = .7+i*(h-1.6)/2+.0; p.box((L,2.3,.2), (0,-1.2,z), 0xF0B23A); x = -L/2+.4
            while x < L/2-1.5:
                k = rng.randrange(5)
                if k == 0: p.box((1.5,1.6,1.2), (x+.75,-1.2,z+.7), 0xD2A566); p.box((.35,1.64,.05), (x+.75,-1.2,z+1.31), 0xEBD3A0, bevel=0); x += 1.8
                elif k == 1: p.cyl(.6,.6,1.1, (x+.6,-1.2,z+.65), rng.choice(BOOK), seg=12); p.cyl(.63,.63,.12, (x+.6,-1.2,z+1.22), C['metal'], seg=12); x += 1.5
                elif k == 2: [p.cyl(.32,.32,.6, (x+.4+q*.7,-1.2,z+.4), PAPER, seg=10) for q in range(2)]; p.cyl(.32,.32,.6, (x+.75,-1.2,z+1.0), PAPER, seg=10); x += 1.7
                elif k == 3: p.box((1.3,1.4,.9), (x+.65,-1.2,z+.55), rng.choice(BOOK)); x += 1.6
                else: p.sphere(.55, (x+.6,-1.2,z+.65), rng.choice(BOOK), seg=10); x += 1.4
        return p
    rk = [rack('F3_RackA', 7, 7.6, 1), rack('F3_RackB', 7, 7.6, 2)]
    onwall(rk[0], W, 'W', 18.6); onwall(rk[1], W, 'W', 26.6); onwall(rk[1], W, 'E', 15.6); onwall(rk[0], W, 'E', 30.6)
    onwall(V.ward, W, 'E', 23.4)
    p = Piece('F3_PaperPyramid'); k = 0
    for r_, n in enumerate((5,4,3,2,1)):
        for i in range(n): p.cyl(.62,.62,1.05, ((i-(n-1)/2)*1.27,-.7,.53+r_*1.06), PAPER, seg=12); p.cyl(.2,.2,1.07, ((i-(n-1)/2)*1.27,-.7,.53+r_*1.06), 0xB08A5A, seg=8)
    onwall(p, W, 'W', 11.8, 0, .85)
    p = Piece('F3_MopBucket'); p.cyl(.9,1.1,1.5, (0,0,.85), C['blue'], seg=14); p.cyl(1.0,1.0,.05, (0,0,1.45), 0x9FE0E8, seg=14); p.tube([(.2,0,.3),(.9,.2,5.6)], .1, C['woodL'], 7); p.sphere(.5, (.2,0,.5), PAPER, seg=8); [p.cyl(.2,.2,.15, (math.cos(a)*.8,math.sin(a)*.8,.1), C['dark'], seg=8) for a in (0,1.57,3.14,4.71)]; put(p, 34.0, 20.35, 2)
    p = Piece('F3_WetFloor'); [p.box((1.6,.14,2.8), (0,q*.55,1.36), 0xFFD02E, (q*.38,0,0), .05) for q in (-1,1)]; p.text('CAUTION', .3, (0,-.62,1.75), C['dark'], (PI/2-.38,0,0)); p.text('SLIME', .4, (0,-.78,1.3), C['dark'], (PI/2-.38,0,0)); put(p, 27.6, 21.4, .3)
    p = Piece('F3_Glitter'); p.box((3,2,1.8), (0,0,.9), C['purple']); p.sign(['EMERGENCY','GLITTER'], 2.5, 1.2, (0,-1.03,.9), C['pink'], PAPER); r2 = random.Random(2); [p.sphere(.12, (r2.uniform(-1.2,1.2),r2.uniform(-.8,.8),1.85), K.mat((0xFFE58A,0xFFA3CC,0x9CF5FF)[i % 3], emit=1.5), seg=6) for i in range(14)]; put(p, 22.4, 33.4, PI/2)
    p = Piece('F3_ChairStack')
    for i in range(4): p.box((1.7,1.7,.22), (0,-i*.12,1.6+i*.5), BOOK[i]); p.box((1.7,.22,1.2), (0,.75-i*.12,2.6+i*.5), BOOK[i])
    for x in (-.7,.7): p.box((.18,.18,1.5), (x,-.65,.75), C['metal']); p.box((.18,.18,1.5), (x,.7,.75), C['metal'])
    put(p, 24.6, 37.8, .1); put(V.crate, 22.2, 37.6, .1); put(V.box[1], 28.6, 37.6, .1); put(V.box[2], 28.4, 37.6, -.2, 1.63)
    put(V.chest, 26.6, 33.8, .2)
    onwall(poster('F3_StoreSign', ['LOST & FOUND','(MOSTLY LOST)'], 4.6, 2.4, 0xF0B23A, 0x3A2412, C['woodD']), W, 'W', 33.6, 8.4)
    for s_, t_, i in (('W',22.6,0),('W',38.6,1),('E',10,2),('E',20,3),('E',26,0),('E',35.4,1),('S',21.6,3),('S',34,0)): onwall(V.wv[i], W, s_, t_)
    corner(W,'SE',1,.6); corner(W,'NE',0,.7)
    swagx(W, 17, 14.4, 1.8); swagx(W, 30, 14.4, 1.8)
    for x, y, r, i in ((28,18,.4,0),(28.4,27.4,1.4,2)): put(V.creep[i], x, y, r)
    put(V.moss[0], 27, 25, 0); put(V.moss[1], 30, 33, 0)
    for x, y, i in ((25,14,1),(31,20,2),(26,24,0),(29,34,1)): put(V.hang[i], x, y, x, 14.98)
    lights(W, [(28,16),(28,31)], 900)
    mk('LOOT',W,1,24.4,18.6); mk('LOOT',W,2,24.4,26.6); mk('LOOT',W,3,31.6,15.6); mk('LOOT',W,4,31.6,30.6); mk('CHEST',W,1,26.6,33.8); mk('HIDE',W,1,34,23.4); mk('SPAWN_Zombie',W,1,29.6,27)
    K.coll('F3_CHARS'); K.zombie('F3_T_Janitor', (29.8,27,Z), .3, 1.3, shirt=0xE0E4EA, jacket=C['blue'], pants=C['blue'], hair=C['red'], flower=0xFFD95E)

def build():
    K.coll('F3_shared'); make_plants()
    V.pot = [pot('F3_PotA', 2), pot('F3_PotB', 3, 1.0, 3, C['purple'])]
    V.lamp = lamp('F3_Lamp'); V.stack = paperstack('F3_PaperStack', 5, 1); V.stackB = paperstack('F3_PaperStackTall', 9, 2); V.chest = chest()
    V.ward = wardrobe('F3_HideLocker', C['purple'], 0x4B2E86, 'STAFF ONLY'); V.box = [carton('F3_BoxA', 2, 'OLD TESTS'), carton('F3_BoxB', 2, 'WORSE TESTS'), carton('F3_BoxC', 2, 'BANANAS?')]
    V.shelf = [bookshelf('F3_BookshelfA', 5.5, 7.5, 1)]; V.shelfS = bookshelf('F3_BookshelfLow', 4.6, 3.9, 2)
    V.mugs = [mug('F3_Mug%d' % i, c) for i, c in enumerate((C['yellow'],C['blue'],C['green'],C['pink']))]
    p = Piece('F3_Apple'); p.sphere(.3, (0,0,.28), C['red'], seg=10); p.leaf((0,0,.55), .14, C['leafB'], .5); V.apple = p
    p = Piece('F3_FlowerPie'); p.cyl(.9,1.1,.35, (0,0,.18), C['woodL'], seg=16); p.cyl(.9,.9,.1, (0,0,.36), C['pink'], seg=16); blossom(p, (0,0,.5), .5, 0xFFD95E); V.pie = p
    p = Piece('F3_Crate'); p.box((2.2,2.2,2.2), (0,0,1.1), C['woodL'])
    for q in (-1,1):
        for z in (.2,2): p.box((2.36,.12,.3), (0,q*1.1,z), C['wood']); p.box((.12,2.36,.3), (q*1.1,0,z), C['wood'])
        p.box((.3,.12,2.2), (0,q*1.1,1.1), C['wood'], (0,.75,0))
    V.crate = p
    r_class3a(); r_wild(); r_ante(); r_principal(); r_teachers(); r_archive(); r_store3()
    c = bpy.data.collections.get('F3_shared')
    if c and not c.objects: bpy.data.collections.remove(c)
