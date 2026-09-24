"""Refine the inspected source3 shoreline locally, save and reopen through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,time,os,traceback
H=Path(__file__).parent;q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];T=H/q['source_name']
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty and sha(S)==q['parent_sha256'] and not T.exists()
    assert json.loads((H/'source-inspection.json').read_text())['result']=='SHORE4_PARENT_PATCHES_INSPECTED'
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];expected=json.loads((S.parent/'source-readback.json').read_text());obj=bpy.data.objects[q['object']];old=obj.data
    assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature'] and snapshot(sig)==expected['plant_signatures'] and len(bpy.data.objects)==823
    v=arr(old.vertices,'co',3,np.float32);f=arr(old.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(old.polygons,'material_index',1,np.int32);uv=arr(old.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);normals=arr(old.corner_normals,'vector',3,np.float32).reshape(-1,3,3);selected=np.load(S.parent/'candidate.npz')['affected_faces'];oldedges=arr(old.edges,'vertices',2,np.int32);oldsharp=arr(old.attributes['sharp_edge'].data,'value',1,bool).ravel();start=time.monotonic();r=dict(result='SHORE4_AUTHORING',pid=os.getpid(),source_saved=False,parent_sha256=q['parent_sha256'],native_accepted=False)
    try:
        write('author-progress.json',dict(stage='local_refinement',elapsed=0));candidate=runpy.run_path(str(H/'refine.py'))['prepare'](v,f,roles,uv,normals,selected,q);info=candidate.pop('info');write('geometry-review.json',info)
        new=candidate['vertices'];ff=candidate['triangles'];rr=candidate['material_indices'];uu=candidate['corner_uv'];nn=candidate['normals'];write('author-progress.json',dict(stage='local_geometry_checked',elapsed=time.monotonic()-start,**info))
        # Carry sharp flags on surviving edges and both children of split sharp edges.
        sharp_pairs=np.sort(oldedges[oldsharp],axis=1);oldkeys=sharp_pairs[:,0].astype(np.int64)*len(v)+sharp_pairs[:,1];sp=candidate['split_edges'];si=np.isin(sp[:,0].astype(np.int64)*len(v)+sp[:,1],oldkeys);mid=candidate['new_edge_vertices'][si];sp=sp[si]
        pairs=np.concatenate([sharp_pairs,np.stack([sp[:,0],mid],axis=1),np.stack([mid,sp[:,1]],axis=1)]);pairs.sort(axis=1);sharpkeys=pairs[:,0].astype(np.int64)*len(new)+pairs[:,1]
        mesh=bpy.data.meshes.new('SM_Island02_ShoreFoot04');mesh.vertices.add(len(new));mesh.vertices.foreach_set('co',new.ravel());mesh.loops.add(ff.size);mesh.loops.foreach_set('vertex_index',ff.ravel());mesh.polygons.add(len(ff));mesh.polygons.foreach_set('loop_start',np.arange(len(ff),dtype=np.int32)*3);mesh.polygons.foreach_set('loop_total',np.full(len(ff),3,np.int32));mesh.polygons.foreach_set('material_index',rr);mesh.polygons.foreach_set('use_smooth',np.ones(len(ff),bool));mesh.update(calc_edges=True)
        for material in old.materials:mesh.materials.append(material)
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uu.ravel());ne=arr(mesh.edges,'vertices',2,np.int32);ne.sort(axis=1);ns=np.isin(ne[:,0].astype(np.int64)*len(new)+ne[:,1],sharpkeys);attribute=mesh.attributes.get('sharp_edge') or mesh.attributes.new('sharp_edge','BOOLEAN','EDGE');attribute.data.foreach_set('value',ns)
        mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',nn.ravel());mesh.update();obj.data=mesh;bpy.data.meshes.remove(old)
        assert np.max(abs(arr(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3)-nn))<1e-6
        assert np.array_equal(arr(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3),ff) and np.array_equal(arr(mesh.polygons,'material_index',1,np.int32),rr) and np.array_equal(arr(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),uu)
        signature=json.loads(json.dumps(sig(obj)));assert snapshot(sig)==expected['plant_signatures'];np.savez_compressed(H/'candidate.npz',**candidate)
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and json.loads(json.dumps(sig(bpy.data.objects[q['object']])))==signature and snapshot(sig)==expected['plant_signatures']
        write('source-readback.json',dict(terrain_signature=signature,plant_signatures=expected['plant_signatures']))
        r.update(result='SHORE_FOOT_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,candidate_sha256=sha(H/'candidate.npz'),vertices=len(new),triangles=len(ff),all822_plants_exact=True,all_unselected_geometry_uv_normals_exact=True,material_roles_preserved_by_parent=True,**info,scope='One conforming local subdivision and bounded fairing of source3 feet. Heights may change locally; all unselected faces and plants exact. Clays/native correspondence, collisions, depth optics and actual visual acceptance pending.')
    except Exception:r.update(result='SHORE_FOOT_SOURCE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['parent_sha256'];r.update(parent_source3_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return r
