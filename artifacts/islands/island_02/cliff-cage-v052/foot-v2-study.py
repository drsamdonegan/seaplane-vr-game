"""Read-only source52 numerical study through Blender MCP before any source mutation."""
from pathlib import Path
import bpy, numpy as np, json, runpy, hashlib, os, traceback
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

H=Path(__file__).parent
S=H.with_name('cliff-cage-v051')

def write(name,value):
    (H/name.replace('adaptive-','foot-v2-')).write_text(json.dumps(value,indent=2)+'\n')

def run():
    source=S/'DriftwoodCove_CliffCage.blend'
    q=json.loads((H/'foot-config.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    lib=runpy.run_path(str(H/'conforming-oriented.py'))
    field=runpy.run_path(str(H/'foot-field.py'))
    closure=runpy.run_path(str(H/'shared-closure.py'))
    settings=q['profile52']
    fq=json.loads(json.dumps(q))
    fq['support']['y'][1]=q['warp50']['y_high']
    fq['support']['z']=[q['warp50']['z_low'],q['warp50']['z_high']];fq['support']['lower_z_fade']=1.25
    for key in ['runout_wavelength_m','runout_limits','fracture_depth_scale']:
        fq['profile46'][key]=settings[key]
    plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements']
    roots=KDTree(len(plants))
    for i,r in enumerate(plants):roots.insert(Vector((r['location_m'][1],r['ground_z_m'],0)),i)
    roots.balance()
    rows=[];evaluators=[];history=[]
    for si,sector in enumerate(['04','05']):
        name='SM_Island02_Sector_'+sector
        d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];count=int(d['common_cap_face_count'])
        inner=np.zeros(int(d['original_vertex_count']),bool)
        inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        wall=np.all(inner[d['before_triangles']],axis=1)[d['parent_faces']]
        external=closure['masks'](name,d['before_triangles'])[si][d['parent_faces']]
        wall[external]=False;wall[-count:]=False
        allowed=wall.copy();allowed[-count:]=True
        eligible=np.zeros(len(v),bool);eligible[np.unique(f[allowed])]=True;eligible[np.unique(f[~allowed])]=False
        ends=np.unique(f[external]);endtree=KDTree(len(ends))
        for i,j in enumerate(ends):endtree.insert(Vector((-float(v[j,1]),float(v[j,2]),0)),i)
        endtree.balance()
        def make_evaluator(endtree):
            def evaluate(points,weight):
                result=points.copy()
                ids=np.flatnonzero((weight>0)&(points[:,2]>.02)&(points[:,2]<35)&(-points[:,1]>167)&(-points[:,1]<217)&(points[:,0]<65))
                p=points[ids].astype(float)
                rd=np.array([roots.find(Vector((-x[1],x[2],0)))[2] for x in p])
                ed=np.array([endtree.find(Vector((-x[1],x[2],0)))[2] for x in p])
                protect=field['smooth'](2,4,rd)*field['smooth'](0,1.5,ed)*field['smooth'](.02,.7,p[:,2])
                raw=field['field'](fq,p,'fractured')
                bound=settings['maximum_additional_displacement_m']
                delta=bound*np.tanh(raw/bound)*settings['strength']*protect*weight[ids]
                assert np.all(abs(delta)<=bound)
                result[ids,0]=(p[:,0]+delta).astype(np.float32)
                return result
            return evaluate
        evaluators.append(make_evaluator(endtree))
        rows.append(dict(name=name,reference=v.copy(),faces=f.copy(),source_faces=np.arange(len(f)),
                         bary=np.broadcast_to(np.eye(3,dtype=np.float32),(len(f),3,3)).copy(),
                         weight=np.ones(len(v)),vertex_edges=np.empty((0,2),np.int32),
                         source_cap_start=len(f)-count,external_faces=external,source_wall_faces=wall,
                         source_vertex_count=len(v),source_triangle_count=len(f)))
    try:
        for iteration in range(settings['maximum_rounds']+1):
            selected=[lib['selection'](row,evaluate,settings) for row,evaluate in zip(rows,evaluators)]
            paired=lib['synchronize'](rows,selected)
            veto=[lib['precision_veto'](r,s,e) for r,s,e in zip(rows,selected,evaluators)]
            paired=lib['synchronize'](rows,selected)
            # A synchronized veto can change a two-edge diagonal; recheck final masks.
            for check in range(8):
                extra=[lib['precision_veto'](r,s,e) for r,s,e in zip(rows,selected,evaluators)]
                veto=[a+b for a,b in zip(veto,extra)]
                paired=lib['synchronize'](rows,selected)
                if not any(extra):break
            else:raise AssertionError('Paired precision veto did not converge')
            entry=dict(iteration=iteration,meshes=[x[5] for x in selected],shared=paired,precision_vetoed_edges=veto)
            history.append(entry);write('adaptive-progress.json',dict(pid=os.getpid(),history=history))
            if not any(x[2].any() for x in selected) or iteration==settings['maximum_rounds']:
                break
            for i,(row,s) in enumerate(zip(rows,selected)):
                assert len(row['reference'])+s[2].sum()-row['source_vertex_count']<=settings['maximum_added_vertices_per_mesh']
                rows[i]=lib['split'](row,s[0],s[1],s[2])
        records=[];capsets=[]
        for row,evaluate,selection in zip(rows,evaluators,selected):
            v=evaluate(row['reference'],row['weight']);f=row['faces'];parents=row['source_faces']
            xyz=v[f].astype(float);area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
            cm=(v*np.array([100,-100,100],np.float32)).astype(float)
            ca=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5
            assert np.array_equal(v[:,1:],row['reference'][:,1:]) and np.array_equal(v[v[:,2]<=0],row['reference'][v[:,2]<=0])
            cap=f[parents>=row['source_cap_start']]
            capsets.append({tuple(sorted(v[j].tobytes() for j in t)) for t in cap})
            np.savez_compressed(H/('foot-v2-'+row['name']+'.npz'),vertices=v,reference_vertices=row['reference'],triangles=f,source_faces=parents,source_barycentric=row['bary'],vertex_parent_edges=row['vertex_edges'],source_vertex_count=row['source_vertex_count'],source_cap_start=row['source_cap_start'],common_cap_face_count=len(cap),source_wall_faces=row['source_wall_faces'],source_external_faces=row['external_faces'],deformation_weight=row['weight'])
            edges=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];ue,inv,count=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);winding=np.zeros(len(ue),int);np.add.at(winding,inv,np.where(edges[:,0]<edges[:,1],1,-1))
            assert np.all(count==2) and np.all(winding==0)
            changed=np.any(v!=row['reference'],axis=1);outside=~np.any(changed[f],axis=1);outside[parents>=row['source_cap_start']]=False
            vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
            def crosses(i,j):
                a,b=xyz[i],xyz[j];e1,e2=b[1]-b[0],b[2]-b[0]
                for k in range(3):
                    start=a[k];direction=a[(k+1)%3]-start;h=np.cross(direction,e2);det=e1@h
                    if abs(det)<1e-16:continue
                    s=start-b[0];u=(s@h)/det;q=np.cross(s,e1);w=(direction@q)/det;t=(e2@q)/det
                    if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:return True
                return False
            for i,j in pairs:
                if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
                tested+=1
                if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
            records.append(dict(name=row['name'],vertices=len(v),triangles=len(f),added_vertices=len(row['vertex_edges']),common_cap_faces=len(cap),changed_vertices=int(changed.sum()),minimum_source_area_m2=float(area.min()),minimum_native_area_cm2=float(ca.min()),source_area_guard_pass=bool(np.all(area>1e-10)),native_precision_pass=bool(np.all(ca>0)),nonadjacent_pairs_tested=tested,proper_intersections=hits,maximum_additional_x_displacement_m=float(abs(v[:,0]-row['reference'][:,0]).max()),remaining_refinement=selection[5]))
        assert capsets[0]==capsets[1], 'Mapped paired cap differs'
        good=all(r['source_area_guard_pass'] and r['native_precision_pass'] and not r['proper_intersections'] for r in records)
        report=dict(result='ADAPTIVE52_GEOMETRY_SCREEN_PASS' if good else 'ADAPTIVE52_GEOMETRY_REJECTED',records=records,history=history,paired_cap_exact=True,source51_unchanged=not bpy.data.is_dirty,source_sha256=q['immediate_parent_sha256'],root_support_unchecked=True,native_accepted=False,scope='Finite within-mesh proper intersections excluding shared-vertex neighbours and coplanar containment; no global theorem. New subdivision retains source-face barycentric lineage.')
        write('adaptive-geometry.json',report)
        return {k:v for k,v in report.items() if k!='history'}
    except Exception:
        write('adaptive-failure.json',dict(error=traceback.format_exc(),history=history,pid=os.getpid()))
        raise
