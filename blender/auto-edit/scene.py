import bpy,sys,time,math,random,os
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]
MODE,F0,F1,STEP,OUT=A[0],int(A[1]),int(A[2]),int(A[3]),A[4]   # MODE clay|final
RX=int(A[5]) if len(A)>5 else 720; SPP=int(A[6]) if len(A)>6 else 24
CLAY=MODE=='clay'
FPS=24; V=24.0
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
nt.links.new(ramp(nt,noise(nt,.45,3,(1,.3,1)),.40,g(.07),.60,g(.36)),b.inputs['Roughness'])
bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.02
nt.links.new(noise(nt,14,1),bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
b.inputs['Specular IOR Level'].default_value=.28
conc=mat('Concrete',rough=.7);nt,b=nodes(conc)
nt.links.new(ramp(nt,noise(nt,.7,5,(1,.5,2)),.3,(.12,.13,.14),.75,(.27,.28,.29)),b.inputs['Base Color'])
concl=mat('ConcreteCap',(.33,.34,.35),.65)
dark=mat('Dark',(.03,.03,.035),.6)
steel=mat('Steel',(.55,.57,.6),.28,1)
curb=mat('Curb',(.33,.07,.025),.35)
yel=mat('Yellow',(.8,.43,.01),.55); wht=mat('White',(.7,.7,.7),.3)
green=mat('SignG',(.01,.16,.06),.4); blue=mat('SignB',(.01,.06,.3),.4)
red=mat('Red',(.5,.02,.02),.4,emit=(1,.05,.02),es=4)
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
for k,y in enumerate(range(Y0+40,Y1,150)):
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
S.frame_start=0;S.frame_end=700
# ---------- car
def spin(o,sgn=1):
    o.rotation_mode='XYZ'
paint=mat('PaintBlack',(.004,.005,.007),.22,.35,coat=1); 
trim=mat('Trim',(.012,.012,.014),.4)
def load_car(kind):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=CAR)
    obs=[o for o in bpy.data.objects if o not in before]
    root=link(bpy.data.objects.new('CAR_'+kind,None))
    for o in obs:
        if o.parent is None: o.parent=root
    for o in obs:
        if o.type!='MESH': continue
        n=o.name.split('.')[0]
        if n=='License Plate' or n.startswith(('Interior','Engine','BodyWindshieldWipers','BodyHoodInterior','BodyHoodUnder')): o.hide_render=True;o.hide_viewport=True
        for i,m in enumerate(o.data.materials):
            mn=m.name.split('.')[0]
            if kind=='hero':
                if mn.startswith('Paint 1') : o.data.materials[i]=paint
                elif mn.startswith('Paint 2'): o.data.materials[i]=paint
            else:
                if mn.startswith('Paint'): o.data.materials[i]=PAINTS[kind]
            if mn=='Interior 3 Carmine': o.data.materials[i]=trim
            if mn=='Headlight': o.data.materials[i]=HEAD
            if mn=='Brakelight': o.data.materials[i]=TAIL
            if mn=='Brake' : o.data.materials[i]=CAL
            if mn=='Glass': o.data.materials[i]=GLASS
    return root,obs
HEAD=mat('Head',(1,1,1),.2,emit=(.85,.93,1),es=14); TAIL=mat('Tail',(.6,.02,.01),.2,emit=(1,.06,.015),es=22); CAL=mat('Cal',(.5,.02,.02),.3)
GLASS=mat('GlassTint',(.006,.008,.01),.02,0,coat=1)
PAINTS={'white':mat('PW',(.75,.76,.78),.25,0,coat=1),'silver':mat('PS',(.35,.37,.4),.25,.8,coat=1)}
hero,obs=load_car('hero')
bpy.context.view_layer.update()
def wheels(obs):
    for o in obs:
        if o.type=='EMPTY' and o.name.startswith('Wheel'):
            wm=o.matrix_world.translation.copy()
            piv=bpy.data.objects.new('Spin_'+o.name,None);link(piv)
            r=o
            while r.parent and not r.name.startswith('CAR_'): r=r.parent
            piv.parent=r;piv.matrix_world=Matrix.Translation(wm)
            pads=[c for c in o.children if 'BrakePad' in c.name]
            mw={c:c.matrix_world.copy() for c in o.children}
            if DBG: print('WHEEL',o.name,[round(math.degrees(a),1) for a in o.matrix_world.to_euler()],wm)
            # straighten steering: strip yaw
            R=o.matrix_world.to_3x3().normalized();ax=R@Vector((1,0,0));yaw=math.atan2(ax.y,ax.x)
            if yaw>math.pi/2: yaw-=math.pi
            if yaw<-math.pi/2: yaw+=math.pi
            fix=Matrix.Translation(wm)@Matrix.Rotation(-yaw,4,'Z')@Matrix.Translation(-wm)
            for c in list(o.children):
                c.parent=r if c in pads else piv
                bpy.context.view_layer.update();c.matrix_world=fix@mw[c]
            for f in (0,700):
                piv.rotation_euler=(V*f/FPS/.38,0,0);piv.keyframe_insert('rotation_euler',frame=f)
            lin(piv)
