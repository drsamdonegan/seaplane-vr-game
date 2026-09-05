"""Cycle2: preserve L1; replace thinning distant leaves with bounded crown volumes."""
from pathlib import Path
import collections,hashlib,importlib.util,json,math
import bpy,bmesh,numpy as np
HERE=Path(__file__).resolve().parent;FIRST=HERE/'cycle-1';OUT=HERE/'cycle-2'
spec=importlib.util.spec_from_file_location('original_lod_helpers',HERE/'author_lods.py');H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
DIR=np.array([(x,y,z) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if (abs(x)+abs(y)+abs(z)) in (1,3)],float)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):H.write(p,d)
def prepare():
    prior=json.loads((FIRST/'saved-readback.json').read_text());source=FIRST/prior['blend'];assert sha(source)==prior['blend_sha256'] and not bpy.data.is_dirty and not OUT.exists();OUT.mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(source));before=json.loads((FIRST/'source-before.json').read_text());keep={}
    for name,signature in before['records'].items():
        assert H.signature(bpy.data.objects[name])==signature;keep[name]=signature;keep[name+'_LOD1']=H.signature(bpy.data.objects[name+'_LOD1'])
        for level in (0,1):
            path=FIRST/(name+'_LOD'+str(level)+'.npz');(OUT/path.name).write_bytes(path.read_bytes())
        for level in (2,3):
            obj=bpy.data.objects[name+'_LOD'+str(level)];mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
    bpy.context.scene['lod_cycle']=2
    write(OUT/'source-before.json',{'preserved_signatures':keep,'cycle1_blend_sha256':sha(source),'cycle1_readback_sha256':sha(FIRST/'saved-readback.json'),
        'builder_sha256':sha(__file__),'support_directions':DIR.tolist(),'distant_clusters_large':10,'distant_clusters_small':6,
        'placement_profile_sha256':prior['placement_profile_sha256'],'source_blend_sha256':prior['source_blend_sha256']})
    return {'preserved_lod0_and_lod1':len(keep),'cycle1_source_sha256':sha(source)}
def components(a,bark):
    parent=list(range(len(a['vertices'])))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for face in a['faces']:
        for x in face[1:]:parent[find(int(x))]=find(int(face[0]))
    groups=collections.defaultdict(list)
    for i,face in enumerate(a['faces']):groups[find(int(face[0]))].append(i)
    result=[]
    for faces in groups.values():
        indices=a['material_indices'][faces];assert len(set(indices))==1
        if indices[0]==bark:continue
        v,f=H.compact(a['vertices'],a['faces'][faces]);result.append({'vertices':v,'faces':f,'material':int(indices[0]),'center':v.mean(0)})
    return result
def hull(points):
    ids=np.unique(np.argmax(points@DIR.T,axis=0));selected=points[ids];assert len(selected)>=4
    bm=bmesh.new();verts=[bm.verts.new(x) for x in selected];bmesh.ops.convex_hull(bm,input=verts,use_existing_faces=False)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update()
    v=np.array([x.co[:] for x in bm.verts],np.float32);f=np.array([[x.index for x in face.verts] for face in bm.faces],np.int32);volume=bm.calc_volume(signed=True);bm.free();assert volume>0 and len(f)>0
    return v,f
def spray(row):
    v,f=row['vertices'],row['faces'];counts=np.bincount(f.reshape(-1),minlength=len(v));center=int(np.argmax(counts));assert counts[center]==len(f),'Expected pinned source fan'
    ring=np.array([i for i in range(len(v)) if i!=center]);points=v[ring];_,_,basis=np.linalg.svd(points-points.mean(0),full_matrices=False)
    xy=(points-v[center])@basis[:2].T;indices=np.unique(np.concatenate((np.argmax(xy,axis=0),np.argmin(xy,axis=0))));assert len(indices)>=3
    indices=indices[np.argsort(np.arctan2(xy[indices,1],xy[indices,0]))];result=np.concatenate((v[center:center+1],points[indices]));faces=np.array([[0,i+1,(i+1)%len(indices)+1] for i in range(len(indices))],np.int32)
    original_normal=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0);new_normal=np.cross(result[faces[:,1]]-result[faces[:,0]],result[faces[:,2]]-result[faces[:,0]]).sum(0)
    if np.dot(original_normal,new_normal)<0:faces=faces[:,[0,2,1]]
    return result,faces
def clustered(rows,number):
    centers=np.array([r['center'] for r in rows]);chosen=[int(np.argmax(np.linalg.norm(centers-centers.mean(0),axis=1)))]
    while len(chosen)<number:
        distance=np.min(np.sum((centers[:,None]-centers[chosen][None])**2,axis=-1),axis=1);chosen.append(int(np.argmax(distance)))
    means=centers[chosen].copy();labels=None
    for _ in range(16):
        labels=np.argmin(np.sum((centers[:,None]-means[None])**2,axis=-1),axis=1)
        new=np.array([centers[labels==i].mean(0) if np.any(labels==i) else means[i] for i in range(number)])
        if np.allclose(new,means,rtol=0,atol=1e-7):break
        means=new
    result=[]
    for i in range(number):
        group=[r for r,label in zip(rows,labels) if label==i]
        if not group:continue
        points=np.concatenate([r['vertices'] for r in group]);v,f=hull(points);material=collections.Counter({})
        for r in group:material[r['material']]+=len(r['faces'])
        result.append((v,f,material.most_common(1)[0][0]))
    return result
