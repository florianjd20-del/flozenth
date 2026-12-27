import bpy,sys,time,math,random,os
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]
MODE,F0,F1,STEP,OUT=A[0],int(A[1]),int(A[2]),int(A[3]),A[4]   # MODE clay|final
RX=int(A[5]) if len(A)>5 else 720; SPP=int(A[6]) if len(A)>6 else 24
CLAY=MODE=='clay'
FPS=30; V=75.0; VW=26.0; SHOT=os.environ['SHOT']
CAR='/home/user/khronosgroup/gltf-sample-assets/Models/CarConcept/glTF-JPG/CarConcept.gltf'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.fps=FPS
random.seed(4)
def link(o): S.collection.objects.link(o); return o
# ---------- materials
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=0,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.02
    if emit: b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    return m
def nodes(m):
    nt=m.node_tree;return nt,next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
def noise(nt,scale,detail=4,stretch=(1,1,1)):
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
def ramp(nt,src,p0,c0,p1,c1):
    r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=p0;e[0].color=(*c0,1);e[1].position=p1;e[1].color=(*c1,1);nt.links.new(src,r.inputs[0]);return r.outputs[0]
g=lambda v:(v,v,v)
road=mat('Road');nt,b=nodes(road)
nt.links.new(ramp(nt,noise(nt,.5,3,(1,.25,1)),.35,g(.012),.7,g(.03)),b.inputs['Base Color'])
nt.links.new(ramp(nt,noise(nt,1.0,3,(1.5,.035,1)),.40,g(.09),.62,g(.42)),b.inputs['Roughness'])
bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.02
nt.links.new(noise(nt,14,1),bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
b.inputs['Specular IOR Level'].default_value=.24
conc=mat('Concrete',rough=.7);nt,b=nodes(conc)
nt.links.new(ramp(nt,noise(nt,.7,5,(1,.5,2)),.3,(.09,.09,.09),.75,(.2,.2,.195)),b.inputs['Base Color'])
concl=mat('ConcreteCap',(.2,.2,.2),.7)
dark=mat('Dark',(.03,.03,.035),.6)
steel=mat('Steel',(.55,.57,.6),.28,1)
curb=mat('Curb',(.33,.07,.025),.35)
yel=mat('Yellow',(.75,.45,.03),.8); wht=mat('White',(.7,.7,.7),.3)
green=mat('SignG',(.01,.16,.06),.4); blue=mat('SignB',(.01,.06,.3),.4)
redm=mat('RedM',(.6,.02,.02),.4);red=mat('Red',(.5,.02,.02),.4,emit=(1,.05,.02),es=4)
# ---------- meshes
def boxes(name,lst,m,parent=None):
    vs=[];fs=[]
    for (cx,cy,cz,sx,sy,sz) in lst:
        i=len(vs)
        for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]: vs.append((cx+dx*sx/2,cy+dy*sy/2,cz+dz*sz/2))
        fs+=[tuple(i+k for k in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(m);o=link(bpy.data.objects.new(name,me));o.parent=parent;return o
def extrude(name,prof,y0,y1,m,parent):
    n=len(prof);vs=[(x,y,z) for y in (y0,y1) for x,z in prof];fs=[(i,i+1,n+i+1,n+i) for i in range(n-1)]
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(m);o=link(bpy.data.objects.new(name,me));o.parent=parent;return o
env=link(bpy.data.objects.new('ENV',None))
Y0,Y1=-900,900;L=Y1-Y0
WL,WR=-8.2,11.0
boxes('Road',[(1.4,0,-.05,30,L,.1)],road,env)
boxes('LineYellow',[(1.95,0,.002,.13,L,.006),(2.25,0,.002,.13,L,.006)],yel,env)
boxes('LineWhite',[(-6.2,0,.002,.13,L,.006),(9.2,0,.002,.13,L,.006)],wht,env)
boxes('LineDash',[(x,y,.002,.13,3.5,.006) for x in (-2.15,5.8) for y in range(Y0,Y1,10)],wht,env)
for nm,x,s in (('L',WL,1),('R',WR,-1)):
    boxes('Wall'+nm,[(x-s*.3,0,2.0,.6,L,4.0)],conc,env)
    boxes('Cap'+nm,[(x-s*.2,0,4.2,.8,L,.7)],concl,env)
    boxes('Joint'+nm,[(x+s*.002,y,2,.02,.05,3.8) for y in range(Y0,Y1,8)],dark,env)
    boxes('Seam'+nm,[(x+s*.002,0,2.9,.02,L,.04)],dark,env)
    boxes('Curb'+nm,[(x+s*.6,0,.12,1.2,L,.26)],curb,env)
    gx=x+s*.95
    w=[(0,.5),(.07,.56),(.07,.64),(0,.69),(.0,.71),(.07,.76),(.07,.84),(0,.9)]
    extrude('Rail'+nm,[(gx+s*a,z) for a,z in w],Y0,Y1,steel,env)
    extrude('RailTop'+nm,[(gx+s*a,z+.55) for a,z in w[:4]],Y0,Y1,steel,env)
    boxes('Posts'+nm,[(gx-s*.08,y,.65,.1,.1,1.25) for y in range(Y0,Y1,3)],steel,env)
# overpasses
for k,y in enumerate(range(Y0+40,Y1,300)):
    boxes('Deck%d'%k,[(1.4,y,8.2,60,11,1.0),(1.4,y-5.3,9.1,60,.4,1.0),(1.4,y+5.3,9.1,60,.4,1.0)],concl,env)
    boxes('Beams%d'%k,[(1.4,y+d,7.4,60,.7,.9) for d in (-4,-2,0,2,4)],conc,env)
    boxes('Pier%d'%k,[(x,y,3.6,1.4,2.2,7.2) for x in (-10.2,13.0)],conc,env)
    boxes('ORail%d'%k,[(1.4,y+d,10.2+h,60,.07,.07) for d in (-5.3,5.3) for h in (0,.35)]+[(x,y+d,9.95,.08,.08,.9) for d in (-5.3,5.3) for x in range(-28,31,2)],steel,env)
# gantries
def truss(y):
    l=[];z0,z1=6.6,7.8
    for z in (z0,z1):
        for d in (-.5,.5): l.append((1.4,y+d,z,20.6,.1,.1))
    for x in range(-8,12,1):
        for d in (-.5,.5): l.append((x+.4,y+d,(z0+z1)/2,.05,.05,1.2))
    for x in (-8.6,11.4):
        for d in (-.5,.5): l.append((x,y+d,3.9,.16,.16,7.8))
    return l
for k,y in enumerate(range(Y0+95,Y1,75)):
    boxes('Gantry%d'%k,truss(y),steel,env)
    boxes('SignG%d'%k,[(x,y-.62,7.35,2.7,.08,1.7) for x in (-4.4,4.6)],green,env)
    boxes('SignB%d'%k,[(x,y-.62,7.2,2.2,.08,1.2) for x in (-1.4,7.6)],blue,env)
    t=[]
    for x in (-4.4,4.6):
        for zz,w in ((7.75,1.7),(7.35,2.1),(6.95,1.2)): t.append((x-(2.3-w)/2,y-.67,zz,w,.02,.17))
    for x in (-1.4,7.6):
        for zz,w in ((7.4,1.5),(7.0,1.1)): t.append((x,y-.67,zz,w,.02,.15))
    boxes('SignT%d'%k,t,wht,env)
# lamps
for s,x in ((1,-8.7),(-1,11.5)):
    boxes('Lamps%d'%s,[b for y in range(Y0+(10 if s>0 else 28),Y1,38) for b in ((x,y,5.5,.14,.14,11),(x+s*1.0,y,11,2.1,.1,.1),(x+s*2.1,y,10.95,.8,.3,.12))],steel,env)
# Masten mit Rundschild und Tafeln
for k,y in enumerate(range(Y0+57,Y1,75)):
    q=1 if k%2==0 else -1;px=10.1 if q>0 else -7.4
    boxes('Mast%d'%k,[(px,y,3.7,.18,.18,7.4),(px-q*2.6,y,7.1,5.2,.12,.12)],steel,env)
    boxes('SignK%d'%k,[(px-q*4.9,y-.1,7.1,1.5,.08,.5)],dark,env);boxes('SignG9%d'%k,[(px-q*3.1,y-.1,7.1,1.5,.08,.5)],green,env)
    for rr,mm,dd in((.42,redm,.0),(.31,wht,.03)):
        bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=.06,location=(px-q*1.7,y-.1-dd,7.1),rotation=(math.pi/2,0,0));o=bpy.context.object;o.name='SignO%d'%k;o.data.materials.append(mm);o.parent=env
env.scale=(-1,1,1)
S.frame_start=0;S.frame_end=301
# ---------- car
def spin(o,sgn=1):
    o.rotation_mode='XYZ'
paint=mat('PaintBlack',(.004,.005,.007),.22,.35,coat=1); 
trim=mat('Trim',(.012,.012,.014),.4)
def lin(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
HEAD=mat('Head',(1,1,1),.2,emit=(.85,.93,1),es=12);TAIL=mat('Tail',(.6,.02,.01),.2,emit=(1,.012,.004),es=4)
GLASS=mat('GlassTint',(.006,.008,.01),.02,0,coat=1)
PW=mat('PaintWhite',(.72,.73,.75),.25,0,coat=1);PG=mat('PaintGrey',(.14,.15,.17),.25,.6,coat=1)
M3=os.environ.get('M3','/tmp/claude-0/s/607350849832/scratchpad/work/m3b.blend')
with bpy.data.libraries.load(M3) as (src,dst): dst.objects=[n for n in src.objects if n.startswith('M3')]
proto=[o for o in dst.objects if o]
def mk(kind,pm):
    root=link(bpy.data.objects.new('CAR_'+kind,None));mp={}
    for o in proto:
        n=o.name.split('.')[0]
        if 'Hoodclear' in n or any(q in n for q in('Interioralcantara','Interiordark','Interiortiling','carbon11Mtl_19','carbon11Mtl_23','carbon11Mtl_22','carbon11Mtl_18','gloss1Mtl_0')): continue
        c=o.copy();link(c);mp[o]=c
        if o.type=='EMPTY':
            c.parent=root;R=o['r']
            for f in (0,700): c.rotation_euler=(VW*f/FPS/R,0,0);c.keyframe_insert('rotation_euler',frame=f)
            lin(c)
        else:
            sl=c.material_slots[0];mn=o.data.materials[0].name
            t=pm if mn.startswith(('Merged_mat','Hoodpaint')) else PLATE if mn.startswith('Steeringwheelgloss1Mtl_3') or mn.startswith('Steeringwheelgloss1Mtl_4') else GLASS if mn.startswith(('Window1','Rearleftdoorwindow','Taillightglass21Mtl_0')) else HEAD if mn.split('.')[0] in LIGHTS else TAIL if mn.split('.')[0] in TAILS else None
            if t: sl.link='OBJECT';sl.material=t
    for o,c in mp.items():
        if o.type!='EMPTY': c.parent=mp.get(o.parent,root)
    return root
LIGHTS=('Drl21Mtl',);TAILS=('M3TailLED','Steeringwheelcarbon11Mtl_11')
PLATE=mat('Plate',(.62,.62,.62),.4)
HERO=os.environ.get('HERO','m3')
def mkLF():
    LF=os.environ.get('LAFERRARI','/tmp/claude-0/s/607350849832/scratchpad/work/lf/lf.blend')
    with bpy.data.libraries.load(LF) as (src,dst): dst.objects=[n for n in src.objects if n.startswith('LF')]
    root=link(bpy.data.objects.new('CAR_hero',None))
    rosso=mat('PaintRosso',(.50,.006,.008),.2,.15,coat=1);blk=mat('LFBlack',(.008,.008,.009),.45)
    TL2=mat('LFTail',(.6,.02,.01),.2,emit=(1,.03,.012),es=16)
    T={'LFB12':rosso,'LFB80':HEAD,'LFB84':HEAD,'LFB66':TL2,'LFB62':TL2,'LFB40':TAIL,'LFB16':TAIL,'LFB8':blk,'LFB58':GLASS,'LFB56':GLASS}
    for o in dst.objects:
        link(o);t=T.get(o.name.split('_')[0])
        if t: o.material_slots[0].link='OBJECT';o.material_slots[0].material=t
        if o.type=='EMPTY':
            o.parent=root
            for f in (0,700): o.rotation_euler=(VW*f/FPS/o['r'],0,0);o.keyframe_insert('rotation_euler',frame=f)
            lin(o)
        elif not o.parent: o.parent=root
    return root
hero=mkLF() if HERO=='laferrari' else mk('hero',paint)
if HERO=='m3':
  for nm,loc,rot in(('PlateTextR',(-.002,2.273,.80),(77,0,180)),('PlateTextF',(-.186,-2.3555,.30),(90,0,-6))):
    tcu=bpy.data.curves.new(nm,'FONT');tcu.body='M3';tcu.size=.12;tcu.align_x='CENTER';tcu.align_y='CENTER';tcu.offset=.002;tcu.materials.append(trim)
    to=link(bpy.data.objects.new(nm,tcu));to.location=loc;to.rotation_euler=[math.radians(a) for a in rot];to.parent=hero
def key(o,path,v,f): setattr(o,path,v);o.keyframe_insert(path,frame=f)
ss=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
mix=lambda a,b,t:a+(b-a)*t
rig=link(bpy.data.objects.new('RIG_Fahrt',None))
NF={'0':102,'A':150,'B':301,'C':150}[SHOT];ys={'0':470,'A':451,'B':500,'C':420}[SHOT]
for f in (-5,NF+5): key(rig,'location',(0,ys-V*f/FPS,0),f)
lin(rig)
cars=[]
def tcar(kind,pm,x,y0,vy):
    c=mk(kind,pm);c.parent=rig
    for f in (-5,NF+5): key(c,'location',(x,y0+vy*f,0),f)
    lin(c);cars.append((c,x))
if SHOT=='A': tcar('t0',PW,-7.5,-4-42*.62,.62);tcar('t1',PG,-7.8,-4-45*.62-75,.62)
if SHOT=='B': tcar('t0',PW,-3.9,-3-58*.24,.24);tcar('t1',PG,-7.7,34,.16);tcar('t2',PW,-4.4,60,.13)
if SHOT=='0': tcar('t0',PW,-3.9,-3-6*.2,.2);tcar('t1',PG,-7.7,38,.16);tcar('t2',PW,-4.4,60,.13)
hero.parent=rig
def heropos(f):
    if SHOT=='A': return -4.7+2.5*ss((f-24)/26)-1.1*ss((f-62)/50)
    if SHOT=='B': return 1.5-1.2*ss((f-40)/190)
    if SHOT=='0': return 1.5
    return .2
for f in range(-5,NF+6):
    x=heropos(f);dx=heropos(f+1)-heropos(f-1);key(hero,'location',(x,0,.007*math.sin(f/4.1)),f);key(hero,'rotation_euler',(0,-dx*.10,dx*.42),f)
lin(hero)
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cam.parent=rig;cd.lens=28;cd.sensor_width=36;cd.clip_end=3000
def campos(f):
    bob=.012*math.sin(f/7.3)+.008*math.sin(f/3.1)
    if SHOT=='A':
        t=ss((f-55)/70);bx=mix(-4.7,-3.3,t);a=mix(39,42,t);rr=mix(7.5,7.2,t);tx=mix(-4.7,-3.35,t);ty=-.1;h=1.02
    elif SHOT=='B':
        t=ss((f-85)/185);bx=heropos(f);a=mix(-1,-43,t);rr=mix(8.9,7.4,ss(f/200));tx=bx-.35*(1-t);ty=-.1;h=1.08
    elif SHOT=='0':
        t=f/102;bx=1.5;a=-2;rr=mix(8.9,7.8,t);tx=1.05;ty=-.1;h=1.08
    else:
        t=f/150;bx=.2;a=mix(-148,-146,t);rr=mix(6.25,6.6,ss(t));tx=.1;ty=.35;h=1.2
    a=math.radians(a);return Vector((bx+rr*math.sin(a),-rr*math.cos(a),h+bob)),Vector((tx,ty,(1.10 if HERO=='laferrari' else 1.22)+bob*.5))
pq=None
for f in range(-5,NF+6):
    p,t=campos(f);cam.location=p;cam.rotation_mode='QUATERNION';q=(t-p).to_track_quat('-Z','Y')
    if pq and q.dot(pq)<0: q.negate()
    pq=q;cam.rotation_quaternion=q;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
lin(cam)
# ---------- world
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wd.cycles.sampling_method='MANUAL';wd.cycles.sample_map_resolution=256;nt=wd.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
if CLAY: bg.inputs[0].default_value=(.045,.045,.045,1)
else:
    tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
    r=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(sep.outputs[2],r.inputs[0]);e=r.color_ramp.elements
    e[0].position=0;e[0].color=(1.0,1.0,1.0,1);e[1].position=1;e[1].color=(.10,.22,.42,1);x=e.new(.22);x.color=(.78,.9,1,1);x=e.new(.5);x.color=(.35,.56,.8,1)
    # clouds: project direction on plane
    dv=nt.nodes.new('ShaderNodeVectorMath');dv.operation='DIVIDE';cx=nt.nodes.new('ShaderNodeCombineXYZ');ad=nt.nodes.new('ShaderNodeMath');ad.inputs[1].default_value=.12
    nt.links.new(sep.outputs[2],ad.inputs[0]);[nt.links.new(ad.outputs[0],cx.inputs[i]) for i in range(3)]
    nt.links.new(tc.outputs['Generated'],dv.inputs[0]);nt.links.new(cx.outputs[0],dv.inputs[1])
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=6.5;n.inputs['Detail'].default_value=5;nt.links.new(dv.outputs[0],n.inputs['Vector'])
    cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.55;cr.color_ramp.elements[1].position=.72;nt.links.new(n.outputs[0],cr.inputs[0])
    mx=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(cr.outputs[0],mx.inputs[0]);nt.links.new(r.outputs[0],mx.inputs[1]);mx.inputs[2].default_value=(1.15,1.15,1.15,1)
    nt.links.new(mx.outputs[0],bg.inputs[0]);lp=nt.nodes.new('ShaderNodeLightPath');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=1.25;mr.inputs[4].default_value=2.7;nt.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]);nt.links.new(mr.outputs[0],bg.inputs[1])
    sd=bpy.data.lights.new('sun','SUN');sd.energy=1.6;sd.angle=.15;sd.color=(1,.95,.88);so_=link(bpy.data.objects.new('sun',sd));so_.rotation_euler=(math.radians(50),0,math.radians(35))
