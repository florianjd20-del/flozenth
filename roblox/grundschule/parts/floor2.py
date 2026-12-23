"""PART F2: furniture and decoration of the second floor rooms (z=16).
Convention: every item faces SOUTH (-Y) at rz=0; wall items have their back at local y=0."""
import math, random
import bmesh
from mathutils import Vector
import kit as K
C, PI, mat = K.C, math.pi, K.mat
Z = 16
E_, W_, N_ = PI/2, -PI/2, PI          # rz so that the front looks east / west / north
BOOKS = [0xC23B3B, 0x3577B5, 0x3F9B52, 0xF0B23A, 0xE07A3F, 0x8A5FD0, 0xD9487F, 0x2FA7A0]
KEYCOL = [0xFFC52E, 0x39C6FF, 0xFF5FC0]   # ingredient 1,2,3
SHELF, SHELFD = 0x9A5A2E, 0x5A3218
CEIL = 14.9

def put(p, x, y, rz=0, z=0, scale=1, name=None): return p.place((x, y, Z+z), rz, scale, name)
def P(n): return K.Piece('F2_'+n)
def mk(name, x, y, z=1.5): return K.marker(name, (x, y, Z+z))
def lamp(room, i, x, y, power=1200, color=(1, .93, .82), z=12): return K.light((x, y, Z+z), power, color, 1.5, 'LIGHT_%s_%d' % (room, i))

