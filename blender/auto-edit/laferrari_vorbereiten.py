# LaFerrari vorbereiten: echte Groesse, Raeder als drehbare Gruppen
import bpy,numpy as np,sys
from mathutils import Matrix,Vector
SRC,OUT=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC);bpy.context.view_layer.update()
S=bpy.context.scene;obs=[o for o in bpy.data.objects if o.type=='MESH']
def co(o):
    a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
for o in obs:
    m=o.matrix_world.copy();o.parent=None;o.data.transform(m);o.matrix_world=Matrix()
A=np.concatenate([co(o) for o in obs]);mn,mx=A.min(0),A.max(0);s=4.702/(mx[1]-mn[1]);c=(mn+mx)/2
M=Matrix.Scale(s,4)@Matrix.Translation((-c[0],-c[1],-mn[2]))
for o in obs: o.data.transform(M)
g={}
for o in obs:
    n=int(o.name.split('_')[1]);k=0 if 127<=n<=139 else 1 if 142<=n<=154 else 2 if 157<=n<=169 else 3 if 172<=n<=184 else None
    mt=o.data.materials[0]
    b=next((x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if b: print('MAT',n,mt.name,'tex' if b.inputs['Base Color'].is_linked else [round(x,2) for x in b.inputs['Base Color'].default_value[:3]],'a%.2f'%b.inputs['Alpha'].default_value,'m%.1f r%.1f'%(b.inputs['Metallic'].default_value,b.inputs['Roughness'].default_value),'T%.1f'%b.inputs['Transmission Weight'].default_value)
    if k is None: o.name='LFB%d_%s'%(n,mt.name)
    else: g.setdefault(k,[]).append(o)
for k,l in g.items():
    v=co(l[0]);c=Vector([float(x) for x in (v.min(0)+v.max(0))/2]);r=float(v[:,2].max()-v[:,2].min())/2;print('WHEEL',k,c,r)
    e=bpy.data.objects.new('LFWheel%d'%k,None);S.collection.objects.link(e);e.location=c;e['r']=r
    for o in l: o.data.transform(Matrix.Translation(-c));o.name='LFW%d_%s'%(k,o.data.materials[0].name);o.parent=e
for o in [o for o in bpy.data.objects if o.type=='EMPTY' and not o.name.startswith('LFWheel')]: bpy.data.objects.remove(o)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=OUT)
