import bpy,bmesh,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]);S=bpy.context.scene
o=bpy.data.objects['M3B_Merged_materials.007']
def pick(o,test,name,mn):
    n=o.copy();n.data=o.data.copy();S.collection.objects.link(n);n.name=name;m=bpy.data.materials.new(mn);m.use_nodes=True;n.data.materials.clear();n.data.materials.append(m)
    c=0
    for ob,keep in((n,True),(o,False)):
        bm=bmesh.new();bm.from_mesh(ob.data);f=[x for x in bm.faces if test(x.calc_center_median())!=keep];bmesh.ops.delete(bm,geom=f,context='FACES');c=len(bm.faces) if keep else c;bm.to_mesh(ob.data);bm.free()
    print('PICK',name,c)
pick(o,lambda c:abs(c.x)>.42 and c.y>1.85 and .79<c.z<.96,'M3T_LED','M3TailLED')
for o in S.objects:
    if o.type=='MESH' and any(k in o.name for k in('Window1Mtl','Rearleftdoorwindow','Taillightglass21Mtl_0')):
        for a in [a.name for a in o.data.attributes if a.name=='custom_normal']: o.data.attributes.remove(o.data.attributes[a])
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);
        for f in bm.faces:f.smooth=True
        bm.to_mesh(o.data);bm.free();print('WIN',o.name)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
