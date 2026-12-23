"""SHELL: walls, floors, ceilings, stairs, facade, entrance, roof, corridor contents."""
import math, random
import numpy as np
import kit as K
from kit import PI, C

# ---------------------------------------------------------------- layout (shared data, other parts may read it)
Z0 = {1: 0, 2: 16, 3: 32}
N_ROOMS = {1: [('class1a',-60,-28),('class1b',-28,4),('wc',4,20),('secret1',20,36),('stairs1',36,60)],
           2: [('lab',-60,-24),('music',-24,8),('store2',8,20),('wc2',20,36),('stairs2',36,60)],
           3: [('teachers',-60,-24),('archive',-24,4),('secret3',4,20),('store3',20,36),('stairs3',36,60)]}
S_ROOMS = {1: [('office',-60,-40),('art',-40,-16),('hall',-16,16),('cafeteria',16,60)],
           2: [('library',-60,-16),('secret2',-16,0),('computer',0,28),('class2a',28,60)],
           3: [('class3a',-60,-32),('wild',-32,8),('ante',8,28),('principal',28,60)]}
NO_DOOR = {'secret1','secret2','secret3','hall','principal'}
SECRET = {1: (20, 34), 2: (-16, -24), 3: (4, 34)}          # wall x, centre y of the 5x8 openings
HALL_W, HALL_H = 24, 13
WIN_S = {1: [-48,-36,-24,-12,12,24,36,48], 2: [-48,-36,-24,12,24,36,48], 3: [-48,-36,-24,-12,0,12,24,36,48]}
WIN_N = {1: [-48,-36,-24,-12,0,12], 2: [-48,-36,-12,0,12,24], 3: [-48,-36,-12,0,24]}   # + stairs window x=48, z+10..z+14.5
HATCH = (29.6,34.6,33.6,38.6)                              # roof hatch above store3 (x0,x1,y0,y1), ladder on its north side
BOARDED = [('S',2,-12),('N',1,24),('N',3,12)]              # fake windows outside of the secret rooms
def doors(f):
    """[(room, x centre, side)] of the 6x9 corridor doors."""
    return [(r,(a+b)/2,s) for s,T in (('N',N_ROOMS),('S',S_ROOMS)) for r,a,b in T[f] if r not in NO_DOOR]
LABEL = dict(class1a='CLASS 1A',class1b='CLASS 1B',wc='TOILETS',stairs1='STAIRS UP',office='OFFICE',art='ART ROOM',cafeteria='CAFETERIA',
             lab='BIO LAB',music='MUSIC ROOM',store2='STORAGE',wc2='TOILETS',stairs2='STAIRS',library='LIBRARY',computer='COMPUTER LAB',class2a='CLASS 2A',
             teachers='TEACHERS ONLY',archive='ARCHIVE',store3='STORAGE',stairs3='STAIRS DOWN',class3a='CLASS 3A',wild='DO NOT ENTER',ante='PRINCIPAL')
SHORT = dict(class1a='1A',class1b='1B',wc='WC',stairs1='UP',office='101',art='102',cafeteria='YUM',lab='201',music='202',store2='203',wc2='WC',stairs2='UP',library='204',
             computer='205',class2a='2A',teachers='301',archive='302',store3='303',stairs3='DOWN',class3a='3A',wild='???',ante='BOSS')
# wall palette: lower band, rail/skirting, upper
WALL = {1: (0xEBA552,0xA8623A,0xFBEBC4), 2: (0x4DB2BF,0x2A7686,0xCFEDEF), 3: (0x9A70CC,0x5C3D92,0xDFCDEE)}
ROOMWALL = {'secret': (0x6A3FB5,0x3E2478,0x9A72DC), 'wc': (0x46B7A8,0x2A7F78,0xEFF8F4), 'wild': (0x7FB062,0x4F7F3C,0xCDE3B4),
            'principal': (0x8E3F3A,0x5E2A22,0xE9D3B8), 'lab': (0x4F8FC4,0x2B5F92,0xE2F1F8), 'library': (0xC08A50,0x7A4B2A,0xD3ECE8), 'music': (0xB56FC4,0x6F3C86,0xF0D9F2)}
FLOOR = {'corr1': ('tile',4,0xF4F2EA,0xBFE3CF), 'corr2': ('tile',4,0xF2F6F8,0xA9D3E8), 'corr3': ('tile',4,0xC3D48C,0x93B565),
         'class1a': ('plank',2,0xE6C08A,0xDDB47A), 'class1b': ('plank',2,0xE6C08A,0xDDB47A), 'class2a': ('plank',2,0xEACB94,0xE0BE84), 'class3a': ('plank',2,0xE2C49A,0xD6B488),
         'wc': ('tile',2,0xEAF6F6,0xA9DCE0), 'wc2': ('tile',2,0xEAF6F6,0xA9DCE0), 'stairs': ('tile',4,0xEDE5D6,0xDFD3BE), 'secret': ('tile',4,0x7A52C4,0x6A43B2),
         'office': ('plank',2,0xD9B59A,0xCDA688), 'art': ('tile',4,0xF3E9DA,0xEADBC4), 'hall': ('tile',2,0xF6F1E4,0xE3C68C), 'cafeteria': ('tile',4,0xF2F3E6,0xC9E0B8),
         'lab': ('tile',2,0xE4EDF6,0xCBDCEC), 'music': ('plank',2,0xD9A9DC,0xCE9AD2), 'store2': ('plank',2,0xC9A276,0xBE9568), 'store3': ('plank',2,0xC9A276,0xBE9568),
         'library': ('plank',2,0xD08F4F,0xC48244), 'computer': ('tile',4,0xCFD6EE,0xBBC5E4), 'teachers': ('plank',2,0xE2C08E,0xD7B27C), 'archive': ('tile',4,0xC7CCC4,0xB6BDB4),
         'wild': ('tile',4,0x86B04E,0x78A244), 'ante': ('plank',2,0xE0BE9C,0xD5B08C), 'principal': ('plank',2,0xB5652F,0xA85A28)}
TRIM = 0xF3EDDD; MORTAR = 0x8E3B2C; BRICKS = (0xC4553D,0xB84A35,0xCF6246,0xAC4230); STONE = 0xEFE6D0

def room_at(f, x, y):
    if abs(y) < 8: return 'corr%d' % f
    for r,a,b in (N_ROOMS if y > 0 else S_ROOMS)[f]:
        if a <= x < b: return r
    return 'corr%d' % f
def _base(r):
    for k in ('secret','stairs','wc'):
        if r.startswith(k): return k
    return r

# ---------------------------------------------------------------- mesh helpers
class Quads:
    """Collects quads per object; faces are written into a K.Piece."""
    def __init__(s): s.p = {}
    def add(s, name, pts, m):
        p = s.p.get(name) or s.p.setdefault(name, K.Piece(name))
        f = p.bm.faces.new([p.bm.verts.new(q) for q in pts]); f.material_index = p._m(m)
    def place(s, name, **k): return s.p[name].place(**k)

def emit(Q, xs, ys, zs, solid, own, matf, skip=None):
    """Surface of a non-uniform voxel grid. Only faces to empty cells (or to another owner) are made, greedily merged: no gaps, no doubles.
    own(x,y,z)->object name, matf(x,y,z,axis,sign,i,j,k)->colour or None."""
    G = [xs, ys, zs]; mid = [[(a+b)/2 for a,b in zip(g,g[1:])] for g in G]; n = solid.shape; idx = np.argwhere(solid)
    owner = {tuple(c): own(*(mid[d][c[d]] for d in range(3))) for c in idx}; planes = {}
    for c in owner:
        for d in range(3):
            for s in (0,1):
                nb = list(c); nb[d] += 1 if s else -1; nb = tuple(nb)
                if owner.get(nb) == owner[c]: continue
                q = [mid[e][c[e]] for e in range(3)]; q[d] = G[d][c[d]+s] + (.01 if s else -.01)
                m = matf(q, d, s, c)
                if m is None: continue
                a, b = [e for e in range(3) if e != d]
                planes.setdefault((owner[c], d, s, c[d]), {})[(c[a],c[b])] = m
    for (o,d,s,l), cells in planes.items():
        a, b = [e for e in range(3) if e != d]
        while cells:
            (i,j) = min(cells); m = cells[(i,j)]; i1 = i; j1 = j
            while cells.get((i,j1+1)) == m: j1 += 1
            while all(cells.get((i1+1,k)) == m for k in range(j,j1+1)): i1 += 1
            for u in range(i,i1+1):
                for v in range(j,j1+1): del cells[(u,v)]
            pts = []
            for u,v in ((G[a][i],G[b][j]),(G[a][i1+1],G[b][j]),(G[a][i1+1],G[b][j1+1]),(G[a][i],G[b][j1+1])):
                q = [0,0,0]; q[a] = u; q[b] = v; q[d] = G[d][l+s]; pts.append(tuple(q))
            if (s == 1) == (d == 1): pts.reverse()
            Q.add(o, pts, m)

