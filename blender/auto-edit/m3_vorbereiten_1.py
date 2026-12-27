import bpy,numpy as np,sys,math
from mathutils import Matrix,Vector
P='/home/user/holding-1-at-a-time/ai-scheduler/public/2021-BMW-M3/scene.gltf'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=P);bpy.context.view_layer.update()
obs=[o for o in bpy.data.objects if o.type=='MESH']
def co(o):
    a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
allv=[]
for o in obs:
    m=o.matrix_world.copy();o.parent=None;o.data.transform(m);o.matrix_world=Matrix();allv.append(co(o))
A=np.concatenate(allv);mn,mx=A.min(0),A.max(0);s=4.794/(mx[1]-mn[1]);c=(mn+mx)/2
M=Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((-c[0],-c[1],-mn[2]))
for o in obs: o.data.transform(M)
A=np.concatenate([co(o) for o in obs]);print('SIZE',A.min(0),A.max(0),len(A))
# wheel centres: lowest points
low=A[A[:,2]<.02];WC=[]
for sx in(-1,1):
    for sy in(-1,1):
        q=low[(low[:,0]*sx>0)&(low[:,1]*sy>0)]; WC.append((q[:,0].min(),q[:,0].max(),(q[:,1].min()+q[:,1].max())/2)); print('LOW',sx,sy,WC[-1],len(q))
def mname(o): return o.data.materials[0].name
def comps(me):
    n=len(me.vertices);e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    v=co_(me);_,w=np.unique(np.round(v,4),axis=0,return_inverse=True);w=w.ravel();lab=np.arange(w.max()+1);E=w[e]
    while True:
        a=lab[E[:,0]];b=lab[E[:,1]];m=np.minimum(a,b);L=lab.copy();np.minimum.at(L,a,m);np.minimum.at(L,b,m);np.minimum.at(L,E[:,0],m);np.minimum.at(L,E[:,1],m);L=L[L]
        if (L==lab).all():break
        lab=L
    return lab[w],v
def co_(me):
    a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);return a.reshape(-1,3)
import bmesh
wheels={i:[] for i in range(4)};R=None
for o in list(obs):
    b=next((n for n in o.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    v=co_(o.data);bc=b.inputs['Base Color'];print('MAT',o.name,mname(o),'tex' if bc.is_linked else [round(x,2) for x in bc.default_value[:3]],'a%.2f'%b.inputs['Alpha'].default_value,'em',b.inputs['Emission Color'].is_linked,'n',len(v),np.round(v.min(0),2),np.round(v.max(0),2))
    if 'allipe' in mname(o): continue
    lab,v=comps(o.data);ids,inv=np.unique(lab,return_inverse=True);inv=inv.ravel();sel=np.full(len(ids),-1)
    for i,(x0,x1,cy) in enumerate(WC):
        cx=(x0+x1)/2;r=np.hypot(v[:,1]-cy,v[:,2]-.345);ok=(r<.365)&(np.abs(v[:,0]-cx)<.21)
        good=np.ones(len(ids),bool);np.logical_and.at(good,inv,ok);sel[good]=i
    vs=sel[inv]
    if (vs<0).all(): continue
    for i in range(4):
        if not (vs==i).any(): continue
        n=o.copy();n.data=o.data.copy();bpy.context.scene.collection.objects.link(n)
        bm=bmesh.new();bm.from_mesh(n.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[x for x in bm.verts if vs[x.index]!=i],context='VERTS');bm.to_mesh(n.data);bm.free()
        wheels[i].append(n)
    if (vs>=0).all(): bpy.data.objects.remove(o)
    else:
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[x for x in bm.verts if vs[x.index]>=0],context='VERTS');bm.to_mesh(o.data);bm.free()
for i,l in wheels.items():
    v=np.concatenate([co(o) for o in l]);x0,x1,cy=WC[i]
    rr=(v[:,2].max()-v[:,2].min())/2;c=Vector(((x0+x1)/2,(v[:,1].min()+v[:,1].max())/2,(v[:,2].max()+v[:,2].min())/2));print('WHEEL',i,c,'r',rr,len(v),[mname(o) for o in l])
    e=bpy.data.objects.new('M3Wheel%d'%i,None);bpy.context.scene.collection.objects.link(e);e.location=c;e['r']=float(rr)
    for o in l:
        o.data.transform(Matrix.Translation(-c));o.parent=e;o.name='M3W%d_%s'%(i,mname(o))
for o in [o for o in bpy.data.objects if o.type=='EMPTY' and not o.name.startswith('M3Wheel')]: bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.startswith('M3W'): o.name='M3B_'+mname(o)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
