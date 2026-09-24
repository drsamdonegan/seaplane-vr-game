"""Diagnose recorded flat-normal outliers with cyclic corner order only."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')/'DriftwoodCove_CliffCage.blend'
def run():
 rows,proof=runpy.run_path(str(H/'ridge-build.py'))['build'](False);records=json.loads((H/'normal-probe.json').read_text())['records']
 try:
  for d,smooth,r in rows:
   diagnostic=H/(r['name']+'-normal-diagnostic.json');bad=json.loads(diagnostic.read_text())['failed_faces'] if diagnostic.exists() else [];v=d['blender_vertices_m'];f=d['triangles']
   for face in bad:
    assert not smooth[face] and face<len(f)-int(d['common_cap_face_count'])
    points=v[f[face]];p=points.astype(float);n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n);tests=[]
    for rotation in range(3):
     small=bpy.data.meshes.new('CyclicNormalProbe42');small.from_pydata(points.tolist(),[],[np.roll(np.arange(3),-rotation).tolist()]);small.update();small.normals_split_custom_set(np.tile(n,(3,1)).tolist());small.update();cn=np.array([tuple(c.vector) for c in small.corner_normals],float);cn/=np.linalg.norm(cn,axis=1)[:,None];tests.append(dict(rotation=rotation,error_degrees=float(np.degrees(np.arccos(np.clip(cn@n,-1,1))).max())));bpy.data.meshes.remove(small)
    best=min(tests,key=lambda t:t['error_degrees']);assert best['error_degrees']<.1
    records.append(dict(name=r['name'],face=face,vertices=f[face].tolist(),positions=points.tolist(),tests=tests,rotation=best['rotation']))
 finally:bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
 out=dict(result='CYCLIC_NORMAL_ORDER_DIAGNOSIS',records=records,source_unchanged=True,source_sha256=hashlib.sha256(S.read_bytes()).hexdigest());(H/'normal-probe.json').write_text(json.dumps(out,indent=2)+'\n');return out