def _bp(vals): return sorted({round(float(v),4) for v in vals})
def _fill(arr, G, box, val=True):
    sl = []
    for g,(a,b) in zip(G, box):
        i = [k for k in range(len(g)-1) if (g[k]+g[k+1])/2 > a and (g[k]+g[k+1])/2 < b]
        if not i: return
        sl.append(slice(i[0], i[-1]+1))
    arr[tuple(sl)] = val

# ---------------------------------------------------------------- walls
def walls(f, Q):
    z = Z0[f]; S = .12
    W = [(-60.5,60.5,7.5,8.5),(-60.5,60.5,-8.5,-7.5),(-60.5,60.5,-40.5,-39.5),(-60.5,60.5,39.5,40.5),(-60.5,-59.5,-39.5,39.5),(59.5,60.5,-39.5,39.5)]
    W += [(b-.5,b+.5,8.5,39.5) for _,_,b in N_ROOMS[f][:-1]] + [(b-.5,b+.5,-39.5,-8.5) for _,_,b in S_ROOMS[f][:-1]]
    O = []                                                  # openings: x0,x1,y0,y1,z0,z1, trim cut margin
    for r,c,s in doors(f): y = 8 if s == 'N' else -8; O.append((c-3,c+3,y-.7,y+.7,0,9,.5))
    if f == 1: O += [(-HALL_W/2,HALL_W/2,-8.7,-7.3,0,HALL_H,.5), (-6,6,-40.7,-39.3,0,11,.5)]
    if f == 3: O.append((27.3,28.7,-27,-21,0,9,.5))
    sx, sy = SECRET[f]; O.append((sx-.7,sx+.7,sy-2.5,sy+2.5,0,8,0))
    O += [(c-3,c+3,-40.7,-39.3,4,11,.45) for c in WIN_S[f]] + [(c-3,c+3,39.3,40.7,4,11,.45) for c in WIN_N[f]] + [(45,51,39.3,40.7,10,14.5,.45)]
    xs = [v for w in W for v in (w[0],w[1],w[0]-S,w[1]+S)]; ys = [v for w in W for v in (w[2],w[3],w[2]-S,w[3]+S)] + [12]
    for o in O:
        e = o[6]; along_x = o[1]-o[0] > 2
        if along_x: xs += [o[0],o[1],o[0]-e,o[1]+e]
        else: ys += [o[2],o[3],o[2]-e,o[3]+e]
    for r,a,b in N_ROOMS[f]:
        if r.startswith('wc'): xs += list(np.arange(a+2,b,2)); ys += list(np.arange(10,40,2))
    xs = [v for v in _bp(xs) if -60.5 <= v <= 60.5]; ys = [v for v in _bp(ys) if -40.5 <= v <= 40.5]
    zs = _bp([-2 if f == 1 else -1,-1,0,.5,2.5,5,5.35,4,8,9,10,11,HALL_H,14.5,15])
    G = (xs,ys,zs); shp = tuple(len(g)-1 for g in G); core = np.zeros(shp,bool); trim = np.zeros(shp,bool)
    for w in W:
        out = w[2] < -40 or w[3] > 40 or abs(w[0]) > 59 and abs(w[1]) > 59 and w[1]-w[0] < 2
        _fill(core, G, ((w[0],w[1]),(w[2],w[3]),(-2 if out else 0,15)))
        for a,b in ((0,.5),(5,5.35)): _fill(trim, G, ((w[0]-S,w[1]+S),(w[2]-S,w[3]+S),(a,b)))
    if f > 1: _fill(trim, G, ((36.4,59.6),(12,39.6),(0,.5)), False)       # no skirting above the stair hole
    for o in O:
        _fill(core, G, ((o[0],o[1]),(o[2],o[3]),(o[4],o[5])), False); e = o[6]
        ax = o[1]-o[0] > 2; b = ((o[0]-e,o[1]+e),(o[2],o[3])) if ax else ((o[0],o[1]),(o[2]-e,o[3]+e))
        _fill(trim, G, (*b,(o[4]-(e if o[4] else 0),o[5]+e)), False)
    trim &= ~core
    def own(x,y,zz):
        if y < -39.38: return 'SHELL_wall_S%d' % f
        if y > 39.38 or abs(x) > 59.38: return 'SHELL_wall_out%d' % f
        return 'SHELL_walls%d' % f
    def inw(x,y): return any(w[0] < x < w[1] and w[2] < y < w[3] for w in W)
    def matf(q, d, s, c):
        x,y,zz = q
        if d == 2 and not s and zz < .1: return None                       # bottoms sit on the slab
        if abs(x) > 60.5 or abs(y) > 40.5: return MORTAR
        r = room_at(f,x,y); pal = ROOMWALL.get(_base(r)) or WALL[f]
        if zz < 0 and d < 2: return TRIM if f > 1 and r.startswith('stairs') and y > 12 else None
        if trim[c]:
            return pal[1]
        if d == 2: return TRIM if zz < 14.9 else WALL[f][2]
        if inw(x,y): return pal[1] if _near_secret(f,x,y) else TRIM
        if zz < 5.2:
            if r.startswith('wc'): return pal[0] if (int((x+100)//2)+int((y+100)//2)+int(zz//2.5)) % 2 else 0x7AD3C6
            return pal[0]
        return pal[2]
    emit(Q, xs, ys, zs, core|trim, own, matf)

def _near_secret(f, x, y): sx,sy = SECRET[f]; return abs(x-sx) < .6 and abs(y-sy) < 2.6

def floor(f, Q):
    xs = _bp([-59.5,59.5,36.5]+[v for v in range(-58,60,2)]+[v for r,c,s in doors(f) for v in (c-3,c+3)]+[27.5,28.5])
    ys = _bp([-59.5+20,39.5,7.5,8.5,-7.5,-8.5,12,-27,-21]+list(range(-38,40,2))); zs = [-1,0]
    G = (xs,ys,zs); sol = np.ones((len(xs)-1,len(ys)-1,1),bool)
    if f > 1: _fill(sol, G, ((36.5,59.5),(12,39.5),(-1,0)), False)
    D = doors(f)
    def matf(q, d, s, c):
        x,y,zz = q
        if d < 2: return TRIM if 36 < x < 60 and y > 11 else None if f == 1 else TRIM
        if s == 0: return 0xE9E4D8 if f > 1 else None
        if 7.5 < abs(y) < 8.5 and any(abs(x-dc) < 3 and (sd == 'N') == (y > 0) for _,dc,sd in D): return 0xB07A45
        if f == 3 and 27.5 < x < 28.5 and -27 < y < -21: return C['gold']
        t,n,a,b = FLOOR[_base(room_at(f,x,y))]
        if t == 'plank': return a if int((y+100)//n) % 2 else b
        return a if (int((x+100)//n)+int((y+100)//n)) % 2 else b
    emit(Q, xs, ys, zs, sol, lambda *a: 'SHELL_floor%d' % f, matf)

# ---------------------------------------------------------------- frames, doors
def frame_piece(name, w, h, col, both=True):
    p = K.Piece(name)
    for s in ((-1,1) if both else (-1,)):
        for x in (-1,1): p.box((.5,.24,h), (x*(w/2+.25),s*.6,h/2), col, bevel=.05)
        p.box((w+1.3,.3,.6), (0,s*.63,h+.3), col, bevel=.06)
    return p
def leaf_piece(name, w, h, col, dark, win=True):
    """Door leaf, hinge at the origin, leaf along +X."""
    p = K.Piece(name); p.box((w,.3,h), (w/2,0,h/2+.06), col, bevel=.05)
    for s in (-1,1):
        p.box((w-.5,.06,1.2), (w/2,s*.17,.95), C['gold'], bevel=.02)
        p.box((w-.9,.08,h*.24), (w/2,s*.17,h*.34), dark, bevel=.03)
        if win: p.box((w-1.1,.08,h*.3), (w/2,s*.17,h*.72), C['white'], bevel=.03); p.box((w-1.5,.06,h*.3-.4), (w/2,s*.2,h*.72), K.mat(0xA8DCF0,.15), bevel=.02)
        p.sphere(.26, (w-.32,s*.38,h*.46), C['gold'], seg=8); p.cyl(.1,.1,.3,(w-.32,s*.22,h*.46),C['gold'],(PI/2,0,0),6)
    return p
DOORCOL = {1: ((0x3F9B52,0x2F7A40),(0xD9553F,0xA83E2E)), 2: ((0x3577B5,0x275A8C),(0xF0A23A,0xC47F22)), 3: ((0x6A45A8,0x4C2F80),(0x3F8F6A,0x2C6A4D))}
def openings(f):
    z = Z0[f]; fr = frame_piece('SHELL_doorframe%d' % f, 6, 9, WALL[f][1])
    lv = [leaf_piece('SHELL_doorleaf%d_%d' % (f,i), 2.85, 8.75, a, b) for i,(a,b) in enumerate(DOORCOL[f])]
    for r,c,s in doors(f):
        y = 8 if s == 'N' else -8; fr.place((c,y,z), name='DOORFRAME_'+r)
        if r.startswith('stairs'): continue                                # stairs stay an open archway
        g = 1 if s == 'N' else -1
        for q,n in ((-1,'L'),(1,'R')):                                     # double door: short leaves keep the way to the furniture free
            lv[1 if r in ('wc','wc2','art','cafeteria','music','archive','ante','wild') else 0].place((c+q*3.2,y+g*.8,z), g*PI/2, name='DOOR_%s_%s' % (r,n))
    if f == 1:
        frame_piece('SHELL_hallframe',HALL_W,HALL_H,WALL[1][1]).place((0,-8,0), name='DOORFRAME_hall')
    if f == 3:
        p = frame_piece('SHELL_bossframe',6,9,C['gold']); p.place((28,-24,z), PI/2, name='DOORFRAME_principal')
        l = leaf_piece('SHELL_bossleaf',2.85,8.75,0x7A2F22,0x5A2018,False)
        for t in (-1,1): l.sign('BOSS',2.1,1.2,(1.42,t*.2,6.6),C['gold'],0x5A2018,(PI/2,0,0) if t < 0 else (PI/2,0,PI))
        for q,n in ((1,'L'),(-1,'R')): l.place((28.8,-24+q*3.2,z), 0, name='DOOR_principal_'+n)

# ---------------------------------------------------------------- secret doors (front faces -Y locally, hinge = origin at the left bottom corner)
def secret_doors(f):
    sx, sy = SECRET[f]; z = Z0[f]; p = K.Piece('SECRETDOOR_%d' % f); rnd = random.Random(f)
    pur = ROOMWALL['secret']
    if f == 1:                                                             # copies the toilet wall
        pal = ROOMWALL['wc']; p.box((4.9,.8,7.92), (2.5,.02,3.98), pal[2], bevel=0)
        for i in range(4):                                                 # same 2-stud tile raster as the wall
            x0,x1 = [(.05,.5),(.5,2.5),(2.5,4.5),(4.5,4.95)][i]
            for j in range(2):
                col = pal[0] if (int((19.5+100)//2)+int((sy+2.5-(x0+x1)/2+100)//2)+j) % 2 else 0x7AD3C6
                zl = .5 if j == 0 else 2.5; zh = 2.5 if j == 0 else 5
                odd = i == 1 and j == 1                                    # one tile sticks out: the push button
                p.box((x1-x0-(.12 if odd else 0),.24 if odd else .12,zh-zl-(.12 if odd else 0)), ((x0+x1)/2,-.44 if not odd else -.5,(zl+zh)/2), col, (0,.05 if odd else 0,0), .02)
        for a,b in ((0.03,.5),(5,5.35)): p.box((4.9,.24,b-a), (2.5,-.5,(a+b)/2), pal[1], bevel=0)
    elif f == 2:
        w = C['wood']; p.box((4.9,.9,7.9), (2.5,.02,3.97), 0x5A3820, bevel=0)
        p.box((5.9,.3,8.6), (2.5,-.68,4.32), 0x6B4226, bevel=.03)
        for x in (-.3,5.3): p.box((.35,1.5,8.6), (x,-1.55,4.32), w, bevel=.06)
        for i in range(5): p.box((5.4,1.4,.28), (2.5,-1.52,.35+i*2.02), w, bevel=.04)
        for i in range(4):
            x = -.05
            while x < 4.75:
                bw = rnd.uniform(.28,.5); h = rnd.uniform(1.15,1.6)
                if x+bw > 5.05: break
                p.box((bw-.03,1,h), (x+bw/2,-1.5,.5+i*2.02+h/2), rnd.choice([C['red'],C['blue'],C['green'],C['yellow'],C['orange'],C['purple']]), bevel=.04); x += bw
        p.box((6.2,1.8,.4), (2.5,-1.5,8.8), w, bevel=.1)
    else:
        g = 0x8E9C86; p.box((4.9,.9,7.9), (2.5,.02,3.97), 0x55604F, bevel=0)
        for k in range(2):
            x = 1.13+k*2.74; p.box((2.7,1.2,8.5), (x,-1.15,4.27), g, bevel=.08)
            for i in range(4):
                p.box((2.4,.14,1.86), (x,-1.78,1.15+i*2.05), 0xA5B29C, bevel=.05); p.box((.9,.16,.16), (x,-1.92,1.45+i*2.05), C['dark'], bevel=.03); p.box((.8,.05,.36), (x,-1.87,1.0+i*2.05), C['white'], bevel=.01)
        p.text('TOP SECRET', .3, (1.13,-1.9,8.0), C['red'], width=1.9, depth=.06)
        p.leaf((3.9,-1.85,5.9), .4, C['leafB'], -1.2)
    p.box((4.7,.1,7.7), (2.5,.46,3.95), pur[0], bevel=0)
    p.box((.24,.24,1.6), (.7,.6,4), C['gold'], bevel=.05)
    p.place((sx,sy+2.5,z), -PI/2, name='SECRETDOOR_%d' % f)
    K.marker('SECRETDOOR_%d_TRIGGER' % f, (sx-3,sy,z+3), 'SPHERE', .8)

# ---------------------------------------------------------------- ceilings
def ceiling(f, Q):
    z = Z0[f]+15; lamp = K.Piece('SHELL_lamp%d' % f); lamp.box((6.4,2.6,.28), (0,0,-.14), 0xD8DCE0, bevel=.06); lamp.box((6,2.2,.12), (0,0,-.32), K.mat(0xFFF6DC if f < 3 else 0xF0FFD0,.4,emit=2.2), bevel=.04)
    R = [('corr%d'%f,-60,60,-8,8)] + [(r,a,b,8,40) for r,a,b in N_ROOMS[f]] + [(r,a,b,-40,-8) for r,a,b in S_ROOMS[f]]
    for r,a,b,c,d in R:
        if r.startswith('stairs') and f < 3: d = 12.5
        col = {'secret':0x4A2C86}.get(_base(r), {1:0xFBF7EA,2:0xEAF4F6,3:0xE9E2F0}[f]); n = 'SHELL_ceil%d' % f
        x0,x1,y0,y1 = a+.5,b-.5,c+.5,d-.5; lo = z-.12
        if r == 'store3':                                                 # four strips around the hatch
            h0,h1,h2,h3 = HATCH
            for u0,u1,v0,v1 in ((x0,h0,y0,y1),(h1,x1,y0,y1),(h0,h1,y0,h2),(h0,h1,h3,y1)):
                Q.add(n, [(u0,v0,lo),(u0,v1,lo),(u1,v1,lo),(u1,v0,lo)], col); Q.add(n, [(u0,v0,z-.001),(u1,v0,z-.001),(u1,v1,z-.001),(u0,v1,z-.001)], col)
            for j in (0,1): lamp.place((28,16+16*j,lo+.01))
            continue
        Q.add(n, [(x0,y0,lo),(x0,y1,lo),(x1,y1,lo),(x1,y0,lo)], col)
        if d == 12.5: Q.add(n, [(x0,y1,lo),(x0,y1,z),(x1,y1,z),(x1,y1,lo)], TRIM); Q.add(n,[(x0,y0,z-.001),(x1,y0,z-.001),(x1,y1,z-.001),(x0,y1,z-.001)],col)
        else: Q.add(n, [(x0,y0,z-.001),(x1,y0,z-.001),(x1,y1,z-.001),(x0,y1,z-.001)], col)
        if d == 12.5 or _base(r) == 'secret': continue
        nx = max(1,round((b-a)/15)); ny = 1 if r.startswith('corr') else 2
        for i in range(nx):
            for j in range(ny): lamp.place((a+(b-a)*(i+.5)/nx, c+(d-c)*(j+.5)/ny, lo+.01))

# ---------------------------------------------------------------- stairs
def stair_piece(f):
    """Both flights from floor f to f+1 (world coordinates in x/y, z relative to the floor)."""
    p = K.Piece('SHELL_stairs%d' % f); acc = WALL[f][0]; tr = 0xF1E8D6
    def quad(pts, m, flip=False):
        g = p.bm.faces.new([p.bm.verts.new(q) for q in (pts[::-1] if flip else pts)]); g.material_index = p._m(m)
    def flight(x0, x1, up):                                               # up: A (north) else B (south)
        for i in range(16):
            y0 = 12+1.2*i; y1 = y0+1.2
            if up: t = .5*(i+1); b0 = max(0,-1+.5*i) if f == 1 else -1+.5*i; b1 = max(0,-1+.5*(i+1)) if f == 1 else -1+.5*(i+1); yr = y0; tp = t-.5
            else: t = 16-.5*i; b0 = 15-.5*i; b1 = b0-.5; yr = y1; tp = t-.5
            quad([(x0,y0,t),(x1,y0,t),(x1,y1,t),(x0,y1,t)], tr)
            yn = y0+.16 if up else y1-.16
            quad([(x0,yr,tp),(x1,yr,tp),(x1,yr,t),(x0,yr,t)], acc, not up)
            quad([(x0,y1,b1),(x1,y1,b1),(x1,y0,b0),(x0,y0,b0)], WALL[f][2])
            for x,s in ((x0,0),(x1,1)): quad([(x,y0,b0),(x,y1,b1),(x,y1,t),(x,y0,t)], tr, not s)
        # yellow nosings
        for i in range(16):
            t = .5*(i+1) if up else 16-.5*i; y = 12+1.2*i+.11 if up else 12+1.2*(i+1)-.11
            p.box((x1-x0-.7,.24,.06), ((x0+x1)/2,y,t+.012), C['yellow'], bevel=0)
    flight(37,47,True); flight(49,59,False)
    def prism(x0, x1, prof, m):
        n = len(prof); quad([(x0,y,z) for y,z in prof], m, True); quad([(x1,y,z) for y,z in prof], m)
        for (ya,za),(yb,zb) in zip(prof, prof[1:]+prof[:1]): quad([(x0,ya,za),(x0,yb,zb),(x1,yb,zb),(x1,ya,za)], m)
    wood = WALL[f][1]; low = 0 if f == 1 else -1.02
    A = [(12.02,.0 if f == 1 else -1.02),(14.4 if f == 1 else 12.03,0 if f == 1 else -1.02),(31.18,6.96),(31.18,8.9),(12.02,1.0)]
    B = [(12.02,14.96),(31.18,6.96),(31.18,8.95),(12.02,16.95)]
    prism(36.5,37,A,wood); prism(47,47.4,A,wood); prism(48.6,49,B,wood); prism(59,59.5,B,wood)
    p.box((23,8.3,1), (48,35.35,7.5), tr, bevel=0)                                       # landing
    p.box((1.2,.4,1.9), (48,31.32,8.05), wood, bevel=.04)
    # railings (inner sides + landing gap)
    gold = K.mat(C['yellow'],.35); dn = K.mat(0xC98A1E,.4)
    for x,za,zb in ((47.2,.9,8.9),(48.8,16.9,8.9)):
        g = lambda y: za+(zb-za)*(y-12)/19.2
        for k in range(9):
            y = 12.4+k*2.3; p.box((.22,.22,2.6), (x,y,g(y)+1.2), gold if k%8 else dn, bevel=.03)
        for h in (1.4,2.5): p.tube([(x,12.2,g(12.2)+h),(x,31.0,g(31.0)+h)], .16 if h > 2 else .1, gold, 8)
    for h in (1.4,2.5): p.tube([(47.2,31,8.86+h),(47.6,31.4,8.9+h),(48.4,31.4,8.9+h),(48.8,31,8.86+h)], .16 if h > 2 else .1, gold, 8)
    return p
def roof_ladder():
    p = K.Piece('SHELL_roofladder'); y = HATCH[3]-.35; g = K.mat(C['yellow'],.35); x = (HATCH[0]+HATCH[1])/2; w = 39.5-y
    for t in (-1.2,1.2):
        p.box((.26,.34,18.9),(t,0,9.45),g,bevel=.05)
        for z in (3,8,13): p.box((.2,w,.2),(t,w/2,z),C['metal'],bevel=.03)
    for k in range(18): p.cyl(.13,.13,2.3,(0,0,.8+k),0xC98A1E,(0,PI/2,0),8)
    p.place((x,y,32)); K.marker('LADDER_Roof',(x,y-1.2,32),'ARROWS',2); K.marker('LADDER_Roof_Top',(x,HATCH[2]-1.8,48),'ARROWS',2)
def guard(name, L):
    """Straight guard rail along X, length L, centre origin."""
    p = K.Piece(name); g = K.mat(C['yellow'],.35); n = max(1,int(L/1.6))
    for i in range(n+1): p.box((.24,.24,3.6), (-L/2+.15+(L-.3)*i/n,0,1.8), g, bevel=.03)
    for h in (.5,2,3.6): p.box((L,.3,.26), (0,0,h), g, bevel=.06)
    return p
def stairs():
    top = K.coll('SHELL_STAIRS')
    for f in (1,2):
        K.coll('SHELL_STAIRS_%d' % f, top); z = Z0[f]; stair_piece(f).place((0,0,z))
        s = K.Piece('SHELL_landing_sign%d' % f); s.sign(['FLOOR %d' % (f+1),'KEEP LEFT. RUN RIGHT.' if f == 1 else 'ARE YOU SURE?'],8,2.6,(0,-.1,0),(0x2E7D4F,0x7A3FA8)[f-1],0xFFF3C0,border=0xFFF3C0); s.place((41,39.4,z+12))
        K.light((48,30,z+13.5),1100,name='LIGHT_stairs%d_1' % f); K.light((48,24,z+5),500,name='LIGHT_stairs%d_2' % f)
        K.marker('LOOT_stairs%d_1' % f, (54,34,z+(0 if f == 1 else 8))); K.marker('SPAWN_Zombie_stairs%d_1' % f, (54,35.5,z+8) if f == 1 else (48,35.5,z+8))
        b = K.Piece('SHELL_floorbadge%d' % f); b.cyl(1.9,1.9,.3,(0,-.16,0),WALL[f][1],(PI/2,0,0),28); b.cyl(1.6,1.6,.16,(0,-.33,0),C['white'],(PI/2,0,0),28); b.text(str(f),2.6,(0,-.44,0),WALL[f][1]); b.place((59.36,20,z+5.5 if f == 1 else z+3.5),-PI/2)
    K.coll('SHELL_STAIRS_2'); guard('SHELL_guard_gap',2).place((48,11.7,16))
    K.coll('SHELL_STAIRS_3', top); guard('SHELL_guard_f3',12.6).place((42.8,11.7,32)); K.light((48,24,45),1100,name='LIGHT_stairs3_1'); roof_ladder()

# ---------------------------------------------------------------- facade
def window_piece(name, w, h, both=True):
    """Outside = -Y, origin = centre of the opening."""
    p = K.Piece(name); f = 0xF4EFE0
    for x in (-1,1): p.box((.45,.34,h+.9), (x*(w/2+.225),-.65,0), f, bevel=.05)
    p.box((w,.34,.45), (0,-.65,h/2+.225), f, bevel=.05); p.box((w+1.5,.8,.5), (0,-.85,-h/2-.25), f, bevel=.08)
    if both:
        for x in (-1,1): p.box((.42,.2,h+.84), (x*(w/2+.21),.58,0), f, bevel=.04)
        p.box((w,.2,.42), (0,.58,h/2+.21), f, bevel=.04); p.box((w+1.2,.5,.3), (0,.72,-h/2-.15), f, bevel=.05)
        for x in (-1,1): p.box((.26,.5,h-.02), (x*(w/2-.14),0,0), f, bevel=.03)
        for zz in (-1,1): p.box((w-.54,.5,.26), (0,0,zz*(h/2-.14)), f, bevel=.03)
        p.box((.26,.36,h-.54), (0,0,0), f, bevel=.03)
        for x in (-1,1): p.box((w/2-.42,.34,.24), (x*(w/4-.075),0,.3), f, bevel=.03)
        p.box((w-.4,.07,h-.4), (0,0,0), K.mat(0xAEE3F5,.08,alpha=.28), bevel=0)
    else:
        p.box((w,.2,h), (0,-.56,0), 0x3A2A4A, bevel=0)
        for i,(zz,a) in enumerate(((-2.2,.06),(-.6,-.09),(1.1,.05),(2.6,-.04))): p.box((w+.3,.2,1.1), (0,-.86-.02*(i%2),zz), (0xB5803F,0xA06C34)[i%2], (0,a,0), .05)
    return p
def brick_skin(name, L, f, cuts, seed):
    """Real raised bricks on a wall of length L (local x), outside = -Y at y=0, z relative to the floor."""
    p = K.Piece(name); R = random.Random(seed); H = 14.7/11; ms = [p._m(m) for m in BRICKS]; bm = p.bm
    for r in range(11):
        z0 = r*H+.05; z1 = (r+1)*H-.05; seg = [(-L/2,L/2)]
        for a,b,c,d in cuts:
            if z1 > c and z0 < d: seg = [q for s0,s1 in seg for q in ((s0,min(s1,a)),(max(s0,b),s1)) if q[1]-q[0] > .25]
        for a,b in seg:
            g = -L/2-(1.5 if r%2 else 0)
            while g < b:
                x0 = max(a,g+.05); x1 = min(b,g+2.95); g += 3
                if x1-x0 < .2: continue
                e = .05; v = [bm.verts.new(q) for q in ((x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1),(x0+e,-.12,z0+e),(x1-e,-.12,z0+e),(x1-e,-.12,z1-e),(x0+e,-.12,z1-e))]; m = R.choice(ms)
                for i in ((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([v[k] for k in i]).material_index = m
    return p
def facade(Q):
    N = K.coll('SHELL_FACADE'); S = K.coll('SHELL_FACADE_S')
    win = window_piece('SHELL_window',6,7); wst = window_piece('SHELL_window_stairs',6,4.5); brd = window_piece('SHELL_window_boarded',6,7,False)
    corn = K.Piece('SHELL_cornice_long'); corn.box((123,1.1,1.2), (0,-.52,0), STONE, bevel=.1); corn.box((122.4,.76,.35), (0,-.36,-.76), 0xD9CDB2, bevel=.05)
    cors = K.Piece('SHELL_cornice_side'); cors.box((80.9,1.1,1.2), (0,-.52,0), STONE, bevel=.1); cors.box((80.9,.76,.35), (0,-.36,-.76), 0xD9CDB2, bevel=.05)
    quo = K.Piece('SHELL_quoins')
    for i in range(7):
        a,b = ((2.6,1.6),(1.6,2.6))[i%2]; zq = 1.1+i*2.05                   # two plates, so nothing reaches into the rooms
        quo.box((a+.25,.6,1.9),(a/2-.125,.05,zq),STONE,bevel=.08); quo.box((.6,b-.2,1.9),(.05,b/2+.1,zq),STONE,bevel=.08)
    for f in (1,2,3):
        z = Z0[f]
        def cuts(side):
            c = [(x-3.6,x+3.6,3.45,11.45) for x in (WIN_S if side == 'S' else WIN_N)[f]] + [(x-3.6,x+3.6,3.45,11.45) for s,g,x in BOARDED if s == side and g == f]
            if side == 'N': c.append((44.4,51.6,9.4,14.95))
            elif f == 1: c.append((-6.6,6.6,-1,11.6))
            return c if side == 'S' else [(-b,-a,u,v) for a,b,u,v in c]
        for side,par in (('S',S),('N',N)):
            K.coll('SHELL_FACADE_%s%d' % (side if side == 'S' else 'O',f), par); y = -40.5 if side == 'S' else 40.5; rz = 0 if side == 'S' else PI
            brick_skin('SHELL_bricks_%s%d' % (side,f),121,f,cuts(side),f*10+(side == 'N')).place((0,y,z),rz)
            Q.place('SHELL_wall_%s%d' % ('S' if side == 'S' else 'out',f), loc=(0,0,z))
            for x in (WIN_S if side == 'S' else WIN_N)[f]: win.place((x,y*40/40.5,z+7.5),rz)
            for s,g,x in BOARDED:
                if s == side and g == f: brd.place((x,y*40/40.5,z+7.5),rz)
            if side == 'N':
                wst.place((48,40,z+12.25),PI)
                bw = brick_skin('SHELL_bricks_WE%d' % f,81,f,[],f*10+5)
                for s in (-1,1):
                    bw.place((s*60.5,0,z),s*PI/2)
                    if f < 3: cors.place((s*60.5,0,z+15.3),s*PI/2)
            if f < 3: corn.place((0,y,z+15.3),rz)
            for s in (-1,1):
                if side == 'S': quo.place((s*60.5,-40.5,z),0 if s < 0 else PI/2)
                else: quo.place((s*60.5,40.5,z),-PI/2 if s < 0 else PI)
            if f == 1:                                                    # stone plinth, leaves the main door free
                p = K.Piece('SHELL_plinth_'+side); 
                for a,b in (((-60.9,-6.6),(6.6,60.9)) if side == 'S' else ((-60.9,60.9),)): p.box((b-a,.45,2.95), ((a+b)/2,-.2,-.52), STONE, bevel=.08)
                p.place((0,y,0),rz)
                if side == 'N':
                    q = K.Piece('SHELL_plinth_side'); q.box((80.95,.45,2.95),(0,-.2,-.52),STONE,bevel=.08)
                    for s in (-1,1): q.place((s*60.5,0,0),s*PI/2)
    K.coll('SHELL_FACADE_S2')                                             # school crest clock above the entrance
    c = K.Piece('SHELL_facade_clock'); c.cyl(3.4,3.4,.7,(0,-.35,0),STONE,(PI/2,0,0),36); c.cyl(2.9,2.9,.2,(0,-.75,0),K.mat(0xFFF6D8,.5,emit=.5),(PI/2,0,0),36)
    for k in range(12): a = k*PI/6; c.box((.2,.1,.6 if k%3 == 0 else .35),(math.sin(a)*2.4,-.88,math.cos(a)*2.4),C['dark'],(0,a,0),.02)
    c.box((.28,.1,1.6),(math.sin(.9)*.7,-.92,math.cos(.9)*.7),C['red'],(0,.9,0),.03); c.box((.22,.1,2.2),(math.sin(-.5)*1,-1.0,math.cos(-.5)*1),C['dark'],(0,-.5,0),.03); c.sphere(.3,(0,-1,0),C['gold'],seg=10)
    c.place((0,-40.5,24))

# ---------------------------------------------------------------- entrance
def entrance():
    K.coll('SHELL_ENTRANCE'); p = K.Piece('SHELL_portico'); y0 = -40.62
    p.box((22,9.52,2), (0,y0-4.64,-1), STONE, bevel=.04)
    p.box((24.4,10.6,1.75), (0,y0-5.3+.02,-1.05), 0xD9CDB2, bevel=.06)                      # lower step, top -0.175; grass is -0.5
    p.box((11,8.2,.06), (0,y0-4.6,.03), 0xC8453C, bevel=0)
    for x in (-9.4,9.4):
        for y in (y0-1.4,y0-8.2):
            p.box((2.1,2.1,.6),(x,y,.3),C['white'],bevel=.08); p.cyl(.82,.72,10.6,(x,y,5.9),C['white'],seg=20); p.box((2.1,2.1,.6),(x,y,11.4),C['white'],bevel=.08)
    p.box((23.4,10.4,1.5),(0,y0-4.95,12.45),STONE,bevel=.12); p.box((24.4,11,.5),(0,y0-5.2,13.45),0xD9CDB2,bevel=.08)
    p.text('WELCOME (BACK)',1.05,(0,y0-10.2,12.45),0x23406E,width=20,depth=.12)
    p.box((5,2,.2),(0,y0-4.6,11.62),K.mat(0xFFF6DC,.4,emit=2.5),bevel=.04); p.place()
    fr = K.Piece('SHELL_mainframe'); w = 0xF4EFE0
    for s in (-1,1):
        for x in (-1,1): fr.box((.6,.3,11.1),(x*6.3,s*.64,5.55),w,bevel=.06)
        fr.box((13.6,.36,.6),(0,s*.66,11.32),w,bevel=.06)
    fr.place((0,-40,0),name='DOORFRAME_main')
    l = leaf_piece('SHELL_mainleaf',5.9,10.75,0xD13A33,0x9E2822); l.box((.24,.24,2.6),(5.1,-.45,5.2),C['gold'],bevel=.05)
    l.place((-6.25,-39.1,0),PI/2,name='DOOR_main_L'); l.place((6.25,-39.1,0),PI/2,name='DOOR_main_R')
    K.light((0,-46,10.5),700,name='LIGHT_entrance_1'); K.marker('SPAWN_Players',(0,-56,GROUND+.2),'ARROWS',2)
GROUND = -.5                                                              # grass level of outside.py

# ---------------------------------------------------------------- roof
def roof():
    K.coll('SHELL_ROOF'); p = K.Piece('SHELL_roof')
    h0,h1,h2,h3 = HATCH
    for a,b,c,d in ((-60.5,h0,-40.5,40.5),(h1,60.5,-40.5,40.5),(h0,h1,-40.5,h2),(h0,h1,h3,40.5)): p.box((b-a,d-c,1),((a+b)/2,(c+d)/2,47.5),0x9AA3A8,bevel=0)
    for s in (-1,1): p.box((121,1,2.5),(0,s*40,49.25),0xB84A35,bevel=0); p.box((1,79,2.5),(s*60,0,49.25),0xB84A35,bevel=0)
    for s in (-1,1):
        p.box((123.6,2.2,.9),(0,s*40.4,50.9),STONE,bevel=.12); p.box((2.2,78.6,.9),(s*60.4,0,50.9),STONE,bevel=.12)
        p.box((123.4,1.3,1.6),(0,s*41.1,47.2),STONE,bevel=.12); p.box((1.3,80.9,1.6),(s*61.1,0,47.2),STONE,bevel=.12)
    for x,y in ((24,18),(24,-14),(46,6)):
        p.box((7,5,3.4),(x,y,49.7),0xC9D0D4,bevel=.12); p.cyl(1.7,1.7,.4,(x-1.2,y,51.5),0x5A6470,seg=20)
        for k in range(4): p.box((3,.35,.12),(x-1.2,y,51.76),0x8A93A0,(0,0,k*PI/4),.02)
    for x,y in ((-46,20),(-46,-20),(40,28)): p.cyl(.9,.9,3,(x,y,49.5),0x9AA3A8,seg=14); p.cyl(1.5,.4,1,(x,y,51.4),0x6E7880,seg=14)
    p.place()
    q = K.Piece('SHELL_hatchrim'); cx,cy = (h0+h1)/2,(h2+h3)/2; Y = 0xF0B23A                # lines the hole, 0.5 high on the roof
    for t in (-1,1): q.box((.34,h3-h2+.6,1.66),(cx+t*((h1-h0)/2+.13),cy,47.67),Y,bevel=.05); q.box((h1-h0-.08,.34,1.66),(cx,cy+t*((h3-h2)/2+.13),47.67),Y,bevel=.05)
    q.place()
    q = K.Piece('ROOFHATCH_lid'); q.box((5.6,5.6,.3),(-2.8,0,.15),0x3577B5,bevel=.08); q.box((4.6,4.6,.12),(-2.8,0,.34),0x5A9AD6,bevel=.04); q.box((.3,1.6,.3),(-5.2,0,-.12),C['gold'],bevel=.05)
    q.text('MIND YOUR HEAD',.6,(-2.8,0,-.02),C['yellow'],(PI,0,-PI/2),width=4.6)
    q.place((h1+.36,cy,48.52),(0,1.8,0))                                   # origin = hinge; rotation (0,0,0) = closed
    s = K.Piece('SHELL_bigsign'); s.box((53,.9,9.4),(0,0,0),C['gold'],bevel=.15); s.box((52,.5,8.4),(0,-.35,0),0x1F3A6E,bevel=.1)
    s.text('RIDGEMOOR ELEMENTARY',5,(0,-.75,.3),K.mat(0xFFF6D8,.5,emit=1.4),width=48,depth=.4)
    for x in range(-24,25,4): s.sphere(.32,(x,-.65,-3.6),K.mat(0xFFE08A,.4,emit=3),seg=8)
    for x in (-20,0,20): s.box((.8,.8,10.5),(x,.8,-1.2),0x5A6470,bevel=.06); s.box((.6,7.6,.6),(x,3.4,-2.2),0x5A6470,(-.75,0,0),.05)
    s.place((22,-40.3,56.0)); K.light((22,-47,57),900,name='LIGHT_sign_1')

# ---------------------------------------------------------------- corridor pieces (back at y=0 on the wall, front = -Y)
def locker(name, col, dark, seed, opened=False, mess=0):
    p = K.Piece(name); R = random.Random(seed); T = .14                     # keeps clear of the skirting
    p.box((1.96,1.3,.4),(0,-T-.65,.2),dark,bevel=.04)
    if not opened:
        p.box((1.96,1.3,7.7),(0,-T-.65,4.25),col,bevel=.06); p.box((1.7,.12,7.2),(0,-T-1.33,4.25),col,bevel=.05)
        for k in range(3): p.box((1,.06,.1),(0,-T-1.4,7+k*.28),dark,bevel=0); p.box((1,.06,.1),(0,-T-1.4,1.1+k*.28),dark,bevel=0)
        p.box((.22,.2,.8),(.6,-T-1.46,4.2),0xD5DBE2,bevel=.04); p.box((.7,.05,.36),(0,-T-1.4,6.1),C['white'],bevel=.01)
        if mess:
            p.box((.8,.04,.8),(-.25,-T-1.41,5),R.choice([0xFFE066,0xFF9ECF,0x9BE8FF]),(0,R.uniform(-.2,.2),0),0); p.sphere(.1,(-.35,-T-1.44,5.1),C['dark'],seg=6); p.sphere(.1,(-.1,-T-1.44,5.1),C['dark'],seg=6)
    else:
        for x in (-.92,.92): p.box((.12,1.3,7.7),(x,-T-.65,4.25),col,bevel=.02)
        p.box((1.76,.12,7.7),(0,-T-.06,4.25),dark,bevel=0)
        for z in (.46,5.2,8.04): p.box((1.76,1.18,.14),(0,-T-.7,z),col,bevel=.02)
        x = -.7
        for k in range(4): h = R.uniform(1,1.5); p.box((.26,.8,h),(x,-T-.6,5.27+h/2),[C['red'],C['blue'],C['yellow'],C['green']][k],bevel=.03); x += .3
        p.box((1.2,.8,.9),(0,-T-.65,1),C['orange'],bevel=.1); p.sphere(.5,(.1,-T-.7,1.95),C['pink'],seg=10); p.leaf((.5,-T-1,5.3),.35,C['leafB'],-.8)
        a = -1.9; c,s = math.cos(a),math.sin(a); hx,hy = -.95,-T-1.34
        p.box((1.8,.1,7.2),(hx+c*.9,hy+s*.9,4.25),col,(0,0,a),.04); p.box((.9,.05,1.1),(hx+c*.9+.06,hy+s*.9-.03,5.4),0xFFE066,(0,0,a),.01)
    return p
def board(name, title, notes, seed, w=7):
    p = K.Piece(name); R = random.Random(seed); p.box((w,.2,4.4),(0,-.1,0),C['wood'],bevel=.08); p.box((w-.5,.12,3.9),(0,-.19,0),0xD9AE74,bevel=.02)
    p.sign(title,w-1.4,.75,(0,-.32,1.45),0x23406E,0xFFF3C0)
    cols = [0xFFF7D6,0xFFD1E3,0xCDEBFF,0xD8F5B8]; n = len(notes)
    for i,t in enumerate(notes):
        x = -w/2+.55+(w-1.1)*(i+.5)/n; r = R.uniform(-.07,.07); y = -.28-.015*i
        p.box(((w-1.4)/n,.05,2.3),(x,y,-.4),cols[i%4],(0,r,0),.01)
        for j,l in enumerate(t.split('|')): p.text(l,.42,(x,y-.04,.2-j*.55),C['dark'],width=(w-1.9)/n,depth=.02)
        p.sphere(.12,(x,y-.06,.62),C['red'],seg=6)
    return p
def clock(name, t):
    p = K.Piece(name); p.cyl(1.05,1.05,.3,(0,-.15,0),C['dark'],(PI/2,0,0),24); p.cyl(.9,.9,.1,(0,-.32,0),C['white'],(PI/2,0,0),24)
    for k in range(12): a = k*PI/6; p.box((.07,.04,.2),(math.sin(a)*.72,-.38,math.cos(a)*.72),C['dark'],(0,a,0),0)
    for a,l,w,m in ((t,.45,.12,C['dark']),(t*12%6.28,.68,.08,C['red'])): p.box((w,.05,l),(math.sin(a)*l/2,-.4,math.cos(a)*l/2),m,(0,a,0),0)
    return p
def flower(p, loc, r, col, d=(0,-1,0)):
    x,y,z = loc
    for k in range(5):
        a = k/5*2*PI; p.sphere(r*.55,(x+math.cos(a)*r*.6,y,z+math.sin(a)*r*.6),col,(1,.35,.75),(0,-a,0),8)
    p.sphere(r*.36,(x,y-r*.15,z),K.mat(C['gold'],emit=.6),seg=8)
def vine(name, h, r, seed, leaves=26, wob=.7, flowers=2, col=None):
    """Climbs a wall: back at y=0, from z=0 to h."""
    p = K.Piece(name); R = random.Random(seed); n = 9
    P = [(math.sin(i*1.3+seed)*wob*(.35+.65*i/n),-r-.05-abs(math.sin(i*2.1))*.12,h*i/n) for i in range(n+1)]
    p.curve(P,r,C['leafA'],4,r_end=r*.45)
    for i in range(leaves):
        t = (i+.5)/leaves*n; k = min(int(t),n-1); u = t-k; q = [P[k][d]*(1-u)+P[k+1][d]*u for d in range(3)]; s = 1 if i%2 else -1
        p.leaf((q[0]+s*r*.6,q[1]-r*.4,q[2]),R.uniform(.45,.7)*(1+r),R.choice([C['leafB'],C['leafB'],C['leafA'],C['leafC']]),(-.35 if s > 0 else PI+.35)+R.uniform(-.25,.15),R.uniform(-.2,.8))
    for i in range(flowers): k = 2+i*3; flower(p,(P[k][0],P[k][1]-r-.25,P[k][2]),.6+r*.5,R.choice([C['pink'],0xFFD23E,0xB98CFF]))
    return p
def garland(name, L, r, seed, leaves):
    p = K.Piece(name); R = random.Random(seed); n = 8; P = [(-L/2+L*i/n,-r-.08,(math.sin(i*PI*.5)*.45-.2) if 0 < i < n else 0) for i in range(n+1)]
    p.curve(P,r,C['leafA'],3)
    for i in range(leaves):
        t = (i+.5)/leaves*n; k = min(int(t),n-1); u = t-k; q = [P[k][d]*(1-u)+P[k+1][d]*u for d in range(3)]
        p.leaf((q[0],q[1]-.1,q[2]),R.uniform(.45,.85),R.choice([C['leafB'],C['leafA'],C['leafC']]),-PI/2+R.uniform(-1.2,1.2),R.uniform(-1.3,.2))
    flower(p,(-L*.2,-r-.5,.1),.7,C['pink']); flower(p,(L*.3,-r-.5,-.1),.6,0xFFD23E); return p
def hanging(name, seed, h):
    p = K.Piece(name); R = random.Random(seed)
    for j in range(3):
        x = -1.6+j*1.6; l = h*R.uniform(.55,1); p.curve([(x,0,0),(x+.3,.2,-l*.4),(x-.2,-.1,-l*.75),(x+.1,0,-l)],.13,C['leafA'],3,seg=6,r_end=.06)
        for k in range(7): p.leaf((x,0,-l*(k+.6)/7.4),R.uniform(.4,.65),R.choice([C['leafB'],C['leafA'],C['leafC']]),R.uniform(0,6.28),-.5)
    p.sphere(.32,(0,0,-h*.52),K.mat(C['glow'],.4,emit=1.5),seg=8); return p
def clump(name, seed, n=12, s=.9):
    """Low plant at the wall foot (max 1.7 deep)."""
    p = K.Piece(name); R = random.Random(seed)
    for i in range(n): p.leaf((R.uniform(-.7,.7),-.55,.12),R.uniform(.55,1)*s,R.choice([C['leafB'],C['leafA'],C['leafC']]),-PI/2+R.uniform(-1.45,1.45),R.uniform(.75,1.35))
    flower(p,(.1,-.95,1.6),.55,R.choice([C['pink'],0xB98CFF])); p.tube([(.1,-.5,0),(.1,-.75,.9),(.1,-.85,1.6)],.08,C['leafA'],6); return p
def bench():
    p = K.Piece('SHELL_bench')
    for x in (-1.9,1.9): p.box((.35,1.3,1.6),(x,-.95,.8),C['metal'],bevel=.05)
    for k in range(3): p.box((4.6,.42,.24),(0,-.5-k*.46,1.7),C['wood'],bevel=.05)
    return p
def fountain():
    p = K.Piece('SHELL_waterfountain'); p.box((2.2,1.3,3.2),(0,-.8,1.9),0xB8C6D2,bevel=.12); p.box((2,1.1,.3),(0,-.85,3.6),C['metal'],bevel=.08); p.box((1.5,.75,.1),(0,-.85,3.76),0x3E9BD8,bevel=.03)
    p.tube([(-.6,-.5,3.7),(-.6,-.5,4.3),(-.3,-.75,4.45),(-.1,-.9,4.3)],.09,C['metal'],8); p.box((2.2,.2,1),(0,-.1,5.0),0x3577B5,bevel=.05); p.text('DO NOT WATER PLANTS',.3,(0,-.24,5),C['white'],width=2); return p
def bin_():
    p = K.Piece('SHELL_bin'); p.cyl(.75,.95,2.3,(0,-1.15,1.15),0x3F9B52,seg=16); p.cyl(1.02,1.02,.22,(0,-1.15,2.35),0x2C6E3A,seg=16); p.box((.7,.5,.5),(.1,-1.1,2.6),C['white'],(.4,.5,.2),.05); return p
def extinguisher():
    p = K.Piece('SHELL_extinguisher'); p.box((1.5,.14,2.6),(0,-.09,0),C['white'],bevel=.04); p.cyl(.36,.36,1.6,(0,-.55,-.1),C['red'],seg=14); p.sphere(.36,(0,-.55,.7),C['red'],seg=12); p.box((.5,.3,.2),(0,-.6,1.08),C['dark'],bevel=.03); p.tube([(.2,-.6,1),(.6,-.7,.6),(.5,-.75,-.3)],.07,C['dark'],6); return p
def hangsign(name, lines, bg, w=6, back=None):
    p = K.Piece(name)
    for x in (-w*.36,w*.36): p.box((.12,.12,1.5),(x,0,-.75),C['metal'],bevel=0)
    for r in ((PI/2,0,0),(PI/2,0,PI)): p.sign(lines if r[2] == 0 else back or lines,w,1.5,(0,-.1 if r[2] == 0 else .1,-2.2),bg,C['white'],r)
    return p
def poster(name, lines, bg, fg, w=4, h=3): p = K.Piece(name); p.sign(lines,w,h,(0,-.1,0),bg,fg,border=C['white']); return p

BOARDS = {1: [('LOST & FOUND',['1 SHOE|(GREEN)','1 TEACHER|(ALSO GREEN)','ASK AT|OFFICE']), ('SCHOOL NEWS',['GARDEN|CLUB IS|HUNGRY','MATH TEST|MOVED TO|NEVER','PIZZA|FRIDAY!']), ('CLUBS',['CHESS','CHOIR','FLOWER|FAN CLUB'])],
          2: [('SCIENCE FAIR',['1ST PLACE:|THE PLANT','2ND PLACE:|ALSO THE|PLANT']), ('HOMEWORK',['PAGE 12','PAGE 13','EAT PAGE|14']), ('WARNING',['DO NOT|FEED THE|FLOWERS','THEY FEED|THEMSELVES'])],
          3: [('DETENTION',['EVERYONE','ALSO YOU']), ('TEACHER OF THE MONTH',['MR. ROOT','MRS. MOSS','MR. FERN']), ('RULES',['NO WATER','NO SUN','NO FUN'])]}

def corridor(f, coll_root=None):
    K.coll('SHELL_CORRIDOR%d' % f); z = Z0[f]; R = random.Random(40+f); used = {'N': [], 'S': []}
    def on(p, side, x, h=0, w=None, off=0, name=None):
        if w: used[side].append((x-w/2,x+w/2))
        return p.place((x,7.5-off,z+h) if side == 'N' else (x,-7.5+off,z+h), 0 if side == 'N' else PI, name=name)
    cols = {1: [(0x2F7FD0,0x1F5890),(0xE0453C,0xA02E28)], 2: [(0x2F9FC0,0x1F6E88),(0xF0A23A,0xB87820)], 3: [(0x7A52C4,0x553790),(0x4F9E5A,0x35703E)]}[f]
    lock = [locker('SHELL_locker%d_%d%d' % (f,i,m),*cols[i],f*7+i,False,m) for i in (0,1) for m in (0,1)]; opn = [locker('SHELL_lockeropen%d_%d' % (f,i),*cols[i],f*9+i,True) for i in (0,1)]
    # door signs
    for r,c,s in doors(f):
        bg = 0x2E7D4F if f == 1 else 0x23608E if f == 2 else 0x5C3D92
        if r in ('stairs1','stairs2','stairs3'): bg = 0xD98A1E
        if r in ('wild','ante'): bg = 0xB8322C
        on(poster('SHELL_sign_'+r,LABEL[r],bg,0xFFF8E0,6,1.3),s,c,10.75)
        pl = poster('SHELL_plate_'+r,SHORT[r],C['white'],WALL[f][1],1.5,1.5); on(pl,s,c+(4.6 if s == 'N' else 4.6),6.6)
        used[s].append((c-3.7,c+5.6))
    if f == 1: used['S'].append((-13,13))
    # free wall intervals -> lockers + boards
    bi = 0; lt = 0; bset = [board('SHELL_board%d_%d' % (f,i),t,n,f*5+i) for i,(t,n) in enumerate(BOARDS[f])]; clk = clock('SHELL_clock%d' % f,1.1+f); extra = [fountain(),bin_(),bench(),extinguisher()]; ew = [2.6,2.2,5.4,1.8]; ei = 0
    tops = []
    def lockers(s, x0, n):
        nonlocal lt
        oi = R.randrange(n) if n > 2 else -1
        for i in range(n):
            x = x0+1+2*i; k = i%2; tops.append((s,x))
            if i == oi: on(opn[k],s,x,0,2); lt += 1; K.marker('LOOT_corridor%d_%d' % (f,lt),(x,(4.8 if s == 'N' else -4.8),z+3),'SPHERE',.7)
            else: on(lock[k*2+(R.random() < .25)],s,x,0,2)
    for s in 'NS':
        u = sorted(used[s]); x = -59.3; gaps = []
        for a,b in u+[(59.3,60)]:
            if a-x > 2: gaps.append((x,a))
            x = max(x,b)
        for a,b in gaps:
            L = b-a
            if f == 1 and s == 'N' and a < 0 < b:                         # opposite the entrance hall
                on(poster('SHELL_norunning',['NO RUNNING','(UNLESS CHASED)'],0x23406E,0xFFE08A,8,3.4),s,(a+b)/2,8,9); on(extra[2],s,(a+b)/2-.2,0); continue
            if L >= 22: n = min(4 if f == 3 else 5,int((L-8.2)//4)); lockers(s,a+.4,n); on(bset[bi%3],s,(a+b)/2,7,8); on(clk,s,(a+b)/2,11.2); on(extra[2],s,(a+b)/2,0); lockers(s,b-.4-2*n,n); bi += 1
            elif L >= 13.5: n = int((L-8.6)//2); lockers(s,a+.4,n); on(bset[bi%3],s,b-4.2,7,8); on(clk,s,b-4.2,11.2); bi += 1
            elif L >= 4.6: n = int((L-.6)//2); n -= (f == 3 and n > 3); lockers(s,a+.4,n)
            else: on(extra[ei%4],s,(a+b)/2,0 if ei%4 < 3 else 4.5,ew[ei%4]); ei += 1
    # corridor ends: big floor badge west, joke poster east
    bad = K.Piece('SHELL_floorsign%d' % f); bad.sign(['FLOOR %d' % f,('EASY PEASY','GETTING TRICKY','GOOD LUCK!')[f-1]],10,4,(0,-.1,0),WALL[f][1],C['white'],border=C['gold']); bad.place((-59.5,0,z+8.5),PI/2)
    jk = poster('SHELL_joke%d' % f,(['KEEP CALM','AND DO NOT','FEED THE PLANTS'],['SILENCE PLEASE','(THEY CAN','HEAR YOU)'],['THE PRINCIPAL','WILL SEE YOU','NOW'])[f-1],(0xD9553F,0x2E7D8E,0x3C7A2E)[f-1],0xFFF3C0,9,5); jk.place((59.5,0,z+8),-PI/2)
    # hanging signs across the corridor (bottom at z+12)
    hs = hangsign('SHELL_hangsign%d' % f,('<<  EXIT','WRONG WAY','WRONG WAY')[f-1],0x2E9E56,6,'<<  STAIRS'); hs.place((33,0,z+15),PI/2)
    if f == 1: hangsign('SHELL_exitsign','EXIT',0x2E9E56,5).place((0,-4.6,z+15))
    else: hangsign('SHELL_exitsign%d' % f,'EXIT (NICE TRY)',0xC23B3B,7).place((-24,0,z+15),PI/2)
    for i,x in enumerate((-45,-15,15,45)): K.light((x,0,z+12.5),(1300,1250,1350)[f-1],((1,.93,.8),(.9,.96,1),(.92,1,.78))[f-1],name='LIGHT_corridor%d_%d' % (f,i+1))
    # loose paper, all floors
    pap = K.Piece('SHELL_paper%d' % f); pap.box((1.1,.8,.03),(0,0,.02),C['white'],bevel=0)
    for k in range(3): pap.box((.7,.06,.01),(0,.2-k*.2,.042),0x9AA3B0,bevel=0)
    for i in range(6+4*f): pap.place((R.uniform(-56,56),R.uniform(-4,4),z+.001*i),R.uniform(0,6))
    overgrow(f,on,used,z,R,tops)
    K.coll('SHELL_CHARS'); par = K.coll('SHELL_CHARS'); K.coll('SHELL_CHARS_%d' % f,par)
    Zs = {1: [(-36,1.5,.6),(24,-1,-.7)], 2: [(-52,1,1.2),(-20,-2,.2),(36,2,-1.1)], 3: [(-48,-2.5,1.4),(-28,2,.4),(-2,-2,2.6),(22,1.5,-.6),(38,-2,-1.4)]}[f]
    for i,(x,y,a) in enumerate(Zs):
        K.zombie('SHELL_zombie%d_%d' % (f,i+1),(x,y,z),a,1,[0x3F86D8,0xE8813A,0x4FAE5A,0xD85A9A,0x8A5FD0][i],flower=[C['pink'],0xFFD23E,0x8FD8FF,0xB98CFF,0xFF6A4A][(i+f)%5]); K.marker('SPAWN_Zombie_corridor%d_%d' % (f,i+1),(x,y,z))
    if f > 1: K.marker('SPAWN_Teacher_corridor%d' % f,(4,0,z))
    globals().setdefault('USED',{})[f] = used

def overgrow(f, on, used, z, R, tops):
    def free(s,x,w): return all(x+w/2 <= a or x-w/2 >= b for a,b in used[s])
    spots = [(s,x) for s in 'NS' for x in np.arange(-58.4,58.6,.4) if free(s,x,1.7)]
    vs = [vine('SHELL_vine%d_%d' % (f,i),13.8 if f == 3 else 12,.3 if f == 3 else .2,f*3+i,30 if f == 3 else 22,.3) for i in range(1 if f == 1 else 3)]
    lim = {1: 1, 2: 7, 3: 14}[f]; R.shuffle(spots); n = 0
    for s,x in spots:
        if n >= lim: break
        if free(s,x,1.7): on(vs[n%len(vs)],s,float(x),0,1.7,.02); n += 1
    if f == 1: on(clump('SHELL_clump1',3),'N',59-1.0,0); return
    g = [garland('SHELL_garland%d_%d' % (f,i),12,.2 if f == 2 else .32,f*7+i,22 if f == 2 else 40) for i in range(2)]
    for i in range(10):
        for s in 'NS':
            if f == 3 or (i*3+(s == 'S')*2)%5 < 2: on(g[(i+(s == 'S'))%2],s,-54+12*i,13.5,None,.01)
    h = [hanging('SHELL_hang%d_%d' % (f,i),f*11+i,(2.6,4.6)[f-2]) for i in range(2)]
    for i in range(5 if f == 2 else 16):
        x = -52+i*(24 if f == 2 else 7) + R.uniform(-1,1); h[i%2].place((x,R.uniform(-5,5),z+14.9),R.uniform(0,6))
    if f == 3:
        c = [clump('SHELL_clump3_%d' % i,30+i) for i in range(3)]
        for s in 'NS':
            for x in np.arange(-58,59,2.2):
                if free(s,x,2.2) and R.random() < .8: on(c[R.randrange(3)],s,float(x),0,None,.15)
        for s,x in tops:                                                    # plants growing on top of the lockers and hanging over them
            if R.random() < .6: on(c[R.randrange(3)],s,x,8.12,None,.1)
        D = [(q,sd) for _,q,sd in doors(3)]
        for s in 'NS':
            for x in np.arange(-56,58,6.5):
                if all(sd != s or abs(x-q) > 5.4 for q,sd in D): h[int(x)%2].place((float(x),6.3 if s == 'N' else -6.3,z+14.9),R.uniform(-.3,.3))
        moss = K.Piece('SHELL_moss')
        for k in range(5): moss.cyl(R.uniform(.8,1.8),R.uniform(.5,1),.05,(R.uniform(-1.8,1.8),R.uniform(-1.2,1.2),.03+.004*k),(0x6FAF3E,0x5C9A34)[k%2],seg=14)
        for i in range(18): moss.place((R.uniform(-56,56),R.uniform(-4.5,4.5),z+.002*i),R.uniform(0,6),R.uniform(.7,1.2))
        root = K.Piece('SHELL_floorroot'); root.curve([(-7,0,.0),(-4,.6,.08),(-1,-.5,.1),(2,.5,.08),(5,-.3,.08),(7,0,0)],.22,C['leafC'],5)
        for k in range(12): root.leaf((-6+k,(.2,-.2)[k%2],.15),.5,(C['leafB'],C['leafA'])[k%2],(1.2,-1.2)[k%2],.3)
        for x,y in ((-50,3.6),(-31,-3.4),(-3,3.2),(17,-3.6),(37,3.4)): root.place((x,y,z),R.uniform(-.2,.2))     # 0.3 high: walk over it

# ----------------------------------------------------------------
def build():
    Q = Quads()
    for f in (1,2,3):
        walls(f,Q); floor(f,Q); K.coll('SHELL_F%d' % f); Q.place('SHELL_walls%d' % f,loc=(0,0,Z0[f])); Q.place('SHELL_floor%d' % f,loc=(0,0,Z0[f]))
        openings(f); secret_doors(f)
        K.coll('SHELL_CEIL%d' % f); ceiling(f,Q); Q.place('SHELL_ceil%d' % f)
    stairs(); facade(Q); entrance(); roof()
    for f in (1,2,3): corridor(f)