def build(start='0',count='7'):
    prior=json.loads((FIRST/'saved-readback.json').read_text());before=json.loads((OUT/'source-before.json').read_text());assert before['builder_sha256'] in (sha(__file__),sha(HERE/'author_volume_lods_initial.py')) and bpy.context.scene.get('lod_cycle')==2
    names=sorted({r['prototype'] for r in prior['records']})[int(start):int(start)+int(count)];records=[]
    for name in names:
        original=bpy.data.objects[name];assert H.signature(original)==before['preserved_signatures'][name];a=H.arrays(original.data);materials=list(original.data.materials);bark=next(i for i,m in enumerate(materials) if m.name=='MAT_Bark');is_bark=a['material_indices']==bark;bv,bf=H.compact(a['vertices'],a['faces'][is_bark]);parts=components(a,bark)
        for level in (1,2,3):
            full=name+'_LOD'+str(level)
            if level==1:
                obj=bpy.data.objects[full];assert H.signature(obj)==before['preserved_signatures'][full]
            else:
                shapes=[]
                if level==2:
                    for row in parts:
                        v,f=hull(row['vertices']) if len(row['faces'])==80 else spray(row);shapes.append((v,f,row['material']))
                else:shapes=clustered(parts,6 if 'small_tree' in name else 10)
                shapes.append((bv,bf,bark));offset=0;vs=[];fs=[];indices=[]
                for v,f,m in shapes:vs.append(v);fs.append(f+offset);indices.extend([m]*len(f));offset+=len(v)
                obj=H.mesh_object(full,np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),indices,materials);obj['lod']=level;obj['prototype_id']=name;obj.hide_render=True;obj.hide_set(True)
            saved=H.arrays(obj.data);assert np.array_equal(saved['vertices'][saved['faces'][saved['material_indices']==bark]],a['vertices'][a['faces'][is_bark]])
            areas=np.linalg.norm(np.cross(saved['vertices'][saved['faces'][:,1]]-saved['vertices'][saved['faces'][:,0]],saved['vertices'][saved['faces'][:,2]]-saved['vertices'][saved['faces'][:,0]]),axis=1);assert (areas>1e-12).all(),full
            lo,hi=saved['vertices'].min(0),saved['vertices'].max(0)
            expansion=float(max(0,np.max(a['vertices'].min(0)-lo),np.max(hi-a['vertices'].max(0))))
            if level>1:assert expansion<=1e-6,'New crown volume expanded source envelope'
            path=OUT/(full+'.npz')
            if level==1:assert all(np.array_equal(saved[k],np.load(path)[k]) for k in saved)
            else:assert not path.exists();np.savez_compressed(path,**saved)
            records.append({'prototype':name,'lod':level,'object':full,'array_file':path.name,'array_sha256':sha(path),'triangles':len(saved['faces']),
                'method':{1:'preserved-cycle1-leaf-collapse',2:'per-source-clump-support-hull-and-four-tip-spray',3:'grouped-crown-support-hulls'}[level],
                'bark_triangles_preserved':len(bf),'bounds_m':[lo.tolist(),hi.tolist()],'source_aabb_outward_drift_m':expansion,'material_slots':[m.name for m in materials],
                'used_slots':sorted({materials[int(i)].name for i in saved['material_indices']}),'scale':[1,1,1],'uv_channels':0})
    write(OUT/('build-'+str(start)+'.json'),records);return {'prototypes':len(names),'rows':[{k:r[k] for k in ('prototype','lod','triangles')} for r in records]}
def finish():
    before=json.loads((OUT/'source-before.json').read_text());records=sum((json.loads(p.read_text()) for p in sorted(OUT.glob('build-*.json'))),[]);assert len(records)==63
    for name,sig in before['preserved_signatures'].items():assert H.signature(bpy.data.objects[name])==sig
    path=OUT/'RetainedFoliage_LODs.blend';assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path));bpy.ops.wm.open_mainfile(filepath=str(path))
    for name,sig in before['preserved_signatures'].items():assert H.signature(bpy.data.objects[name])==sig
    for row in records:
        expected=np.load(OUT/row['array_file']);actual=H.arrays(bpy.data.objects[row['object']].data);assert all(np.array_equal(actual[k],expected[k]) for k in actual)
    placement=H.profile();counts={i:sum(r['triangles']*next(b['count'] for b in placement['batches'] if b['prototype_id']==r['prototype']) for r in records if r['lod']==i) for i in (1,2,3)}
    assert sha(H.SOURCE/placement['source_blend'])==placement['source_blend_sha256']
    result={'schema':1,'status':'SAVED_REOPENED_LOD_SOURCE_CANDIDATE','acceptance_eligible':False,'blend':path.name,'blend_sha256':sha(path),'records':records,
        'original_lod0_signatures_unchanged':21,'cycle1_lod1_signatures_unchanged':21,'source_blend_sha256':placement['source_blend_sha256'],
        'placement_profile_sha256':sha(H.SOURCE/'runtime-profile.json'),'lod0_triangle_instances':placement['full_lod0_triangle_instances'],
        'triangle_instances_if_all_at_one_lod':counts,'source_before_sha256':sha(OUT/'source-before.json'),'builder_sha256':sha(__file__),
        'limits':['No billboard or culling; source geometry only','Far crown hulls fill some internal holes; review actual distance transition before acceptance','LOD2/3 stay within source bounds; preserved collapse LOD1 has separately measured small extent drift. Scale1 and bark preserved']}
    write(OUT/'saved-readback.json',result);return {k:result[k] for k in ('blend_sha256','original_lod0_signatures_unchanged','triangle_instances_if_all_at_one_lod')}
