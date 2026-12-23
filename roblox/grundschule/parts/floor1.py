"""F1: furniture and decoration of the first floor rooms (z = 0).
Pieces are built facing SOUTH (-Y). Wall pieces have their back on y = 0 and are put up with onwall()."""
import kit as K, random, math
from math import sin, cos
PI = math.pi; C = K.C
W_, S_, E_, N_ = -PI/2, 0, PI/2, PI          # rz for "faces west / south / east / north"
RAINBOW = [C['red'], C['orange'], C['yellow'], C['green'], C['blue'], C['purple']]
_p = {}

def once(key, fn, *a):
    """Build a piece the first time, then reuse it (linked copies)."""
    if key not in _p:
        _p[key] = K.Piece('F1_' + key); fn(_p[key], *a)
    return _p[key]

def onwall(p, wall, border, along, z=0, name=None, gap=0):
    """wall = side of the room the wall is on; border = its centre line."""
    o = .5 + gap + (.13 if z == 0 else 0)      # floor items stay clear of the skirting board
    loc, rz = {'N': ((along, border-o, z), 0), 'S': ((along, border+o, z), PI),
               'E': ((border-o, along, z), W_), 'W': ((border+o, along, z), E_)}[wall]
    return p.place(loc, rz, name=name)

# ---------------------------------------------------------------- pieces
def star(p, r, loc, m, d=.14):
    """Five-point star made of a pentagon and five spikes, facing south."""
    x, y, z = loc
    p.cyl(r*.5, r*.5, d, loc, m, (PI/2,0,0), 5)
    for k in range(5):
        a = k/5*2*PI + PI/2
        p.cyl(r*.36, 0, r*.72, (x+cos(a)*r*.68, y, z+sin(a)*r*.68), m, (0, PI/2-a, 0), 4)

def apple(p, loc, r=.42):
    x, y, z = loc
    p.sphere(r, (x,y,z+r*.9), 0xE02B2B, (1,1,.9)); p.box((.08,.08,.3), (x,y,z+r*1.9), C['woodD'], bevel=0); p.leaf((x,y,z+r*1.95), .18, C['leafB'], .5)

def desk_set(p, col, kind):
    """School desk with chair; the pupil looks south."""
    p.box((3.5,2.1,.24), (0,0,2.7), 0xE3BE80, bevel=.08); p.box((3.1,1.7,.5), (0,.05,2.36), C['metal'], bevel=.05)
    p.box((2.5,.1,.3), (0,.92,2.36), C['dark'], bevel=0)
    for x in (-1.5,1.5):
        for y in (-.8,.8): p.cyl(.11,.11,2.6,(x,y,1.3),C['metal'],seg=8); p.cyl(.16,.16,.14,(x,y,.07),C['dark'],seg=8)
    cy = 2.05
    p.box((1.8,1.7,.2), (0,cy,1.62), col, bevel=.07); p.box((1.8,.2,1.5), (0,cy+.85,2.75), col, (-.1,0,0), .07)
    for x in (-.7,.7):
        for y in (cy-.65,cy+.65): p.cyl(.09,.09,1.55,(x,y,.775),C['metal'],seg=8)
        p.box((.14,.12,.7), (x,cy+.82,1.95), C['metal'], bevel=.02)
    if kind == 1: p.box((1,1.3,.16), (-.7,-.1,2.9), C['blue'], (0,0,.2), .03); p.box((.9,1.2,.1), (-.7,-.1,3.02), C['white'], (0,0,.2), .02)
    if kind == 2: p.box((1.1,1.4,.05), (.4,0,2.845), C['white'], (0,0,-.25), 0); p.cyl(.05,.05,1,(.95,.1,2.87),C['yellow'],(PI/2,0,.5),6)
    if kind == 3: p.box((1,1.3,.2), (.7,0,2.92), C['purple'], (0,0,-.15), .03); p.cyl(.22,.22,.55,(-1.2,-.5,3.09),C['orange'],seg=10)

def chalkboard(p, w, h):
    p.box((w+.8,.3,h+.8), (0,-.15,0), C['wood'], bevel=.08); p.box((w,.12,h), (0,-.32,0), 0x2C6B45, bevel=.02)
    p.box((w*.7,.55,.16), (0,-.5,-h/2-.35), C['woodL'], bevel=.04)
    for i, c in enumerate((C['white'], C['yellow'], C['pink'])): p.cyl(.08,.08,.5,(-2+i*.8,-.55,-h/2-.19),c,(0,PI/2,0),6)
    p.box((.9,.35,.3), (2.4,-.53,-h/2-.12), C['blue'], bevel=.05)

def board_a(p):
    chalkboard(p, 13, 6)
    p.text('A B C', 1.9, (0,-.4,1.5), C['white']); p.text('1 + 2 = 3', 1.6, (0,-.4,-.3), C['white']); p.text('DO NOT FEED THE PLANTS!', .8, (0,-.4,-2), C['yellow'], width=11)

def board_b(p):
    chalkboard(p, 13, 6.4)
    p.text('COUNT THEM! (NOT THESE 3)', .85, (0,-.4,2.5), C['yellow'], width=12)
    apple(p, (-4.2,-.5,.55), .5); p.sphere(.55, (0,-.5,1.05), 0x2F7FE0, (1,.6,1)); star(p, .75, (4.2,-.44,1.05), C['gold'])
    for x in (-4.2,0,4.2): p.text('?', 1.7, (x,-.4,-.75), C['white']); p.box((1.7,.06,.1), (x,-.4,-1.65), C['white'], bevel=0)
    p.text('= CODE FOR THE KEY BOX', .75, (0,-.4,-2.45), C['white'], width=11)

def teacher_desk(p):
    p.box((6,2.8,.3), (0,0,3), C['wood'], bevel=.08)
    for x in (-2.1,2.1): p.box((1.5,2.4,2.85), (x,0,1.425), C['woodD'], bevel=.06)
    for x in (-2.1,2.1):
        for z in (.7,1.5,2.3): p.box((1.25,.1,.65), (x,1.22,z), C['wood'], bevel=.03); p.box((.4,.12,.1), (x,1.3,z), C['gold'], bevel=.02)
    p.box((2.8,.15,2), (0,-1,1.9), C['wood'], bevel=.03)
    p.box((1.2,1.6,.3), (1.4,0,3.3), C['red'], (0,0,.2), .04); p.box((1.1,1.5,.25), (1.45,0,3.57), C['green'], (0,0,-.1), .04)

def globe(p):
    p.cyl(.6,.5,.16,(0,0,.08),C['woodD']); p.cyl(.08,.08,.5,(0,0,.35),C['gold'],seg=8); p.sphere(.8,(0,0,1.3),0x2F7FE0)
    for a, z, s in ((0,.2,.4),(1.6,-.1,.5),(3.1,.25,.45),(4.6,-.2,.35)): p.sphere(s, (cos(a)*.55,sin(a)*.55,1.3+z), C['leafB'], (.8,.8,.7), seg=8)

def office_chair(p, col):
    p.cyl(.9,.8,.18,(0,0,.12),C['dark'],seg=10); p.cyl(.14,.14,1.4,(0,0,.85),C['metal'],seg=8); p.box((2.1,2,.35),(0,0,1.7),col,bevel=.12); p.box((2,.35,2.2),(0,.95,3.1),col,bevel=.12)

def books(p, r, x0, x1, y, z, h, dep):
    x = x0
    while x < x1-.35:
        w = r.uniform(.28,.5); hh = h*r.uniform(.68,.95)
        if r.random() < .14: x += .5; continue
        p.box((w-.03,dep,hh), (x+w/2,y,z+hh/2), r.choice(RAINBOW+[C['cream'],C['pink']]), bevel=.02); x += w

def shelf(p, w, h, rows, seed, dep=1.6, cols=1, boxes=False):
    """Wall shelf, back on y = 0."""
    r = random.Random(seed); t = .18; y = -dep/2
    p.box((w-.1,.14,h-.08), (0,-.08,h/2), C['woodD'], bevel=0)
    for i in range(cols+1): p.box((t,dep-.06,h-.08), (-w/2+.03+t/2+(w-t-.06)*i/cols,y,h/2), C['woodL'], bevel=.03)
    for i in range(rows+1): p.box((w,dep,t), (0,y,t/2+(h-t)*i/rows), C['woodL'], bevel=.03)
    ch = (h-t)/rows; cw = (w-t)/cols
    for i in range(rows):
        for j in range(cols):
            x0 = -w/2+t+cw*j; z = t+ch*i
            if boxes and r.random() < .55:
                c = r.choice(RAINBOW); p.box((cw-.45,dep-.4,ch*.62), (x0+(cw-t)/2,y,z+ch*.31), c, bevel=.07); p.box((.6,.06,.18), (x0+(cw-t)/2,-dep+.19,z+ch*.42), C['white'], bevel=0)
            else: books(p, r, x0+.08, x0+cw-t-.08, y+.1, z, ch-t, dep*.62)

def closet(p, col, col2):
    """Hiding spot: a cupboard big enough for a player, one door ajar."""
    w, d, h = 5, 3, 8
    p.box((w-.1,.2,h-.1), (0,-.12,h/2), col2, bevel=.03)
    for x in (-w/2+.12,w/2-.12): p.box((.24,d-.06,h-.08), (x*.985,-d/2,h/2), col, bevel=.05)
    for z in (.15,h-.15): p.box((w,d,.3), (0,-d/2,z), col, bevel=.05)
    p.box((2.35,.2,h-.7), (-1.2,-d+.1,h/2), col2, bevel=.05)
    for k in range(4): p.box((1.5,.08,.16), (-1.2,-d-.02,5.4+k*.4), C['dark'], bevel=0)
    a = 1.05; x, y = 2.38, -d+.1; L = 2.35      # open door, hinge at the right edge
    p.box((L,.2,h-.7), (x-cos(a)*L/2,y-sin(a)*L/2,h/2), col2, (0,0,a), .05)
    p.sphere(.16, (-.3,-d-.08,4), C['gold'], seg=8); p.cyl(.07,.07,w-.5,(0,-d/2,6.8),C['metal'],(0,PI/2,0),8)
    p.box((.5,1.3,2.2), (-1.4,-d/2,5.6), C['red'], bevel=.12); p.box((.5,1.3,2), (-.7,-d/2,5.7), C['blue'], bevel=.12)

