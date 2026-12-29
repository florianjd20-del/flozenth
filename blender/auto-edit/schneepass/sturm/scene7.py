# LaFerrari: Schneepass + Tunnel. SHOT=P Pass, E Einfahrt, T Tunnel, S Seite, F Front
import bpy,sys,time,math,random,os,glob
import numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]
MODE,F0,F1,STEP,OUT=A[0],int(A[1]),int(A[2]),int(A[3]),A[4]
RX=int(A[5]) if len(A)>5 else 720; SPP=int(A[6]) if len(A)>6 else 32
CLAY=MODE=='clay'; SHOT=os.environ['SHOT']; FPS=60; V=58.0; LANE=-1.85
W=os.environ.get('WORK',os.getcwd()); TEX=W+'/tex/acg/'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=FPS
random.seed(4); RNG=np.random.default_rng(4)
def link(o): S.collection.objects.link(o); return o
def pbsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=0,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=pbsdf(m)
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.015
    if emit: b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    return m
class N:                                   # kleine Hilfe fuer Shader-Knoten
    def __init__(s,m): s.nt=m.node_tree;s.b=pbsdf(m)
    def new(s,t,**k):
        n=s.nt.nodes.new(t)
        for a,v in k.items(): setattr(n,a,v)
        return n
    def l(s,a,b): s.nt.links.new(a,b)
    def coord(s,scale):
        if not hasattr(s,'tc'): s.tc=s.new('ShaderNodeTexCoord')
        mp=s.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;s.l(s.tc.outputs['Object'],mp.inputs[0]);return mp.outputs[0]
    def img(s,base,kind,scale,raw=True):
        f=glob.glob(TEX+base+'_*_'+kind+'.jpg')[0];n=s.new('ShaderNodeTexImage',projection='BOX',projection_blend=.25);n.image=bpy.data.images.load(f,check_existing=True)
        if raw: n.image.colorspace_settings.name='Non-Color'
        s.l(s.coord((scale,)*3),n.inputs[0]);return n.outputs[0]
    def noise(s,scale,detail=3,st=(1,1,1),rough=.5):
        n=s.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;s.l(s.coord(st),n.inputs['Vector']);return n.outputs[0]
    def rmp(s,src,p0,v0,p1,v1):
        n=s.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP'
        for i,v in enumerate((p0,p1,v0,v1)): n.inputs[i+1].default_value=v
        s.l(src,n.inputs[0]);return n.outputs[0]
    def math(s,op,a,b):
        n=s.new('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: s.l(v,n.inputs[i])
        return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.new('ShaderNodeMixRGB',blend_type=mode)
        for i,v in enumerate((f,a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: s.l(v,n.inputs[i])
        return n.outputs[0]
    def bump(s,h,strength,dist):
        n=s.new('ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;s.l(h,n.inputs['Height']);s.l(n.outputs[0],s.b.inputs['Normal'])
SNOWY=SHOT in 'PEVHNAG'; PASS=SHOT in 'PVHNAG'   # V Front im Sturm, H von oben, N Hinterrad, X Tunnel-Umrundung, A Ausfahrt, G Einfahrt hinter dem Auto
# ---------- Materialien
road=mat('Road');n=N(road)
col=n.mix(1,n.img('Asphalt025C','Color',.42,False),(.62,.64,.70) if SNOWY else (.5,.52,.56),'MULTIPLY')
patch=n.noise(.35,5,(1,.22,1),.62); fine=n.img('Asphalt025C','Roughness',.42)
if SNOWY:
    r=n.math('MULTIPLY',fine,n.rmp(patch,.42,.55,.62,1.0))
    sx=n.new('ShaderNodeSeparateXYZ');n.l(n.coord((1,1,1)),sx.inputs[0]);ax=n.math('ABSOLUTE',sx.outputs[0],0)
    dust=n.math('MULTIPLY',n.rmp(ax,2.2,.10,4.6,1.0),n.rmp(n.noise(.9,7,(1,.12,1),.7),.46,0,.68,1));col=n.mix(dust,col,(.62,.66,.72));r=n.mix(dust,r,(.8,.8,.8))
    ICE=n.new('ShaderNodeValue');ICE.name='EIS'          # Vereisung waechst mit dem Sturm
    if SHOT=='P':
        for f_,v_ in((0,0),(205,.12),(300,1),(460,1)): ICE.outputs[0].default_value=v_;ICE.outputs[0].keyframe_insert('default_value',frame=f_)
    else: ICE.outputs[0].default_value=1
    im_=n.rmp(n.math('ADD',n.noise(.34,7,(1,.20,1),.62),n.math('MULTIPLY',ICE.outputs[0],.34)),.78,0,.86,1)
    vo=n.new('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');vo.inputs['Scale'].default_value=1.5;wv=n.new('ShaderNodeVectorMath',operation='ADD');n.l(n.coord((1,.55,1)),wv.inputs[0]);n.l(n.math('MULTIPLY',n.noise(1.3,3),.22),wv.inputs[1]);n.l(wv.outputs[0],vo.inputs['Vector'])
    crk=n.math('MULTIPLY',n.rmp(vo.outputs[0],.0,1,.012,0),n.rmp(n.noise(.6,3),.42,0,.6,1));fro=n.rmp(n.noise(.9,8,(1,.16,1),.72),.41,0,.60,1)
    fro=n.math('MAXIMUM',n.math('MULTIPLY',fro,.9),n.math('MULTIPLY',crk,.45));icol=n.mix(fro,(.055,.085,.115),(.70,.79,.88));irgh=n.mix(fro,(.045,.045,.045),(.42,.42,.42))
    if SHOT=='G':                            # Schnee und Eis enden im Tunnel, dann nasser Boden
        inn=n.rmp(sx.outputs[1],-45,0,3,1);im_=n.math('MULTIPLY',im_,inn);c0=n.mix(1,n.img('Asphalt025C','Color',.42,False),(.5,.52,.56),'MULTIPLY');col=n.mix(inn,c0,col);r=n.mix(inn,n.math('ADD',n.math('MULTIPLY',fine,.18),n.rmp(patch,.40,.015,.64,.26)),r)
    col=n.mix(im_,col,icol);r=n.mix(im_,r,irgh)
else: r=n.math('ADD',n.math('MULTIPLY',fine,.18),n.rmp(patch,.40,.015,.64,.26))      # nasser Tunnelboden
n.l(col,n.b.inputs['Base Color']);n.l(r,n.b.inputs['Roughness']);n.bump(n.img('Asphalt025C','Displacement',.42),.35 if SNOWY else .10,.012)
def concrete(name,tex,scale,tint,rough):
    m=mat(name);n=N(m);c=n.mix(1,n.img(tex,'Color',scale,False),tint,'MULTIPLY');c=n.mix(n.rmp(n.noise(.5,6,(1,1.2,.18),.65),.45,.0,.75,.65),c,(.012,.012,.013))
    n.l(c,n.b.inputs['Base Color']);n.b.inputs['Roughness'].default_value=rough;n.bump(n.img(tex,'Displacement',scale),.5,.02);return m
conc=concrete('Concrete','Concrete042A',.3,(.75,.8,.86),.55);ceil_=concrete('Ceiling','Concrete044A',.3,(.22,.23,.25),.7);port=concrete('Portal','Concrete042A',.35,(1.6,1.68,1.8),.8)
rock=mat('Rock');n=N(rock);c=n.mix(1,n.img('Rock022','Color',.12,False),(1.0,1.06,1.18) if PASS else (.6,.64,.72),'MULTIPLY');c=n.mix(.5,c,n.mix(1,n.img('Rock028','Color',.35,False),(1.2,1.3,1.5),'MULTIPLY'))
g=n.new('ShaderNodeNewGeometry');sz=n.new('ShaderNodeSeparateXYZ');n.l(g.outputs['Normal'],sz.inputs[0])
sn=n.rmp(n.math('ADD',sz.outputs[2],n.math('MULTIPLY',n.math('SUBTRACT',n.mix(.5,n.noise(.45,8,(1,1,1),.65),n.noise(.7,6,(1.3,1.3,.16),.6)),.5),1.9)),.38 if SHOT=='E' else .56,0,.47 if SHOT=='E' else .70,1)
c=n.mix(sn,c,(.80,.85,.93));n.l(c,n.b.inputs['Base Color']);n.b.inputs['Roughness'].default_value=.85
n.bump(n.mix(sn,n.img('Rock022','Displacement',.12),n.noise(1.6,5)),.8,.16)
paintline=mat('LineW');n=N(paintline);n.l(n.mix(n.rmp(n.noise(5,6,(1,.5,1),.7),.50,0,.66,1),(.55,.56,.58),(.06,.06,.065)),n.b.inputs['Base Color']);n.b.inputs['Roughness'].default_value=.5
steel=mat('Steel',(.30,.31,.33),.38,1);dark=mat('Dark',(.02,.02,.022),.6)
strip=mat('Strip',(1,1,1),.3,emit=(.80,.90,1.0),es=26);flake=mat('Flake',(.9,.93,.97),.6,emit=(.75,.85,1),es=.18)
def nebel(m,D,col,mx):                    # Dunst nach Entfernung, nur fuer die Kamera sichtbar
    nt=m.node_tree;q=lambda t:nt.nodes.new('ShaderNode'+t);out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');sh=out.inputs[0].links[0].from_socket
    cdn=q('CameraData');a=q('Math');a.operation='DIVIDE';a.inputs[1].default_value=-D;nt.links.new(cdn.outputs['View Distance'],a.inputs[0]);b=q('Math');b.operation='EXPONENT';nt.links.new(a.outputs[0],b.inputs[0]);c=q('Math');c.operation='SUBTRACT';c.inputs[0].default_value=1;nt.links.new(b.outputs[0],c.inputs[1])
    lp=q('LightPath');d=q('Math');d.operation='MULTIPLY';nt.links.new(c.outputs[0],d.inputs[0]);nt.links.new(lp.outputs['Is Camera Ray'],d.inputs[1]);e_=q('Math');e_.operation='MULTIPLY';e_.inputs[1].default_value=mx;nt.links.new(d.outputs[0],e_.inputs[0])
    em=q('Emission');em.inputs[0].default_value=(*col,1);mx_=q('MixShader');nt.links.new(e_.outputs[0],mx_.inputs[0]);nt.links.new(sh,mx_.inputs[1]);nt.links.new(em.outputs[0],mx_.inputs[2]);nt.links.new(mx_.outputs[0],out.inputs[0])
if SNOWY:
    for m_ in ((rock,) if SHOT in 'AG' else (rock,road,paintline)): nebel(m_,190 if PASS else 330,(.48,.56,.664) if PASS else (.81,.945,1.12),.995)
# ---------- Netze
def mesh(name,vs,fs,m,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(m);me.update()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    return link(bpy.data.objects.new(name,me))
def boxes(name,lst,m,bev=0):
    vs=[];fs=[]
    for (cx,cy,cz,sx,sy,sz) in lst:
        i=len(vs)
        for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]: vs.append((cx+dx*sx/2,cy+dy*sy/2,cz+dz*sz/2))
        fs+=[tuple(i+k for k in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    o=mesh(name,vs,fs,m)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def extrude(name,prof,y0,y1,m):
    k=len(prof);return mesh(name,[(x,y,z) for y in (y0,y1) for x,z in prof],[(i,i+1,k+i+1,k+i) for i in range(k-1)],m)
def vn(x,y,seed):                          # Wertrauschen
    G=np.random.default_rng(seed).random((256,256));xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);u=x-xi;v=y-yi;u=u*u*(3-2*u);v=v*v*(3-2*v)
    a=lambda i,j:G[(xi+i)%256,(yi+j)%256];return (a(0,0)*(1-u)+a(1,0)*u)*(1-v)+(a(0,1)*(1-u)+a(1,1)*u)*v
def fbm(x,y,seed,o=6,ridge=False):
    r=0;am=.5
    for i in range(o):
        q=vn(x*2**i+i*17.3,y*2**i-i*9.1,seed+i);r=r+am*((1-np.abs(2*q-1))**2 if ridge else q);am*=.5
    return r
def grid(name,xs,ys,hf,m,cut=None):
    X,Y=np.meshgrid(xs,ys,indexing='ij');P=hf(X,Y);nx,ny=X.shape
    vs=np.stack(P,-1).reshape(-1,3);I=np.arange(nx*ny).reshape(nx,ny);f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    if cut is not None: f=f[~cut(vs[f].mean(1),vs[f])]
    return mesh(name,vs.tolist(),f.tolist(),m,True)
def lines(y0,y1,xs,dash,half=4.05):
    boxes('LineE',[(s*(half+d),(y0+y1)/2,.004,.10,y1-y0,.004) for s in(-1,1) for d in (0,)],paintline)
    boxes('LineD',[(xs,y,.004,.11,3.2,.004) for y in np.arange(y0,y1,dash)],paintline)
def rail(x,s,y0,y1):
    w=[(0,.42),(.08,.48),(.08,.56),(0,.61),(0,.64),(.08,.69),(.08,.77),(0,.83)]
    extrude('Rail',[(x+s*a,z) for a,z in w],y0,y1,steel);boxes('Posts',[(x-s*.08,y,.4,.1,.12,.85) for y in np.arange(y0,y1,2.5)],steel)
HW=5.4
def tunnel(y0,y1):
    L=y1-y0;m=(y0+y1)/2
    boxes('RoadT',[(0,m,-.1,2*HW,L,.2)],road)
    for s in(-1,1):
        extrude('Wall',[(s*HW,0),(s*HW,4.7)][::s],y0,y1,conc);extrude('Cham',[(s*HW,4.7),(s*(HW-1.5),6.3)][::s],y0,y1,ceil_)
        boxes('Seam',[(s*(HW-.012),y,2.3,.02,.05,4.6) for y in np.arange(y0,y1,6)],dark);boxes('Duct',[(s*(HW-.10),m,4.62,.2,L,.16)],dark)
        boxes('Kerb',[(s*(HW-.35),m,.09,.7,L,.18)],conc);rail(s*(HW-.62),-s,y0,y1)
        boxes('StripS',[(s*(HW-.17),y,4.42,.10,5.0,.10) for y in np.arange(y0+3,y1-2,5.9)],strip)
        boxes('Pipe',[(s*2.2,m,6.18,.10,L,.10),(s*2.6,m,6.2,.06,L,.06)],dark)
    extrude('Ceil',[(-HW+1.5,6.3),(HW-1.5,6.3)],y0,y1,ceil_);boxes('Beam',[(0,y,6.2,7.6,.35,.22) for y in np.arange(y0+1,y1,11.8)],ceil_)
    boxes('StripC',[(.9,y,6.05,.12,2.6,.08) for y in np.arange(y0+6,y1,11.8)],strip);lines(y0,y1,0,9)
def flakes(name,k,lo,hi,rad,low=0):
    P=RNG.uniform(lo,hi,(k,3))
    if PASS and not low: P=P[~((np.abs(P[:,0]+2)<1.7)&(P[:,2]<3.2))];k=len(P)
    if low: P[:,2]=np.abs(RNG.normal(0,low,k))+.01
    base=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float);F=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    r=RNG.uniform(.4,1,(k,1,1))**2*rad;v=(P[:,None]+base[None]*r).reshape(-1,3);f=(F[None]+np.arange(k)[:,None,None]*6).reshape(-1,3);return mesh(name,v.tolist(),f.tolist(),flake)
if PASS and SHOT!='G':
    Y0,Y1=-900,(0 if SHOT=='A' else 60)
    boxes('RoadP',[(0,(Y0+Y1)/2,-.1,10.4,Y1-Y0,.2)],road);lines(Y0,Y1,0,9);boxes('LineE2',[(4.32,(Y0+Y1)/2,.004,.10,Y1-Y0,.004)],paintline)
    xs=np.concatenate([5+np.cumsum(np.geomspace(.12,9,120))]);ys=np.concatenate([np.arange(Y1,-300,-.8),np.arange(-300,-620,-1.0),np.arange(-620,Y0,-3)])
    def hf(s):
        def h(X,Y):
            d=X-5.12;z=-.12+.95*np.clip(d/2.2,0,1)**.7*(.35+.9*fbm(Y*.25+s*50,d*.3,11))+(d>0)*fbm(X*.5+s*9,Y*.5,5,5)*.5*np.clip(d/3,0,1)
            w=np.clip((d-3)/70,0,1);z=z+w**1.35*(95 if s<0 else 60)*(fbm(X*.012+s*40,Y*.012,21,7,True)+.15)*(1+.004*d)+np.clip(d/12,0,1)*3.2*fbm(X*.12,Y*.12+s*7,33,5,True);return s*X,Y,z
        return h
    for s in(-1,1): grid('Terr%d'%s,xs,ys if s<0 else ys[::-1],hf(s),rock)
    xm=np.linspace(-900,900,260);ym=np.linspace(-2600,-900,120);grid('Peaks',xm,ym,lambda X,Y:(X,Y,-60+np.clip(np.abs(X)/260,.05,1)*640*fbm(X*.0022+3,Y*.0022,61,8,True)),rock)
    boxes('Pole',[(s*5.0,y,.6,.05,.05,1.2) for s in(-1,1) for y in range(Y0,Y1,25)],dark);boxes('PoleR',[(s*5.0,y,1.05,.056,.056,.16) for s in(-1,1) for y in range(Y0,Y1,25)],mat('PoleRed',(.45,.02,.02),.5))
    flakes('Drift',30000,(-6,-520,0),(6,30,1),.007,.16)
if SHOT=='E':
    tunnel(-170,0);boxes('RoadE',[(0,60,-.1,10.8,120,.2)],road);lines(0,120,0,9)
    boxes('Portal',[(-6.12,.1,1.5,1.5,2.36,9.2),(6.12,.1,1.5,1.5,2.36,9.2),(0,.1,7.2,13.74,2.4,2.2),(0,.1,8.45,14.3,2.7,.3)],port,.05)
    bpy.data.objects['Portal'].location.z=0
    def hm(X,Y):                             # Berg ueber dem Tunnel, davor Absturz zur Kamera
        rg=fbm(X*.06+2,Y*.06,71,7,True);rf=fbm(X*.35,Y*.35,81,6,True)
        back=np.clip((-Y-.3)/2.2,0,1);side=np.clip((np.abs(X)-6.9)/3,0,1)
        mt=8.2+(-Y).clip(0)*.95+rg*16*np.clip(-Y/14,0,1)+rf*2.0;left=np.clip((-X-6.4)/5,0,1)**.8*(7+rg*22+(-X-6.4).clip(0)*.6)
        up=np.where(X<0,np.maximum(left+rf*1.2*np.clip((-X-6)/2,0,1),mt*back),mt*back)
        dn=-np.clip(X-5.9,0,None)**1.05*2.1-(rf-.35)*4.5*np.clip((X-6.2)/2,0,1)-(rg-.3)*13*np.clip((X-6)/5,0,1)+.12*(X>5.5)
        rgt=np.clip((-Y+1.0+2*(rf-.5))/2.5,0,1);z=np.where(X>5.45,dn*(1-rgt)+(mt*np.clip(1-(X-7)/38,.1,1))*rgt,up)
        z=np.where((np.abs(X)<=5.45)&(Y>-.6),-.35,z);fr_=np.clip((np.abs(X)-7)/2,0,1);return X+.35*(rf-.5)*side,Y+(1.6*(rf-.45)+4.0*(rg-.35))*fr_*np.clip(1-np.abs(Y+1.5)/9,0,1),z
    xs=np.concatenate([np.arange(-60,-14,.7),np.arange(-14,34,.22),np.arange(34,60,.8)]);ys=np.concatenate([np.arange(40,16,-.5),np.arange(16,-24,-.22),np.arange(-24,-90,-.9)])[::-1]
    grid('Berg',xs,ys,hm,rock,lambda c,v:(np.abs(c[:,0])<6.7)&(c[:,1]>-3.4)&(c[:,1]<1.4)&(c[:,2]<8.2))
    xm=np.linspace(-420,300,260);ym=np.linspace(-700,-110,200);grid('Peaks',xm,ym,lambda X,Y:(X,Y,-40+330*np.exp(-((X+150)/170)**2-((Y+430)/190)**2)*(.35+1.0*fbm(X*.007,Y*.007,91,8,True))),rock)
    for i,(vx,vy,vz) in enumerate(((-1.6,1.0,-1.5),(-2.4,.4,-1.1),(-1.0,1.5,-1.9))):
        o=flakes('Fl%d'%i,2600,(-6,0,-9),(28,34,17),(.022,.03,.018)[i])
        for f in(-5,400): o.location=(vx*f/FPS+2,vy*f/FPS-1,vz*f/FPS+2);o.keyframe_insert('location',frame=f)
if SHOT=='G':
    tunnel(-430,0);boxes('RoadE',[(0,80,-.1,10.8,160,.2)],road);lines(0,160,0,9);boxes('LineE2',[(4.32,80,.004,.10,160,.004)],paintline)
    boxes('Portal',[(-6.12,.1,1.5,1.5,2.36,9.2),(6.12,.1,1.5,1.5,2.36,9.2),(0,.1,7.2,13.74,2.4,2.2),(0,.1,8.45,14.3,2.7,.3)],port,.05)
    for s in(-1,1): mesh('PortalE%d'%s,[(s*x,y,z) for y in(1.24,-1.1) for x,z in((5.5,4.6),(5.5,6.4),(3.75,6.4))],[(0,1,2),(3,5,4),(0,2,5,3)],port)
    xs=np.concatenate([5+np.cumsum(np.geomspace(.12,9,120))]);ys=np.arange(150,-.3,-.6)
    def hf(s):
        def h(X,Y):
            d=X-5.12;z=-.12+.95*np.clip(d/2.2,0,1)**.7*(.35+.9*fbm(Y*.25+s*50,d*.3,11))+(d>0)*fbm(X*.5+s*9,Y*.5,5,5)*.5*np.clip(d/3,0,1)
            w=np.clip((d-3)/70,0,1);z=z+w**1.35*(95 if s<0 else 60)*(fbm(X*.012+s*40,Y*.012,21,7,True)+.15)*(1+.004*d)+np.clip(d/12,0,1)*3.2*fbm(X*.12,Y*.12+s*7,33,5,True);return s*X,Y,z
        return h
    for s in(-1,1): grid('Terr%d'%s,xs,ys if s<0 else ys[::-1],hf(s),rock)
    def hm(X,Y):                             # Berg, in den der Tunnel hineinfuehrt
        rg=fbm(X*.06+2,Y*.06,71,7,True);rf=fbm(X*.35,Y*.35,81,6,True);ax=np.abs(X);back=np.clip((-Y-.3)/2.2,0,1);side=np.clip((ax-6.9)/3,0,1)
        mt=8.2+(-Y).clip(0)*.95+rg*16*np.clip(-Y/14,0,1)+rf*2.0;wd_=np.clip((ax-6.4)/5,0,1)**.8*(5+rg*18+(ax-6.4).clip(0)*.6)*np.clip((5-Y)/6,0,1)
        z=np.maximum(wd_+rf*1.2*np.clip((ax-6)/2,0,1)*np.clip((5-Y)/3,0,1)-.4,mt*back);z=np.where((ax<=5.45)&(Y>-.6),-.35,z);z=np.where((ax<6.8)&(Y>1.2),-.6,z)
        return X+.35*(rf-.5)*side,Y+(1.6*(rf-.45)+4.0*(rg-.35))*np.clip((ax-7)/2,0,1)*np.clip(1-np.abs(Y+1.5)/9,0,1),z
    grid('Berg',np.concatenate([np.arange(-70,-14,.7),np.arange(-14,14,.22),np.arange(14,70,.7)]),np.concatenate([np.arange(8,-24,-.22),np.arange(-24,-110,-.9)])[::-1],hm,rock,lambda c,v:(np.abs(c[:,0])<6.7)&(c[:,1]>-3.4)&(c[:,2]<8.2))
    boxes('Pole',[(s*5.0,y,.6,.05,.05,1.2) for s in(-1,1) for y in range(12,160,25)],dark);boxes('PoleR',[(s*5.0,y,1.05,.056,.056,.16) for s in(-1,1) for y in range(12,160,25)],mat('PoleRed',(.45,.02,.02),.5))
if SHOT in 'TSFX': tunnel(-430,60)
if SHOT=='A': tunnel(0,150)
# ---------- Auto
def lin(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def key(o,path,v,f): setattr(o,path,v);o.keyframe_insert(path,frame=f)
ss=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));mix=lambda a,b,t:a+(b-a)*t
rosso=mat('PaintRosso',(.36,.0025,.004),.24,.55,coat=1);n=N(rosso);n.bump(n.noise(900,1),.06,.0006)
HEAD=mat('Head',(1,1,1),.2,emit=(.86,.94,1),es=5 if SHOT=='V' else 13);TAIL=mat('Tail',(.6,.02,.01),.2,emit=(1,.018,.008),es=55 if not SNOWY else 32)
blk=mat('LFBlack',(.006,.006,.007),.42)
gl=bpy.data.materials.new('Glass');gl.use_nodes=True;nt=gl.node_tree;nt.nodes.clear();o_=nt.nodes.new('ShaderNodeOutputMaterial');mx=nt.nodes.new('ShaderNodeMixShader');fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.5;tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.16,.18,.19,1);gs=nt.nodes.new('ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=.01
for a,b in((fr.outputs[0],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(gs.outputs[0],mx.inputs[2]),(mx.outputs[0],o_.inputs[0])): nt.links.new(a,b)
with bpy.data.libraries.load(os.environ.get('LAFERRARI',W+'/lf/lf.blend')) as (src,dst): dst.objects=[x for x in src.objects if x.startswith('LF')]
rig=link(bpy.data.objects.new('RIG_Fahrt',None));hero=link(bpy.data.objects.new('CAR_hero',None));hero.parent=rig
T_={'LFB12':rosso,'LFB80':HEAD,'LFB84':HEAD,'LFB66':TAIL,'LFB62':TAIL,'LFB40':TAIL,'LFB16':TAIL,'LFB8':blk,'LFB58':gl,'LFB56':gl}
for o in dst.objects:
    link(o);t=T_.get(o.name.split('_')[0])
    if t: o.material_slots[0].link='OBJECT';o.material_slots[0].material=t
    if o.type=='EMPTY':
        o.parent=rig if False else hero
        for f in(-10,500): o.rotation_euler=(V*f/FPS/o['r'],0,0);o.keyframe_insert('rotation_euler',frame=f)
        lin(o)
    elif not o.parent: o.parent=hero
NF={'P':456,'E':76,'T':166,'S':90,'F':150,'V':176,'H':151,'N':76,'X':126,'A':201,'G':226}[SHOT]
Ys={'P':-20,'E':26,'T':30,'S':20,'F':30,'V':-200,'H':-60,'N':-150,'X':30,'A':75,'G':68}[SHOT]
for f in(-6,NF+6): key(rig,'location',(LANE,Ys-V*f/FPS,0),f)
lin(rig)
sm=lambda f,a,s:a*(math.sin(f/s)+.6*math.sin(f/s*2.3+1.1)+.35*math.sin(f/s*5.1+2.2))
def hx(f):                                   # leichtes Lenken in der eigenen Spur
    if SHOT=='P': return .55*ss(f/170)-.25-.50*ss((f-210)/130)+.35*ss((f-350)/100)
    if SHOT in 'VH': return .28*math.sin(f/38)
    if SHOT=='T': return -.25+.35*ss((f-50)/100)
    return .05*math.sin(f/40)
for f in range(-6,NF+7):
    d=hx(f+1)-hx(f-1);key(hero,'location',(hx(f),0,-.006+sm(f,.0022,7)),f);key(hero,'rotation_euler',(sm(f+40,.0011,8),-d*.9+sm(f+9,.0012,9),d*2.2),f)
lin(hero)
for s in(-1,1):                             # Abblendlicht auf der Strasse
    ld=bpy.data.lights.new('Abblend','SPOT');ld.energy=300 if not SNOWY else 350;ld.spot_size=math.radians(62);ld.spot_blend=.8;ld.shadow_soft_size=.05;ld.color=(.88,.95,1);lo=link(bpy.data.objects.new('Abblend%d'%s,ld));lo.parent=hero;lo.location=(s*.72,-2.42,.60);lo.rotation_euler=(math.radians(82),0,math.pi)
# ---------- Kamera
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cd.sensor_width=36;cd.clip_end=6000;cd.clip_start=.03
if SHOT!='E': cam.parent=rig
cd.lens={'P':34,'E':27,'T':27,'S':23.5,'F':33,'V':33,'H':27,'N':38,'X':24,'A':30,'G':29}[SHOT]
def campos(f):
    sh=Vector((sm(f+3,.006,11),0,sm(f+50,.005,9)));lk=Vector((sm(f+80,.010,13),0,sm(f+21,.009,10)));roll=math.radians(sm(f+5,.25,17))
    if SHOT=='P':
        u=ss(f/200);w=ss((f-215)/225);g=ss((f-215)/60);p=Vector((mix(mix(-1.15,.80,u),-.85,w),mix(mix(6.2,7.3,u),6.0,w),mix(mix(.62,.88,u),.66,w)));q=Vector((mix(mix(.15,-.05,u),.12,w),0,mix(1.24,1.30,u)));roll+=math.radians(mix(mix(4.5,-1.2,u),2.2,w));sh*=1+1.3*g;lk*=1+1.1*g
    elif SHOT=='E': t=f/80;p=Vector((mix(15.6,15.0,t),mix(19.2,18.6,t),3.7));q=Vector((1.0,-.6,mix(4.5,4.4,t)));sh*=.6;lk*=2
    elif SHOT=='T':
        t=ss((f-4)/62);e=ss((f-60)/110);up=mix(56,3.5,1-(1-t)**1.6)+1.4*math.sin(max(0,f-60)/16)*math.exp(-max(0,f-60)/26);p=Vector((mix(.75,-.1,ss(f/120)),mix(4.9,mix(6.4,8.0,e),t),mix(1.25,1.05,t)));y=math.radians(mix(-7,1.0,ss(f/110)));q=p+Vector((math.sin(y)*math.cos(math.radians(up)),-math.cos(y)*math.cos(math.radians(up)),math.sin(math.radians(up))));lk*=.12;roll+=math.radians(mix(5,0,t))
    elif SHOT=='V': t=ss(f/176);p=Vector((mix(-1.55,1.25,t),mix(-6.9,-6.4,t),mix(.46,.72,t)));q=Vector((mix(-.1,-.25,t),0,mix(1.12,1.0,t)));roll+=math.radians(mix(3.5,-2.5,t));sh*=2;lk*=1.8
    elif SHOT=='H': t=ss(f/151);p=Vector((mix(4.4,-1.6,t),mix(7.6,10.2,t),mix(3.1,5.2,t)));q=Vector((0,mix(-1.5,-4.5,t),mix(.9,.5,t)));roll+=math.radians(mix(-4,3,t));sh*=2;lk*=2
    elif SHOT=='N': t=f/76;p=Vector((mix(2.15,1.75,t),mix(3.55,4.0,t),mix(.36,.44,t)));q=Vector((mix(.62,.45,t),.6,mix(.62,.66,t)));sh*=1.6;lk*=1.3;roll+=math.radians(-3)
    elif SHOT=='X': t=ss(f/126);an=mix(-.72,.78,t);p=Vector((3.35*math.cos(an)+.35,3.9*math.sin(an)+.1,mix(.42,.92,t)));q=Vector((.25,mix(-.95,.95,t),mix(.72,.80,t)));roll+=math.radians(mix(-4,3,t))
    elif SHOT=='A':
        w=V/FPS*sum(ss((k-95)/50) for k in range(0,max(0,f)));t=ss(f/90);p=Vector((mix(.7,-.1,t),mix(5.6,7.2,t)+w,mix(.62,.95,t)));q=Vector((mix(.1,0,t),-4,mix(1.25,1.45,t)));roll+=math.radians(mix(-4,0,t))
    elif SHOT=='G':                          # hinter dem Auto bleiben und mit in den Tunnel fahren
        t=ss(f/105);w=ss((f-85)/140);g=math.exp(-((f-78)/9)**2);p=Vector((mix(mix(.85,-.75,t),.15,w),mix(mix(6.3,5.7,t),7.0,w),mix(mix(.95,.72,t),1.0,w)));q=Vector((mix(-.25,0,t),-3,mix(1.45,1.35,w)));roll+=math.radians(mix(mix(-3.5,2.5,t),0,w));sh*=1.6-.6*w+g;lk*=1.5-.5*w+g
    elif SHOT=='S': t=f/100;p=Vector((6.75,mix(.25,-.35,t),1.0));q=Vector((0,mix(.25,-.35,t)+.02,1.28));lk*=.8
    else: t=ss(f/156);p=Vector((mix(1.5,-.95,t),mix(-6.2,-5.5,t),mix(.42,.60,t)));q=Vector((mix(.12,-.05,t),0,mix(1.02,.95,t)));roll+=math.radians(mix(-3,2,t))
    return p+sh,q+lk,roll
pq=None
for f in range(-6,NF+7):
    p,t,ro=campos(f);cam.location=p;cam.rotation_mode='QUATERNION';q=((t-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(ro,3,'Z')).to_quaternion()
    if pq and q.dot(pq)<0: q.negate()
    pq=q;cam.rotation_quaternion=q;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
lin(cam)
if SHOT!='E' and not CLAY: cd.dof.use_dof=True;cd.dof.aperture_fstop=2.0;cd.dof.focus_distance={'P':4.6,'T':4.6,'S':5.8,'F':3.9,'V':3.9,'H':9.5,'N':2.7,'X':2.9,'A':5.2,'G':5.0}[SHOT]
if os.environ.get('KAM'):
    import json;D_=[]
    for f in range(NF): S.frame_set(f);D_.append(dict(cam=[list(x) for x in cam.matrix_world],rig=list(rig.location) if SHOT!='E' else [0,0,0],hero=list(hero.matrix_world.translation)))
    json.dump(dict(lens=cd.lens,frames=D_),open(os.environ['KAM'],'w'));sys.exit(0)
# ---------- Himmel
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=next(x for x in nt.nodes if x.type=='BACKGROUND')
if CLAY: bg.inputs[0].default_value=(.045,.045,.045,1)
elif not SNOWY: bg.inputs[0].default_value=(.02,.025,.035,1);bg.inputs[1].default_value=.35
else:
    q=lambda t:nt.nodes.new('ShaderNode'+t);tc=q('TexCoord');sp=q('SeparateXYZ');nt.links.new(tc.outputs['Generated'],sp.inputs[0]);ad=q('Math');ad.inputs[1].default_value=.16;nt.links.new(sp.outputs[2],ad.inputs[0]);cx=q('CombineXYZ');[nt.links.new(ad.outputs[0],cx.inputs[i]) for i in range(3)]
    dv=q('VectorMath');dv.operation='DIVIDE';nt.links.new(tc.outputs['Generated'],dv.inputs[0]);nt.links.new(cx.outputs[0],dv.inputs[1]);nz=q('TexNoise');nz.inputs['Scale'].default_value=1.35;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.56;nz.inputs['Distortion'].default_value=.35;nt.links.new(dv.outputs[0],nz.inputs['Vector'])
    cr=q('ValToRGB');e=cr.color_ramp.elements;e[0].position=.36;e[0].color=(.20,.245,.31,1);e[1].position=.68;e[1].color=(.74,.82,.93,1);nt.links.new(nz.outputs[0],cr.inputs[0]);hz=q('MapRange');hz.interpolation_type='SMOOTHSTEP';hz.inputs[1].default_value=.02;hz.inputs[2].default_value=.42;nt.links.new(sp.outputs[2],hz.inputs[0]);hm_=q('MixRGB');nt.links.new(hz.outputs[0],hm_.inputs[0]);hm_.inputs[1].default_value=(.60,.70,.83,1);nt.links.new(cr.outputs[0],hm_.inputs[2]);nt.links.new(hm_.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.8 if PASS else 1.35
wd.mist_settings.start=0;wd.mist_settings.depth=2000;wd.mist_settings.falloff='LINEAR'
# ---------- Viewport-Look
if CLAY:
    m=bpy.data.materials.new('Clay');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();q=lambda t:nt.nodes.new('ShaderNode'+t)
    out=q('OutputMaterial');em=q('Emission');nt.links.new(em.outputs[0],out.inputs[0]);oi=q('ObjectInfo');geo=q('NewGeometry');d=q('VectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=Vector((.35,.45,.82)).normalized();nt.links.new(geo.outputs['Normal'],d.inputs[0])
    mr=q('MapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;mr.inputs[3].default_value=.20;mr.inputs[4].default_value=1.0;nt.links.new(d.outputs['Value'],mr.inputs[0])
    ao=q('AmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.35;ml=q('Math');ml.operation='MULTIPLY';nt.links.new(mr.outputs[0],ml.inputs[0]);nt.links.new(ao.outputs['AO'],ml.inputs[1])
    mu=q('VectorMath');mu.operation='SCALE';nt.links.new(oi.outputs['Color'],mu.inputs[0]);nt.links.new(ml.outputs[0],mu.inputs['Scale']);nt.links.new(mu.outputs[0],em.inputs[0]);S.view_layers[0].material_override=m
    fx={'Road':(.36,.36,.22),'Wall':(.28,.40,.42),'Cham':(.22,.33,.34),'Ceil':(.20,.31,.32),'Line':(.45,.27,.42),'Rail':(.30,.42,.24),'Posts':(.30,.42,.24),'Strip':(.62,.36,.30),'Portal':(.48,.46,.30),'Terr':(.36,.52,.47),'Berg':(.36,.54,.46),'Peaks':(.33,.42,.56),'Kerb':(.42,.27,.36),'LFB12':(.52,.40,.60),'LFB58':(.62,.34,.36),'LFB56':(.62,.34,.36),'LFB8':(.36,.44,.60),'LFB10':(.38,.46,.62),'LFB14':(.34,.5,.5)}
    for o in bpy.data.objects:
        if o.type=='MESH':
            k=o.name.split('.')[0].split('_')[0];c=fx.get(k) or next((v for a,v in fx.items() if not a.startswith('LFB') and k.startswith(a)),None) or [x*.62 for x in __import__('colorsys').hsv_to_rgb(random.Random(o.name).random(),.38,1)];o.color=(*c,1)
# ---------- Render
S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=12 if CLAY else SPP;C.use_adaptive_sampling=not CLAY;C.adaptive_threshold=float(os.environ.get('ADT','.05'));C.adaptive_min_samples=8
C.use_denoising=True;C.denoising_prefilter=os.environ.get('PRE','ACCURATE');C.denoising_quality=os.environ.get('DQ','HIGH');C.max_bounces=int(os.environ.get('MB','4'));C.diffuse_bounces=1;C.glossy_bounces=3;C.transparent_max_bounces=8;C.transmission_bounces=2;C.caustics_reflective=False;C.caustics_refractive=False;C.sample_clamp_indirect=6;C.sample_clamp_direct=0;C.blur_glossy=.4
C.use_light_tree=False;S.render.use_persistent_data=True;S.render.use_motion_blur=not CLAY;S.render.motion_blur_shutter=.55
S.render.resolution_x=RX;S.render.resolution_y=RX*16//9;S.view_settings.view_transform='Standard'
S.frame_start=0;S.frame_end=NF-1
if len(A)>7: S.render.threads_mode='FIXED';S.render.threads=int(A[7])
im=S.render.image_settings;EXT='png'
if OUT.endswith('.blend'):
    S.view_settings.view_transform='AgX';bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.file.pack_all();S.render.filepath='//render/';S.frame_set(40);bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);sys.exit(0)
TIEFE=bool(os.environ.get('TIEFE'))         # nur Tiefe, Scheiben zaehlen als Auto
if CLAY and 'Drift' in bpy.data.objects: bpy.data.objects['Drift'].hide_render=True
if TIEFE: C.samples=1;C.use_denoising=False;C.pixel_filter_type='BOX';C.filter_width=.01
if CLAY and not TIEFE: im.file_format='PNG'
else:
    S.view_layers[0].use_pass_mist=True;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='DWAA';EXT='exr'
L=range(F0,min(F1,NF),STEP)
for f in L:
    p=f'{OUT}/{f:04d}.{EXT}'
    if os.path.exists(p) and os.path.getsize(p)>1000: continue
    t=time.time();S.frame_set(f);S.render.filepath=f'{OUT}/{f:04d}_t.{EXT}';bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('FRAME',SHOT,f,round(time.time()-t,1),flush=True)
