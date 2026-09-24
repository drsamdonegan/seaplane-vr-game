"""Save the visually selected interpolation study with exact immediate61 lineage."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v061');T=H.with_name('cliff-cage-v063')
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(n,x):(T/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    decision=json.loads((H/'decision63.json').read_text());prefix=decision['selected_prefix'];assert decision['save_candidate'] and not decision['native_accepted']
    source=S/'DriftwoodCove_CliffCage.blend';target=T/source.name;q=json.loads((H/'config.json').read_text());assert T.is_dir() and not target.exists()
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['source_sha256']
    screen=json.loads((H/(prefix+'-geometry.json')).read_text());preview=json.loads((H/(prefix+'-preview-review.json')).read_text());assert not screen['proper_intersections'] and preview['root_count']==822 and not preview['failed_roots'] and preview['proper_intersection_count']==0
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        return json.loads(json.dumps(result))
    before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
    try:
        for sector in ['04','05']:
            name='SM_Island02_Sector_'+sector;old=np.load(S/(name+'.npz'));data=np.load(H/(prefix+'-'+name+'.npz'));shade=np.load(H/(prefix+'-shaded-'+name+'.npz'));v=data['vertices'];f=data['triangles']
            assert np.array_equal(v,shade['vertices']) and np.array_equal(f,shade['triangles']) and np.array_equal(f,old['triangles']) and np.array_equal(data['reference_vertices'],old['blender_vertices_m'])
            mesh=bpy.data.objects[name].data;mesh.vertices.foreach_set('co',v.ravel());mesh.update()
            wanted=shade['intended_corner_normals'].astype(float);wanted/=np.linalg.norm(wanted,axis=2)[:,:,None]
            attr=mesh.attributes.get('custom_normal');assert attr and attr.domain=='CORNER';attr.data.foreach_set('vector',wanted.astype(np.float32).ravel());mesh.polygons.foreach_set('use_smooth',shade['use_smooth']);mesh.update()
            cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.array_equal(cn,shade['corner_normals'])
            d={k:old[k] for k in old.files};d.update(blender_vertices_m=v,corner_normals_blender=cn,explicit_flat_normal_faces=shade['normal_flat_faces'],deliberately_smooth_normal_faces=shade['normal_smooth_faces'],intended_smooth_corner_normals=shade['intended_corner_normals'][shade['normal_smooth_faces']],interpolated63_reference_vertices=old['blender_vertices_m'])
            assert np.array_equal(a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['uv']) and np.array_equal(a(mesh.polygons,'material_index',1,np.int32),d['roles'])
            np.savez_compressed(T/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(v),used_vertices=len(np.unique(f)),triangles=len(f),changed_vertices=int(np.any(v!=old['blender_vertices_m'],axis=1).sum()),maximum_additional_x_m=float(abs(v[:,0]-old['blender_vertices_m'][:,0]).max()),topology_uv_roles_historical_metadata_exact=True))
        after=snapshot();names={x['name'] for x in records};assert len(after)==840 and all(after[k]==before[k] for k in before if k not in names) and all(after[k]['matrix']==before[k]['matrix'] for k in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        write('source-before.json',before);write('source-readback.json',after)
        write('config.json',dict(source=str(source),immediate_parent_sha256=sha(source),selected_study=prefix,study_inputs={p.name:sha(p) for p in H.glob(prefix+'*') if p.is_file()},fold_collars=json.loads((H/'fold-collars.json').read_text()),normal_face_deviation_limit_degrees=14,scope='Same-topology source61 revision; identity face/corner/vertex lineage. interpolated63_reference_vertices owns immediate61 positions; older fields are preserved historical metadata. No native acceptance yet.'))
        result=dict(result='INTERPOLATED63_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,records=records,paired_boundary_edges=1050,retained=False,native_accepted=False,full_AAA_complete=False)
        write('manifest.json',result);return result
    except Exception:
        write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