def posters(p, items, step=3.3):
    """Row of posters: (text, background, foreground)."""
    r = random.Random(3)
    for i, (t, b, f) in enumerate(items):
        p.sign(t.split('|'), 2.6, 3.2, ((i-(len(items)-1)/2)*step, -.08, r.uniform(-.25,.25)), b, f, (PI/2, r.uniform(-.06,.06), 0))

def kid_art(p, seed):
    r = random.Random(seed)
    for i in range(6):
        x = (i-2.5)*2.3; z = r.uniform(-.7,.7); a = r.uniform(-.12,.12)
        p.box((1.8,.08,2.1), (x,-.05,z), r.choice([0xFFF3C4,0xBFE6FF,0xFFD0E4,0xD5F5B8]), (0,a,0), .02)
        c = r.choice(RAINBOW)
        if i % 3 == 0:
            for k in range(5): p.cyl(.26,.26,.05,(x+cos(k*1.257)*.38,-.12,z+.25+sin(k*1.257)*.38),c,(PI/2,0,0),8)
            p.cyl(.2,.2,.07,(x,-.13,z+.25),C['yellow'],(PI/2,0,0),8); p.box((.1,.05,.8), (x,-.11,z-.5), C['green'], bevel=0)
        elif i % 3 == 1: p.box((.9,.05,.7), (x,-.11,z-.3), c, bevel=0); p.box((1.1,.05,.25), (x,-.11,z+.2), C['red'], bevel=0)
        else:
            p.cyl(.6,.6,.05,(x,-.11,z),0x93BF66,(PI/2,0,0),12)
            for q in (-.2,.22): p.cyl(.11,.11,.05,(x+q,-.14,z+.15),C['dark'],(PI/2,0,0),8)
            p.box((.6,.05,.12), (x,-.14,z-.25), C['dark'], bevel=0)
        p.sphere(.09, (x,-.13,z+.92), C['red'], seg=6)

def bunting(p, w):
    n = int(w/1.3); f = lambda t: -math.sin(PI*t)*1.1
    p.tube([(-w/2+w*i/16,-.12,f(i/16)) for i in range(17)], .05, C['white'], 5)
    for i in range(n):
        t = (i+.5)/n; p.cyl(.02,.62,.9,(-w/2+w*t,-.13,f(t)-.45),RAINBOW[i%6],(0,0,PI/4),4)

def flatten_bunting(p):
    """Squash everything toward the wall (flags are built from pyramids)."""
    for v in p.bm.verts: v.co.y = -.12 + (v.co.y+.12)*.12

def clock(p):
    p.cyl(1.1,1.1,.25,(0,-.13,0),C['red'],(PI/2,0,0),20); p.cyl(.92,.92,.1,(0,-.26,0),C['white'],(PI/2,0,0),20)
    for k in range(12): p.box((.07,.04,.2), (sin(k*PI/6)*.75,-.32,cos(k*PI/6)*.75), C['dark'], (0,k*PI/6,0), 0)
    p.box((.1,.05,.55), (.18,-.34,.2), C['dark'], (0,.75,0), 0); p.box((.08,.05,.75), (0,-.36,.35), C['dark'], bevel=0)

def bin_(p, col):
    p.cyl(.75,.95,2,(0,0,1),col,seg=12); p.cyl(1.02,1.02,.18,(0,0,2.02),C['dark'],seg=12); p.sphere(.35,(.2,.1,2.2),C['white'],seg=6); p.sphere(.32,(-.3,-.1,2.2),C['cream'],seg=6)

def papers(p, seed, n=6, rad=2.6):
    r = random.Random(seed)
    for i in range(n):
        a = r.random()*2*PI; q = rad*math.sqrt(r.random()); p.box((.85,1.15,.03), (cos(a)*q,sin(a)*q,.03+i*.012), C['white'] if i%3 else 0xFFF0A8, (0,0,r.random()*3), 0)

def plant(p, h, pot, seed=1, flower=None, n=11):
    r = random.Random(seed)
    p.cyl(.8,1.15,1.7,(0,0,.85),pot,seg=12); p.cyl(1.28,1.28,.3,(0,0,1.65),pot,seg=12); p.cyl(1.05,1.05,.1,(0,0,1.8),0x4A3222,seg=12)
    p.curve([(0,0,1.7),(.15,.05,1.7+h*.35),(-.05,0,1.7+h*.7)], .16, C['leafC'], 4)
    for i in range(n):
        z = 1.8+h*.7*(i/(n-1)); a = i*2.4; p.leaf((cos(a)*.1,sin(a)*.1,z), r.uniform(.75,1.05), [C['leafA'],C['leafB'],C['leafC']][i%3], a, r.uniform(.3,.85))
    if flower: blossom(p, (-.05,0,1.75+h*.7), .42, flower)

def blossom(p, loc, r, col, face=False):
    x, y, z = loc
    for k in range(6):
        a = k*PI/3; o = (x+cos(a)*r, y-.05, z+sin(a)*r) if face else (x+cos(a)*r, y+sin(a)*r, z)
        p.sphere(r*.75, o, col, (1,.3,.7) if face else (1,.7,.3), (0,-a,0) if face else (0,0,a), 8)
    p.sphere(r*.55, (x,y-.12,z) if face else (x,y,z+.1), K.mat(C['gold'], emit=.6), seg=8)

def wleaf(p, loc, size, m, ang):
    """Leaf parallel to the wall, pointing along ang in the x-z plane."""
    p.sphere(1, (loc[0]+cos(ang)*size*.9, loc[1], loc[2]+sin(ang)*size*.9), m, (size,size*.14,size*.5), (0,-ang,0), 8)

def wall_vine(p, w, h, seed, col=C['pink']):
    """Vine that hangs down from the ceiling along the wall. Origin = top centre."""
    r = random.Random(seed)
    for i in range(3):
        x = (i-1)*w/2.4; L = h*(1, .65, .85)[i]; q = [(x+r.uniform(-.5,.5),-.22,-L*k/6) for k in range(7)]
        p.curve(q, .13-.02*i, [C['leafA'],C['leafC'],C['leafB']][i], 4, seg=6)
        for k in range(1,7):
            a, b = q[k-1], q[k]
            for s in (0,PI):
                a2 = (-.45 if s == 0 else PI+.45) + r.uniform(-.4,.4)
                wleaf(p, ((a[0]+b[0])/2,-.32,(a[2]+b[2])/2+r.uniform(-.3,.3)), r.uniform(.38,.55), r.choice([C['leafA'],C['leafB'],C['leafC']]), a2)
        blossom(p, (q[-1][0],-.35,q[-1][2]), .28, col, True)

def round_table(p, col):
    p.cyl(2.6,2.6,.28,(0,0,2.56),col,seg=20); p.cyl(2.66,2.66,.12,(0,0,2.5),C['white'],seg=20); p.cyl(.3,.3,2.3,(0,0,1.25),C['metal'],seg=10); p.cyl(1.3,.5,.25,(0,0,.125),C['metal'],seg=12)

def stool(p, col, h=1.5):
    p.cyl(.78,.78,.25,(0,0,h),col,seg=14); p.cyl(.12,.12,h-.1,(0,0,h/2),C['metal'],seg=8); p.cyl(.62,.4,.16,(0,0,.08),C['metal'],seg=12)

def crayons(p):
    p.cyl(.35,.35,.8,(0,0,.4),C['blue'],seg=10)
    for i, c in enumerate(RAINBOW): a = i*1.05; p.cyl(.08,.08,.9,(cos(a)*.18,sin(a)*.18,.85),c,(sin(a)*-.15,cos(a)*.15,0),6); p.cyl(.08,.01,.18,(cos(a)*.25,sin(a)*.25,1.38),c,(sin(a)*-.15,cos(a)*.15,0),6)