# ---------- clay override
if CLAY:
    def wire(n,l): o=boxes(n,l,dark,hero)
    T=.007
    for i,(cx,cy,z,w,h) in enumerate([(0,-.2,.02,3.2,5.6),(0,-.2,3.6,2.6,3.4),(-3.2,-.5,2.6,1.4,3.0),(3.4,0,2.8,1.4,3.0)]):
        wire('Zline%d'%i,[(cx,cy-h/2,z,w,T,T),(cx,cy+h/2,z,w,T,T),(cx-w/2,cy,z,T,h,T),(cx+w/2,cy,z,T,h,T)])
    wire('Zaxis',[(-1.1,-2.2,1.5,T,T,3.0)])
    m=bpy.data.materials.new('Clay');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');nt.links.new(em.outputs[0],out.inputs[0])
    oi=nt.nodes.new('ShaderNodeObjectInfo');geo=nt.nodes.new('ShaderNodeNewGeometry')
    d=nt.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=Vector((.35,-.45,.82)).normalized();nt.links.new(geo.outputs['Normal'],d.inputs[0])
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;mr.inputs[3].default_value=.22;mr.inputs[4].default_value=1.0;nt.links.new(d.outputs['Value'],mr.inputs[0])
    mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';nt.links.new(oi.outputs['Color'],mul.inputs[0]);nt.links.new(mr.outputs[0],mul.inputs['Scale'])
    wf=nt.nodes.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.55
    k=nt.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.28;nt.links.new(wf.outputs[0],k.inputs[0])
    mxx=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(k.outputs[0],mxx.inputs[0]);nt.links.new(mul.outputs[0],mxx.inputs[1]);mxx.inputs[2].default_value=(.01,.01,.012,1);nt.links.new(mxx.outputs[0],em.inputs[0])
    S.view_layers[0].material_override=m
    pal=[(.42,.47,.16),(.52,.23,.33),(.23,.45,.36),(.27,.36,.5),(.5,.42,.2),(.42,.3,.5),(.2,.42,.42)]
    fixd={'Z':(.01,.01,.01),'Road':(.17,.115,.075),'Wall':(.33,.38,.14),'Cap':(.4,.45,.19),'Rail':(.24,.33,.45),'Posts':(.24,.33,.45),'Curb':(.2,.28,.42),'Line':(.24,.16,.1),'Joint':(.25,.3,.1),'Seam':(.25,.3,.1),'Gantry':(.55,.32,.48),'Sign':(.5,.25,.42),'Deck':(.45,.48,.2),'Beams':(.3,.36,.45),'Pier':(.5,.45,.25),'ORail':(.5,.45,.3),'Mast':(.5,.3,.42),'Lamps':(.6,.42,.42)}
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        n=o.name.split('.')[0]
        c=next((v for k_,v in fixd.items() if n.startswith(k_)),None)
        if c is None:
            if n.startswith('LF'):
                k=n.split('_')[0];c=pal[0] if k=='LFB12' else pal[1] if k in('LFB58','LFB56','LFB80','LFB38') else (.3,.46,.36) if k in('LFB10','LFB8','LFB14') else (.27,.36,.5) if 'rim' in n else random.Random(n).choice(pal)
            elif 'indow' in n: c=pal[1]
            elif 'Hoodpaint' in n or 'eadlightglass' in n: c=(.5,.24,.34)
            elif 'Merged' in n: c=pal[0]
            elif any(q in n for q in ('Hood','Panels','Pillars','Color1','Color2','Wing')): c=pal[0] if 'Hood' not in n else (.5,.24,.34)
            else: c=random.Random(n).choice(pal)
        q=o
        while q.parent and not q.name.startswith('CAR_'): q=q.parent
        if q.name.startswith('CAR_t'): c=(.45,.2,.2) if 'M3W' in n else (.14,.36,.27) if 'indow' not in n and 'Hood' not in n else (.2,.36,.4)
        o.color=(*c,1)
