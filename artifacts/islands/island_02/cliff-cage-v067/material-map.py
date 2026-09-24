"""Transfer original surface roles and regenerate the existing 8m box UV convention."""
from pathlib import Path
import bpy,numpy as np,json,time,os,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;BASE=H.with_name('cliff-cage-v065')
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and not (H/'materials-uv.npz').exists();start=time.monotonic();q=json.loads((H.with_name('massing-v035')/'authoring-config.json').read_text());ranges=json.loads((BASE/'source-face-ranges.json').read_text())['records'];old=np.load(BASE/'original-union.npz');ov=old['vertices'];of=old['triangles'];roles=[];slots=[]
    for row in ranges:
        o=bpy.data.objects[row['name']];slots.append([m.name for m in o.data.materials]);data=np.load(BASE/('base-'+row['name']+'.npz'));roles.append(data['roles'])
        startface=row['source_face_start'];count=row['source_face_count'];ids=np.unique(np.r_[np.arange(min(64,count)),np.arange(max(0,count-64),count)])
        assert np.array_equal(ov[of[startface+ids]],data['vertices'][data['triangles'][ids]])
    assert all(s==slots[0] for s in slots);oldroles=np.concatenate(roles);assert len(oldroles)==len(of)
    tree=BVHTree.FromPolygons([Vector(p) for p in ov],of.tolist(),all_triangles=True);d=np.load(H/'rooted2-exterior.npz');v=d['vertices'];f=d['triangles'];nearest=np.empty(len(f),np.int32);distances=np.empty(len(f),np.float32)
    for begin in range(0,len(f),100000):
        centres=v[f[begin:begin+100000]].mean(1)
        for i,p in enumerate(centres,begin):
            location,normal,index,distance=tree.find_nearest(Vector(p));assert index is not None;nearest[i]=index;distances[i]=distance
        write('material-map-progress.json',dict(pid=os.getpid(),stage='nearest_source_surface_roles',faces_done=min(begin+len(centres),len(f)),total_faces=len(f),elapsed=time.monotonic()-start))
    material=oldroles[nearest].astype(np.int32);assert distances.max()<8
    # Same box-projection formula as scripts/game/author_new_island.py, using the new
    # geometric face normal. UVs are newly authored, not claimed identical to63.
    uv=np.empty((len(f),3,2),np.float32);axes=np.array([[1,2],[0,2],[0,1]]);tile=q['terrain']['uv_tile_m']
    for begin in range(0,len(f),100000):
        p=v[f[begin:begin+100000]];normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);axis=np.argmax(abs(normal),axis=1);uv[begin:begin+len(p)]=np.take_along_axis(p,axes[axis,None,:],axis=2)/tile
    assert np.isfinite(uv).all();np.savez_compressed(H/'materials-uv.npz',material_indices=material,corner_uv=uv,nearest_source_faces=nearest,nearest_source_distances_m=distances)
    counts=np.bincount(material,minlength=len(slots[0]));result=dict(result='SOURCE67_MATERIAL_MAPPING_PREPARED_PENDING_VISUAL_REVIEW',pid=os.getpid(),material_slots=slots[0],triangles=len(f),counts={n:int(x) for n,x in zip(slots[0],counts)},uv_method='Existing dominant-geometric-axis box projection on new triangles',uv_tile_m=tile,maximum_nearest_source_distance_m=float(distances.max()),distance_quantiles_m=np.quantile(distances,[.5,.9,.99,1]).tolist(),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,scope='Nearest source face material-role transfer, including original cap faces. New UVs need actual material/native seam review; this is not appearance acceptance.',elapsed=time.monotonic()-start);write('material-map-review.json',result);return result