def lin(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
DBG=True
wheels(obs)
# body kit: wing, splitter, skirts, diffuser, plate
def rbox(name,lst,m,bev=.012):
    o=boxes(name,lst,m,hero);md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=2;return o
wing=extrude('Wing',[(0,0)],0,1,paint,hero);bpy.data.objects.remove(wing)
prof=[(-.17,.0),(-.10,.035),(0,.045),(.10,.055),(.17,.085),(.17,.075),(.08,.03),(0,.012),(-.10,.0)]
vs=[];fs=[];xs=[-.9,-.6,-.3,0,.3,.6,.9];n=len(prof)
for x in xs:
    for y,z in prof: vs.append((x,1.66+y,1.13+z))
for i in range(len(xs)-1):
    for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
fs+=[tuple(range(n)),tuple((len(xs)-1)*n+j for j in reversed(range(n)))]
me=bpy.data.meshes.new('Wing');me.from_pydata(vs,[],fs);me.materials.append(paint)
o=link(bpy.data.objects.new('Wing',me));o.parent=hero
for p in me.polygons:p.use_smooth=len(p.vertices)==4
rbox('WingEnds',[(s*.905,1.66,1.16,.016,.38,.15) for s in (-1,1)],paint,.006)
rbox('WingPylon',[(s*.45,1.62,1.0,.022,.12,.30) for s in (-1,1)],trim,.006)
rbox('Splitter',[(0,-2.2,.115,1.45,.34,.022)],trim)
rbox('Diffuser',[(x,1.74,.2,.016,.26,.09) for x in (-.45,-.15,.15,.45)],trim,.004)
rbox('Skirts',[(s*1.02,-.1,.13,.10,1.95,.03) for s in (-1,1)],trim)
# ---------- traffic
traffic=[]
def dup(root,obs):
    r2=link(bpy.data.objects.new(root.name+'_d',None));mp={root:r2}
    for o in obs+[c for c in bpy.data.objects if c.name.startswith('Spin_') and c.parent==root]:
        c=o.copy();c.animation_data_clear() if o.type=='MESH' else None;link(c);mp[o]=c
    for o,c in mp.items():
        if c is not r2 and o.parent in mp: c.parent=mp[o.parent]
    return r2
w,wo=load_car('white');bpy.context.view_layer.update();wheels(wo)
s_,so=load_car('silver');bpy.context.view_layer.update();wheels(so)
cars=[(w,3.95),(s_,4.0),(dup(w,wo),7.6),(dup(s_,so),7.5),(dup(w,wo),-4.2)]
# shots (frames)
CUT_A,CUT_B,CUT_C,END=156,276,492,636
def key(o,path,v,f): setattr(o,path,v);o.keyframe_insert(path,frame=f)
def tr(o,x,segs):
    for f0,y0,f1,y1 in segs:
        key(o,'location',(x,y0,0),f0);key(o,'location',(x,y1,0),f1)
    lin(o)
tr(cars[0][0],3.95+.15,[(0,14,CUT_A+13,60),(CUT_A+14,70,CUT_B-1,95),(CUT_B,3,CUT_C-1,42),(CUT_C,-22,END,-9)])
tr(cars[1][0],4.1,[(0,46,CUT_A+13,90),(CUT_A+14,110,CUT_B-1,120),(CUT_B,26,CUT_C-1,70),(CUT_C,-55,END,-36)])
tr(cars[2][0],7.6,[(0,34,CUT_A+13,75),(CUT_A+14,95,CUT_B-1,120),(CUT_B,38,CUT_C-1,85),(CUT_C,-38,END,-24)])
tr(cars[3][0],7.5,[(0,70,CUT_A+13,110),(CUT_A+14,130,CUT_B-1,150),(CUT_B,62,CUT_C-1,105),(CUT_C,-75,END,-50)])
tr(cars[4][0],-4.2,[(0,60,CUT_A+13,95),(CUT_A+14,95,CUT_B-1,120),(CUT_B,48,CUT_C-1,85),(CUT_C,-60,END,-42)])
# env motion
OFF=-330
rig=link(bpy.data.objects.new('RIG_Fahrt',None))
for f in (0,700): key(rig,'location',(0,-OFF-V*f/FPS,0),f)
lin(rig)
for o in [hero]+[c[0] for c in cars]: o.parent=rig
for f in range(0,701):   # gentle suspension
    if f%6==0: key(hero,'location',(.05*math.sin(f/47),0,.006*math.sin(f/5.3)),f)
# ---------- camera
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cam.parent=rig;cd.lens=36;cd.sensor_width=36;cd.clip_end=3000
ss=lambda t:t*t*(3-2*t)
def campos(f):
    if f<CUT_B:
        t=f/CUT_B; u=ss(min(1,max(0,(f-40)/150)))
        a=-4+44*u-6*max(0,(f-150)/126); r=10.6-1.6*u+.5*max(0,(f-150)/126); h=.95+.1*math.sin(f/60); tx=.0;tz=1.0
    elif f<CUT_C:
        t=(f-CUT_B)/(CUT_C-CUT_B);a=14-46*ss(t);r=10.2-1.5*ss(t);h=.8+.35*t;tz=1.0
    else:
        t=(f-CUT_C)/(END-CUT_C);a=154-14*ss(t);r=10.2-.7*t;h=1.3-.2*t;tz=1.0
    a=math.radians(a);return Vector((r*math.sin(a),-r*math.cos(a)-.2,h)),Vector((0,-.2 if f<CUT_C else .45,tz))
for f in range(0,701):
    p,t=campos(min(f,END));cam.location=p;cam.rotation_mode='QUATERNION';q=(t-p).to_track_quat('-Z','Y')
    if f and q.dot(pq)<0: q.negate()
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
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.6;n.inputs['Detail'].default_value=5;nt.links.new(dv.outputs[0],n.inputs['Vector'])
    cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.48;cr.color_ramp.elements[1].position=.7;nt.links.new(n.outputs[0],cr.inputs[0])
    mx=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(cr.outputs[0],mx.inputs[0]);nt.links.new(r.outputs[0],mx.inputs[1]);mx.inputs[2].default_value=(1.15,1.15,1.15,1)
    nt.links.new(mx.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.75
    sd=bpy.data.lights.new('sun','SUN');sd.energy=1.6;sd.angle=.15;sd.color=(1,.95,.88);so_=link(bpy.data.objects.new('sun',sd));so_.rotation_euler=(math.radians(50),0,math.radians(35))
# ---------- clay override
if CLAY:
    def wire(n,l): o=boxes(n,l,dark,rig)
    T=.012
    for i,(cx,cy,z,w,h) in enumerate([(0,-.2,.02,3.2,5.6),(0,-.2,3.6,2.6,3.4),(-3.2,-.5,2.6,1.4,3.0),(3.4,0,2.8,1.4,3.0)]):
        wire('Zline%d'%i,[(cx,cy-h/2,z,w,T,T),(cx,cy+h/2,z,w,T,T),(cx-w/2,cy,z,T,h,T),(cx+w/2,cy,z,T,h,T)])
    wire('Zaxis',[(-1.6,-3.2,1.6,T,T,3.2)])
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
    fixd={'Z':(.01,.01,.01),'Road':(.17,.115,.075),'Wall':(.33,.38,.14),'Cap':(.4,.45,.19),'Rail':(.24,.33,.45),'Posts':(.24,.33,.45),'Curb':(.2,.28,.42),'Line':(.24,.16,.1),'Joint':(.25,.3,.1),'Seam':(.25,.3,.1),'Gantry':(.55,.32,.48),'Sign':(.5,.25,.42),'Deck':(.45,.48,.2),'Beams':(.3,.36,.45),'Pier':(.5,.45,.25),'ORail':(.5,.45,.3),'Lamps':(.6,.42,.42)}
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        n=o.name.split('.')[0]
        c=next((v for k_,v in fixd.items() if n.startswith(k_)),None)
        if c is None:
            if 'Glass' in n or 'Wind' in n: c=pal[1]
            elif any(q in n for q in ('Hood','Panels','Pillars','Color1','Color2','Wing')): c=pal[0] if 'Hood' not in n else (.5,.24,.34)
            else: c=random.Random(n).choice(pal)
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
    bpy.ops.file.pack_all();S.frame_end=635;S.render.filepath='//render/';S.render.threads_mode='AUTO';S.frame_set(200);bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);sys.exit(0)
for f in range(F0,F1,STEP):
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and os.path.getsize(p)>1000: continue
    t=time.time();S.frame_set(f);S.render.filepath=p[:-4]+'_t.png';bpy.ops.render.render(write_still=True);os.replace(p[:-4]+'_t.png',p);print('FRAME',f,round(time.time()-t,1),flush=True)
