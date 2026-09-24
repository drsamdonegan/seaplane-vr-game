"""Independent source checks for the full changed arc, not just the old two panels."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,time,runpy,gc
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def arr(c,key,width,dtype):
    a=np.empty(len(c)*width,dtype);c.foreach_get(key,a);return a.reshape(-1,width)
def key(points):return np.ascontiguousarray(points).view(np.dtype((np.void,points.dtype.itemsize*points.shape[-1]))).reshape(-1)
def run():
    q=json.loads((H/'config.json').read_text());assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256']
    assert not (H/'baseline-geometry-geometry-review.json').exists();started=time.monotonic();rows=[];trees=[];by_name={}
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        m=o.data;ref=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);p=H/('scan-beds-'+o.name+'.npz')
        if p.exists():
            d=np.load(p);assert np.array_equal(d['reference_vertices'],ref) and np.array_equal(d['triangles'],f);v=ref.copy();used=np.unique(f)
            unused=np.ones(len(v),bool);unused[used]=False;assert np.array_equal(v[unused],ref[unused]) and np.array_equal(v[:,2],ref[:,2])
        else:v=ref.copy();used=np.unique(f)
        compact=v[used];reference=ref[used];lookup=np.full(len(v),-1,np.int32);lookup[used]=np.arange(len(used));faces=lookup[f]
        row=dict(name=o.name,changed=p.exists(),vertices=compact,reference=reference,triangles=faces);rows.append(row);by_name[o.name]=row
        trees.append((o.name,BVHTree.FromPolygons([Vector(x) for x in compact],faces.tolist(),all_triangles=True)))
    # Every exactly shared used source vertex must still coincide after the map.
    joins=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if not (a['changed'] or b['changed']):continue
            common,ia,ib=np.intersect1d(key(a['reference']),key(b['reference']),return_indices=True)
            if not len(common):continue
            errors=np.linalg.norm(a['vertices'][ia]-b['vertices'][ib],axis=1)
            joins.append(dict(first=a['name'],second=b['name'],shared_source_vertices=len(common),maximum_separation_m=float(errors.max()),exact=bool(np.array_equal(a['vertices'][ia],b['vertices'][ib]))))
    plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];distribution=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution'];roots=[]
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
            if p is not None:hits.append((p.z,n.z,name))
        return max(hits) if hits else None
    for p in plants:
        x,y,z=p['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in [(0.3,0),(-0.3,0),(0,.3),(0,-.3)]];relief=max(f[0] for f in feet)-min(f[0] for f in feet) if all(feet) else None
        good=bool(hit and all(feet) and hit[0]>=distribution['minimum_height_m'] and hit[1]>=distribution['minimum_normal_z'] and abs(hit[0]-p['ground_z_m'])<.0001 and relief<=distribution['maximum_root_relief_m'])
        roots.append(dict(id=p['id'],hit=hit,relief_m=relief,passed=good))
    write('baseline-geometry-root-review.json',dict(result='SOURCE64_ROOT_DIAGNOSIS',roots=roots,failed=[r for r in roots if not r['passed']]))
    write('baseline-geometry-shared-vertices.json',dict(result='SOURCE64_INTERFACE_DIAGNOSIS',records=joins,failed=[r for r in joins if not r['exact']]))
    trees.clear();gc.collect();screen=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'];records=[]
    units=[[by_name['SM_Island02_Sector_04'],by_name['SM_Island02_Sector_05']]]+[[r] for r in rows if r['changed'] and r['name'] not in ['SM_Island02_Sector_04','SM_Island02_Sector_05']]
    for group in units:
        vertices=[];faces=[];offset=0
        for r in group:vertices.append(r['vertices']);faces.append(r['triangles']+offset);offset+=len(r['vertices'])
        v,inv=np.unique(np.concatenate(vertices),axis=0,return_inverse=True);f=inv[np.concatenate(faces)];areas=[]
        for coords in [v,v*np.array([100,-100,100],np.float32)]:
            p=coords[f].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
        topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f)
        write('baseline-geometry-check-progress.json',dict(pid=os.getpid(),stage='intersection_screen',current=[r['name'] for r in group],completed=records,elapsed=time.monotonic()-started))
        hits,tested=screen(v,f)
        record=dict(names=[r['name'] for r in group],triangles=len(f),welded_vertices=len(v),topology=topology,minimum_source_area_m2=float(areas[0].min()),minimum_native_area_cm2=float(areas[1].min()),source_precision_failures=np.flatnonzero(areas[0]<=1e-10).tolist(),native_collapsed_faces=np.flatnonzero(areas[1]<=0).tolist(),proper_intersections=hits,nonadjacent_pairs_tested=tested)
        records.append(record);del v,f,p,areas;gc.collect()
    good=all(not r['proper_intersections'] and not r['source_precision_failures'] and not r['native_collapsed_faces'] and not r['topology']['not_two'] and not r['topology']['bad_winding'] for r in records) and all(r['passed'] for r in roots) and all(r['exact'] for r in joins)
    result=dict(result='BASELINE63_BROAD_GEOMETRY_PASS' if good else 'BASELINE63_BROAD_GEOMETRY_REJECTED',pid=os.getpid(),source_sha256=q['source_sha256'],records=records,root_count=len(roots),failed_roots=[r for r in roots if not r['passed']],shared_vertices_exact=all(r['exact'] for r in joins),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='All changed sectors individually,04/05 as the existing welded exterior pair; complete within-unit proper crossing screen excluding shared-vertex neighbours/coplanar containment. Exact shared vertices and all822 root supports. Does not establish all cross-sector surface intersections, route clearance, custom normals, native collision or final art acceptance.')
    write('baseline-geometry-geometry-review.json',result)
    return dict(result=result['result'],records=[dict(names=r['names'],proper_intersections=len(r['proper_intersections']),precision_failures=len(r['source_precision_failures']),native_collapses=len(r['native_collapsed_faces']),topology=r['topology']) for r in records],failed_roots=len(result['failed_roots']),shared_vertices_exact=result['shared_vertices_exact'],elapsed=result['elapsed'])
