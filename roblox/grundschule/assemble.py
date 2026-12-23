import sys,time,importlib,traceback; d=sys.argv[1]; sys.path.insert(0,d); sys.path.insert(0,d+'/parts')
import kit as K, bpy
t=time.time(); K.reset()
for m in ('shell','floor1','floor2','floor3','outside'):
    try: importlib.import_module('parts.'+m).build(); print(m,'ok',round(time.time()-t))
    except Exception: traceback.print_exc()
K.report(); print(sorted(c.name for c in bpy.data.collections))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
