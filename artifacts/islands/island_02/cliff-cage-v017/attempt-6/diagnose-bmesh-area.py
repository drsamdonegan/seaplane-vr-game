"""Compare identical stored triangles at world coordinates and at local origins."""
from pathlib import Path
import bpy,bmesh,numpy as np,json
H=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840
    d=np.load(H/'final-stage.npz');v=d['vertices'];f=d['triangles'];bm=bmesh.new();bv=[bm.verts.new(p) for p in v]
    for tri in f:bm.faces.new([bv[int(i)] for i in tri])
    bm.faces.ensure_lookup_table();global_areas=np.array([face.calc_area() for face in bm.faces]);bad=np.flatnonzero(global_areas<=1e-10);bm.free();xyz=v.astype(float);exact=np.linalg.norm(np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]),axis=1)*.5;rows=[]
    for i in bad:
        triangle=xyz[f[i]];local=triangle-triangle[0];bb=bmesh.new();pts=[bb.verts.new(p) for p in local];face=bb.faces.new(pts);area=face.calc_area();bb.free()
        rows.append(dict(face=int(i),global_bmesh_area_m2=float(global_areas[i]),translated_bmesh_area_m2=float(area),serialized_triangle_cross_area_m2=float(exact[i]),positions=triangle.tolist()))
    assert len(rows)>0 and all(row['translated_bmesh_area_m2']>1e-10 and row['serialized_triangle_cross_area_m2']>1e-10 for row in rows)
    assert exact.min()>1e-10
    report=dict(result='GLOBAL_BMFACE_AREA_PRECISION_LOSS_CONFIRMED',global_bmesh_failures=len(rows),all_translated_identical_triangles_pass=True,minimum_serialized_triangle_area_m2=float(exact.min()),rows=rows,scope='Diagnostic mesh copies only; no scene or source changes. Same stored triangle positions and 1e-10 area criterion; only local-origin evaluation differs.')
    (H/'bmesh-area-diagnosis.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='rows'}
