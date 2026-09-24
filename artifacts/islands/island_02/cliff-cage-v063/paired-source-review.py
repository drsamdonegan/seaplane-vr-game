"""Independent actual saved63 geometry and identity source61 provenance checks."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v061')
def run():
    m=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==m['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array'];closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'));records=[];points=[];faces=[];offset=0;boundaries=[]
    changed_keys={'blender_vertices_m','corner_normals_blender','intended_smooth_corner_normals'}
    for si,row in enumerate(m['records']):
        name=row['name'];d=np.load(H/(name+'.npz'));old=np.load(S/(name+'.npz'));mesh=bpy.data.objects[name].data;v=a(mesh.vertices,'co',3,np.float32);f=a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles']) and np.array_equal(cn,d['corner_normals_blender'])
        ref=d['interpolated63_reference_vertices'];assert np.array_equal(ref,old['blender_vertices_m']) and np.array_equal(v[:,1:],ref[:,1:])
        for key in old.files:
            if key not in changed_keys:assert np.array_equal(d[key],old[key]),key
        assert np.array_equal(uv,old['uv']) and np.array_equal(a(mesh.polygons,'material_index',1,np.int32),old['roles'])
        used=np.unique(f);unused=np.ones(len(v),bool);unused[used]=False;assert np.array_equal(v[unused],ref[unused]) and np.array_equal(v[v[:,2]<=0],ref[v[:,2]<=0])
        external=closure['masks'](name,d['before_triangles'])[si][d['parent_faces']];external_delta=float(abs(v[np.unique(f[external])]-ref[np.unique(f[external])]).max());assert external_delta==0
        edges=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];ue,inv,c=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);wind=np.zeros(len(ue),int);np.add.at(wind,inv,np.where(edges[:,0]<edges[:,1],1,-1));assert np.all((c==1)|(c==2)) and not wind[c==2].any()
        keys=lambda pairs:{tuple(sorted((v[i].tobytes(),v[j].tobytes()))) for i,j in pairs};boundary=keys(ue[c==1]);ring=d['shared_boundary_vertex_ids'];assert boundary==keys(zip(ring,np.roll(ring,-1)));boundaries.append(boundary)
        areas=[]
        for coords in [v,v*np.array([100,-100,100],np.float32)]:
            p=coords[f].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
        assert areas[0].min()>1e-10 and areas[1].min()>0
        u,idx=np.unique(f,return_inverse=True);points.append(v[u]);faces.append(idx.reshape(-1,3)+offset);offset+=len(u)
        records.append(dict(name=name,vertices=len(v),used_vertices=len(u),triangles=len(f),source61_identity_lineage_exact=True,historical_metadata_exact=True,external_maximum_deformation_m=external_delta,shared_boundary_edges=len(boundary),minimum_source_area_m2=float(areas[0].min()),minimum_native_area_cm2=float(areas[1].min()),zero_area_triangles=0,proper_intersections=[],actual_uv_roles_normals_exact=True))
    assert boundaries[0]==boundaries[1];v,inv=np.unique(np.concatenate(points),axis=0,return_inverse=True);f=inv[np.concatenate(faces)];topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topo['not_two'] and not topo['bad_winding']
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f);assert not hits
    result=dict(result='SAVED63_PAIRED_EXTERIOR_SOURCE_PASS',source_sha256=m['source_sha256'],records=records,triangles=len(f),welded_vertices=len(v),paired_boundary_edges=len(boundaries[0]),topology=topo,proper_intersections=hits,nonadjacent_pairs_tested=tested,native_accepted=False,scope='Actual saved arrays; exact identity immediate61 topology/UV/roles/metadata lineage; only used X and declared smooth normals change. Old fields retain historical provenance. Finite proper-crossing screen excludes shared-vertex neighbours and coplanar containment.')
    (H/'geometry-review.json').write_text(json.dumps(result,indent=2)+'\n');return result