# ------------------------------------------------------------------ small helpers
def prism(p, pts, z0, z1, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Extruded outline (pts counter-clockwise)."""
    a = [p.bm.verts.new((x, y, z0)) for x, y in pts]; b = [p.bm.verts.new((x, y, z1)) for x, y in pts]
    p.bm.faces.new(a[::-1]); p.bm.faces.new(b)
    for i in range(len(pts)): j = (i+1) % len(pts); p.bm.faces.new((a[i], a[j], b[j], b[i]))
    return p._fin(a+b, m, loc, rot)

def flower(p, loc, r, col, up=False):
    """Six petals; faces south, or up."""
    x, y, z = loc
    for k in range(6):
        a = k/6*2*PI; c, s = math.cos(a)*r*.62, math.sin(a)*r*.62
        if up: p.sphere(r*.5, (x+c, y+s, z), col, (1, .7, .3), (0, 0, a), 6)
        else: p.sphere(r*.5, (x+c, y, z+s), col, (1, .3, .7), (0, -a, 0), 6)
    p.sphere(r*.34, (x, y, z+r*.12) if up else (x, y-r*.12, z), mat(C['gold'], emit=.5), seg=6)

def glass(col=0xCFF2F5, a=.28): return mat(col, .08, alpha=a)

def flask(p, x, y, z, col, s=1.):
    m = mat(col, .25, emit=.9)
    p.cyl(.42*s, .16*s, .8*s, (x, y, z+.4*s), m, seg=12); p.cyl(.14*s, .14*s, .5*s, (x, y, z+1.02*s), glass(a=.5), seg=10)
    p.cyl(.18*s, .18*s, .08*s, (x, y, z+1.27*s), 0xE8F6F8, seg=10)

def tubes(p, x, y, z, rng):
    p.box((1.5, .4, .12), (x, y, z+.06), C['woodL'], bevel=.02); p.box((1.5, .4, .08), (x, y, z+.55), C['woodL'], bevel=.02)
    for s in (-.7, .7): p.box((.1, .4, .6), (x+s, y, z+.3), C['woodL'], bevel=.02)
    for k in range(4): p.cyl(.11, .11, .8, (x-.48+k*.32, y, z+.52), mat(rng.choice([0x7DFF5A, 0xFF6FAE, 0x4FC9FF, 0xFFD23F]), .3, emit=.8), seg=8)

def snapper(p, x, y, z, h, s=1., lean=0.):
    """Friendly snapping plant: stem of height h and a toothy head facing south."""
    hx, hy, hz = x+lean, y-.3*s, z+h
    p.curve([(x, y, z), (x-.4*s, y+.15*s, z+h*.35), (x+.35*s+lean*.6, y+.1*s, z+h*.7), (hx, hy+.35*s, hz)], .2*s, C['leafA'], 5)
    for k, a in enumerate((.3, 2.6, 4.2)): p.leaf((x, y, z+h*(.12+.12*k)), .55*s, C['leafB'], a, .5)
    p.sphere(1.0*s, (hx, hy, hz+.52*s), C['leafB'], (1, 1, .5), (-.38, 0, 0), 14); p.sphere(.96*s, (hx, hy, hz-.2*s), C['leafB'], (1, 1, .45), (.32, 0, 0), 14)
    p.sphere(.8*s, (hx, hy-.1*s, hz+.15*s), 0xE8486E, (1, 1, .45), seg=10)
    for k in range(7):
        a = -PI/2 + (k-3)*.36; c, d = math.cos(a)*.86*s, math.sin(a)*.86*s
        p.cyl(.001, .1*s, .3*s, (hx+c, hy+d, hz+.33*s-.03*abs(k-3)*0), C['white'], seg=5); p.cyl(.1*s, .001, .28*s, (hx+c*.96, hy+d*.96, hz+.03*s), C['white'], seg=5)
    for k in range(5): a = k*1.3; p.sphere(.14*s, (hx+math.cos(a)*.6*s, hy+.15*s+math.sin(a)*.5*s, hz+.92*s), C['pink'], (1, 1, .5), seg=6)
    for sx in (-.36, .36): p.sphere(.2*s, (hx+sx*s, hy-.5*s, hz+.92*s), C['white'], seg=8); p.sphere(.09*s, (hx+sx*s, hy-.68*s, hz+.94*s), 0x1A2010, seg=6)

# ------------------------------------------------------------------ infection
def wleaf(p, loc, size, m, a):
    """Leaf lying flat on a wall (face south); a = direction in the wall plane, 0 = east, PI/2 = up."""
    return p.sphere(size, (loc[0]+math.cos(a)*size*.9, loc[1], loc[2]+math.sin(a)*size*.9), m, (1, .1, .52), (0, -a, 0), 8)

def wallvine(seed, w=5, drop=7, cols=(0xFF6FAE, 0xFFC52E)):
    r = random.Random(seed); p = P('WallVine%d' % seed)
    for k in range(4):
        x = -w/2 + w*(k+.5)/4; L = drop*(.55+.45*r.random()); ph = r.uniform(0, 6); q = [(x+.28*math.sin(ph+j*1.5), -.13, CEIL-.1-L*j/5) for j in range(6)]
        p.curve(q, .1, C['leafA' if k % 2 else 'leafC'], 3, seg=5, r_end=.04); n = int(L/.62)
        for j in range(n):
            t = (j+.6)/n*5; i = min(int(t), 4); u = t-i; px, pz = q[i][0]*(1-u)+q[i+1][0]*u, q[i][2]*(1-u)+q[i+1][2]*u
            wleaf(p, (px, -.17-.02*(j % 3), pz), r.uniform(.36, .52), C['leafB' if (j+k) % 3 else 'leafA'], (-.55 if j % 2 else PI+.55)+r.uniform(-.25, .25))
        if k % 2 == seed % 2: flower(p, (q[3][0], -.32, q[3][2]), .52, r.choice(cols))
    for k in range(int(w*2.6)): wleaf(p, (-w/2+k/2.6, -.16-.05*(k % 3), CEIL-.62+r.uniform(-.05, .05)), r.uniform(.42, .5), C[('leafC', 'leafA', 'leafB')[k % 3]], (-PI/2+r.uniform(-.7, .7)))
    p.tube([(-w/2-.2, -.13, CEIL-.35), (0, -.13, CEIL-.2), (w/2+.2, -.13, CEIL-.4)], .13, C['leafC'], 5)
    return p

def cornervine(seed, cols=(0xFF6FAE, 0x7FD0FF)):
    """Low creeper for a floor corner: the corner is at local (0,0), it grows to -x/-y."""
    r = random.Random(seed); p = P('CornerVine%d' % seed)
    for k in range(4):
        a = PI + PI/2*(k+.5)/4; L = r.uniform(2, 3.4)
        pts = [(math.cos(a)*L*t-.25, math.sin(a)*L*t-.25 + math.sin(t*5+k)*.22, .1) for t in (0, .33, .66, 1)]
        pts = [(min(x, -.2), min(y, -.2), z) for x, y, z in pts]
        p.curve(pts, .13, C['leafA'], 3, seg=5, r_end=.06)
        for q in pts[1:]: p.leaf((min(q[0],-.75), min(q[1],-.75), q[2]), .4, C['leafB'], a+.9, .35); p.leaf(q, .4, C['leafA'], a-.9, .35)
        flower(p, (pts[2][0], pts[2][1], .5), .42, r.choice(cols), True); p.cyl(.05, .05, .4, (pts[2][0], pts[2][1], .28), C['leafA'], seg=5)
    p.curve([(-.2, -.2, 0), (-.25, -.18, 2.2), (-.18, -.3, 4.4), (-.22, -.2, 6.5)], .15, C['leafC'], 3, seg=5, r_end=.05)
    for k in range(6): p.leaf((-.28, -.28, .9+k*.95), .45, C['leafB' if k % 2 else 'leafA'], PI+PI/4+(.7 if k % 2 else -.7), .3)
    flower(p, (-.42, -.5, 4.2), .45, cols[0])
    return p

def potplant(name, col, fl=None, h=2.2):
    p = P(name); p.cyl(.6, .8, 1.1, (0, 0, .55), col, seg=12); p.cyl(.88, .88, .2, (0, 0, 1.15), col, seg=12); p.cyl(.72, .72, .05, (0, 0, 1.26), 0x4A2E1A, seg=12)
    for k in range(8): p.leaf((0, 0, 1.2+.08*k), .3*h+.04*k, C['leafB' if k % 2 else 'leafA'], k*2.4, .5+.07*k)
    if fl: p.cyl(.07, .07, h*.7, (0, 0, 1.2+h*.35), C['leafA'], seg=6); flower(p, (0, -.1, 1.3+h*.7), .55, fl)
    return p

# ------------------------------------------------------------------ general furniture
def chair(col):
    p = P('Chair_%06X' % col)
    p.box((1.7, 1.6, .2), (0, 0, 1.55), col); p.box((1.7, .2, 1.3), (0, .78, 2.75), col, (-.08, 0, 0))
    for x in (-.7, .7):
        for y in (-.65, .65): p.box((.16, .16, 1.5), (x, y, .75), C['metal'], bevel=.02)
        p.box((.14, .14, 1.2), (x, .72, 2.05), C['metal'], bevel=.02)
    return p

def stool(col):
    p = P('Stool_%06X' % col); p.cyl(.75, .75, .25, (0, 0, 1.95), col, seg=14); p.cyl(.12, .12, 1.8, (0, 0, .95), C['metal'], seg=8); p.cyl(.65, .5, .15, (0, 0, .08), C['dark'], seg=14); return p

def cupboard(name, w, h, d, col, doors=2, top=None, label=None, fg=0x333333):
    p = P(name); p.box((w, d, h-.25), (0, -d/2, h/2+.12), col); p.box((w-.2, d-.2, .3), (0, -d/2+.05, .15), C['dark'], bevel=.02)
    if top is not None: p.box((w+.12, d+.05, .2), (0, -d/2-.02, h+.02), top)
    dw = (w-.3)/doors
    for k in range(doors):
        x = -w/2+.15+dw*(k+.5); p.box((dw-.12, .12, h-.7), (x, -d-.03, h/2+.12), col, bevel=.04); p.box((.12, .14, .6), (x+(dw/2-.3)*(1 if k % 2 == 0 else -1), -d-.14, h/2+.2), C['gold'], bevel=.03)
    if label: p.sign(label, min(w*.8, 3), .8, (0, -d-.12, h*.8), C['cream'], fg)
    return p

def closet(col):
    """Hiding spot: tall locker the player can jump into."""
    p = P('HideCloset_%06X' % col); w, h, d = 3.6, 7.4, 2.6; k = 0x1C1626
    p.box((w, .2, h), (0, -.1, h/2), col); p.box((w+.1, d+.08, .3), (0, -d/2, .15), col); p.box((w+.14, d+.14, .34), (0, -d/2, h), col)
    for x in (-1.7, 1.7): p.box((.2, d, h), (x, -d/2, h/2), col)
    p.box((3.1, .1, h-.6), (0, -.25, h/2), k, bevel=0)
    for x in (-.82, .82):
        p.box((1.56, .16, 4.2), (x, -d+.02, 2.45), col, bevel=.04); p.box((1.56, .16, .8), (x, -d+.02, 6.65), col, bevel=.04)
        for q in range(3): p.box((1.56, .16, .3), (x, -d+.02, 4.9+q*.52), col, (.4, 0, 0), .03)
        p.box((.14, .2, .7), (x*.3, -d-.12, 3.6), C['gold'], bevel=.03)
    p.sign('HIDE HERE!', 2.4, .6, (0, -d-.1, 2.6), C['yellow'], C['dark'])
    return p

def chest(col=0x8A5FD0):
    p = P('Chest_%06X' % col); g = mat(C['gold'], .35, .5)
    p.box((2.8, 1.8, 1.1), (0, 0, .55), col, bevel=.08); p.cyl(.9, .9, 2.8, (0, 0, 1.12), col, (0, PI/2, 0), 14)
    for x in (-1.15, 1.15): p.box((.3, 1.92, 1.14), (x, 0, .57), g, bevel=.03); p.cyl(.96, .96, .3, (x, 0, 1.12), g, (0, PI/2, 0), 14)
    p.box((2.86, 1.88, .14), (0, 0, 1.12), g, bevel=.02); p.box((.6, .3, .7), (0, -.9, 1.05), g, bevel=.05); p.text('?', .5, (0, -1.08, 1.05), C['dark'])
    return p

def crate(name, s, col, txt=None, open_=False):
    p = P(name); p.box((s, s, s*.8), (0, 0, s*.4), col, bevel=.04); p.box((s*.18, s+.02, .02), (0, 0, s*.8), 0xE8C88F, bevel=0); p.box((s*.18, .02, s*.3), (0, -s/2, s*.65), 0xE8C88F, bevel=0)
    if txt: p.text(txt, s*.2, (0, -s/2-.03, s*.3), C['dark'], width=s*.85)
    return p

def ingredient(i):
    """Glowing collectable jar on a gold foot."""
    p = P('Ingredient%d' % i); c = KEYCOL[i-1]; m = mat(c, .3, emit=1.1); g = mat(C['gold'], .3, .6)
    p.cyl(.85, .75, .18, (0, 0, .09), g, seg=16); p.cyl(.6, .6, 1.0, (0, 0, .68), m, seg=14); p.sphere(.6, (0, 0, 1.18), m, (1, 1, .55), seg=14)
    p.cyl(.68, .68, 1.12, (0, 0, .74), glass(), seg=14); p.cyl(.32, .32, .35, (0, 0, 1.6), glass(a=.5), seg=12); p.cyl(.34, .28, .3, (0, 0, 1.85), C['woodL'], seg=10)
    p.box((.62, .1, .6), (0, -.68, .72), C['white'], bevel=.02); p.text(str(i), .5, (0, -.76, .72), C['dark'])
    for k in range(5): a = k/5*2*PI; p.sphere(.1, (math.cos(a)*.8, math.sin(a)*.8, .24), mat(C['glow'], emit=2), seg=6)
    return p

def poster(name, lines, w, h, bg, fg, border=C['wood'], art=None):
    """Wall poster: text on top, picture below. Back at y=0, origin = centre."""
    p = P(name); p.box((w+.3, .12, h+.3), (0, -.06, 0), border, bevel=.03); p.box((w, .1, h), (0, -.13, 0), bg, bevel=.02); th = h*(.3 if art else .8); n = len(lines)
    for i, l in enumerate(lines): p.text(l, th/n*.7, (0, -.2, h/2-.15-th*(i+.5)/n if art else th/2-th*(i+.5)/n), fg, width=w*.9)
    zc = -h*.17
    if art == 'flower': p.box((.12, .06, h*.42), (0, -.2, zc-h*.08), C['leafA'], bevel=0); flower(p, (0, -.24, zc+h*.12), h*.2, C['pink']); p.leaf((0, -.24, zc-h*.12), h*.11, C['leafB'], 0, .4); p.leaf((0, -.24, zc-h*.12), h*.11, C['leafB'], PI, .4)
    if art == 'snap':
        p.box((.14, .06, h*.36), (0, -.2, zc-h*.12), C['leafA'], bevel=0); p.sphere(h*.2, (0, -.2, zc+h*.12), C['leafB'], (1, .3, 1), seg=12); p.box((h*.3, .06, h*.1), (0, -.2-h*.06, zc+h*.08), 0x3A1F2A, bevel=.01)
        for k in range(4): p.box((h*.045, .06, h*.05), (-h*.1+k*h*.067, -.23-h*.06, zc+h*.1), C['white'], bevel=0)
        for s in (-1, 1): p.sphere(h*.045, (s*h*.08, -.2-h*.06, zc+h*.2), C['white'], (1, .4, 1), seg=8)
    if art == 'parts':
        for k, (c, t) in enumerate(((C['pink'], 'PETAL'), (C['leafB'], 'LEAF'), (C['white'], 'TEETH ?!'))): z = h*.12-k*h*.22; p.box((h*.14, .06, h*.14), (-w*.3, -.2, z), c, bevel=.02); p.text(t, h*.1, (w*.12, -.2, z), fg, width=w*.55)
    if art == 'note':
        for x in (-w*.2, w*.12): p.sphere(h*.07, (x, -.2, zc-h*.14), fg, (1.2, .3, 1), seg=8); p.box((.12, .06, h*.34), (x+h*.07, -.2, zc+h*.03), fg, bevel=0)
        p.box((w*.32+.12, .06, h*.07), (-w*.04+h*.07, -.2, zc+h*.19), fg, bevel=0)
    return p

# ------------------------------------------------------------------ books
def fillbooks(p, rng, x0, x1, yb, d, z, hmax, s, gap=None):
    """Row of books. yb = back y, s = -1 books look south, +1 north."""
    x = x0
    while x < x1-.3:
        w = rng.uniform(.3, .52)
        if x+w > x1: break
        if gap and x+w > gap[0] and x < gap[1]: x = gap[1]; continue
        if rng.random() < .09: x += rng.uniform(.4, .9); continue
        h, dd = hmax*rng.uniform(.66, .94), d*rng.uniform(.8, .97); c = rng.choice(BOOKS)
        p.box((w-.03, dd, h), (x+w/2, yb+s*dd/2, z+h/2), c, bevel=0)
        if rng.random() < .3: p.box((w-.02, .03, .1), (x+w/2, yb+s*(dd+.005), z+h*.72), C['cream'], bevel=0)
        x += w

def bookshelf(name, w, h, seed, double=False, n=5, d=1.1, gap=None):
    """gap=(row, x0, x1) leaves a hole in the books (secret lever)."""
    p = P(name); r = random.Random(seed); D = d*2+.15 if double else d+.15; yc = 0 if double else -D/2
    for x in (-w/2+.13, w/2-.13): p.box((.26, D+.06, h), (x, yc, h/2), SHELF, bevel=.05)
    p.box((w+.1, D+.2, .3), (0, yc, h+.0), SHELF); p.box((w-.3, D, .3), (0, yc, .15), SHELF, bevel=.03)
    yb = 0 if double else -.1; p.box((w-.4, .15, h-.2), (0, yb, h/2), SHELFD, bevel=0); step = (h-.35)/n
    for k in range(n):
        z = .3+k*step
        if k: p.box((w-.4, D, .16), (0, yc, z-.08), SHELF, bevel=.02)
        for s in ((-1, 1) if double else (-1,)): fillbooks(p, r, -w/2+.3, w/2-.3, yb+s*.08, d-.05, z, step-.2, s, gap[1:] if gap and gap[0] == k else None)
    return p

def bookpile(seed, n):
    p = P('BookPile%d' % seed); r = random.Random(seed); z = 0
    for k in range(n): h = r.uniform(.2, .32); a = r.uniform(-.5, .5); p.box((1.25, .9, h), (0, 0, z+h/2), r.choice(BOOKS), (0, 0, a), .03); p.box((1.2, .84, h*.6), (.04, -.05, z+h/2), C['white'], (0, 0, a), 0); z += h
    return p

# ================================================================== LAB
def lab():
    K.coll('F2_lab'); r = random.Random(21); blk, tl = 0x263038, 0x2C5F78; fc = [0x8CF04A, 0xFF6FAE, 0x4FC9FF, 0xFFD23F]
    # specimen tank, focal point on the west wall
    t = P('SpecimenTank'); t.cyl(3.1, 2.9, 1.3, (0, 0, .65), blk, seg=24); t.cyl(2.75, 2.75, .25, (0, 0, 1.4), mat(C['leafB'], emit=1.2), seg=24); t.cyl(2.5, 2.5, .5, (0, 0, 1.75), 0x4A2E1A, seg=20)
    t.cyl(2.6, 2.6, 7.6, (0, 0, 5.2), mat(0x9CFF6A, .06, emit=.25, alpha=.2), seg=28); t.cyl(2.95, 2.95, .8, (0, 0, 9.3), blk, seg=24); t.cyl(2.0, 1.6, .5, (0, 0, 9.95), C['metal'], seg=18)
    snapper(t, 0, .2, 1.9, 3.7, 1.35)
    for k in range(9): a = k*2.4; t.sphere(.1+.03*(k % 3), (math.cos(a)*1.9, math.sin(a)*1.9, 2.6+k*.68), mat(0xE8FFD0, emit=1.2), seg=6)
    for x in (-1.1, 1.1): t.curve([(x, 0, 9.9), (x, .8, 11.4), (x, 2.6, 11.6), (x, 3.55, 11.2)], .22, C['metal'], 4)
    t.sign('DO NOT TICKLE', 3.2, .8, (0, -3.12, .7), C['yellow'], C['dark'])
    put(t, -55.8, 24, E_); K.light((-51.9, 24, Z+6), 350, (.55, 1, .3), 1, 'LIGHT_lab_tank')
    # benches with flasks: 2 columns x 3 rows
    b = P('LabBench'); b.box((6.4, 2.6, .3), (0, 0, 3.1), blk, bevel=.05); b.box((1.6, 2.2, 2.95), (-2.2, 0, 1.48), tl); b.box((1.6, 2.2, 2.95), (2.2, 0, 1.48), tl); b.box((3, .3, 2.9), (0, -.9, 1.5), tl)
    for x in (-2.2, 2.2):
        for z in (.9, 1.7, 2.45): b.box((1.35, .1, .6), (x, -1.13, z), 0x3A7A98, bevel=.03); b.box((.5, .12, .1), (x, -1.2, z+.05), C['metal'], bevel=.02)
    b.cyl(.09, .09, .8, (2.9, .9, 3.6), C['metal'], seg=8); b.cyl(.07, .07, .5, (2.7, .9, 3.98), C['metal'], (0, PI/2, 0), 8); b.box((.9, .8, .04), (2.45, .7, 3.27), 0x9FB4BD, bevel=0)
    sts = [stool(C['orange']), stool(C['green'])]; tops = []
    for v in range(3):
        q = P('BenchTop%d' % v)
        for k in range(4 if v else 5): flask(q, -2.7+k*(1.15 if v else 1.0), r.uniform(-.5, .3), 0, fc[(k+v) % 4], r.uniform(.85, 1.35))
        if v: tubes(q, .9 if v == 1 else -1.6, .95 if v == 2 else -.95, 0, r)
        if v == 2: q.box((.9, .7, .15), (2.3, -.4, .08), C['white']); q.cyl(.14, .14, .9, (2.3, -.3, .6), C['metal'], (.4, 0, 0), 8); q.box((.3, .3, .9), (2.3, 0, .55), C['white']); q.cyl(.12, .12, .5, (2.3, -.42, 1.1), C['dark'], (.5, 0, 0), 8)
        tops.append(q)
    n = 0
    for iy, y in enumerate((16.6, 24.6, 32.6)):
        for ix, x in enumerate((-45.6, -34.8)):
            put(b, x, y); put(tops[(ix+iy) % 3], x, y, z=3.25)
            for sx in (-.75, .85): put(sts[n % 2], x+sx, y+1.35, .3*n); n += 1
    # west wall counters left and right of the tank
    cn = cupboard('LabCounter', 5.6, 3.1, 2.2, tl, 3, blk); put(cn, -59.3, 16.6, E_); put(cn, -59.3, 31.4, E_)
    tr = P('SeedTray'); tr.box((3.4, 1.4, .4), (0, 0, .2), C['wood']); tr.box((3.2, 1.2, .1), (0, 0, .4), 0x4A2E1A, bevel=0)
    for k in range(4): tr.cyl(.05, .05, .6, (-1.2+k*.8, 0, .7), C['leafA'], seg=5); tr.leaf((-1.2+k*.8, 0, .7), .28, C['leafB'], .3); tr.leaf((-1.2+k*.8, 0, .8), .28, C['leafB'], 3.4); flower(tr, (-1.2+k*.8, -.05, 1.15), .3, fc[k])
    put(tr, -58.2, 16.6, E_, 3.22); q = P('JarRow')
    for k in range(4): x = -1.9+k*1.25; q.cyl(.45, .45, 1.2, (x, 0, .6), mat(fc[k], .15, emit=.5, alpha=.55), seg=12); q.cyl(.48, .48, .18, (x, 0, 1.27), C['dark'], seg=12); q.sphere(.24, (x, 0, .6), C['leafB'], seg=8); q.leaf((x, 0, .7), .2, C['leafA'], 1+k, .8)
    put(q, -58.2, 31.4, E_, 3.22)
    # ingredient 1 on its own little stand next to the tank
    st = P('KeyStand'); st.cyl(1.0, .8, .3, (0, 0, .15), C['dark'], seg=14); st.cyl(.35, .35, 2.2, (0, 0, 1.3), C['metal'], seg=10); st.cyl(.7, 1.1, .4, (0, 0, 2.5), C['purple'], seg=14)
    put(st, -57.6, 36.7); put(ingredient(1), -57.6, 36.7, E_, 2.7, name='KEY_Ingredient_1')
    # south wall (solid): shelves and closet
    sh = [bookshelf('BookshelfWallA', 6, 7.6, 31), bookshelf('BookshelfWallB', 6, 7.6, 32)]
    put(sh[0], -55.9, 8.7, N_); put(closet(0x2FA7A0), -49.6, 8.7, N_)
    put(sh[1], -34.6, 8.7, N_); sp = P('SpecimenShelf'); sp.box((5.2, 1.5, .25), (0, -.8, .12), blk)
    for x in (-2.5, 2.5): sp.box((.2, 1.5, 7), (x, -.8, 3.5), C['metal'], bevel=.03)
    for k in range(4):
        sp.box((5, 1.5, .15), (0, -.8, .3+k*1.85), blk, bevel=.02)
        for j in range(4):
            x = -1.85+j*1.22; c = fc[(j+k) % 4]
            if (j+k) % 3: sp.cyl(.4, .4, 1.05, (x, -.8, .9+k*1.85), mat(c, .15, emit=.5, alpha=.6), seg=10); sp.cyl(.43, .43, .15, (x, -.8, 1.48+k*1.85), C['dark'], seg=10)
            else: flask(sp, x, -.8, .38+k*1.85, c, .95)
    put(sp, -28.2, 8.7, N_)
    # antidote mixer on the east wall
    m = P('Mixer'); g = mat(C['gold'], .35, .5); m.box((9, 3, 3), (0, -1.55, 1.5), C['purple'], bevel=.12); m.box((9.2, 3.2, .3), (0, -1.55, 3.1), C['dark']); m.box((9, .5, 8.4), (0, -.3, 4.2), 0x5B3C9A, bevel=.1)
    for k, x in enumerate((-3.3, 0, 3.3)):
        kc = KEYCOL[k]; m.cyl(.95, 1.05, .35, (x, -1.9, 3.4), g, seg=16); m.cyl(.8, .8, .1, (x, -1.9, 3.6), mat(kc, emit=1.5), seg=16)
        m.sign(str(k+1), .9, .9, (x, -3.1, 2.1), kc, C['dark']); m.box((1.6, .16, .3), (x, -3.1, 1.1), mat(kc, emit=1), bevel=.03)
        m.curve([(x, -.6, 4.4), (x, -1.0, 5.3), (x*.55, -1.05, 5.9), (x*.3, -1.15, 6.2)], .2, kc, 4)
    m.sphere(1.45, (0, -1.5, 6.4), mat(0xC9F5FF, .06, alpha=.25), seg=20); m.sphere(1.25, (0, -1.5, 6.2), mat(0xB04DFF, .3, emit=1.4), (1, 1, .8), seg=16); m.cyl(.7, .9, .4, (0, -1.5, 5.0), g, seg=16); m.cyl(.08, .08, 1.0, (0, -1.5, 4.55), g, seg=8); m.cyl(.5, .4, .5, (0, -1.5, 7.9), g, seg=14)
    m.sign('ANTIDOTE MIXER 3000', 8.2, 1.2, (0, -.5, 9.2), C['dark'], mat(C['glow'], emit=2), border=C['gold']); m.box((7, .3, 1.2), (0, -.3, 8.6), 0x5B3C9A)
    m.box((.2, .2, 1.4), (4.75, -1.6, 3.2), C['metal'], (0, .35, 0)); m.sphere(.35, (5.0, -1.6, 3.95), C['red'], seg=10)
    for k, c in enumerate((C['red'], C['green'], C['yellow'])): m.sphere(.2, (-1.75+k*.5-.4*(k > 9), -3.08, 2.5), mat(c, emit=.8), seg=8)
    put(m, -24.7, 24.6, W_, name='MIXER_Antidote'); K.light((-29.5, 24.6, Z+7), 200, (.8, .5, 1), 1, 'LIGHT_lab_mixer')
    sk = cupboard('LabSink', 5, 3.1, 2.3, tl, 2, 0xC9D4DA); sk.box((2, 1.2, .06), (0, -1.2, 3.16), 0x7E929C, bevel=0); sk.curve([(0, -.3, 3.1), (0, -.3, 4.3), (0, -.8, 4.6), (0, -1.1, 4.1)], .1, C['metal'], 4); sk.box((1.1, .7, .5), (1.8, -1.1, 3.35), C['green']); put(sk, -24.7, 14.6, W_)
    put(cupboard('LabCabinet', 5, 7, 2, 0xE4ECEF, 2, tl, 'PLANT FOOD', C['green']), -24.7, 34.2, W_)
    # posters
    for q, x, y, rz, z in ((poster('PosterParts', ['PLANT PARTS'], 4, 4.6, C['cream'], C['leafC'], art='parts'), -59.5, 14.4, E_, 8), (poster('PosterWater', ['WATER ME', '...OR ELSE'], 4, 4.6, 0xBFE8FF, C['dark'], art='snap'), -59.5, 34.4, E_, 8.5),
                         (poster('PosterSmell', ['SMELL', 'RESPONSIBLY'], 3.4, 4.2, 0xFFD9EA, C['purple'], art='flower'), -24.5, 14.6, W_, 8.6), (poster('PosterLabRules', ['LAB RULES', '1. NO RUNNING', '2. OK, RUN!'], 5, 3, C['green'], C['white']), -47, 8.5, N_, 11)): put(q, x, y, rz, z)
    put(potplant('PotOrange', C['orange'], C['pink']), -26, 38.3); put(cornervine(61), -24.5, 8.5, -PI/2); put(wallvine(1), -59.5, 21, E_); put(wallvine(2, 6, 6), -53, 8.5, N_); put(wallvine(3, 4, 6), -24.5, 34.5, W_)
    sg = P('BenchSign'); sg.sign('OOPS!', 1.6, .8, (0, 0, .55), C['white'], C['red']); sg.box((1.2, .6, .15), (0, 0, .08), C['wood']); put(sg, -32.4, 15.75, 0, 3.25, .8)
    lamp('lab', 1, -48, 16); lamp('lab', 2, -34, 16); lamp('lab', 3, -48, 33); lamp('lab', 4, -34, 33)
    for i, (x, y) in enumerate(((-57, 16.6), (-57, 31.4), (-28.2, 10.6), (-27, 34.6), (-27.3, 14.6)), 1): mk('LOOT_lab_%d' % i, x, y, 3)
    mk('HIDE_lab_1', -49.6, 10.2); mk('SPAWN_Zombie_lab_1', -40.3, 20.6, 0); mk('SPAWN_Zombie_lab_2', -40.3, 28.8, 0); mk('SPAWN_Zombie_lab_3', -30, 37, 0); mk('SPAWN_Teacher_lab', -51.3, 28.6, 0)

# ================================================================== MUSIC
def grand():
    p = P('GrandPiano'); k = mat(0x17181E, .22)
    o = [(-2.8, -1.4), (2.8, -1.4), (2.8, 1.2), (2.3, 2.5), (1.1, 3.4), (.4, 4.6), (-.5, 5.6), (-1.6, 5.9), (-2.5, 5.6), (-2.8, 4.9)]
    prism(p, o, 2.1, 3.3, k); prism(p, [(x*.9, y*.9+.25) for x, y in o], 3.3, 3.34, mat(C['gold'], .4, .4))
    prism(p, [(x+2.8, y) for x, y in o], 0, .14, k, (-2.8, 0, 3.36), (0, -.6, 0)); p.box((.12, .12, 3.0), (1.6, 1.4, 4.8), k, bevel=.02)
    p.box((5.6, 1.2, .5), (0, -1.9, 2.35), k); p.box((5.2, .95, .12), (0, -1.95, 2.66), C['white'], bevel=.02)
    for i in range(20): p.box((.02, .95, .02), (-2.6+i*.26+.13, -1.95, 2.72), 0x555555, bevel=0)
    for i in range(19):
        if i % 7 not in (2, 6): p.box((.15, .55, .12), (-2.34+i*.26+.13, -1.72, 2.77), k, bevel=0)
    for x in (-2.72, 2.72): p.box((.2, 1.2, .5), (x, -1.9, 2.75), k)
    p.box((3.2, .12, 1.1), (0, -1.1, 3.85), k, (-.2, 0, 0)); p.box((1.1, .05, .85), (-.6, -1.2, 3.9), C['white'], (-.2, 0, 0), 0); p.box((1.1, .05, .85), (.6, -1.2, 3.9), C['white'], (-.2, 0, 0), 0)
    for x, y in ((-2.3, -1), (2.3, -1), (-1.5, 4.8)): p.cyl(.18, .28, 2.0, (x, y, 1.1), k, seg=10); p.sphere(.2, (x, y, .18), mat(C['gold'], .3, .6), seg=8)
    p.box((.9, .3, .1), (0, -.4, .3), mat(C['gold'], .3, .6), bevel=.02); p.box((.5, .16, 2), (0, -.3, 1.2), k)
    return p

def drums():
    p = P('DrumKit'); rd, wh, mt, g = C['red'], C['white'], C['metal'], mat(C['gold'], .3, .5)
    p.cyl(1.45, 1.45, 1.6, (0, 0, 1.5), rd, (PI/2, 0, 0), 22); p.cyl(1.3, 1.3, 1.64, (0, 0, 1.5), wh, (PI/2, 0, 0), 22); p.text('THE ZOMBEATS', .5, (0, -.86, 1.5), C['purple'], width=2.2)
    for x in (-1.15, 1.15): p.box((.12, .12, 1.2), (x, -.3, .55), mt, (0, .5*(1 if x < 0 else -1), 0), 0)
    for x, c in ((-.85, C['blue']), (.85, C['yellow'])): p.cyl(.7, .7, .75, (x, .1, 3.45), c, (.25, 0, 0), 16); p.cyl(.72, .72, .06, (x, .2, 3.84), wh, (.25, 0, 0), 16); p.cyl(.08, .08, .7, (x*.6, .1, 3.0), mt, seg=6)
    for x, rr, h, c in ((-2.3, .8, .6, C['green']), (2.4, .95, 1.4, rd)):
        zc = 2.4-h/2; p.cyl(rr, rr, h, (x, 1.3, zc), c, seg=18); p.cyl(rr+.03, rr+.03, .06, (x, 1.3, 2.42), wh, seg=18)
        for a in range(3): a = a*2.1; p.cyl(.05, .05, 2.4-h+.2, (x+math.cos(a)*rr*.8, 1.3+math.sin(a)*rr*.8, (2.4-h)/2+.05), mt, seg=6)
    for x, y, z, rr in ((-2.9, 0, 4.5, 1.2), (2.9, .1, 4.7, 1.3), (-3.8, 1.6, 3.2, .75)): p.cyl(.05, .05, z, (x, y, z/2), mt, seg=6); p.cyl(.6, .1, .2, (x, y, .1), mt, seg=8); p.cyl(rr, .12, .16, (x, y, z), g, (.12, 0, 0), 20)
    p.cyl(.75, .75, .3, (0, 2.6, 1.8), C['dark'], seg=14); p.cyl(.1, .1, 1.7, (0, 2.6, .85), mt, seg=8); p.cyl(.6, .15, .2, (0, 2.6, .1), mt, seg=8)
    for a in (-.3, .3): p.cyl(.05, .05, 1.4, (-2.3+a, 1.2, 2.5), C['woodL'], (PI/2, a, 0), 6)
    return p

def guitar(p, x, z, c):
    """Guitar hung on a wall panel."""
    p.cyl(.75, .75, .35, (x, -.35, z), c, (PI/2, 0, 0), 14); p.cyl(.58, .58, .35, (x, -.35, z+.85), c, (PI/2, 0, 0), 14); p.cyl(.24, .24, .02, (x, -.54, z+.45), C['dark'], (PI/2, 0, 0), 12)
    p.box((.24, .16, 2.3), (x, -.5, z+2.1), C['woodD'], bevel=.02); p.box((.42, .18, .55), (x, -.5, z+3.4), C['dark'], bevel=.03); p.box((.6, .08, .12), (x, -.56, z-.3), C['dark'], bevel=0)

def music():
    K.coll('F2_music'); r = random.Random(22)
    rug = P('MusicRug'); rug.cyl(8.2, 8.2, .06, (0, 0, .03), 0x6B49B5, seg=40); rug.cyl(7.4, 7.4, .07, (0, 0, .045), 0xB79BE8, seg=40); rug.cyl(3, 3, .08, (0, 0, .055), 0x6B49B5, seg=32); put(rug, -8, 24)
    put(grand(), -18.6, 30.5); pb = P('PianoBench'); pb.box((3, 1.3, .3), (0, 0, 1.6), C['red'], bevel=.08)
    for x in (-1.2, 1.2):
        for y in (-.45, .45): pb.box((.2, .2, 1.5), (x, y, .75), 0x17181E, bevel=.02)
    put(pb, -18.6, 27.0)
    ri = P('DrumRiser'); ri.box((11, 8.6, .6), (0, 0, .3), 0x5B3C9A, bevel=.05); ri.box((10.6, 8.2, .05), (0, 0, .61), 0xD84C6A, bevel=0)
    for k in range(9): ri.sphere(.16, (-4.8+k*1.2, -4.32, .32), mat([C['gold'], C['pink'], 0x4FC9FF][k % 3], emit=2), seg=6)
    put(ri, 1.4, 34.6); put(drums(), 1.4, 33.4, z=.64)
    pod = P('Podium'); pod.box((3.4, 2.6, .5), (0, 0, .25), C['wood']); pod.box((3, 2.2, .05), (0, 0, .52), C['red'], bevel=0); pod.box((.9, .6, .15), (0, -.8, .6), C['woodD']); pod.box((.3, .3, 2.6), (0, -.8, 1.8), C['woodD']); pod.box((2.4, 1.7, .2), (0, -.8, 3.15), C['woodD']); put(pod, -8, 27.5)
    put(ingredient(2), -8, 26.7, 0, 3.25, name='KEY_Ingredient_2')
    ch = [chair(c) for c in (C['blue'], C['red'], C['yellow'], C['green'])]
    ns = P('NoteStand'); ns.cyl(.06, .06, 2.7, (0, 0, 1.4), C['dark'], seg=6); ns.box((1.7, .1, 1.15), (0, 0, 3.2), C['dark'], (.3, 0, 0), .03); ns.box((1.7, .35, .1), (0, .22, 2.65), C['dark'], bevel=.02); ns.box((1.3, .03, .9), (0, .09, 3.22), C['white'], (.3, 0, 0), 0)
    for k in range(3): ns.box((1.1, .02, .04), (0, .125+.07*(1-k), 3.0+k*.22), 0x333333, (.3, 0, 0), 0)
    for a in range(3): ns.box((.9, .08, .08), (math.cos(a*2.1)*.4, math.sin(a*2.1)*.4, .1), C['dark'], (0, 0, a*2.1), 0)
    n = 0
    for R, As in ((6.2, (-47, 47)), (10.2, (-68, -46, -25, 25, 46, 68))):
        for a in As:
            t = math.radians(a); x, y = -8+math.sin(t)*R, 27-math.cos(t)*R
            put(ch[n % 4], x, y, PI+t); n += 1
            put(ns, -8+math.sin(t)*(R-1.95), 27-math.cos(t)*(R-1.95), PI+t+PI)
    # west wall: guitar panel; low instrument chest below
    gp = P('GuitarWall'); gp.box((10, .15, 5.4), (0, -.08, 0), 0x5B3C9A, bevel=.04)
    for k, c in enumerate((C['orange'], C['blue'], C['red'], C['green'])): guitar(gp, -3.6+k*2.4, -1.4, c)
    put(gp, -23.5, 18, E_, 7.4); lc = cupboard('MusicLowboard', 8, 3, 1.9, C['yellow'], 4, C['wood']); put(lc, -23.3, 18, E_)
    xy = P('Xylophone'); xy.box((4, .2, .15), (0, -.45, .1), C['wood'], (0, 0, .06), .02); xy.box((4, .2, .15), (0, .45, .1), C['wood'], (0, 0, -.06), .02)
    for k in range(8): xy.box((.4, 1.7-k*.11, .12), (-1.75+k*.5, 0, .24), BOOKS[k], bevel=.03)
    put(xy, -22.3, 16.6, E_, 3.12); tb = P('Bongos')
    for x, s in ((-.5, .55), (.55, .45)): tb.cyl(s*.8, s, 1.1, (x, 0, .55), C['orange'], seg=14); tb.cyl(s+.02, s+.02, .08, (x, 0, 1.12), C['white'], seg=14)
    put(tb, -22.3, 20.6, E_, 3.12)
    # south wall
    put(closet(C['purple']), -20.6, 8.7, N_); cs = P('CaseRack'); cs.box((6, 2, .3), (0, -1, .15), C['woodD'])
    for x in (-2.9, 0, 2.9): cs.box((.2, 2, 6.4), (x, -1, 3.2), C['woodD'])
    for z in (2.2, 4.3, 6.4): cs.box((6, 2, .2), (0, -1, z), C['woodD'])
    for i, (x, z, w, h, c) in enumerate(((-1.45, .3, 2.3, 1.6, C['blue']), (1.45, .3, 2.4, 1.5, C['dark']), (-1.45, 2.3, 2.4, 1.4, C['red']), (1.45, 2.3, 2.0, 1.7, C['green']), (-1.45, 4.4, 2.0, 1.6, C['orange']), (1.45, 4.4, 2.5, 1.3, C['purple']))): cs.box((w, 1.6, h), (x, -1.05, z+h/2), c, bevel=.15); cs.box((.7, .15, .15), (x, -1.92, z+h*.6), C['gold'], bevel=.03); cs.box((w+.02, 1.62, .06), (x, -1.05, z+h*.5), C['dark'], bevel=0)
    put(cs, 0.6, 8.7, N_)
    # east wall: amps, gramophone, harp
    am = P('Amp'); am.box((3, 1.8, 3.2), (0, -.9, 1.6), C['dark'], bevel=.1); am.box((2.6, .1, 2.2), (0, -1.82, 1.3), 0x4A5260, bevel=.03)
    for x in (-.65, .65): am.cyl(.55, .55, .1, (x, -1.88, 1.3), 0x2A2F38, (PI/2, 0, 0), 14); am.cyl(.2, .2, .14, (x, -1.9, 1.3), C['metal'], (PI/2, 0, 0), 10)
    for k in range(5): am.cyl(.12, .12, .15, (-1+k*.5, -1.85, 2.8), [C['gold'], C['red']][k == 4], (PI/2, 0, 0), 8)
    put(am, 7.3, 25.5, W_); put(am, 7.3, 22.3, W_); put(am, 7.3, 23.9, W_, 3.2)
    gr = cupboard('GramophoneTable', 3.2, 2.8, 2, C['red'], 2, C['woodD']); gr.box((1.8, 1.6, .7), (0, -1, 3.2), C['wood']); gr.cyl(.7, .7, .06, (0, -1, 3.6), C['dark'], seg=18); gr.cyl(.22, .22, .08, (0, -1, 3.62), C['red'], seg=10); gr.curve([(.6, -.5, 3.5), (.75, -.4, 4.4), (.4, -.5, 5.0), (0, -.9, 5.3)], .14, C['gold'], 4); gr.cyl(1.2, .16, 1.5, (0, -1.35, 5.55), mat(C['pink']), (-1.95+PI, 0, 0), 12)
    put(gr, 7.3, 16.5, W_)
    for q, x, y, rz, z in ((poster('PosterBand', ['TONIGHT:', 'THE ZOMBEATS'], 5, 5, 0x3B2A66, C['gold'], art='note'), 7.5, 16.6, W_, 9.4), (poster('PosterPractice', ['PRACTICE MAKES', 'NOISE'], 5.4, 2.6, C['cream'], C['purple']), 7.5, 25, W_, 9.6), (poster('PosterNotes', ['MUSIC!'], 4, 4, 0xFFD9EA, C['purple'], art='note'), -14.4, 8.5, N_, 8)): put(q, x, y, rz, z)
    put(chest(C['pink']), -21.3, 24.4, E_); put(potplant('PotBlue', C['blue'], C['gold']), -14.8, 10.1)
    put(cornervine(62, (C['gold'], C['pink'])), -23.5, 39.5, PI/2); put(cornervine(63), 7.5, 8.5, -PI/2); put(wallvine(4, 5, 6), -23.5, 28.5, E_); put(wallvine(5, 5, 7), 7.5, 31.5, W_); put(wallvine(6, 5, 5), 0.6, 8.5, N_)
    dv = P('DrumVine'); dv.curve([(-5.2, -3.6, .75), (-3, -3.2, .75), (-1.2, -3.7, .75), (.6, -3.3, .75)], .11, C['leafA'], 4, seg=5)
    for k in range(5): dv.leaf((-4.8+k*1.1, -3.45, .8), .4, C['leafB'], k*2.2, .5)
    flower(dv, (-3, -3.3, 1.1), .45, C['pink'], True); put(dv, 1.4, 34.6)
    lamp('music', 1, -16, 17); lamp('music', 2, 0, 17); lamp('music', 3, -14, 32); lamp('music', 4, 0, 31, 1100, (1, .8, .95))
    for i, (x, y) in enumerate(((-21, 18), (.6, 11), (5, 16.5), (5.2, 24)), 1): mk('LOOT_music_%d' % i, x, y, 2.5)
    mk('CHEST_music_1', -21.3, 24.4); mk('HIDE_music_1', -20.6, 10.2); mk('SPAWN_Zombie_music_1', -8, 21.5, 0); mk('SPAWN_Zombie_music_2', -10, 34, 0); mk('SPAWN_Teacher_music', -8, 31, 0)

# ================================================================== STORE2
def store2():
    K.coll('F2_store2'); r = random.Random(23)
    sh = P('MetalShelf'); sh_m = C['metal']
    for x in (-3.9, 3.9):
        for y in (-.15, -1.75): sh.box((.18, .18, 7.6), (x, y, 3.8), sh_m, bevel=.02)
    for z in (.4, 2.5, 4.6, 6.7): sh.box((8, 1.8, .14), (0, -.95, z), sh_m, bevel=.02)
    cs = [0xC99A5B, 0xB98545, C['blue'], C['red'], C['yellow'], C['green']]
    fs = []
    for v in range(2):
        q = P('ShelfGoods%d' % v)
        for z in (.47, 2.57, 4.67, 6.77):
            x = -3.6
            while x < 2.8:
                w, h = r.uniform(.8, 1.7), r.uniform(.7, 1.6); k = r.random()
                if x+w > 3.7: break
                if k < .7: q.box((w, 1.4, h), (x+w/2, -.95, z+h/2), r.choice(cs), bevel=.05)
                elif k < .88: q.cyl(.42, .42, 1.1, (x+.45, -.95, z+.55), r.choice(cs), seg=12); q.cyl(.45, .45, .12, (x+.45, -.95, z+1.1), C['white'], seg=12); w = .9
                else:
                    for t in range(3): q.cyl(.38, .38, .38, (x+.4, -1.2, z+.19+t*.4), C['white'], seg=12)
                    w = .8
                x += w+.15
        fs.append(q)
    for x, y, rz, v in ((8.7, 19, E_, 0), (8.7, 27.4, E_, 1), (19.3, 30.4, W_, 0)): put(sh, x, y, rz); put(fs[v], x, y, rz)
    put(closet(C['orange']), 19.3, 16.6, W_)
    cart = P('CleaningCart'); cart.box((1.7, 3.2, .2), (0, 0, .5), C['yellow']); cart.box((1.7, 3.2, .2), (0, 0, 2.4), C['yellow'])
    for x in (-.7, .7):
        for y in (-1.45, 1.45): cart.box((.14, .14, 2.3), (x, y, 1.45), C['dark'], bevel=0); cart.cyl(.25, .25, .16, (x, y, .25), C['dark'], (0, PI/2, 0), 10)
    for y, c in ((-1, C['blue']), (-.4, C['pink']), (.2, C['green'])): cart.cyl(.22, .22, .7, (.2, y, 2.85), c, seg=10); cart.box((.35, .14, .16), (.2, y, 3.28), C['white'], bevel=.02)
    cart.box((1.3, 1.5, 1.3), (0, .6, 1.25), C['blue'], bevel=.1); cart.cyl(.4, .4, .4, (0, 1.1, 2.7), C['white'], seg=12); put(cart, 18.3, 21.3)
    mp = P('MopBucket'); mp.cyl(.7, .95, 1.4, (0, 0, .7), C['blue'], seg=16); mp.cyl(.85, .85, .04, (0, 0, 1.39), 0x9ADCF5, seg=16); mp.cyl(.09, .09, 5.4, (.2, .1, 3.3), C['woodL'], (.06, .12, 0), 8)
    for k in range(6): mp.box((.2, .2, .7), (.02+math.cos(k)*.25, math.sin(k)*.25, 1.2), C['white'], bevel=.04)
    put(mp, 10.1, 33.4)
    big = P('HideBox'); big.box((4.2, 3.4, 3.2), (0, 0, 1.6), 0xC99A5B, bevel=.04); big.box((.6, 3.42, .02), (0, 0, 3.2), 0xE8C88F, bevel=0); big.text('NOT A', .6, (0, -1.73, 1.45), C['dark']); big.text('HIDING SPOT', .6, (0, -1.73, .75), C['dark'], width=3.6)
    for x in (-.6, .6): big.cyl(.3, .3, .03, (x, -1.71, 2.4), C['dark'], (PI/2, 0, 0), 14); big.sphere(.13, (x, -1.72, 2.42), mat(C['white'], emit=.6), (1, .3, 1), seg=8)
    put(big, 11.2, 37.2); a, b, c = crate('CrateA', 2.4, 0xC99A5B, 'GLITTER'), crate('CrateB', 2, 0xB98545, 'LOST SOCKS'), crate('CrateC', 1.6, 0xD8AE6E, 'BRAINS?')
    put(a, 17.9, 37.8, .1); put(a, 15.1, 37.9, -.05); put(b, 17.9, 37.8, -.2, 1.94); put(c, 15.1, 37.9, .15, 1.94)
    ml = P('GymMats')
    for k, cc in enumerate((C['blue'], C['red'], C['blue'], C['green'])): ml.box((.36, 3, 4), (-.2-.38*k, 0, 2), cc, bevel=.06)
    put(ml, 10.45, 11.6, 0); ld = P('Ladder')
    for y in (-.8, .8): ld.box((.2, .2, 8.4), (0, y, 4.15), C['yellow'], (0, -.12, 0), .03)
    for k in range(7): ld.box((.16, 1.5, .16), (.42-k*.13, 0, .7+k*1.1), C['yellow'], (0, -.12, 0), .02)
    put(ld, 18.5, 11.6, PI, .04); fb = P('FuseBox'); fb.box((2, .4, 2.6), (0, -.2, 0), C['metal']); fb.box((1.6, .1, 2.1), (0, -.43, 0), 0xB6C0CB, bevel=.03); fb.box((.8, .06, .8), (0, -.49, .3), C['yellow'], bevel=.02); fb.text('ZAP!', .36, (0, -.54, .3), C['dark']); put(fb, 8.5, 33.3, E_, 6)
    put(poster('PosterStore', ['JANITOR SAYS:', 'MOP. DONT CHOMP.'], 5, 2.6, C['yellow'], C['dark']), 19.5, 22.4, W_, 8.6)
    put(chest(C['green']), 18.2, 24.75, W_); put(cornervine(64), 19.5, 39.5, 0); put(wallvine(7, 4, 5), 8.5, 23, E_); put(wallvine(8, 4, 6), 19.5, 30.4, W_)
    lamp('store2', 1, 14, 16, 900); lamp('store2', 2, 14, 31, 900)
    for i, (x, y) in enumerate(((11, 19), (11, 27.4), (17, 30), (15.1, 36.4)), 1): mk('LOOT_store2_%d' % i, x, y, 2.5)
    mk('CHEST_store2_1', 18.2, 24.75); mk('HIDE_store2_1', 11.2, 37.2); mk('HIDE_store2_2', 17.9, 16.6); mk('SPAWN_Zombie_store2_1', 14, 28, 0)

# ================================================================== WC2
def wc2():
    K.coll('F2_wc2'); cy, wh, dk = 0x4DB6C6, mat(0xFAFCFC, .2), 0x2B7F92
    st = P('WCStall'); st.box((.25, 5, 6.2), (-2.3, -2.5, 3.9), cy)          # partition on the west side of each stall (local)
    for y in (-.4, -4.7): st.box((.3, .3, .9), (-2.3, y, .45), C['metal'], bevel=.02)
    st.box((.7, .25, 6.2), (-1.85, -4.95, 3.9), dk); st.box((.7, .25, 6.2), (1.85, -4.95, 3.9), dk); st.box((4.6, .3, .35), (0, -4.95, 7.1), dk)
    end = P('WCStallEnd'); end.box((.25, 5, 6.2), (0, -2.5, 3.9), cy)
    for y in (-.4, -4.7): end.box((.3, .3, .9), (0, y, .45), C['metal'], bevel=.02)
    tl = P('Toilet'); tl.box((1.9, .9, 1.7), (0, -.5, 2.5), wh, bevel=.12); tl.box((2, 1, .2), (0, -.5, 3.42), wh); tl.cyl(.6, .75, 1.4, (0, -1.6, .7), wh, seg=16); tl.cyl(.85, 1.0, .5, (0, -1.75, 1.5), wh, seg=20); tl.cyl(1.02, 1.02, .14, (0, -1.75, 1.8), C['yellow'], seg=20); tl.cyl(.68, .68, .16, (0, -1.75, 1.81), 0x7FD0E8, seg=18); tl.box((.5, .12, .16), (-.5, -1, 2.95), C['metal'], bevel=.02); tl.box((.6, 1.3, 1.0), (0, -.8, 1.2), wh, bevel=.1)
    rl = P('PaperHolder'); rl.cyl(.32, .32, .5, (.35, 0, 0), C['white'], (0, PI/2, 0), 12); rl.box((.14, .8, .2), (.07, 0, .35), C['metal'], bevel=.02)
    door = P('StallDoor'); door.box((2.9, .18, 5.6), (1.45, 0, 3.9), dk); door.box((.2, .3, .5), (2.6, -.1, 3.6), C['gold'], bevel=.03)
    y0 = 17.2; tags = ['OCCUPIED', 'YES, STILL', None, 'NOPE', None]
    for i in range(5):
        y = y0+i*4.6; put(st, 35.3, y, W_); put(tl, 35.3, y, W_); put(rl, 35.3-2.2, y+2.18, -PI/2, 2.6)
        # W_ : local x -> -y world ; hinge is on the north side
        if tags[i]:
            put(door, 30.35, y+1.48, W_); q = P('StallTag%d' % i); q.sign(tags[i], 1.9, .55, (0, -.14, 0), C['yellow'], C['dark']); put(q, 30.35, y, W_, 5)
        else: put(door, 30.5, y+1.5, -.12)
    put(end, 35.3, y0-2.42, W_)
    tp = P('ToiletPlant'); snapper(tp, 0, 0, 1.7, 2.1, .85)
    for a in range(5): tp.leaf((0, 0, 1.9), .5, C['leafA'], a*1.26, .1)
    put(tp, 33.55, y0+2*4.6, W_)
    # sinks with mirror on the west wall
    sk = P('WashStand'); sk.box((9, 2.2, .35), (0, -1.1, 3), 0xE4ECEF); sk.box((8.8, .4, 2.2), (0, -.3, 1.8), cy)
    for x in (-4.2, 4.2): sk.box((.4, 2, 2.9), (x, -1.05, 1.45), dk)
    for x in (-2.9, 0, 2.9): sk.cyl(.95, .95, .1, (x, -1.2, 3.2), wh, seg=20); sk.cyl(.75, .75, .12, (x, -1.2, 3.21), 0xA9C3CB, seg=20); sk.curve([(x, -.25, 3.1), (x, -.25, 3.9), (x, -.6, 4.1), (x, -.85, 3.8)], .1, C['metal'], 3); sk.cyl(.2, .2, .5, (x+1.2, -.4, 3.42), C['pink'], seg=10)
    put(sk, 20.7, 21, E_); put(sk, 20.7, 31.5, E_); mi = P('Mirror'); mi.box((8.6, .15, 3.2), (0, -.08, 0), dk); mi.box((8.2, .06, 2.8), (0, -.17, 0), mat(0xBFE3EE, .05, .9), bevel=0)
    put(mi, 20.5, 21, E_, 6.2); put(mi, 20.5, 31.5, E_, 6.2); lp = P('MirrorText'); lp.text('YOU LOOK GREEN TODAY', .62, (0, -.22, 0), C['leafC']); put(lp, 20.5, 21, E_, 6.8)
    dr = P('HandDryer'); dr.box((1.5, .9, 1.4), (0, -.45, 0), 0xDDE3E8, bevel=.15); dr.cyl(.2, .2, .4, (0, -.6, -.8), C['metal'], seg=10); dr.sphere(.15, (0, -.92, .1), C['red'], seg=8); put(dr, 20.5, 14.6, E_, 4.5)
    bn = P('TrashBin'); bn.cyl(.75, .95, 2.2, (0, 0, 1.1), C['green'], seg=16); bn.cyl(1, 1, .25, (0, 0, 2.25), C['dark'], seg=16)
    for a in range(4): bn.sphere(.28, (math.cos(a*1.6)*.4, math.sin(a*1.6)*.4, 2.45), C['white'], seg=6)
    put(bn, 21.9, 12); wt = P('WetFloor')
    for s in (-1, 1): wt.box((1.7, .12, 2.6), (0, s*.42, 1.25), C['yellow'], (s*.3, 0, 0), .04)
    wt.text('SLIPPERY', .34, (0, -.6, 1.35), C['dark'], (PI/2-.3, 0, 0), width=1.4); wt.text('SLIME!', .4, (0, -.75, .85), C['red'], (PI/2-.3, 0, 0), width=1.4); put(wt, 22.6, 26.25, E_)
    pu = P('Puddle')
    for x, y, a in ((0, 0, 1.7), (1.3, .6, 1.1), (-1.2, .8, 1.0), (.4, -1.2, .9)): pu.cyl(a, a, .05, (x, y, .025+.004*a), mat(0x7CD64A, .1, emit=.15), seg=20)
    put(pu, 25.0, 27.6); du = P('RubberDuck'); du.sphere(.55, (0, 0, .42), C['gold'], (1, 1.2, .75), seg=12); du.sphere(.36, (0, -.35, 1.0), C['gold'], seg=10); du.box((.28, .3, .12), (0, -.76, .95), C['orange'], bevel=.03)
    for x in (-.16, .16): du.sphere(.07, (x, -.64, 1.12), C['dark'], seg=6)
    put(du, 24.6, 28.3, .9, .05)
    cub = cupboard('PaperCupboard', 4.4, 3.4, 1.7, 0xE4ECEF, 2, cy, None)
    for k in range(5): cub.cyl(.38, .38, .5, (-1.4+k*.7, -.8, 3.37), C['white'], seg=12)
    for k in range(4): cub.cyl(.38, .38, .5, (-1.05+k*.7, -.8, 3.87), C['white'], seg=12)
    put(cub, 23.3, 39.3, 0); put(poster('PosterWash', ['WASH YOUR', 'LEAVES'], 3.6, 4.2, 0xBFE8FF, C['leafC'], art='flower'), 33.6, 8.5, N_, 6.6)
    put(potplant('PotPink', C['pink']), 34, 10.2)
    put(wallvine(9, 5, 5), 20.5, 26.2, E_); put(wallvine(10, 5, 5), 35.5, 27, W_); put(cornervine(66), 20.5, 8.5, PI)
    lamp('wc2', 1, 26.5, 16, 900, (.9, .97, 1)); lamp('wc2', 2, 26.5, 32, 900, (.9, .97, 1))
    mk('LOOT_wc2_1', 23.3, 36.8, 2.5); mk('LOOT_wc2_2', 21.9, 12, 2.5); mk('LOOT_wc2_3', 32.5, y0+4*4.6, 2)
    mk('HIDE_wc2_1', 32.5, y0+4*4.6); mk('SPAWN_Zombie_wc2_1', 27, 34, 0); mk('SPAWN_Zombie_wc2_2', 32.3, y0+4.6, 0)

# ================================================================== LIBRARY
def library():
    K.coll('F2_library'); r = random.Random(24)
    w = [bookshelf('BookWall%d' % v, 8, 8.6, 70+v) for v in range(3)]; m = [bookshelf('BookIsland%d' % v, 6, 7.6, 80+v, True) for v in range(4)]
    # wall shelves
    for i, (x, y, rz) in enumerate(((-53.65, -8.7, 0), (-45.52, -8.7, 0), (-30, -8.7, 0), (-21.8, -8.7, 0), (-59.3, -16.4, E_), (-59.3, -24.4, E_), (-59.3, -32.4, E_), (-16.7, -14.6, W_))): put(w[i % 3], x, y, rz)
    # shelf with the secret lever book, next to the hidden opening (W_: local -x = world +y)
    lv = bookshelf('BookWallLever', 8, 8.6, 77, gap=(2, -2.6, -1.5)); put(lv, -16.7, -33.4, W_)
    lb = P('LeverBook'); mg = mat(0xFF4FB8, .3, emit=1.0); lb.box((.6, 1.15, 1.35), (0, -.575, .675), mg, bevel=.05); lb.box((.64, .06, .16), (0, -1.15, 1.05), mat(C['gold'], emit=1.5), bevel=0); lb.text('PULL', .36, (0, -1.17, .5), C['dark'], (PI/2, PI/2, 0), width=.9)
    zl = .3+2*(8.6-.35)/5
    put(lb, -17.15, -33.4+2.05, W_, zl, name='LEVER_Book'); K.light((-19.5, -31, Z+5), 90, (1, .4, .85), .5, 'LIGHT_library_lever')
    # maze of free-standing shelves
    for i, (x, y, rz) in enumerate(((-50.4, -17, 0), (-44.4, -17, 0), (-54.8, -24.5, 0), (-48.8, -24.5, 0), (-39.6, -25, PI/2), (-50.4, -32.2, 0), (-44.4, -32.2, 0))): put(m[i % 4], x, y, rz)
    for i, (t, x, y, rz) in enumerate((('MONSTERS A-Z', -47.4, -17, 0), ('SPOOKY MATHS', -51.8, -24.5, 0), ('COOKING WITH VINES', -47.4, -32.2, 0), ('SHHH!', -39.6, -25, PI/2))):
        q = P('ShelfSign%d' % i); q.box((5.6, .3, 1.2), (0, 0, .6), C['wood']); 
        for s, ro in ((-1, (PI/2, 0, 0)), (1, (PI/2, 0, PI))): q.box((5.2, .06, .9), (0, s*.17, .6), C['green'], bevel=0); q.text(t, .7, (0, s*.22, .6), C['white'], ro, width=4.8)
        put(q, x, y, rz, 7.72)
    # stand with ingredient 3 deep in the maze
    st = P('BookPlinth'); st.box((1.8, 1.8, .4), (0, 0, .2), C['purple']); st.box((1.3, 1.3, 1.8), (0, 0, 1.2), C['cream']); st.box((1.8, 1.8, .3), (0, 0, 2.2), C['purple']); put(st, -56.7, -22.3); put(ingredient(3), -56.7, -22.3, E_, 2.35, name='KEY_Ingredient_3'); K.light((-54.5, -20.7, Z+5), 80, (1, .5, .85), .5, 'LIGHT_library_key')
    # reading tables
    rug = P('LibraryRug'); rug.box((12, 16.6, .05), (0, 0, .025), 0x8C2F3A, bevel=0); rug.box((11, 15.6, .06), (0, 0, .035), 0xC9574A, bevel=0); rug.box((10.4, 15, .07), (0, 0, .045), 0x8C2F3A, bevel=0); put(rug, -30, -28.6)
    tb = P('ReadingTable'); tb.box((7.4, 3.4, .3), (0, 0, 2.75), C['wood'], bevel=.08); tb.box((6.8, 2.8, .3), (0, 0, 2.5), C['woodD'], bevel=.02)
    for x in (-3.3, 3.3):
        for y in (-1.3, 1.3): tb.box((.36, .36, 2.6), (x, y, 1.3), C['woodD'])
    la = P('GreenLamp'); la.cyl(.45, .35, .15, (0, 0, .08), C['gold'], seg=14); la.cyl(.08, .08, 1.2, (0, 0, .7), C['gold'], seg=8); la.cyl(.95, .3, .7, (0, 0, 1.5), mat(0x6BEFA0, .3, emit=2.2), seg=16); la.cyl(.12, .12, .2, (0, 0, 1.93), C['gold'], seg=8)
    ob = P('OpenBook')
    for s in (-1, 1):
        ob.box((.8, 1.05, .08), (s*.4, 0, .07), C['blue'], (0, -s*.06, 0), .01); ob.box((.72, .96, .1), (s*.38, 0, .14), C['white'], (0, -s*.12, 0), .01)
        for k in range(4): ob.box((.5, .05, .02), (s*.4, .3-k*.18, .2+.03), 0x888888, (0, -s*.12, 0), 0)
    chs = [chair(C['green']), chair(C['red'])]; bp = [bookpile(1, 4), bookpile(2, 3), bookpile(3, 6)]
    for i, y in enumerate((-23.6, -33.6)):
        put(tb, -30, y); put(la, -32.2, y, 0, 2.9); put(la, -27.8, y, 0, 2.9); put(ob, -30.6, y-.8, .1, 2.9); put(bp[i], -29.8, y+.7, .3, 2.9); K.light((-30, y, Z+5.6), 60, (.5, 1, .65), .4, 'LIGHT_library_table%d' % (i+1))
        for k, x in enumerate((-31.9, -28.1)): put(chs[(k+i) % 2], x, y-2.0, PI); put(chs[(k+i+1) % 2], x, y+2.0, 0)
    # librarian desk
    dk = P('LibrarianDesk'); dk.box((7, 2.2, 2.9), (0, 0, 1.45), C['wood'], bevel=.1); dk.box((7.4, 2.5, .3), (0, 0, 3.05), C['woodD']); dk.sign('NO EATING THE READERS', 6, 1.0, (0, -1.13, 1.7), C['cream'], C['red']); dk.cyl(.35, .3, .2, (2.6, -.6, 3.3), C['gold'], seg=12); dk.sphere(.28, (2.6, -.6, 3.4), C['gold'], seg=8); put(dk, -27.6, -15.6); put(la, -30.3, -15.4, 0, 3.2); put(bp[2], -26.6, -15.3, .2, 3.2)
    # globe, beanbags, cart, chest
    gl = P('Globe'); gl.cyl(.9, .7, .25, (0, 0, .12), C['woodD'], seg=14); gl.cyl(.12, .12, 1.3, (0, 0, .85), C['gold'], seg=8); gl.sphere(1.1, (0, 0, 2.45), 0x3FA0D8, seg=18)
    for a, z, s in ((0, .3, .5), (1.6, -.2, .6), (3, .4, .45), (4.4, 0, .6), (5.4, -.5, .35)): c = math.sqrt(1-(z/1.1)**2); gl.sphere(s, (math.cos(a)*c*.86, math.sin(a)*c*.86, 2.45+z), C['green'], (.6, .6, .9), seg=8)
    put(gl, -36.2, -37.2); bb = [P('Beanbag%d' % k) for k in range(2)]
    for q, c in zip(bb, (C['orange'], C['blue'])): q.sphere(1.7, (0, 0, .85), c, (1, 1, .5), seg=16); q.sphere(1.1, (0, .7, 1.5), c, (1.1, .6, .8), seg=14)
    put(bb[0], -20.6, -37.3, .5); put(bb[1], -24.6, -37.4, -.3)
    ct = P('BookCart'); ct.box((3.4, 1.5, .15), (0, 0, .6), C['red']); ct.box((3.4, 1.5, .15), (0, 0, 2.1), C['red'])
    for x in (-1.7, 1.7): ct.box((.15, 1.5, 3), (x, 0, 1.9), C['red']); [ct.cyl(.25, .25, .15, (x*.9, y, .25), C['dark'], (PI/2, 0, 0), 10) for y in (-.6, .6)]; ct.box((.12, .12, .3), (x*.9, 0, .45), C['dark'], bevel=0)
    fillbooks(ct, r, -1.55, 1.55, .5, 1, .68, 1.3, -1); fillbooks(ct, r, -1.55, 1.55, .5, 1, 2.18, 1.3, -1); put(ct, -54.5, -37.9, .0)
    put(chest(C['blue']), -46.5, -37.9, .1)
    fo = P('BookFort'); rr = random.Random(5)   # hiding spot built of giant books
    fo.box((.5, 3, 3.4), (-1.9, 0, 1.7), C['red']); fo.box((.5, 3, 3.4), (1.9, 0, 1.7), C['blue']); fo.box((4.9, 3.3, .5), (0, 0, 3.65), C['yellow'], (0, 0, .05)); fo.box((3.3, .3, 3.3), (0, 1.3, 1.65), C['purple']); fo.box((4.7, 3.1, .3), (.02, -.06, 3.65), C['white'], (0, 0, .05)); fo.text('BOOK FORT', .42, (0, -1.7, 3.65), C['dark'], (PI/2, 0, .05), width=3)
    put(fo, -40.5, -37.2)
    for k in range(17):    # loose books, all in open areas
        x, y = [(-52, -20.5), (-46.3, -21.2), (-42.8, -28.5), (-49, -28.6), (-55.4, -28.1), (-36.4, -18.5), (-35.6, -29.2), (-24.3, -20.4), (-22.5, -27.6), (-24.4, -32.2), (-34.6, -14.6), (-46, -12.6), (-52.7, -13), (-55.6, -34.4), (-41, -34.7), (-21.8, -23), (-36.5, -23)][k]
        if k < 4: q = P('LooseBook%d' % k); q.box((1.5, 1.05, .3), (0, 0, .15), BOOKS[k], bevel=.04); q.box((1.42, 1.02, .2), (.05, -.04, .15), C['white'], bevel=0); bb.append(q)
        put(bb[2+k % 4], x, y, r.uniform(0, 6)) if k % 5 != 4 else put(ob, x, y, r.uniform(0, 6))
    put(bookpile(4, 5), -20, -18.9, .4); put(bookpile(5, 7), -37.3, -35, 1)
    put(poster('PosterQuiet', ['QUIET! THE BOOKS', 'ARE SLEEPING'], 7, 2.4, C['cream'], C['purple']), -38, -8.5, 0, 12); put(cornervine(67, (0x7FD0FF, C['gold'])), -59.5, -39.5, PI)
    put(wallvine(11, 6, 5), -59.5, -20.5, E_); put(wallvine(12, 6, 6), -25.9, -8.5, 0); put(wallvine(13, 5, 5.5), -16.5, -31.5, W_); put(wallvine(14, 5, 5.5), -49.6, -8.5, 0)
    sv = P('ShelfVine')
    for k, x in enumerate((-2.2, -.6, 1, 2.3)):
        L = (3, 4.4, 2.4, 3.6)[k]; sv.curve([(x, 0, .12), (x+.1, -1.2, .15), (x+.2, -1.42, -.5), (x, -1.42, -L)], .1, C['leafA'], 4, seg=5, r_end=.05)
        for j in range(4): sv.leaf((x+.1, -1.45, -.3-j*L/4.2), .4, C['leafB' if j % 2 else 'leafA'], (.2 if j % 2 else PI-.2)*1., -.2)
        flower(sv, (x, -1.55, -L), .42, (C['pink'], 0x7FD0FF)[k % 2])
    put(sv, -44.4, -17, 0, 7.75); put(sv, -50.4, -32.2, PI, 7.75)
    for i, (x, y) in enumerate(((-52, -13), (-38, -30.5), (-28, -13), (-52, -27.8), (-30, -28.6)), 1): lamp('library', i, x, y, 1000, (1, .86, .65))
    lamp('library', 6, -44, -36.5, 900, (1, .86, .65)); lamp('library', 7, -21.5, -24, 800, (.95, .75, 1))
    for i, (x, y) in enumerate(((-45.7, -11), (-57, -30), (-54.5, -36.6), (-27.6, -13.8), (-21.8, -11), (-37.3, -34)), 1): mk('LOOT_library_%d' % i, x, y, 2.5)
    mk('CHEST_library_1', -46.5, -37.9); mk('HIDE_library_1', -40.5, -37.2); mk('HIDE_library_2', -30, -28.6)
    for i, (x, y) in enumerate(((-47, -28.4), (-43, -21), (-36.3, -20), (-23, -34)), 1): mk('SPAWN_Zombie_library_%d' % i, x, y, 0)
    mk('SPAWN_Teacher_library', -27.6, -12.6, 0)

# ================================================================== COMPUTER
def computer():
    K.coll('F2_computer'); r = random.Random(25); dkc = 0x1B1F2A
    d = P('PCDesk'); d.box((4.9, 2.6, .25), (0, 0, 2.7), 0xEDEFF4); 
    for x in (-2.3, 2.3): d.box((.2, 2.4, 2.6), (x, 0, 1.3), C['blue'])
    d.box((4.5, .15, 1.4), (0, 1.1, 1.85), C['blue'], bevel=.02); d.box((1.0, 2, 2.0), (1.6, .1, 1.05), dkc, bevel=.06); d.box((.6, .06, .1), (1.6, -.93, 1.7), mat(0x4FC9FF, emit=2), bevel=0); d.cyl(.2, .2, .06, (1.6, -.93, 1.25), mat(0x7DFF5A, emit=2), (PI/2, 0, 0), 10)
    d.box((1.9, .7, .12), (-.3, -.75, 2.88), 0x343B4C, bevel=.03)
    for j in range(3): d.box((1.7, .14, .05), (-.3, -.95+j*.2, 2.96), 0xC8D0DC, bevel=0)
    d.box((.36, .55, .16), (1.1, -.75, 2.9), C['white'], bevel=.05); d.box((1.0, .6, .1), (-.3, .45, 2.87), dkc, bevel=.02); d.box((.25, .2, .8), (-.3, .6, 3.2), dkc, bevel=.02); d.box((2.9, .25, 1.9), (-.3, .45, 4.25), dkc, bevel=.06)
    stk = [P('MonitorSticker%d' % k) for k in range(3)]
    for q, c in zip(stk, (C['pink'], C['gold'], 0x7FD0FF)): flower(q, (.6, 0, .25), .5, c); q.box((1.0, .04, .5), (-.55, 0, -.2), [C['green'], C['purple'], C['orange']][stk.index(q)], (0, .2, 0), .01); q.text(('HI!', 'BOO!', 'YUM')[stk.index(q)], .3, (-.55, -.03, -.2), C['white'], (PI/2, .2, 0))
    oc = [P('OfficeChair_%d' % k) for k in range(2)]
    for q, c in zip(oc, (C['blue'], C['orange'])):
        q.box((1.7, 1.6, .3), (0, 0, 1.7), c, bevel=.08); q.box((1.6, .25, 1.6), (0, .85, 2.9), c, (-.08, 0, 0), .08); q.box((.3, .2, .9), (0, .8, 2.0), C['dark'], bevel=.02); q.cyl(.12, .12, 1.3, (0, 0, .95), C['metal'], seg=8)
        for a in range(5): a = a*1.2566; q.box((.9, .16, .14), (math.cos(a)*.42, math.sin(a)*.42, .3), C['dark'], (0, 0, a), .02); q.sphere(.14, (math.cos(a)*.82, math.sin(a)*.82, .14), C['dark'], seg=6)
    txt = [(['FEED ME'], 0x0E3B1A, 0x8CFF5A), (['404', 'BRAIN NOT', 'FOUND'], 0x3B0E2A, 0xFF8AC4), (['GROW!'], 0x0E2A3B, 0x7FE0FF), (['LOADING', '1% ...'], 0x14204A, 0xFFFFFF), ([': )'], 0x3A2C08, 0xFFD23F), (['ERROR:', 'TOO GREEN'], 0x0E3B1A, 0xC8FF7A), (['HELLO', 'LUNCH'], 0x2C1450, 0xE0B0FF), (['WATER', 'ME!'], 0x0E2A3B, 0x5FC8FF),
           (['UPDATE:', '9999 YEARS'], 0x163A7A, 0xFFFFFF), (['WIFI =', 'WILD FERN'], 0x0E3B1A, 0x8CFF5A), (['PLEASE', 'BLINK'], 0x4A1414, 0xFFC0A0), (['zZz'], 0x1A1A3A, 0xA8B8FF)]
    i = 0; mug = P('DeskMug'); mug.cyl(.22, .22, .45, (0, 0, .22), C['red'], seg=10); can = P('SodaCan'); can.cyl(.18, .18, .55, (0, 0, .28), C['green'], seg=10); can.box((.2, .38, .16), (0, 0, .28), C['yellow'], bevel=0)
    for y in (-17.4, -25.9, -34.4):
        for x in (3.3, 8.25, 19.75, 24.7):
            put(d, x, y); t, bg, fg = txt[i]; q = P('Screen%02d' % i); q.box((2.6, .05, 1.6), (0, 0, 0), mat(bg, .3, emit=.6), bevel=0)
            for k, l in enumerate(t): q.text(l, 1.35/len(t)*(.75 if len(t) > 1 else .55), (0, -.04, .72-1.44*(k+.5)/len(t)), mat(fg, emit=2.5), width=2.35)
            put(q, x-.3, y+.31, 0, 4.25)
            put(stk[i % 3], x-.3, y+.62, N_, 4.25)
            put(oc[i % 2], x-.2+r.uniform(-.2, .2), y-1.95+r.uniform(-.1, 0), PI+r.uniform(-.25, .25)); put(mug if i % 2 else can, x-2, y-.5, i, 2.83); i += 1
    # north (corridor) wall: servers, big screen, printer
    sv = P('ServerRack'); sv.box((2.6, 2, 7.6), (0, -1, 3.8), dkc, bevel=.08)
    for k in range(9): sv.box((2.2, .1, .55), (0, -2.03, .9+k*.72), 0x343B4C, bevel=.02); [sv.sphere(.08, (-.8+j*.28, -2.1, .9+k*.72), mat([0x7DFF5A, 0x4FC9FF, 0xFF6FAE, 0xFFD23F][(k*3+j) % 4], emit=3), seg=6) for j in range(4)]; sv.box((.7, .04, .1), (.6, -2.1, .9+k*.72), C['metal'], bevel=0)
    put(sv, 2.2, -8.7); put(sv, 4.95, -8.7); put(closet(C['blue']), 8.2, -8.7)
    bs = P('BigScreen'); bs.box((8, .3, 4.8), (0, -.15, 0), dkc, bevel=.08); bs.box((7.5, .06, 4.3), (0, -.31, 0), mat(0x123A5C, .3, emit=.7), bevel=0)
    for k, (l, c) in enumerate((('TODAY:', 0xFFD23F), ('COPY + PASTE', 0xFFFFFF), ('YOUR HOMEWORK', 0xFFFFFF), ('(THE VINES DID)', 0x8CFF5A))): bs.text(l, .8, (0, -.36, 1.5-k*1.0), mat(c, emit=2), width=6.6)
    put(bs, 22.7, -8.5, 0, 7.6); pt = cupboard('PrinterTable', 5, 2.6, 2.2, 0xEDEFF4, 2, C['blue']); pt.box((2.6, 1.7, 1.2), (-.7, -1.1, 3.3), 0xD5DAE2, bevel=.1); pt.box((1.8, .3, .1), (-.7, -2.0, 3.25), dkc, bevel=0); pt.box((1.4, .9, .06), (-.7, -2.2, 3.12), C['white'], bevel=0); pt.box((.6, .5, .1), (.2, -1.3, 3.95), mat(0x7DFF5A, emit=1.5), bevel=.02)
    for k in range(5): pt.box((1.1, 1.4, .1), (1.6, -1.1, 2.77+k*.11), C['white'], (0, 0, .1*k-.2), 0)
    put(pt, 22.7, -8.7); hs = P('PrinterSign'); hs.sign('PAPER JAM (YUM)', 2.8, .5, (0, 0, 0), C['yellow'], C['dark']); put(hs, 22.0, -10.62, 0, 1.6)
    # helper robot in the middle aisle at the south wall
    rb = P('CableRobot'); rb.box((2.2, 1.7, 1.5), (0, 0, 1.25), C['orange'], bevel=.15); rb.box((1.8, 1.4, 1.1), (0, 0, 2.7), 0xD5DAE2, bevel=.15); rb.box((1.5, .1, .7), (0, -.72, 2.7), dkc, bevel=.05); rb.cyl(.25, .25, .3, (0, 0, 2.1), C['dark'], seg=10)
    for x in (-.35, .35): rb.sphere(.17, (x, -.78, 2.75), mat(0x7FE0FF, emit=3), (1, .4, 1), seg=8); rb.cyl(.45, .45, .4, (x*2.6, 0, .45), C['dark'], (0, PI/2, 0), 14); rb.tube([(x*3.3, 0, 1.6), (x*4.4, -.3, 1.1), (x*4.3, -.9, 1.0)], .16, C['metal'])
    rb.text('I M HELPING', .3, (0, -.88, 1.3), C['white'], width=1.8); put(rb, 14, -37.6, PI)
    vc = P('CableVine'); vc.curve([(-2.6, 0, .1), (-1, .5, .1), (.6, -.3, .1), (2.4, .4, .1)], .12, C['leafA'], 4, seg=5); vc.curve([(-2.6, .5, .08), (-.8, -.2, .08), (.8, .4, .08), (2.4, -.2, .08)], .08, C['blue'], 4, seg=5)
    for k in range(6): vc.leaf((-2.2+k*.85, .1, .12), .38, C['leafB'], k*2.3, .4)
    flower(vc, (0, .1, .4), .42, C['pink'], True); put(vc, 14, -21.6, .3); put(vc, 14.4, -31, 2.2)
    dv = P('DeskVine')
    for x in (-1.6, .2, 1.7): dv.curve([(x, .9, .1), (x+.2, -.6, .1), (x+.1, -1.42, .05), (x, -1.45, -1.5)], .09, C['leafA'], 4, seg=5); [dv.leaf((x+.1, -1.5, -.2-j*.45), .3, C['leafB'], j*PI+.1, -.2) for j in range(3)]; flower(dv, (x, -1.55, -1.5), .32, C['gold'])
    put(dv, 24.7, -25.9, PI, 2.83)
    put(poster('PosterMouse', ['DO NOT FEED', 'THE MOUSE'], 5.4, 2.8, C['yellow'], C['dark']), .5, -21.6, E_, 9); put(poster('PosterCtrl', ['CTRL + ALT', '+ RUN!'], 5.4, 2.8, C['purple'], C['white']), 27.5, -21.6, W_, 9); put(poster('PosterPass', ['PASSWORD:', '1234 (SECRET)'], 5.4, 2.8, C['cream'], C['blue']), .5, -31, E_, 9)
    put(wallvine(15, 5, 6), 27.5, -31, W_); put(wallvine(16, 5, 5), .5, -14, E_); put(cornervine(68), 27.5, -39.5, -PI/2); put(cornervine(69), 27.5, -8.5, 0)
    lamp('computer', 1, 7, -16, 1000, (.88, .94, 1)); lamp('computer', 2, 21, -16, 1000, (.88, .94, 1)); lamp('computer', 3, 7, -31, 1000, (.88, .94, 1)); lamp('computer', 4, 21, -31, 1000, (.88, .94, 1))
    for i, (x, y) in enumerate(((3.6, -11.5), (22.7, -11.5), (14, -35.6), (4.9, -20)), 1): mk('LOOT_computer_%d' % i, x, y, 2.5)
    mk('HIDE_computer_1', 8.2, -10.2); mk('SPAWN_Zombie_computer_1', 14, -19, 0); mk('SPAWN_Zombie_computer_2', 14, -29, 0); mk('SPAWN_Zombie_computer_3', 22, -29.8, 0)

# ================================================================== CLASS 2A
def class2a():
    K.coll('F2_class2a'); r = random.Random(26)
    bd = P('Chalkboard'); bd.box((13, .25, 5.6), (0, -.12, 0), C['wood']); bd.box((12.4, .1, 5), (0, -.25, 0), 0x1F6B45, bevel=.02); bd.box((12.4, .6, .2), (0, -.5, -2.75), C['wood'])
    bd.text('TODAY: RUN!', 1.3, (-1.2, -.33, 1.5), C['white'], width=8.5); bd.text('2 ZOMBIES + 2 ZOMBIES', .8, (-1.2, -.33, .1), 0xFFE08A, width=9); bd.text('= TOO MANY', .95, (-1.2, -.33, -1.2), 0xFFB3D1, width=8); flower(bd, (4.7, -.35, .7), .8, C['pink']); bd.box((.12, .04, 2), (4.7, -.31, -1), C['white'], bevel=0)
    for k, c in enumerate((C['white'], C['yellow'], C['pink'])): bd.box((.5, .14, .14), (-3+k*.8, -.55, -2.58), c, bevel=.03)
    bd.box((1, .35, .3), (2, -.5, -2.5), C['blue']); put(bd, 59.5, -24, W_, 6.4)
    td = P('TeacherDesk'); td.box((6.4, 2.6, .3), (0, 0, 2.9), C['wood'], bevel=.08); td.box((1.7, 2.3, 2.75), (2.1, 0, 1.4), C['woodD']); td.box((.35, 2.3, 2.75), (-2.8, 0, 1.4), C['woodD']); td.box((3.8, .2, 1.8), (-.7, -1, 1.85), C['woodD'], bevel=.02)
    td.sphere(.4, (1.9, -.5, 3.42), C['red'], (1, 1, .92), seg=12); td.leaf((1.9, -.5, 3.75), .18, C['leafB'], .5, .7)
    for k in range(4): td.box((1.4, 1.0, .16), (-1.8, 0, 3.14+k*.17), BOOKS[k], (0, 0, .15*k), .02)
    td.sign('MR. GREEN', 2.2, .5, (0, -1.1, 3.3), C['cream'], C['green']); put(td, 55.2, -24, W_)
    ch = [chair(c) for c in (C['blue'], C['red'], C['yellow'], C['green'])]
    dk = P('PupilDesk'); dk.box((3.8, 2, .22), (0, 0, 2.6), 0xE8C07A, bevel=.06); dk.box((3.5, 1.7, .5), (0, 0, 2.3), 0xC79A54, bevel=.03)
    for x in (-1.65, 1.65):
        for y in (-.8, .8): dk.box((.2, .2, 2.2), (x, y, 1.1), C['metal'], bevel=.02)
    tops = []
    for v in range(3):
        q = P('DeskStuff%d' % v)
        for x in (-1, 1): q.box((.9, 1.1, .05 if v else .16), (x, 0, .03 if v else .08), C['white'] if v else BOOKS[r.randrange(8)], (0, 0, r.uniform(-.3, .3)), 0); q.box((.08, .8, .08), (x+.65, -.1, .04), [C['yellow'], C['red']][v % 2], (0, 0, .3), 0)
        if v == 2: q.cyl(.25, .25, .6, (0, .5, .3), C['blue'], seg=10); [q.box((.07, .07, .7), (-.08+k*.08, .5, .65), BOOKS[k], (0, .1*(k-1), 0), 0) for k in range(3)]
        tops.append(q)
    n = 0
    for x in (33.3, 41.1, 48.9):
        for y in (-17.6, -25.8, -34):
            put(dk, x, y, W_ + PI); put(tops[n % 3], x, y, E_, 2.72)
            for s in (-1, 1): put(ch[r.randrange(4)], x-1.75-(r.random()*.15), y+s*.95, E_+r.uniform(-.05, .05))
            n += 1
    pb = P('PaperBall'); pb.sphere(.28, (0, 0, .28), C['white'], seg=6); pl = P('PaperPlane')
    for q in (-1, 1): pl.box((.42, 1.3, .04), (q*.24, 0, .16), 0xBFE8FF, (0, -q*.35, q*.16), 0)
    pl.box((.05, 1.2, .2), (0, 0, .11), 0x8FD0F5, bevel=0)
    for k, (x, y) in enumerate(((37.1, -13.5), (45.2, -14.5), (37.4, -29.5), (45, -37.3), (52.2, -30.1), (31, -21.5), (40.5, -21.4), (31.5, -38), (52.4, -19.2))): put((pb, pl)[k % 2], x, y, k*1.3)
    bk = P('Backpack'); bk.box((1.3, .8, 1.6), (0, 0, .8), C['red'], bevel=.2); bk.box((.9, .3, .8), (0, -.5, .55), C['yellow'], bevel=.1); put(bk, 33.5, -16.8, .3); put(bk, 41.2, -26.6, 1.2); put(bk, 48.9, -33.2, 2)
    # north (corridor) wall
    cb = P('Cubbies'); cb.box((9, 1.8, .25), (0, -.9, .12), C['blue']); cb.box((9, .15, 5), (0, -.08, 2.5), 0x27567F, bevel=0)
    for k in range(4): cb.box((.2, 1.8, 5), (-4.4+k*2.933, -.9, 2.5), C['blue'])
    for z in (1.7, 3.3, 4.95): cb.box((9, 1.8, .2), (0, -.9, z), C['blue'])
    for i in range(9):
        x, z = -2.93+(i % 3)*2.93, .25+(i//3)*1.6; c = BOOKS[(i*3) % 8]
        if i % 3 == 0: cb.box((1.5, 1.1, 1.0), (x, -.9, z+.53), c, bevel=.18)
        elif i % 3 == 1: cb.box((2.1, 1.3, .8), (x, -.9, z+.43), c, bevel=.05); cb.box((.8, .06, .25), (x, -1.57, z+.45), C['white'], bevel=0)
        else: [cb.box((.34, 1.1, 1.0+.1*(q % 2)), (x-.8+q*.38, -.9, z+.6), BOOKS[(i+q) % 8], bevel=0) for q in range(5)]
    put(cb, 34.2, -8.7); hc = P('HamsterCage'); hc.box((3.2, 1.5, .3), (0, 0, .15), C['pink'], bevel=.06); hc.box((3.1, 1.4, 1.5), (0, 0, 1.0), glass(a=.22), bevel=0); hc.box((3.2, 1.5, .2), (0, 0, 1.8), C['pink'], bevel=.05); hc.cyl(.55, .55, .3, (.8, .1, .95), C['yellow'], (PI/2, 0, 0), 14); hc.cyl(.45, .45, .34, (.8, .1, .95), 0xFFF3C0, (PI/2, 0, 0), 14)
    hc.sphere(.42, (-.6, -.1, .62), 0x93BF66, (1.2, 1, .9), seg=10); [hc.sphere(.1, (-.6+s*.25, -.15, 1.0), C['pink'], seg=6) for s in (-1, 1)]; [hc.sphere(.07, (-.6+s*.15, -.5, .72), C['dark'], seg=6) for s in (-1, 1)]; hc.sign('MR. NIBBLES', 1.9, .36, (0, -.76, .2), C['white'], C['dark']); put(hc, 32.4, -9.65, 0, 5.05)
    gl = P('SmallGlobe'); gl.cyl(.6, .5, .15, (0, 0, .08), C['woodD'], seg=12); gl.cyl(.07, .07, .5, (0, 0, .35), C['gold'], seg=6); gl.sphere(.75, (0, 0, 1.2), 0x3FA0D8, seg=14); [gl.sphere(.35, (math.cos(a)*.55, math.sin(a)*.55, 1.2+.2*math.sin(a*2)), C['green'], (.7, .7, .9), seg=8) for a in (0, 1.7, 3.2, 4.8)]; put(gl, 36.6, -9.6, 0, 5.05)
    put(closet(C['red']), 50.4, -8.7); put(cupboard('ClassCabinet', 5, 7, 2, C['yellow'], 2, C['wood'], 'GLUE + GLITTER', C['purple']), 55.4, -8.7)
    # south-east reading corner and north-east corner plant
    rg = P('ClassRug'); rg.cyl(3.3, 3.3, .06, (0, 0, .03), C['green'], seg=28); rg.cyl(2.6, 2.6, .07, (0, 0, .045), C['yellow'], seg=28); put(rg, 55.6, -35.4)
    cu = P('FloorCushion'); cu.cyl(.95, .95, .5, (0, 0, .25), C['pink'], seg=16); cu2 = P('FloorCushionB'); cu2.cyl(.95, .95, .5, (0, 0, .25), C['blue'], seg=16)
    put(cu, 54, -36.3, 0, .08); put(cu2, 56.4, -37.2, 0, .08); put(cu, 57.4, -34.6, 0, .08); tb = P('TeddyZombie'); g = 0x93BF66; tb.sphere(.6, (0, 0, .6), g, seg=10); tb.sphere(.48, (0, -.05, 1.45), g, seg=10)
    for s in (-1, 1): tb.sphere(.18, (s*.36, 0, 1.85), g, seg=6); tb.sphere(.22, (s*.6, -.2, .85), g, (1, 1, 1.4), seg=6); tb.sphere(.25, (s*.35, -.5, .25), g, seg=6); tb.sphere(.09, (s*.17, -.46, 1.55), C['white'], seg=6); tb.sphere(.05, (s*.17, -.54, 1.55), C['dark'], seg=6)
    tb.box((.3, .06, .08), (0, -.5, 1.28), 0x3A1F2A, bevel=0); put(tb, 56.4, -37.1, -.5, .58)
    # west wall: children's paintings, sign, rows between desks
    for k, (t, bg, a) in enumerate((('MY MUM', 0xFFF1B8, 'flower'), ('MY TEACHER', 0xCFEBFF, 'snap'), ('ME', 0xFFD9EA, 'flower'), ('LUNCH', 0xDDF7C8, 'snap'))): put(poster('KidArt%d' % k, [t], 3, 3.4, bg, C['dark'], BOOKS[k], a), 28.5, -14.5-k*5.6, E_, 6.8+.4*(k % 2))
    put(poster('PosterABC', ['A B C D E F G ... HELP!'], 12, 1.4, C['white'], C['red'], C['blue']), 28.5, -23, E_, 11.4); put(poster('PosterBest', ['CLASS 2A', 'BEST IN BITING'], 5.4, 2.6, C['purple'], C['gold']), 34.2, -8.5, 0, 9.6); ck = P('WallClock'); ck.cyl(1.1, 1.1, .3, (0, -.15, 0), C['red'], (PI/2, 0, 0), 24); ck.cyl(.92, .92, .32, (0, -.16, 0), C['white'], (PI/2, 0, 0), 24); ck.box((.1, .04, .7), (0, -.34, .3), C['dark'], bevel=0); ck.box((.5, .04, .1), (.22, -.34, 0), C['dark'], bevel=0); put(ck, 59.5, -24, W_, 11.6)
    pp = potplant('PotRed', C['red'], C['pink']); put(pp, 58, -31.7); put(snap_pot(), 57.9, -15.6, W_)
    put(wallvine(17, 5, 6), 59.5, -34, W_); put(wallvine(18, 5, 5), 53, -8.5, 0); put(wallvine(19, 4, 4), 28.5, -34.6, E_); put(cornervine(70), 28.5, -39.5, PI)
    lamp('class2a', 1, 36, -17); lamp('class2a', 2, 52, -17); lamp('class2a', 3, 36, -32); lamp('class2a', 4, 52, -32)
    for i, (x, y) in enumerate(((34.2, -11), (55.4, -11.2), (56.6, -25)), 1): mk('LOOT_class2a_%d' % i, x, y, 2.5)
    mk('HIDE_class2a_1', 50.4, -10.2); mk('SPAWN_Zombie_class2a_1', 37.6, -21.8, 0); mk('SPAWN_Zombie_class2a_2', 45, -29.8, 0); mk('SPAWN_Teacher_class2a', 52, -14.5, 0)

def snap_pot():
    p = P('SnapperPot'); p.cyl(.9, 1.15, 1.5, (0, 0, .75), C['purple'], seg=14); p.cyl(1.25, 1.25, .25, (0, 0, 1.5), C['purple'], seg=14); p.cyl(1.05, 1.05, .05, (0, 0, 1.63), 0x4A2E1A, seg=14); snapper(p, 0, 0, 1.6, 2.6, .9); return p

def chars():
    K.coll('F2_CHARS')
    K.zombie('F2_Zombie_ScienceTeacher', (-51, 28.7, Z), .9, 1.4, shirt=0xEDEFF2, jacket=0xF6F5EE, tie=C['green'], glasses=True, flower=C['gold'])
    K.zombie('F2_Zombie_LabKid', (-40.3, 20.8, Z), -.4, 1, shirt=C['orange'], flower=0x7FD0FF)
    K.zombie('F2_Zombie_MusicTeacher', (-8, 31, Z), 0, 1.35, shirt=C['cream'], jacket=C['purple'], tie=C['gold'], flower=C['pink'])
    K.zombie('F2_Zombie_MusicKid', (-8, 21.3, Z), .3, 1, shirt=C['yellow'], hair=0x8A4A20)
    K.zombie('F2_Zombie_Librarian', (-27.6, -12.3, Z), 0, 1.35, shirt=C['cream'], skirt=0x7A4A2A, glasses=True, flower=0x7FD0FF)
    K.zombie('F2_Zombie_ReaderKid', (-43, -21.2, Z), 1.2, 1, shirt=C['green'], flower=C['gold'])
    K.zombie('F2_Zombie_GamerKid', (14, -27, Z), 2.6, 1, shirt=C['purple'], flower=0x7FD0FF)
    K.zombie('F2_Zombie_ClassKid', (45, -21.8, Z), -.7, 1, shirt=C['red'], hair=0x6B3A1A)
    K.zombie('F2_Zombie_WCKid', (27.2, 34.2, Z), .3, 1, shirt=C['blue'], flower=C['gold'])

def build():
    for f in (lab, music, store2, wc2, library, computer, class2a, chars): f()
