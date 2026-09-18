"""Changed-panel crossings against the complete candidate, plus topology and source scope."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    assert not (H/'geometry-check.json').exists();started=time.monotonic();d=np.load(H/'candidate.npz');v=d['vertices'];f=d['triangles'];sel=d['affected_faces'];ids=np.flatnonzero(sel);sf=f[ids]
    def progress(stage,**kw):(H/'check-progress.json').write_text(json.dumps(dict(stage=stage,pid=os.getpid(),elapsed=time.monotonic()-started,**kw),indent=2)+'\n')
    progress('topology')
    topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f)
    progress('bvh_changed_against_complete',topology=topo)
    points=[Vector(x) for x in v];tree=BVHTree.FromPolygons(points,f.tolist(),all_triangles=True);part=BVHTree.FromPolygons(points,sf.tolist(),all_triangles=True);pairs=part.overlap(tree);xyz=v[f].astype(float);hits=[];tested=0
    def crosses(i,j):
        a,b=xyz[i],xyz[j];e1,e2=b[1]-b[0],b[2]-b[0]
        for k in range(3):
            start=a[k];direction=a[(k+1)%3]-start;h=np.cross(direction,e2);det=e1@h
            if abs(det)<1e-16:continue
            s=start-b[0];u=(s@h)/det;cross=np.cross(s,e1);w=(direction@cross)/det;t=(e2@cross)/det
            if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:return True
        return False
    for step,(local,j) in enumerate(pairs):
        i=int(ids[local])
        if i==j or (sel[j] and i>j) or np.any(f[i,:,None]==f[j,None,:]):continue
        tested+=1
        if crosses(i,j) or crosses(j,i):hits.append([i,int(j)])
        if tested%1000==0:progress('proper_crossings',pairs_total=len(pairs),pairs_visited=step,tested=tested,hits=len(hits))
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));expected=json.loads((S.parent/'source-readback.json').read_text());plants=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature']);assert plants==expected['plant_signatures']
    parent=np.load(S.parent/'candidate.npz');pf=d['parent_faces'];unselected=~sel
    assert np.array_equal(f[unselected],parent['triangles'][pf[unselected]]) and np.array_equal(v[np.unique(f[unselected])],parent['vertices'][np.unique(f[unselected])])
    assert np.array_equal(d['corner_uv'][unselected],parent['corner_uv'][pf[unselected]])
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2
    result=dict(result='PANEL_FINITE_GEOMETRY_PASS' if not hits and not topo['not_two'] and not topo['bad_winding'] and area.min()>1e-10 else 'PANEL_GEOMETRY_REJECTED',vertices=len(v),triangles=len(f),topology=topo,minimum_area_m2=float(area.min()),proper_crossings=hits,nonadjacent_pairs_tested=tested,changed_panel_pairs=len(pairs),all822plants_exact=True,unselected_faces_positions_uv_exact=True,scope='Finite proper edge/triangle screen of every changed triangle against all candidate triangles. Shared-vertex pairs and coplanar containment excluded. Unchanged-only pairs not rechecked. Not exhaustive global proof or native acceptance.',elapsed=time.monotonic()-started)
    (H/'geometry-check.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k!='proper_crossings'}|dict(proper_crossing_count=len(hits))
