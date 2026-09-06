import bpy, importlib.util, numpy as np
from pathlib import Path
root=Path('C:/Users/User/Desktop/seaplane-vr-game')
s=importlib.util.spec_from_file_location('_sharp_probe',root/'scripts/game/author_canopy_normals.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=m.read(m.PROFILE);source=root/p['source'];assert m.sha(source)==p['source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source))
rows=[]
for name in ['SM_Veg_broadleaf_a_00'+('' if i==0 else '_LOD'+str(i)) for i in range(4)]:
 o=bpy.data.objects[name];mesh=o.data;before=m.geometry(o);groups,_=m.closed_lobes(o,p)
 old,wanted,selected=m.candidate_normals(o,groups,p)
 edges={mesh.loops[l].edge_index for i in selected for l in mesh.polygons[i].loop_indices}
 original_sharp=m.array(mesh.edges,'use_edge_sharp',1,np.bool_)
 for e in edges:mesh.edges[e].use_edge_sharp=False
 for i in selected:mesh.polygons[i].use_smooth=True
 mesh.update();mesh.normals_split_custom_set(wanted.tolist());mesh.update()
 actual=m.array(mesh.corner_normals,'vector',3);err=np.max(np.abs(actual-wanted),axis=1)
 mask=np.zeros(len(old),dtype=bool)
 for i in selected:mask[list(mesh.polygons[i].loop_indices)]=True
 unselected_edges=np.ones(len(mesh.edges),dtype=bool);unselected_edges[list(edges)]=False
 rows.append({'object':name,'max_error':float(err.max()),'bad_corners':int(np.sum(err>=.002)),
 'unselected_error':float(np.max(np.abs(actual[~mask]-old[~mask]))),
 'geometry_preserved':m.geometry(o)==before,'unselected_sharp_preserved':bool(np.array_equal(original_sharp[unselected_edges],m.array(mesh.edges,'use_edge_sharp',1,np.bool_)[unselected_edges]))})
result={'rows':rows,'source_file_unchanged':m.sha(source)==p['source_sha256']}
bpy.ops.wm.open_mainfile(filepath=str(source))
