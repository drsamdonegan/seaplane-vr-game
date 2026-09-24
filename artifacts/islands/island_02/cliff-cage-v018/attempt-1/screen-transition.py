"""Read-only axis-phased transition study, anchored to Cage17's saved vertices."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v017')
def run(variants=None,output='transition-screen'):
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840 and Path(bpy.data.filepath).parent.name=='canopy-v026'
    q=json.loads((OLD/'config.json').read_text());lib=runpy.run_path(str(OLD/'evaluator.py'));d=np.load(OLD/'SM_Island02_Sector_05.npz');ref=d['before_vertices'].astype(float);actual=d['blender_vertices_m'];f=d['triangles'][:-int(d['common_cap_face_count'])];changed=np.any(actual!=ref,axis=1);outside=~np.any(changed[f],axis=1)
    diag=lib['diagnostic'](q,ref,d['top_values'],d['stable_chart']);old_weight=diag['weight'];z=ref[:,2];top=d['top_values'];control=lib['compiled'](q)
    xy=d['stable_chart'][:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m'];distance=np.min([abs(u-np.interp(z,control['z_m'],b)) for b in control['boundaries']],axis=0)
    if variants is None:variants=[(1.3,7,1,1)]+[(width,lower,px,py) for width,lower in [(2.5,7),(4,9),(8,9)] for px,py in [(1,1),(2,1),(4,1),(1,2),(1,4),(2,4)]]
    rows=[]
    for width,lower,px,py in variants:
        w=lib['smooth'](3,lower,z)*(1-lib['smooth'](top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))*lib['smooth'](0,width,distance);w[(diag['owner']<0)|~changed]=0
        ratio=np.ones((len(ref),2));valid=old_weight>1e-12
        ratio[valid,0]=w[valid]**px/old_weight[valid];ratio[valid,1]=w[valid]**py/old_weight[valid]
        v=ref.copy();v[:,:2]+=(actual[:,:2].astype(float)-ref[:,:2])*ratio;v[:,2]=actual[:,2];v=v.astype(np.float32);v[~changed]=actual[~changed]
        if (width,lower,px,py)==(1.3,7,1,1):assert np.array_equal(v,actual)
        vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                p=intersect_ray_tri(*tri,direction,start,True)
                if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in pairs:
            if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
            tested+=1
            if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
        row=dict(width_m=width,lower_end_m=lower,x_power=px,y_power=py,proper_intersections=len(hits),pairs_tested=tested,maximum_displacement_m=float(np.linalg.norm(v-ref,axis=1).max()),hit_pairs=hits)
        rows.append(row);(H/(output+'-progress.json')).write_text(json.dumps(rows,indent=2)+'\n')
    assert not bpy.data.is_dirty
    report=dict(result='READ_ONLY_AXIS_PHASE_SCREEN',parent_source_sha256=hashlib.sha256((OLD/'DriftwoodCove_CliffCage.blend').read_bytes()).hexdigest(),baseline_vertices_exact=True,records=rows,scope='Only sector05 noncap triangles, saved displacement ratio screen. No source saved. Full fresh evaluator/refinement/closure and both sectors require qualification.')
    (H/(output+'.json')).write_text(json.dumps(report,indent=2)+'\n');return dict(result=report['result'],records=[{k:v for k,v in row.items() if k!='hit_pairs'} for row in rows])
