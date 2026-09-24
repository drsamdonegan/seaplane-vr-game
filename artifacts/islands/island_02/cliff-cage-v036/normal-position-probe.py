"""Diagnose minimal float32 X changes and corner order for numerical normals."""
from pathlib import Path
import numpy as np,bpy,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035');source=S/'DriftwoodCove_CliffCage.blend'
def run():
    expected=json.loads((H/'config.json').read_text())['immediate_parent_sha256'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==expected
    with np.load(H/'construction-cache.npz') as d:v=d['blender_vertices_m'];f=d['triangles']
    failures=json.loads((H/'normal-probe.json').read_text())['records'];records=[]
    try:
        for row in failures:
            face=row['face'];tests=[]
            for steps in (0,1,2):
                for corner in range(3):
                    for direction in (-1,1):
                        points=v[f[face]].copy();original=points[corner,0]
                        for _ in range(steps):points[corner,0]=np.nextafter(points[corner,0],np.float32(direction*np.inf))
                        xyz=points.astype(float);n=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]);area=float(np.linalg.norm(n)*.5);n/=np.linalg.norm(n)
                        for rotation in range(3):
                            m=bpy.data.meshes.new('FloatNormalProbe');m.from_pydata(points.tolist(),[],[np.roll(np.arange(3),-rotation).tolist()]);m.update();m.normals_split_custom_set(np.tile(n,(3,1)).tolist());m.update()
                            cn=np.array([tuple(x.vector) for x in m.corner_normals],float);cn/=np.linalg.norm(cn,axis=1)[:,None];error=float(np.degrees(np.arccos(np.clip(cn@n,-1,1))).max());bpy.data.meshes.remove(m)
                            tests.append(dict(vertex=int(f[face,corner]),corner=corner,steps=steps,direction=direction,x_before_m=float(original),x_after_m=float(points[corner,0]),displacement_m=float(abs(points[corner,0]-original)),rotation=rotation,maximum_error_degrees=error,area_m2=area))
                passing=[t for t in tests if t['maximum_error_degrees']<.08 and t['area_m2']>1e-10]
                if passing:break
            assert passing,row
            best=min(passing,key=lambda t:(t['displacement_m'],t['maximum_error_degrees']))
            records.append(dict(face=face,original_vertices=f[face].tolist(),original_positions=v[f[face]].tolist(),selected=best,tests=tests))
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    r=dict(result='FLOAT32_NORMAL_CONDITIONING_PROPOSAL',source_sha256=expected,source_unchanged=True,records=records,not_applied=True,maximum_displacement_m=max(x['selected']['displacement_m'] for x in records))
    (H/'normal-position-probe.json').write_text(json.dumps(r,indent=2)+'\n');return dict(result=r['result'],source_unchanged=True,records=[dict(face=x['face'],selected=x['selected']) for x in records])