def abc_rug(p):
    p.box((8,10,.08), (0,0,.04), C['blue'], bevel=.02)
    for i in range(9):
        x, y = (i%3-1)*2.45, (1-i//3)*3.05
        p.box((2.2,2.8,.05), (x,y,.1), [C['red'],C['yellow'],C['green'],C['orange'],C['pink'],C['purple']][(i*5+i//3)%6], bevel=0); p.text('ABCDEFGHI'[i], 2, (x,y,.14), C['white'], (0,0,0), .03)

def keybox(p):
    """Pedestal with keypad and glass dome (the key is an own object)."""
    p.box((3.4,3.4,.4), (0,0,.2), C['purple'], bevel=.1); p.box((2.4,2.4,1.8), (0,0,1.3), C['blue'], bevel=.12); p.box((3,3,.3), (0,0,2.35), C['gold'], bevel=.08)
    p.box((1.5,.16,1.4), (0,-1.25,1.35), C['dark'], bevel=.04); p.box((1.2,.06,.35), (0,-1.35,1.78), K.mat(C['glow'],emit=1.5), bevel=0)
    for i in range(9): p.box((.26,.08,.18), ((i%3-1)*.36,-1.36,1.35-(i//3)*.27), C['white'], bevel=.01)
    g = K.mat(0xBFE9FF, .08, alpha=.18); p.box((2.4,2.4,3), (0,0,4), g, bevel=0)
    for x in (-1.2,1.2):
        for y in (-1.2,1.2): p.box((.16,.16,3), (x,y,4), C['gold'], bevel=.03)
    p.box((2.7,2.7,.22), (0,0,5.6), C['gold'], bevel=.06)

def key(p):
    g = K.mat(C['gold'], .35, 0, 1.0)
    p.tube([(cos(a*PI/8)*.5,0,.65+sin(a*PI/8)*.5) for a in range(17)], .14, g, 8); p.cyl(.13,.13,1.4,(0,0,-.5),g,seg=10)
    for z, w in ((-1.05,.5),(-.72,.36)): p.box((w,.2,.2), (w/2+.05,0,z), g, bevel=.03)

def backpack(p, col):
    p.box((1.3,.8,1.6), (0,-.55,-.9), col, bevel=.18); p.box((1,.35,.8), (0,-1.05,-1.15), col, bevel=.1); p.box((.8,.06,.1), (0,-1.24,-.95), C['white'], bevel=0); p.box((.2,.5,.25), (0,-.25,0), C['metal'], bevel=.04)

def coat_rail(p):
    p.box((11,.2,.5), (0,-.1,0), C['woodL'], bevel=.05)
    for i in range(5): p.cyl(.07,.07,.5,((i-2)*2.2,-.4,0),C['metal'],(PI/2,0,0),6)

def toybox(p):
    p.box((4,2,1.7), (0,0,.85), C['yellow'], bevel=.1)
    for i, c in enumerate((C['red'],C['green'],C['purple'])): p.box((.9,.08,.9), ((i-1)*1.2,-1.02,.9), c, bevel=.03); p.text('TOY'[i], .8, ((i-1)*1.2,-1.09,.9), C['white'])
    p.box((1,1,1), (-1.2,.2,1.9), C['green'], (.2,.3,.3), .08); p.box((.8,.8,.8), (.2,-.2,1.95), C['pink'], (.4,.1,.7), .08); p.sphere(.55, (1.3,.1,1.95), C['orange'])

def beanbag(p, col): p.sphere(1.6, (0,0,.72), col, (1,1,.48)); p.sphere(1.05, (0,.75,1.3), col, (1,.6,.7))

# wc
def stall(p, k):
    """5 wide (x), 6 deep, open to the south, back wall at y = 0; left panel only (chained)."""
    t, tl = 0x46B5A0, 0x6CD0BC
    p.box((.2,6,6.6), (-2.5,-3,3.9), t, bevel=.03); p.box((.25,.25,.6), (-2.5,-5.7,.3), C['metal'], bevel=0); p.box((.25,.25,.6), (-2.5,-.4,.3), C['metal'], bevel=0)
    for x in (-2.02,2.02): p.box((.95,.22,6.6), (x,-6,3.9), t, bevel=.03)
    p.box((5.2,.3,.3), (0,-6,7.35), C['metal'], bevel=.04)
    a = (0,1.15,.35,.9)[k]; L = 3.0
    p.box((L,.16,5.8), (1.52-cos(a)*L/2,-6.02+sin(a)*L/2,3.8), tl, (0,0,-a), .04); p.sphere(.13, (1.52-cos(a)*(L-.3)+sin(a)*-.15,-6.16+sin(a)*(L-.3),3.6), C['gold'], seg=8)
    w = C['white']
    p.cyl(.6,.85,1.5,(0,-1.8,.75),w,seg=14); p.sphere(1, (0,-1.95,1.5), w, (.95,1.15,.3)); p.cyl(.72,.72,.1,(0,-2,1.8),0x8FD6F0 if k != 2 else K.mat(0x9BEA3A,.2,emit=.5),seg=14)
    p.box((1.9,.8,1.8), (0,-.45,2.4), w, bevel=.12); p.box((.3,.2,.12), (.5,-.9,3), C['metal'], bevel=.02); p.box((.2,.15,.2), (0,-.1,1.2), w, bevel=0)
    p.cyl(.3,.3,.45,(-2.15,-2.4,2.6),w,(0,PI/2,0),10)

def sinks(p):
    p.box((12,2,.35), (0,-1,3), 0xDDE7EA, bevel=.08); p.box((11.6,.3,1.2), (0,-.15,2.3), 0x46B5A0, bevel=.04)
    for x in (-5.7,0,5.7): p.box((.4,1.7,2.9), (x,-.9,1.45), 0x46B5A0, bevel=.04)
    for x in (-4.2,-1.5,1.5,4.2):
        p.cyl(.8,.8,.08,(x,-1.1,3.19),C['metal'],seg=16); p.cyl(.66,.66,.06,(x,-1.1,3.22),0x9FDDF2,seg=16); p.cyl(.1,.1,.8,(x,-.35,3.5),C['metal'],seg=8); p.box((.2,.9,.18), (x,-.7,3.9), C['metal'], bevel=.04)
        p.box((2.3,.14,3.4), (x,-.07,6.3), C['orange'], bevel=.04); p.box((1.9,.06,3), (x,-.17,6.3), K.mat(0xCFEAF5,.05,.9), bevel=0)
    p.sphere(.36,(3,-1.2,3.4),C['yellow'],(1,1.2,.8)); p.sphere(.24,(3,-1.45,3.78),C['yellow']); p.cyl(.1,.02,.2,(3,-1.75,3.76),C['orange'],(PI/2,0,0),6)

def puddle(p, seed, col, glow=.12, r0=1.9):
    r = random.Random(seed); m = K.mat(col, .08, emit=glow)
    p.sphere(r0, (0,0,.02), m, (1,.75,.05), seg=18)
    for i in range(5): a = i*1.3+r.random(); q = r0*r.uniform(.65,1); p.sphere(r0*r.uniform(.3,.5), (cos(a)*q,sin(a)*q*.8,.02), m, (1,.8,.09), seg=12)

def slip_sign(p):
    for s in (-1,1): p.box((1.7,.12,2.6), (0,s*.42,1.28), C['yellow'], (s*.3,0,0), .04)
    p.text('SLIPPY!', .42, (0,-.6,1.65), C['dark'], (PI/2-.3,0,0), .04, 1.5); p.text('SLIME', .42, (0,-.77,1.1), C['dark'], (PI/2-.3,0,0), .04, 1.4)

def dryer(p): p.box((1.4,.9,1.3), (0,-.45,0), C['white'], bevel=.15); p.cyl(.28,.22,.4,(0,-.6,-.75),C['metal'],seg=10); p.sphere(.14,(.4,-.92,.2),C['red'],seg=8)

def radiator(p, w):
    p.box((w,.2,2.4), (0,-.5,1.6), C['white'], bevel=.04)
    for i in range(int(w/.6)): p.box((.42,.7,2.5), (-w/2+.35+i*.6,-.5,1.6), C['white'], bevel=.1)
    for x in (-w/2+.4,w/2-.5): p.box((.25,.5,.45), (x,-.5,.2), C['metal'], bevel=0)

def mop(p):
    p.box((1.6,1.6,1.3), (0,0,.8), C['yellow'], bevel=.12); p.cyl(.6,.6,.06,(0,0,1.47),0x8FC7D8,seg=12)
    for x in (-.6,.6):
        for y in (-.6,.6): p.sphere(.17,(x,y,.16),C['dark'],seg=8)
    p.cyl(.09,.09,4.8,(.25,.15,3.2),C['wood'],(-.08,.1,0),8)

# office
def counter(p, w):
    p.box((w,1.8,3.2), (0,0,1.6), C['blue'], bevel=.08); p.box((w+.5,2.3,.3), (0,0,3.35), C['woodL'], bevel=.08); p.box((w-.8,.1,1.7), (0,-.93,1.6), 0x5C9BD3, bevel=.03)
    p.text('SECRETARY', 1.1, (0,-1.02,1.65), C['white'], width=w-2)
    p.cyl(.45,.45,.1,(3.2,-.2,3.55),C['woodD'],seg=12); p.sphere(.4,(3.2,-.2,3.6),K.mat(C['gold'],.25,.7),(1,1,.7)); p.sphere(.1,(3.2,-.2,3.93),C['dark'],seg=6)
    p.box((1.6,1.2,.35), (-3.2,0,3.68), C['metal'], bevel=.05); p.box((1.3,.9,.12), (-3.2,0,3.9), C['white'], (0,0,.1), 0); p.box((1.9,.12,.8), (0,-.5,3.92), C['white'], (-.2,0,0), .03); p.text('RING FOR HELP', .3, (0,-.59,3.93), C['red'], (PI/2-.2,0,0), .03, 1.7)

def pc_desk(p):
    """Worker sits north (+y), monitor looks at them."""
    p.box((7,3,.3), (0,0,3), C['wood'], bevel=.08)
    for x in (-2.7,2.7): p.box((1.4,2.6,2.85), (x,0,1.425), C['woodD'], bevel=.05)
    for x in (-2.7,2.7):
        for z in (.7,1.5,2.3): p.box((1.15,.1,.65), (x,1.32,z), C['wood'], bevel=.03); p.box((.4,.12,.1), (x,1.4,z), C['gold'], bevel=.02)
    p.box((4.1,.14,1.6), (0,-1.1,2.1), C['wood'], bevel=.02)
    p.cyl(.55,.55,.1,(0,-.5,3.2),C['dark'],seg=12); p.cyl(.12,.12,.8,(0,-.6,3.6),C['dark'],seg=8); p.box((2.9,.25,1.8), (0,-.6,4.6), C['dark'], bevel=.06); p.box((2.6,.05,1.5), (0,-.46,4.6), K.mat(0x12402A,emit=.4), bevel=0)
    p.text('HELP', .95, (0,-.42,4.6), K.mat(C['glow'],emit=2.5), (PI/2,0,PI), .03)
    p.box((2,.7,.12), (0,.7,3.21), C['dark'], bevel=.03); p.box((1.8,.5,.05), (0,.7,3.29), C['metal'], bevel=0)
    p.box((1,1.2,.25), (-2.6,-.2,3.27), C['red'], bevel=.05); p.tube([(-3,-.6,3.55),(-2.6,-.7,3.62),(-2.2,-.6,3.55)], .15, C['red'], 8)
    p.cyl(.3,.3,.6,(2.5,.4,3.45),C['yellow'],seg=12); p.box((1.1,1.4,.3), (2.6,-.6,3.3), C['green'], (0,0,.2), .03)

def filing(p):
    p.box((2.2,2.2,6), (0,-1.1,3), 0x9AA6B5, bevel=.08)
    for i in range(4): p.box((1.9,.1,1.25), (0,-2.22,.85+i*1.42), 0xB4BFCC, bevel=.04); p.box((.7,.14,.16), (0,-2.32,1.1+i*1.42), C['dark'], bevel=.02); p.box((.7,.06,.26), (0,-2.28,.68+i*1.42), C['white'], bevel=0)
def filing_open(p):
    filing(p); p.box((1.85,1.5,1), (0,-2.95,5.05), 0x9AA6B5, bevel=.04); p.box((2,.12,1.25), (0,-3.72,5.1), 0xB4BFCC, bevel=.04)
    for i, c in enumerate(RAINBOW[:5]): p.box((1.5,.06,.9), (0,-2.45-i*.24,5.4), c, (.1,0,0), 0)

def printer(p):
    p.box((3,2.4,2), (0,-1.2,1), C['wood'], bevel=.05); p.box((2.7,2,1.4), (0,-1.1,2.7), C['white'], bevel=.12); p.box((2.2,.7,.1), (0,-2.3,2.5), C['metal'], (.2,0,0), .02); p.box((1.3,.9,.03), (0,-2.35,2.6), C['white'], (.2,0,0), 0)
    p.box((.8,.5,.1), (.7,-1.6,3.43), C['blue'], bevel=.02); p.sphere(.09,(-.8,-1.7,3.42),K.mat(C['red'],emit=2),seg=6)

def sick_list(p):
    p.box((7.4,.2,5.4), (0,-.1,0), C['wood'], bevel=.06); p.box((7,.08,5), (0,-.23,0), 0xD9A766, bevel=0); p.sign('SICK LIST', 5.6, 1, (0,-.32,1.8), C['red'], C['white'])
    for i, (a, b) in enumerate((('MR. MOSS','PLANT BITE'),('MS. BLOOM','LEAFY HAIR'),('CLASS 1A','ALL GREEN'))):
        z = .65-i*1.1; p.box((6,.06,.92), (0,-.3,z), C['white'], (0,(-.02,.02,-.01)[i],0), .01); p.text(a, .55, (-1.45,-.35,z), C['dark'], width=2.7); p.text(b, .55, (1.55,-.35,z), C['green'], width=2.7)

def key_rack(p):
    p.box((4,.2,2.4), (0,-.1,0), C['woodD'], bevel=.05); p.text('KEYS', .5, (0,-.22,.8), C['white'])
    for i in range(5):
        x = (i-2)*.7; p.cyl(.05,.05,.25,(x,-.3,.3),C['metal'],(PI/2,0,0),6)
        if i != 2: p.cyl(.2,.2,.08,(x,-.38,.05),RAINBOW[i],(PI/2,0,0),10); p.box((.1,.08,.6), (x,-.38,-.4), C['gold'], bevel=0)
    p.text('2ND FLOOR: GONE!', .28, (0,-.22,-1), C['yellow'], width=3.4)

def seats(p, n, col):
    """Row of waiting chairs, back on y = 0."""
    w = n*2.1; p.box((w,.3,.25), (0,-1.1,1.25), C['metal'], bevel=.03)
    for x in (-w/2+.4,w/2-.4): p.box((.3,1.8,.2), (x,-1.1,.1), C['metal'], bevel=.03); p.box((.25,.3,1.2), (x,-1.1,.65), C['metal'], bevel=.03)
    for i in range(n): x = (i-(n-1)/2)*2.1; p.box((1.9,1.8,.25), (x,-1.2,1.5), col, bevel=.08); p.box((1.9,.25,1.7), (x,-.25,2.5), col, bevel=.08); p.box((.2,.2,.8),(x,-.25,1.5),C['metal'],bevel=0)

def safe(p):
    p.box((2.8,2.4,2.8), (0,-1.2,1.4), 0x4C5866, bevel=.12); p.box((2.3,.14,2.3), (0,-2.42,1.4), 0x66758A, bevel=.06); p.cyl(.5,.5,.2,(-.3,-2.55,1.5),C['metal'],(PI/2,0,0),14); p.box((.12,.1,.4), (-.3,-2.68,1.7), C['red'], bevel=0); p.box((.2,.25,.8), (.75,-2.58,1.4), C['gold'], bevel=.04)

# art
def art_table(p):
    p.box((10,4,.3), (0,0,2.75), C['woodL'], bevel=.08); r = random.Random(5)
    for x in (-4.4,4.4):
        for y in (-1.5,1.5): p.box((.4,.4,2.6), (x,y,1.3), C['woodD'], bevel=.05)
    p.box((8.4,.25,.3), (0,0,2.2), C['woodD'], bevel=.03)
    for i, c in enumerate(RAINBOW): x = (i-2.5)*1.25; p.cyl(.36,.42,.7,(x,.2+(i%2)*.4,3.25),C['white'],seg=12); p.cyl(.37,.37,.08,(x,.2+(i%2)*.4,3.6),c,seg=12)
    for i in range(9): p.cyl(r.uniform(.2,.45),r.uniform(.2,.45),.03,(r.uniform(-4.4,4.4),r.uniform(-1.6,1.6),2.9+i*.004),r.choice(RAINBOW),seg=9)
    for x, a in ((-3.2,.2),(.3,-.15),(3.4,.3)): p.box((1.5,1.1,.04), (x,-1.2,2.94), C['white'], (0,0,a), 0); p.cyl(.35,.35,.03,(x,-1.2,2.975),C['green'],seg=8); p.cyl(.06,.06,1.2,(x+1,-1.1,2.97),C['red'],(PI/2,0,a),6)

def easel(p, kind):
    for x in (-1.15,1.15): p.tube([(x,-.55,0),(x*.55,.25,5.9)], .11, C['wood'], 6)
    p.tube([(0,1.7,0),(0,.3,5.5)], .11, C['wood'], 6); p.box((3,.6,.18), (0,-.38,1.95), C['wood'], bevel=.04); R = (PI/2-.135,0,0)
    M = lambda x, z, o=0: (x, -.4+(z-2)*.135-o, z)
    p.box((3.4,.15,2.9), M(0,3.5,0), C['white'], (-.135,0,0), .03)
    if kind == 'PLANT':
        blossom(p, M(0,3.9,.12), .42, C['pink'], True); p.box((.14,.06,1), M(0,2.95,.1), C['green'], (-.135,0,0), 0); p.text('PLANT', .5, M(0,2.35,.11), C['pink'], R)
    elif kind == 'BUD':
        p.sphere(.6, M(0,3.8,.1), 0x93BF66, (1,.15,1)); [p.sphere(.13, M(x,3.95,.2), C['dark'], (1,.4,1), seg=8) for x in (-.22,.24)]; p.box((.5,.05,.1), M(0,3.55,.2), C['dark'], bevel=0); p.text('MY BUD', .5, M(0,2.5,.11), C['blue'], R)
    elif kind == '???': p.text('???', 1.5, M(0,3.6,.11), C['orange'], R)
    else:
        for i, c in enumerate(RAINBOW): p.box((2.8-i*.1,.05,.3), M(0,4.55-i*.36,.09), c, (-.135,0,(0)), 0)

def art_sink(p):
    p.box((5,2.4,2.9), (0,-1.2,1.45), C['orange'], bevel=.08); p.box((5.2,2.6,.25), (0,-1.25,3), C['metal'], bevel=.05); p.box((2.6,1.5,.06), (-.6,-1.3,3.13), 0x6B4FA0, bevel=0)
    p.cyl(.12,.12,1,(-.6,-.35,3.6),C['metal'],seg=8); p.box((.22,1,.2), (-.6,-.75,4.1), C['metal'], bevel=.04)
    for x in (-1.2,1.2): p.box((2.1,.1,2.2), (x,-2.42,1.4), 0xF29A5C, bevel=.05); p.sphere(.13,(x*.3,-2.52,1.6),C['white'],seg=8)
    for i, c in enumerate(RAINBOW[:4]): p.cyl(.05,.05,1,(1.7+i*.15,-1.1,3.8),C['woodL'],(.1*i-.1,.12*i-.2,0),6); p.sphere(.12,(1.7+i*.15+.5*(.12*i-.2),-1.1-.5*(.1*i-.1),4.3),c,(.8,.8,1.5),seg=6)
    p.cyl(.42,.42,.7,(1.9,-1.1,3.45),C['blue'],seg=12)

def drying_rack(p):
    r = random.Random(8)
    for x in (-2.4,2.4):
        for y in (-.2,-2): p.box((.2,.2,6), (x,y,3), C['metal'], bevel=.03)
    for i in range(7): p.box((5,2,.08), (0,-1.1,.5+i*.88), C['metal'], bevel=0); p.box((1.9,1.5,.05), (-1.1+r.uniform(-.2,.2),-1.15,.57+i*.88), r.choice(RAINBOW), (0,0,r.uniform(-.1,.1)), 0); p.box((1.9,1.5,.05), (1.2,-1.15,.57+i*.88), r.choice([C['white'],C['pink'],C['yellow']]), (0,0,r.uniform(-.1,.1)), 0)

def statue(p):
    """Clay statue of a flower, half finished and grinning."""
    c = 0xD98A5B
    p.box((3,3,1.6), (0,0,.8), C['white'], bevel=.1); p.text('ART?', .8, (0,-1.53,.85), C['dark']); p.curve([(0,0,1.5),(.25,0,2.5),(-.1,0,3.6),(0,0,4.6)], .36, c, 5, seg=9)
    for k in range(8): a = k*PI/4; p.sphere(.62, (cos(a)*1.15,0,5.2+sin(a)*1.15), c, (1,.4,.7), (0,-a,0), 10)
    p.sphere(.95,(0,-.05,5.2),0xB96F45,(1,.6,1))
    for x in (-.33,.33): p.sphere(.17,(x,-.6,5.4),C['white'],(1,.5,1),seg=8); p.sphere(.08,(x,-.7,5.4),C['dark'],seg=6)
    p.box((.7,.12,.16), (0,-.6,4.9), C['dark'], bevel=.03); p.leaf((.1,0,2.8),.7,c,0,.5); p.leaf((0,0,3.2),.7,c,PI,.5)

def splats(p, seed, n=6):
    r = random.Random(seed)
    for i in range(n):
        c = RAINBOW[(i+seed)%6]; x, y = r.uniform(-4,4), r.uniform(-3,3); q = r.uniform(.5,.95); h = .035+i*.004
        p.cyl(q,q,.02,(x,y,h),c,seg=12)
        for k in range(5): a = k*1.3+r.random(); p.cyl(q*.28,q*.28,.02,(x+cos(a)*q*1.2,y+sin(a)*q*1.2,h),c,seg=8)

def paper_rolls(p):
    p.box((2.4,2.4,1.6), (0,0,.8), C['purple'], bevel=.1)
    for i, c in enumerate(RAINBOW): a = i*1.05; p.cyl(.27,.27,3.6+(i%3)*.4,(cos(a)*.7,sin(a)*.7,2.1+(i%3)*.2),c,(sin(a)*-.07,cos(a)*.07,0),10)

# hall
def carpet(p):
    p.box((8,30.8,.08), (0,0,.04), 0xD23A3A, bevel=0)
    for x in (-3.7,3.7): p.box((.25,30.8,.03), (x,0,.09), C['gold'], bevel=0)
def spawn_pad(p, n):
    p.cyl(1.35,1.35,.05,(0,0,.105),C['gold'],seg=24); p.cyl(1.15,1.15,.05,(0,0,.12),K.mat([0x3E8BFF,0x4FD06A,0xFFB52E,0xB06BFF][n],emit=.5),seg=24); p.text(str(n+1), 1.5, (0,0,.16), C['white'], (0,0,0), .03)

def trophy(p, x, y, z, s, k):
    g = K.mat(C['gold'], .35, 0, .25)
    p.box((.8*s,.8*s,.3*s), (x,y,z+.15*s), C['woodD'], bevel=.03); p.cyl(.1*s,.1*s,.4*s,(x,y,z+.5*s),g,seg=8)
    if k == 0:
        p.cyl(.18*s,.5*s,.75*s,(x,y,z+1.05*s),g,seg=12)
        for q in (-1,1): p.tube([(x+q*.42*s,y,z+1.3*s),(x+q*.72*s,y,z+1.2*s),(x+q*.62*s,y,z+.95*s),(x+q*.3*s,y,z+.85*s)], .06*s, g, 6)
    elif k == 1: star(p, .55*s, (x,y,z+1.2*s), g, .2*s)
    else: p.sphere(.42*s,(x,y,z+1.05*s),[C['red'],C['blue'],C['orange']][int(x*2+z)%3])

def cabinet(p, title):
    w, d, h = 9, 2.2, 7.6; r = random.Random(len(title)); b = C['wood']
    p.box((w,.2,h), (0,-.1,h/2), C['woodD'], bevel=.03); p.box((w,d,1.8), (0,-d/2,.9), b, bevel=.08); p.box((w+.4,d+.2,.4), (0,-d/2-.05,h), b, bevel=.08)
    for x in (-w/2+.15,w/2-.15): p.box((.3,d,h-1.8), (x,-d/2,1.6+(h-1.8)/2), b, bevel=.05)
    for x in (-2.2,2.2): p.box((4,.1,1.2), (x,-d-.02,.95), C['woodL'], bevel=.05); p.sphere(.12,(x*.2,-d-.1,1),C['gold'],seg=8)
    p.box((w-.6,d-.3,.12), (0,-d/2,4.35), 0xBFE3EE, bevel=.02); p.box((w-.6,.06,5.3), (0,-.24,4.6), 0x35506B, bevel=0)
    for i in range(5): x = (i-2)*1.65; trophy(p, x, -1.15, 1.85, 1.15+.2*(i%2), (i*2)%3); trophy(p, x, -1.15, 4.42, 1.0+.2*((i+1)%2), (i+1)%3)
    p.box((w-.6,.06,5.5), (0,-d+.12,4.6), K.mat(0xBFE9FF,.05,alpha=.12), bevel=0); p.sign(title, 5.6, .9, (0,-d/2-.6,8.25), C['blue'], C['cream'])

def hang_sign(p):
    """Hangs from the ceiling (z = 15), readable from both sides."""
    for x in (-6,6): p.box((.14,.14,2.3), (x,0,13.9), C['metal'], bevel=0)
    p.box((15,.4,3.6), (0,0,11), C['cream'], bevel=.08)
    for s, l in ((-1,('WELCOME TO','RIDGEMOOR')),(1,('BYE BYE!','DOOR IS STUCK'))):
        R = (PI/2,0,0 if s < 0 else PI); p.box((14.4,.1,3), (0,s*.22,11), 0x24508C, bevel=0)
        for i, t in enumerate(l): p.text(t, 1.35, (0,s*.3,11.72-i*1.42), C['cream'], R, .06, 13)
    p.curve([(-7.7,-.1,12.9),(-5.5,-.35,12.7),(-3.5,.1,13.05),(-1.5,-.3,12.75),(1,0,12.95)], .11, C['leafA'], 5)
    for i in range(9): wleaf(p, (-7+i*.9,-.34,12.85), .4, [C['leafA'],C['leafB']][i%2], -1.6+(i%3-1)*.7)
    blossom(p, (-4.4,-.4,12.9), .35, C['pink'], True)

def dropoff(p):
    y = K.mat(C['gold'], emit=.35)
    p.box((8,8,.3), (0,0,.15), 0x24508C, bevel=.08); p.box((6.6,6.6,.06), (0,0,.32), C['blue'], bevel=0)
    for i in range(8):
        t = -3.5+i; c = y if i%2 else C['dark']
        for a, b in (((t,-3.65),(1,.6)),((t,3.65),(1,.6)),((-3.65,t),(.6,1)),((3.65,t),(.6,1))): p.box((*b,.05), (*a,.32), c, bevel=0)
    p.box((.9,2.2,.05), (0,1,.37), y, bevel=0)
    p.cyl(1.3,1.3,.05,(0,-.7,.37),y,(0,0,-PI/2),3); p.text('CHESTS', 1.2, (0,-2.6,.38), C['white'], (0,0,0), .04)

def chest(p, col):
    b = 0x8A4E22
    p.box((3.2,2.1,1.5), (0,0,.8), b, bevel=.06); p.cyl(1.05,1.05,3.2,(0,0,1.55),b,(0,PI/2,0),16)
    for x in (-1.25,1.25): p.box((.32,2.24,1.6), (x,0,.8), col, bevel=.04); p.cyl(1.13,1.13,.32,(x,0,1.55),col,(0,PI/2,0),16)
    for z in (.12,1.55): p.box((3.3,2.24,.22), (0,0,z), col, bevel=.04)
    p.box((.7,.2,.8), (0,-1.15,1.45), K.mat(C['gold'],.3,.5), bevel=.05); p.box((.14,.06,.3), (0,-1.27,1.4), C['dark'], bevel=0)

def bench(p, w, col):
    p.box((w,1.5,.3), (0,0,1.6), col, bevel=.08)
    for x in (-w/2+.7,w/2-.7): p.box((.4,1.2,1.45), (x,0,.725), C['woodD'], bevel=.05)

def mat_(p): p.box((9,2.6,.07), (0,0,.12), 0x3C4A3A, bevel=.02); p.text('WIPE YOUR ROOTS', .9, (0,0,.17), C['glow'], (0,0,0), .03, 8)

def lost_found(p):
    p.box((3.4,2.2,2), (0,0,1), 0xC99A5B, bevel=.06); p.box((3,1.8,.1), (0,0,2), 0x7A5630, bevel=0); p.text('LOST + FOUND', .45, (0,-1.13,1.1), C['dark'], width=3)
    p.box((1.2,.3,1.5), (-.8,.1,2.3), C['red'], (.2,.4,0), .08); p.sphere(.5,(.5,.2,2.3),C['yellow']); p.cyl(.45,.45,.12,(1,-.3,2.4),C['purple'],(1,.4,0),10); p.box((.35,.35,1.6), (.1,-.4,2.4), C['green'], (.5,-.3,0), .08)

def notice(p):
    p.box((8,.2,5), (0,-.1,0), C['woodD'], bevel=.06); p.box((7.6,.08,4.6), (0,-.22,0), 0xD9A766, bevel=0)
    for t, x, z, w, h, b, f, a in ((['MISSING:','MR. MOSS'],-2,.9,3,1.9,C['white'],C['red'],.04),(['SCHOOL GARDEN','CLOSED!'],1.9,1.1,3.1,1.7,C['yellow'],C['dark'],-.05),(['LUNCH:','GREEN SOUP'],-2,-1.3,2.8,1.5,0xD5F5B8,C['leafC'],-.05),(['DO NOT PET','THE FLOWERS'],1.9,-1.1,3.1,1.8,C['pink'],C['white'],.04)):
        p.sign(t, w, h, (x,-.28,z), b, f, (PI/2,a,0)); p.sphere(.12,(x,-.5,z+h/2-.12),C['red'],seg=6)

# cafeteria
def lunch_table(p, col, seed):
    r = random.Random(seed); L = 10
    p.box((L,3,.3), (0,0,2.85), col, bevel=.1)
    for x in (-3.2,3.2): p.box((.8,1.6,2.7), (x,0,1.35), C['metal'], bevel=.08); p.box((1,5,.2), (x,0,.1), C['metal'], bevel=.04)
    for s in (-1,1):
        p.box((L,1,.28), (0,s*2.2,1.65), C['blue'], bevel=.09)
        for x in (-3.2,3.2): p.box((.5,.5,1.4), (x,s*2.2,.85), C['metal'], bevel=.04)
    for i in range(4):
        x = -3.6+i*2.4+r.uniform(-.3,.3); s = 1 if i%2 else -1; a = r.uniform(-.3,.3); k = r.randrange(4)
        p.box((1.7,1.15,.1), (x,s*.7,3.05), [C['red'],C['orange'],C['white']][i%3], (0,0,a), .03)
        if k == 0: p.sphere(.32,(x+.35,s*.7,3.38),0x8BD63A)
        elif k == 1: p.cyl(.28,.45,.35,(x-.2,s*.7,3.27),C['white'],seg=12); p.cyl(.4,.4,.05,(x-.2,s*.7,3.44),K.mat(0x9BEA3A,.2,emit=.5),seg=12)
        elif k == 2: p.box((.55,.4,.7), (x,s*.7,3.44), 0x8FD6F0, bevel=.04); p.cyl(.05,.05,.4,(x,s*.7,3.9),C['red'],seg=6)
        else: p.box((.9,.7,.3), (x,s*.7,3.24), 0xE0A95A, (0,0,a), .08); p.box((1,.8,.08), (x,s*.7,3.25), C['green'], (0,0,a), 0)
    if seed%2: p.sphere(.7,(4,-.4,2.98),K.mat(0x9BEA3A,.1,emit=.12),(1,1,.16)); p.sphere(.25,(4.6,-1.45,2.85),K.mat(0x9BEA3A,.1,emit=.12),(1,1,1.6),seg=8)

def serving(p, L):
    """Customers stand south. L wide."""
    p.box((L,2.6,3), (0,0,1.5), 0xC6CED6, bevel=.08); p.box((L+.3,2.9,.25), (0,0,3.1), C['metal'], bevel=.05); p.box((L-1,.1,1.8), (0,-1.32,1.6), C['orange'], bevel=.04); n = 7
    for i in range(3): p.tube([(-L/2+.2,-1.75-i*.3,2.6),(L/2-.2,-1.75-i*.3,2.6)], .07, C['metal'], 6)
    for i in range(5): p.box((.15,1.2,.15), (-L/2+1+i*(L-2)/4,-1.8,2.5), C['metal'], bevel=0)
    foods = [0x9BEA3A,0xF2C230,0xE3405A,0x9BEA3A,0xF08A35,0xF3E3B3,0x9BEA3A]
    for i in range(n):
        x = (i-(n-1)/2)*(L-2.5)/(n-1); p.cyl(.95,1.15,.5,(x,.1,3.45),C['white'],seg=16); p.sphere(.98,(x,.1,3.68),K.mat(foods[i],.25,emit=.25),(1,1,.35))
        for q in range(4): p.sphere(.2,(x+cos(q*1.7)*.45,.1+sin(q*1.7)*.45,3.98),foods[(i+q)%7] if i%2 else C['leafB'],seg=6)
        p.cyl(.06,.06,1.5,(x+.6,.35,4.2),C['metal'],(0,.5,0),6)
    g = K.mat(0xBFE9FF,.05,alpha=.16); p.box((L-.4,.08,1.8), (0,-1,5.3), g, (-.35,0,0), 0); p.box((L,.9,.12), (0,-.35,6.2), C['metal'], bevel=.03)
    for x in (-L/2+.2,0,L/2-.2): p.box((.14,.14,3.1), (x,-.35,4.7), C['metal'], bevel=0)

def stove(p):
    p.box((7,3,3.2), (0,-1.5,1.6), 0xC6CED6, bevel=.08); p.box((7,.3,1.4), (0,-.15,3.8), 0xC6CED6, bevel=.05)
    for x in (-1.75,1.75):
        p.box((3,.12,1.9), (x,-3.02,1.3), C['dark'], bevel=.05); p.box((2.2,.05,1), (x,-3.1,1.3), K.mat(0xFF9A3C,emit=1.2), bevel=0); p.box((2.6,.2,.16), (x,-3.18,2.4), C['metal'], bevel=.03)
        for y in (-.9,-2.2): p.cyl(.6,.6,.08,(x,y,3.23),C['dark'],seg=14)
    p.cyl(1.35,1.45,2.2,(-1.75,-1.55,4.35),C['metal'],seg=18); p.cyl(1.35,1.35,.1,(-1.75,-1.55,5.44),K.mat(0x9BEA3A,.15,emit=.8),seg=18); p.cyl(1.52,1.52,.18,(-1.75,-1.55,5.38),C['metal'],seg=18)
    r = random.Random(2)
    for i in range(7): p.sphere(r.uniform(.15,.35),(-1.75+r.uniform(-.85,.85),-1.55+r.uniform(-.85,.85),5.52),K.mat(0xB8F55A,.15,emit=.8),seg=8)
    for x in (-3.3,-.2): p.tube([(x,-1.2,4.9),(x+(-.25 if x<-2 else .25),-1.55,4.95),(x,-1.9,4.9)], .1, C['dark'], 6)
    p.curve([(-1.3,-1.3,5.4),(-1,-1.2,6.2),(-.5,-1.1,6.6),(-.3,-1.3,6.3)], .13, C['leafA'], 4); p.leaf((-.9,-1.2,6.3),.45,C['leafB'],0,.4); p.leaf((-.9,-1.2,6.2),.4,C['leafB'],2.8,.4)
    p.cyl(1,1.05,.3,(1.75,-2.1,3.42),C['dark'],seg=14); p.box((.25,1.4,.14), (1.75,-3.4,3.5), C['dark'], bevel=.03); p.sphere(.55,(1.75,-2.1,3.55),C['white'],(1,1,.2)); p.sphere(.25,(1.75,-2.1,3.66),C['yellow'],(1,1,.7),seg=8)

def fridge(p):
    p.box((4,3,8.5), (0,-1.5,4.25), 0xD9E1E8, bevel=.14); p.box((3.7,.14,5), (0,-3.02,5.75), 0xEEF3F6, bevel=.08); p.box((3.7,.14,2.6), (0,-3.02,1.65), 0xEEF3F6, bevel=.08)
    p.box((.2,.35,2.2), (-1.4,-3.2,5.2), C['metal'], bevel=.05); p.box((.2,.35,1.2), (-1.4,-3.2,2), C['metal'], bevel=.05); p.sign(['OPEN AT','OWN RISK'], 2, 1.1, (.4,-3.12,6.6), C['yellow'], C['dark'], (PI/2,.06,0))
    for i, c in enumerate(RAINBOW[:4]): p.box((.35,.1,.35), (-.6+i*.65,-3.14,4.6+(i%2)*.4), c, bevel=.03)
    p.sphere(.6,(1.4,-3.05,.6),K.mat(0x9BEA3A,.1,emit=.3),(1,.35,.8)); p.sphere(.9,(1.2,-3.4,.02),K.mat(0x9BEA3A,.1,emit=.3),(1,.6,.08))

def prep(p):
    p.box((5,2.6,.25), (0,-1.3,3), C['metal'], bevel=.05); p.box((4.6,2.3,.15), (0,-1.3,1), C['metal'], bevel=.03)
    for x in (-2.3,2.3):
        for y in (-.2,-2.4): p.box((.2,.2,2.9), (x,y,1.45), C['metal'], bevel=0)
    p.box((2,1.4,.15), (-1,-1.3,3.2), C['woodL'], bevel=.04); p.cyl(.3,.02,1.4,(-1.1,-1.3,3.55),C['orange'],(0,PI/2,0),8); p.sphere(.35,(-.2,-1.5,3.6),C['red']); p.cyl(.5,.5,1.2,(1.4,-1.2,3.72),C['green'],seg=12)
    p.box((1.6,1.6,1.4), (-1.2,-1.3,1.8), C['yellow'], bevel=.08); p.cyl(.7,.7,1.2,(1,-1.3,1.7),0xE9DDC2,seg=12)

def menu(p):
    p.sign('TODAY: GREEN SOUP', 20, 2.6, (0,-.15,0), C['dark'], K.mat(C['glow'],emit=1.5), border=C['wood'])
def menu2(p): p.sign(['MONDAY: GREEN','TUESDAY: GREENER','FRIDAY: RUN!'], 6, 4, (0,-.15,0), C['dark'], C['cream'], border=C['wood'])

def vending(p, col, name):
    r = random.Random(len(name)); p.box((3.8,2.4,8), (0,-1.2,4), col, bevel=.14); p.box((2.5,.1,5), (-.4,-2.42,4.8), K.mat(0xCDEEFF,emit=.5), bevel=.02); p.sign(name, 3.3, .9, (0,-2.42,7.45), C['white'], col)
    for i in range(4):
        for j in range(4): c = r.choice(RAINBOW); p.cyl(.19,.19,.6,(-1.35+j*.63,-2.5,3+i*1.15),c,seg=8)
        p.box((2.5,.16,.07), (-.4,-2.5,2.66+i*1.15), C['metal'], bevel=0)
    p.box((.6,.12,1), (1.35,-2.44,5), C['dark'], bevel=.03); p.box((2.4,.12,.9), (-.4,-2.44,1.3), C['dark'], bevel=.03)

def trolley(p):
    for x in (-1.6,1.6):
        for y in (-.9,.9): p.box((.16,.16,5), (x,y,2.8), C['metal'], bevel=0); p.sphere(.2,(x,y,.2),C['dark'],seg=8)
    for i in range(5): p.box((3.3,1.9,.1), (0,0,.7+i*1), C['metal'], bevel=0); p.box((2.6,1.5,.12), (0,0,.82+i*1), RAINBOW[i], (0,0,.06*(i%2)), .03)

def bins(p):
    for i, (c, t) in enumerate(((C['green'],'BIO'),(C['blue'],'PAPER'),(C['yellow'],'REST'))): x = (i-1)*2; p.box((1.8,1.8,2.8), (x,-1,1.4), c, bevel=.12); p.box((1.9,1.9,.3), (x,-1,2.9), C['dark'], bevel=.06); p.text(t, .5, (x,-1.92,1.7), C['white'], width=1.4)


# ---------------------------------------------------------------- rooms
def lights(room, pts, power=1200, color=(1,.93,.82)):
    for i, (x, y) in enumerate(pts): K.light((x,y,12), power, color, 1.5, f'LIGHT_{room}_{i+1}')
def loot(room, pts):
    for i, q in enumerate(pts): K.marker(f'LOOT_{room}_{i+1}', q, 'SPHERE', .6)
def hide(room, pts):
    for i, q in enumerate(pts): K.marker(f'HIDE_{room}_{i+1}', q, 'CUBE', .8)
def spawn(room, pts):
    for i, q in enumerate(pts): K.marker(f'SPAWN_Zombie_{room}_{i+1}', (*q, 0), 'SINGLE_ARROW')

def class1a():
    K.coll('F1_class1a'); cols = [C['red'],C['blue'],C['green'],C['yellow']]
    onwall(once('board_a', board_a), 'W', -60, 24, 7.6); onwall(once('clock', clock), 'W', -60, 33.8, 10.5)
    for i in range(3):                                   # 3 rows of double desks, middle aisle
        for j, y in enumerate((16.4,20,27.4,31)):
            c = (i+j*2+j//2) % 4; k = (i*3+j) % 4; once(f'desk_{c}{k}', desk_set, cols[c], k).place((-50+i*6.4,y,0), W_)
    once('tdesk', teacher_desk).place((-55.4,33,0), E_); once('chair_o_g', office_chair, C['green']).place((-57.9,33,0), E_)
    once('globe', globe).place((-55.4,35,3.15)); a = K.Piece('F1_apple'); apple(a, (0,0,0)); _p['apple'] = a; a.place((-55.6,33,3.15))
    onwall(once('shelf_low', shelf, 9, 3.4, 2, 11, 1.6, 3, True), 'N', 40, -54); onwall(_p['shelf_low'], 'N', 40, -34.4)
    onwall(once('radiator', radiator, 7), 'N', 40, -44.2)
    onwall(once('closet_b', closet, C['wood'], C['blue']), 'E', -28, 35.2); onwall(once('shelf_high', shelf, 7, 7, 4, 4, 1.6, 2), 'E', -28, 27.6)
    onwall(once('kid_art_1', kid_art, 1), 'E', -28, 16, 7.4)
    onwall(once('posters_a', posters, [('BE|KIND',C['yellow'],C['dark']),('WASH|YOUR|LEAVES',C['blue'],C['white']),('READ|MORE',C['green'],C['white'])]), 'S', 8, -54, 7)
    onwall(once('radiator_s', radiator, 5), 'S', 8, -55)
    onwall(once('coat_rail', coat_rail), 'S', 8, -34.8, 5.4)
    for i in range(4): once(f'pack_{i}', backpack, [C['red'],C['blue'],C['purple'],C['orange']][i]).place((-34.8+(i-2)*2.2+(2.2 if i>1 else 0),8.8,5.4), N_)
    onwall(once('bunting', lambda p: (bunting(p,15), flatten_bunting(p))), 'W', -60, 24, 13.4)
    once('bin_b', bin_, C['blue']).place((-58,13.4,0)); once('papers_1', papers, 1).place((-52.3,24,0)); once('papers_2', papers, 2, 7).place((-34,19,0))
    onwall(once('vine_1', wall_vine, 3, 6.5, 1), 'N', 40, -59+1.2+.4, 15)
    lights('class1a', [(-51.5,24),(-36.5,24)], 1300); loot('class1a', [(-50,16.4,3),(-43.6,31,3),(-55.4,33,3.4),(-30,27.6,4),(-54,38.6,3.6)]); hide('class1a', [(-30,35.2,1),(-54.5,33,1)]); spawn('class1a', [(-53.2,24),(-32.5,24),(-44,24)])
    K.marker('CHEST_class1a_1', (-31.2,11.2,0), 'CUBE', 1)
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_class1a_1', (-53.2,20,0), E_, 1, 0x3F86D8, flower=C['yellow']); K.zombie('ZOMBIE_class1a_2', (-32.4,23.5,0), W_, .95, 0x8A5FD0, hair=0xC46A2A)

def class1b():
    K.coll('F1_class1b')
    onwall(once('board_b', board_b), 'E', 4, 24, 7.6)
    tc = [C['red'],C['yellow'],C['green'],C['blue']]; pos = [(-21.3,19.4),(-9.8,19.4),(-21.3,31),(-9.8,31)]
    for i, (x, y) in enumerate(pos):
        once(f'rtable_{i}', round_table, tc[i]).place((x,y,0)); once('crayons', crayons).place((x+.5,y+.6,2.7))
        for k in range(4): a = PI/4+k*PI/2; once(f'stool_{(i+k)%4}', stool, tc[(i+k)%4]).place((x+cos(a)*2.95,y+sin(a)*2.95,0))
    # puzzle: 4 red apples, 2 blue balls, 5 gold stars -> code 4 2 5
    for q in ((-22.3,18.4,2.7),(-10.8,32,2.7),(-22,31.9,2.7),(-19,38.7,3.4)): _p['apple'].place(q, name='PUZZLE_Apple')
    b = once('ball', lambda p: (p.sphere(.8,(0,0,.8),0x2F7FE0), p.box((1.62,.3,.3),(0,0,.8),C['white'],bevel=.05)) and None)
    for q in ((-6.5,37.1,0),(-25.4,25.4,0)): b.place(q, .5, name='PUZZLE_Ball')
    s = once('star', lambda p: star(p, 1, (0,-.09,0), K.mat(C['gold'],emit=.5)))
    for w, bo, al, z in (('W',-28,31,9.5),('W',-28,19.5,11),('N',40,-12.2,13),('S',8,-22,10),('E',4,13.5,11)): onwall(s, w, bo, al, z, 'PUZZLE_Star')
    once('keybox', keybox).place((1,33.4,0), W_, name='KEYBOX_class1b'); once('key', key).place((1,33.4,4), W_, name='KEY_Floor2')
    K.light((1,33.4,6.8), 90, (1,.8,.3), .4, 'LIGHT_class1b_key'); K.marker('PUZZLE_class1b_Keypad_CODE_425', (-.5,33.4,1.4), 'SPHERE', .5)
    once('abc_rug', abc_rug).place((-1.2,22,0), W_)
    onwall(once('shelf_low2', shelf, 9, 3.4, 2, 23, 1.6, 3, True), 'N', 40, -20)
    onwall(once('closet_g', closet, C['purple'], C['green']), 'S', 8, -24.3); onwall(once('coat_rail', coat_rail), 'W', -28, 19.6+5.4, 5.4)
    for i in range(3): once(f'pack_{i}', backpack, 0).place((-27.2,25-4.4+i*4.4,5.4), E_)
    onwall(once('shelf_toy', shelf, 6, 3.4, 2, 31, 1.6, 2, True), 'W', -28, 34.4)
    once('toybox', toybox).place((-5.6+.8,10.3,0), N_); once('bean_p', beanbag, C['pink']).place((.8,11.4,0), W_); once('bean_o', beanbag, C['orange']).place((1,15,0), W_)
    onwall(once('posters_b', posters, [('COUNT|TWICE',C['purple'],C['white']),('HUG A|TREE?|NO!',C['green'],C['white'])]), 'S', 8, -4.4, 7.5)
    onwall(once('radiator_s', radiator, 5), 'N', 40, -10) ; once('papers_3', papers, 3, 5).place((-15.6,25,0)); onwall(once('vine_2', wall_vine, 3.4, 8, 2, C['yellow']), 'E', 4, 37.2, 15)
    lights('class1b', [(-19.5,24.5),(-4.5,24.5)], 1300); loot('class1b', [(-21.3,31,3),(-9.8,19.4,3),(-27,34.4,3.6),(-4.8,10.3,2)]); hide('class1b', [(-24.3,10,1),(-21.3,19.4,.5)]); spawn('class1b', [(-15.5,31),(-4.5,30)]); K.marker('SPAWN_Teacher_class1b', (-3.2,23.5,0), 'SINGLE_ARROW')
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_Teacher_class1b', (-3.2,23.5,.13), W_, 1.4, 0xE27AA8, 0x4B2D63, 0xE9E9E4, glasses=True, skirt=0x5B3A78); K.zombie('ZOMBIE_class1b_1', (-15.6,31.5,0), 0, 1, 0x3F9B52, flower=0x8FD6F0)

def wc():
    K.coll('F1_wc')
    for k in range(4): onwall(once(f'stall_{k}', stall, k), 'W', 4, 18.6+k*5)
    once('stall_end', lambda p: (p.box((6,.2,6.6),(0,0,3.9),0x46B5A0,bevel=.03), p.box((.25,.25,.6),(-2.6,0,.3),C['metal'],bevel=0), p.box((.25,.25,.6),(2.6,0,.3),C['metal'],bevel=0)) and None).place((7.5,36.1,0))
    onwall(once('sinks', sinks), 'E', 20, 21.6); onwall(once('dryer', dryer), 'E', 20, 13.4, 5); onwall(_p['dryer'], 'E', 20, 29.4, 5)
    once('bin_g', bin_, C['green']).place((18.2,13.6,0)); once('mop', mop).place((5.9,14,0), .4); onwall(once('radiator_s', radiator, 5), 'N', 40, 12)
    once('wpud', puddle, 1, 0x7CCBEA, .05).place((14,30,0)); once('slime_1', puddle, 1, 0x9BEA3A).place((13.2,20.5,0), .8, .7)
    onwall(once('wash', lambda p: p.sign(['WASH HANDS','AND ROOTS'], 5, 2.2, (0,-.12,0), C['blue'], C['white'])), 'W', 4, 11.7, 7)
    onwall(once('stall_sign', lambda p: p.sign('OUT OF ORDER', 2.4, .8, (0,-.1,0), C['yellow'], C['red'], (PI/2,.08,0))), 'W', 4, 18.6, 5.2, gap=6.06)
    once('papers_1', papers, 1).place((13,25.5,0)); onwall(once('vine_wc', wall_vine, 1.6, 6, 6, C['purple']), 'N', 40, 17.6, 15)
    lights('wc', [(12.5,17),(12.5,31)], 900, (.86,1,.97)); loot('wc', [(18.2,13.6,2.2),(6,33.6,2),(18.5,24,3.4)]); hide('wc', [(7,23.6,1),(7,33.6,1)]); spawn('wc', [(13,33)])
    K.marker('CHEST_wc_1', (8,37.8,0), 'CUBE', 1)
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_wc_1', (12.6,34,0), 0, .95, 0xE0C23A, 0x5B6B7A, 0x20180F)

def office():
    K.coll('F1_office')
    once('counter', counter, 11).place((-53.4,-20,0), N_); once('pc_desk', pc_desk).place((-52.4,-29.4,0), 0)
    once('chair_o_r', office_chair, C['red']).place((-54.3,-26.2,0), .3)
    for i, y in enumerate((-24.4,-26.8,-29.2,-31.6)): onwall(once('filing_open', filing_open) if i == 2 else once('filing', filing), 'E', -40, y)
    onwall(once('printer', printer), 'W', -60, -34.6); onwall(once('safe', safe), 'E', -40, -37.4)
    onwall(once('shelf_off', shelf, 8, 3.4, 2, 41, 1.6, 3, True), 'S', -40, -50); onwall(once('sick', sick_list), 'W', -60, -28.5, 8); onwall(once('key_rack', key_rack), 'E', -40, -19.4, 6)
    onwall(once('seats', seats, 3, C['orange']), 'E', -40, -12.8); onwall(once('posters_o', posters, [('LATE?|TOO|LATE!',C['red'],C['white'])]), 'E', -40, -12.8, 7.5); onwall(once('clock', clock), 'W', -60, -20, 11)
    once('plant_o', plant, 4, C['orange'], 3, C['pink']).place((-57.8,-10.4,0)); onwall(once('posters_o2', posters, [('STAY|CALM',C['blue'],C['white']),('NO|BITING',C['yellow'],C['dark'])]), 'W', -60, -14.6, 7)
    once('bin_g', bin_, C['green']).place((-47.4,-31,0)); once('papers_4', papers, 4, 9).place((-46,-26,0)); onwall(once('vine_1', wall_vine, 3, 6.5, 1), 'S', -40, -57.6, 15)
    lights('office', [(-50,-15),(-50,-29)], 1100); loot('office', [(-50,-28.6,2),(-43,-29.2,5),(-58,-34.6,2),(-41.8,-37.4,1.5),(-50,-38.7,3.6)]); hide('office', [(-52.4,-28.6,.5),(-53.4,-21.8,.5)]); spawn('office', [(-46,-34)])
    K.marker('CHEST_office_1', (-57.6,-22.8,0), 'CUBE', 1)
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_office_1', (-50,-24,0), N_, 1.15, 0x45B3A6, 0x2F3B52, 0xD9822B, glasses=True)

def art():
    K.coll('F1_art'); t = once('art_table', art_table); sc = [C['red'],C['yellow'],C['green'],C['blue']]
    for j, y in enumerate((-20.2,-30.4)):
        t.place((-28,y,0), PI*j)
        for i in range(3):
            for s in (-1,1): once(f'stool_{(i+j+s)%4}', stool, sc[(i+j+s)%4]).place((-31.2+i*3.2,y+s*2.1,0))
    for k, x, y, r in (('PLANT',-36.4,-11.6,.6),('BUD',-19.6,-11.6,-.6),('???',-36.6,-34.8,1.2),('RAIN',-19.6,-35,-1.2)): once('easel_'+('Q' if k == '???' else k), easel, k).place((x,y,0), r)
    onwall(once('drying', drying_rack), 'W', -40, -20); onwall(once('art_sink', art_sink), 'W', -40, -27.4); onwall(once('closet_o', closet, C['orange'], C['yellow']), 'E', -16, -27); onwall(once('shelf_art', shelf, 6, 6.4, 3, 51, 1.6, 2, True), 'E', -16, -19)
    onwall(once('shelf_low3', shelf, 9, 3.4, 2, 52, 1.6, 3, True), 'S', -40, -28)
    onwall(once('kid_art_1', kid_art, 1), 'W', -40, -24, 10.5); onwall(once('kid_art_2', kid_art, 2), 'E', -16, -20.5, 10.5)
    once('rolls', paper_rolls).place((-37.6,-37.6,0)); once('splats_1', splats, 1).place((-28,-15.6,0)); once('splats_2', splats, 2).place((-35,-25.2,0), 1.5); once('splats_3', splats, 3).place((-21.4,-25.2,0), 1.4)
    onwall(once('art_sign', lambda p: [p.text(ch, 2, ((i-3.5)*1.35,-.1,.25*(-1)**i), RAINBOW[i%6], (PI/2,.1*(-1)**i,0), .2) for i, ch in enumerate('ART ROOM') if ch != ' ']), 'N', -8, -28, 12)
    onwall(once('vine_2', wall_vine, 3.4, 8, 2, C['yellow']), 'W', -40, -35.5, 15)
    lights('art', [(-28,-16),(-28,-31)], 1300, (1,.95,.88)); loot('art', [(-28,-20.2,3),(-28,-30.4,3),(-38,-27.4,3.3),(-17.5,-19,3)]); hide('art', [(-18,-27,1),(-28,-30.4,.5)]); spawn('art', [(-23,-25.3),(-34,-16)])
    K.marker('CHEST_art_1', (-32.6,-36.4,0), 'CUBE', 1)
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_art_1', (-28,-25.3,0), .5, 1, 0xE8553A, hair=0x6A3FA0, flower=C['orange'])

def hall():
    K.coll('F1_hall')
    once('carpet', carpet).place((0,-23.9,0)); once('mat', mat_).place((0,-37.6,0))
    onwall(once('cab_w', cabinet, 'BEST SCHOOL 1998'), 'W', -16, -18); onwall(once('cab_e', cabinet, 'GARDEN CLUB'), 'E', 16, -18)
    once('hang', hang_sign).place((0,-10.4,0))
    once('drop', dropoff).place((10.6,-30,0)); once('chest_c', chest, 0x2BB5D6).place((12.3,-28.3,.34), W_+.4); K.marker('DROPOFF_Chests', (10.6,-30,.4), 'CUBE', 3.3)
    onwall(once('drop_sign', lambda p: p.sign(['BRING CHESTS','HERE!'], 7, 2.6, (0,-.15,0), C['blue'], C['gold'], border=C['gold'])), 'E', 16, -30, 8)
    onwall(once('notice', notice), 'W', -16, -30, 7.6); once('bench_r', bench, 8, C['red']).place((-14.2,-30.3,0), E_); once('lost', lost_found).place((-13.6,-36.6,0), E_)
    P = once('plant_big', plant, 5.4, C['orange'], 1, C['pink'], 13)
    for x in (-13.6,13.6): P.place((x,-10.6,0), x)
    once('plant_s', plant, 2.4, C['yellow'], 2, C['blue'], 9).place((-8.6,-37.8,0)); _p['plant_s'].place((8.6,-37.8,0), 1); once('statue', statue).place((-13,-24.3,0), E_)
    onwall(once('vine_1', wall_vine, 3, 6.5, 1), 'W', -16, -37.2, 15); onwall(once('vine_2', wall_vine, 3.4, 8, 2, C['yellow']), 'E', 16, -11, 15)
    for i, (x, y) in enumerate(((-2,-33),(2,-33),(-2,-29),(2,-29))): once(f'pad_{i}', spawn_pad, i).place((x,y,0)); K.marker(f'SPAWN_Player_{i+1}', (x,y,.15), 'SINGLE_ARROW', 3)
    lights('hall', [(0,-17),(0,-31)], 1500); loot('hall', [(-14.5,-18,1),(14.5,-18,1),(-13.6,-36.6,2)])

def cafeteria():
    K.coll('F1_cafeteria'); tc = [C['yellow'],0x5CC46A,0xF0524F]
    for i, y in enumerate((-17,-26.4,-35.8)):
        for j, x in enumerate((25.8,40.4)): once(f'ltable_{(i+j)%3}', lunch_table, tc[(i+j)%3], (i+j)%3+4).place((x,y,0), PI*j)
    once('serving', serving, 23).place((51.6,-25,0), W_); onwall(once('stove', stove), 'E', 60, -23); onwall(once('fridge', fridge), 'E', 60, -34.6); onwall(once('prep', prep), 'E', 60, -14)
    onwall(once('menu', menu), 'E', 60, -25, 11.4); onwall(once('menu2', menu2), 'W', 16, -17, 8.4)
    onwall(once('vend_r', vending, C['red'], 'SNACKS'), 'N', -8, 19.6); onwall(once('vend_b', vending, C['blue'], 'JUICE'), 'N', -8, 24); onwall(once('bins', bins), 'N', -8, 30.4)
    once('trolley', trolley).place((45.6,-10.2,0)); onwall(once('caf_sign', lambda p: p.sign('CAFETERIA', 9, 1.8, (0,-.12,0), C['orange'], C['white'], border=C['cream'])), 'N', -8, 38, 12)
    for k, x, y, r, s in ((1,38,-21.7,.4,1),(2,24,-31.2,2,1.05),(3,47.3,-31.5,1.3,.9),(1,18.6,-23,1.7,.7),(2,54.6,-32.6,0,.75)): once(f'slime_{k}', puddle, k, 0x9BEA3A).place((x,y,0), r, s)
    once('slip', slip_sign).place((42.5,-21.6,0), .7); _p['slip'].place((28.2,-31.2,0), -.4)
    onwall(once('posters_c', posters, [('EAT|YOUR|VEGGIES',C['green'],C['white']),('BEFORE|THEY|EAT YOU',C['purple'],C['white'])]), 'W', 16, -30, 8)
    onwall(_p['bunting'], 'W', 16, -24, 13.6); onwall(once('vine_h', wall_vine, 4, 8, 9), 'W', 16, -36.4, 15)
    lights('cafeteria', [(24,-17),(24,-32),(41,-24),(55.5,-24)], 1300, (1,.95,.85)); loot('cafeteria', [(19.6,-11,1.5),(30.4,-9.5,3),(58,-34.6,5),(58,-14,3.4),(45.6,-10.2,3),(25.5,-26.4,3.2)]); hide('cafeteria', [(25.5,-35.8,.5),(39.5,-26.4,.5),(53.4,-18,.5)]); spawn('cafeteria', [(32.5,-22),(20,-31),(47,-20)])
    K.marker('SPAWN_Teacher_cafeteria', (54.6,-25,0), 'SINGLE_ARROW'); K.marker('CHEST_cafeteria_1', (57.6,-29.6,0), 'CUBE', 1)
    K.coll('F1_CHARS'); K.zombie('ZOMBIE_Cook_cafeteria', (54.8,-26.5,0), W_, 1.35, 0xF4F3EC, 0x2A3140, 0xF4F3EC, jacket=0xFFFFFF); K.zombie('ZOMBIE_cafeteria_1', (32.5,-21.8,0), .6, 1, 0xE8792F, flower=0x8FD6F0); K.zombie('ZOMBIE_cafeteria_2', (47.6,-20,0), -.8, .95, 0x4AA3E0, hair=0xD9B23A)

def build():
    _p.clear()
    class1a(); class1b(); wc(); office(); art(); hall(); cafeteria()