# ---------- render
S.render.engine='CYCLES';C=S.cycles;C.device='CPU'
C.samples=6 if CLAY else SPP;C.use_adaptive_sampling=not CLAY;C.adaptive_threshold=.08;C.adaptive_min_samples=6
C.use_denoising=not CLAY;C.max_bounces=3;C.diffuse_bounces=1;C.glossy_bounces=3;C.denoising_prefilter='FAST';C.denoising_quality='BALANCED';C.transmission_bounces=2;C.transparent_max_bounces=6
C.caustics_reflective=False;C.caustics_refractive=False;C.sample_clamp_indirect=4
S.render.use_persistent_data=True;S.render.use_motion_blur=not CLAY;S.render.motion_blur_shutter=.45
if os.environ.get('NOMB'): S.render.use_motion_blur=False
S.render.resolution_x=RX;S.render.resolution_y=RX*16//9;S.render.resolution_percentage=100
S.view_settings.view_transform='Standard' if CLAY else 'AgX'
if not CLAY: S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=30
if len(A)>7: S.render.threads_mode='FIXED';S.render.threads=int(A[7])
if OUT.endswith('.blend'):
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.file.pack_all();S.frame_end=NF-1;S.render.filepath='//render/';S.render.threads_mode='AUTO';S.frame_set(40);bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);sys.exit(0)
for f in range(F0,F1,STEP):
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and os.path.getsize(p)>1000: continue
    t=time.time();S.frame_set(f);S.render.filepath=p[:-4]+'_t.png';bpy.ops.render.render(write_still=True);os.replace(p[:-4]+'_t.png',p);print('FRAME',f,round(time.time()-t,1),flush=True)
