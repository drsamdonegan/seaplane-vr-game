"""Read-only transition-width screen on the saved fitted mesh, without caps.

Changes to fade widths require fresh refinement and closure before acceptance.
This screen only identifies useful next candidates; it does not save a source.
"""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent

def run():
    source=H/'DriftwoodCove_CliffCage.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    q=json.loads((H/'config.json').read_text());lib=runpy.run_path(str(H/'evaluator.py'));name='SM_Island02_Sector_05';d=np.load(H/(name+'.npz'));ref=d['before_vertices'].astype(float);actual=d['blender_vertices_m'];f=d['triangles'][:-int(d['common_cap_face_count'])];changed=np.any(actual!=ref,axis=1);outside=~np.any(changed[f],axis=1)
    diagnostic=lib['diagnostic'](q,ref,d['top_values'],d['stable_chart']);target=diagnostic['target'];owner=diagnostic['owner'];z=ref[:,2];top=d['top_values'];control=lib['compiled'](q)
    xy=d['stable_chart'][:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m'];distance=np.min([abs(u-np.interp(z,control['z_m'],b)) for b in control['boundaries']],axis=0)
    variants=[(1.3,7),(2.5,7),(4,7),(6,7),(4,9),(6,9),(8,9)]
    rows=[]
    for width,lower_end in variants:
        weight=lib['smooth'](3,lower_end,z)*(1-lib['smooth'](top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))*lib['smooth'](0,width,distance);weight[(owner<0)|~changed]=0
        # Anchor to the actual stored displacement so the baseline is EXACT.
        # Re-evaluation alone differs at conditioned/reconstructed points and
        # is unsuitable as a baseline-preserving transition experiment.
        old_weight=diagnostic['weight'];ratio=np.ones(len(ref));valid=old_weight>1e-12;ratio[valid]=weight[valid]/old_weight[valid]
        v=(ref+(actual.astype(float)-ref)*ratio[:,None]).astype(np.float32);v[~changed]=actual[~changed]
        if width==q['boundary_fade_m'] and lower_end==q['lower_fade_m'][1]:assert np.array_equal(v,actual)
        vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                point=intersect_ray_tri(*tri,direction,start,True)
                if point is not None and 1e-5<(point-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in pairs:
            if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
            tested+=1
            if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
        row=dict(boundary_fade_m=width,lower_fade_end_m=lower_end,proper_intersections=len(hits),nonadjacent_pairs_tested=tested,maximum_displacement_m=float(np.linalg.norm(v-ref,axis=1).max()),baseline_vertex_delta_m=float(np.max(abs(v-actual))),hit_pairs=hits)
        rows.append(row);(H/'blend-diagnostic-progress.json').write_text(json.dumps(rows,indent=2)+'\n')
    assert not bpy.data.is_dirty
    report=dict(result='READ_ONLY_TRANSITION_WIDTH_SCREEN',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),baseline_vertices_exact=True,records=rows,scope=__doc__+' Uses saved displacement ratios; fresh evaluator/refinement/closure remain required.')
    (H/'blend-diagnostic.json').write_text(json.dumps(report,indent=2)+'\n');return dict(result=report['result'],records=[{k:v for k,v in row.items() if k!='hit_pairs'} for row in rows])
