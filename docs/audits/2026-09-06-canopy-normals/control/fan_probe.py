import bpy, importlib.util, numpy as np
from pathlib import Path
root = Path('C:/Users/User/Desktop/seaplane-vr-game')
s = importlib.util.spec_from_file_location('_fan_probe', root/'scripts/game/author_canopy_normals.py')
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
p = m.read(m.PROFILE); source = root/p['source']
assert m.sha(source) == p['source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source))
o = bpy.data.objects['SM_Veg_broadleaf_a_00']; mesh = o.data
groups, _ = m.closed_lobes(o, p)
old, wanted, selected = m.candidate_normals(o, groups, p)
for i in selected: mesh.polygons[i].use_smooth = True
mesh.normals_split_custom_set(wanted.tolist()); mesh.update()
actual = m.array(mesh.corner_normals, 'vector', 3)
err = np.max(np.abs(actual-wanted), axis=1)
loop_face = {l:f.index for f in mesh.polygons for l in f.loop_indices}
rows=[]
for li in np.flatnonzero(err >= .002):
    v=mesh.loops[int(li)].vertex_index
    loops=[l.index for l in mesh.loops if l.vertex_index==v]
    rows.append({'bad_loop':int(li),'vertex':v,'corners':[{'loop':i,'face':loop_face[i],
      'face_normal':list(mesh.polygons[loop_face[i]].normal),'wanted':wanted[i].tolist(),
      'actual':actual[i].tolist(),'error':float(err[i])} for i in loops]})
result={'rows':rows,'blender':bpy.app.version_string,'set_sharp_doc':mesh.set_sharp_from_angle.__doc__}
bpy.ops.wm.open_mainfile(filepath=str(source))
