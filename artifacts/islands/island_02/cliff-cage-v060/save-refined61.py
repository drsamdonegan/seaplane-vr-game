"""Save the selected60 refined lower-wall study as61; preserve59 and all other objects."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v059');T=H.with_name('cliff-cage-v061')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):(T/name).write_text(json.dumps(x,indent=2)+'\n')
def unit(x):return x/np.linalg.norm(x,axis=-1)[...,None]

def run():
    decision=json.loads((H/'decision61.json').read_text());prefix=decision['selected_prefix'];assert decision['save_candidate'] and not decision['native_accepted'];q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend';target=T/'DriftwoodCove_CliffCage.blend';assert T.is_dir() and not target.exists();assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['source_sha256']
    screen=json.loads((H/(prefix+'-geometry.json')).read_text());review=json.loads((H/(prefix+'-preview-review.json')).read_text());assert not screen['proper_intersections'] and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in screen['records']);assert review['root_count']==822 and not review['failed_roots'] and review['proper_intersection_count']==0
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));array=G['array']
    def snapshot():
        cache={};out={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return json.loads(json.dumps(out))
    before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
    try:
        for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
            data=np.load(H/(prefix+'-'+name+'.npz'));shade=np.load(H/(prefix+'-shaded-'+name+'.npz'));old=np.load(S/(name+'.npz'));v=data['vertices'];f=data['triangles'];parents=data['source_faces'];bary=data['source_barycentric'];assert np.array_equal(v,shade['vertices']) and np.array_equal(f,shade['triangles'])
            # Retain old bookkeeping indices for older chart/closure metadata. The
            # new surface uses only the appended compact vertices; old ones are unused.
            base=len(old['blender_vertices_m']);allv=np.r_[old['blender_vertices_m'],v];allf=f+base;ref=np.r_[old['blender_vertices_m'],data['reference_vertices']]
            _,first=np.unique(f.ravel(),return_index=True);vertex_parent=parents[first//3];vertex_bary=bary.reshape(-1,3)[first]
            assert len(first)==len(v)
            def interpolate(key):
                values=old[key];triplets=values[old['triangles'][vertex_parent]];weights=vertex_bary
                if values.ndim==1:out=np.einsum('ij,ij->i',weights,triplets)
                else:out=np.einsum('ij,ijk->ik',weights,triplets)
                return np.concatenate([values,out.astype(values.dtype)])
            d={k:old[k] for k in old.files if k in ['before_triangles','original_vertex_count'] or k.startswith(('conforming57_','broad59_'))}
            for key in ['before_vertices','stable_chart','top_values','parent29_surface_vertices']:
                if key in old:d[key]=interpolate(key)
            roles=old['roles'][parents];uv=shade['uv'];wanted=shade['intended_corner_normals'];smooth=shade['use_smooth'];boundary=data['shared_boundary_vertex_ids']+base
            o=bpy.data.objects[name];prior=o.data;mesh=bpy.data.meshes.new(name+'_Refined61');mesh.from_pydata(allv.tolist(),[],allf.tolist());mesh.update()
            for material in prior.materials:mesh.materials.append(material)
            mesh.uv_layers.new(name=prior.uv_layers.active.name).data.foreach_set('uv',uv.ravel());mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',smooth);attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();cn=array(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.array_equal(cn,shade['corner_normals']);o.data=mesh
            if prior.users==0:bpy.data.meshes.remove(prior)
            smoothids=shade['normal_smooth_faces'];flat=shade['normal_flat_faces'];d.update(blender_vertices_m=allv,triangles=allf,parent_faces=old['parent_faces'][parents],roles=roles,uv=uv,corner_normals_blender=cn,explicit_flat_normal_faces=flat,deliberately_smooth_normal_faces=smoothids,intended_smooth_corner_normals=wanted[smoothids],common_cap_vertex_ids=np.empty(0,np.int32),common_cap_face_count=np.array(0),cap_boundary_count=np.array(len(boundary)),shared_boundary_vertex_ids=boundary,refined61_source_faces=parents,refined61_source_barycentric=bary,refined61_reference_vertices=ref,refined61_source_vertex_count=np.array(base),refined61_newvertex_parent_faces=vertex_parent,refined61_newvertex_parent_barycentric=vertex_bary)
            np.savez_compressed(T/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(allv),used_vertices=len(v),triangles=len(f),retained_unused_bookkeeping_vertices=base,shared_boundary_edges=len(boundary),maximum_additional_x_displacement_m=float(abs(v[:,0]-data['reference_vertices'][:,0]).max()),normal_encoding_exact=True,submerged_positions_unchanged=bool(np.array_equal(v[v[:,2]<=0],data['reference_vertices'][v[:,2]<=0]))))
        after=snapshot();names={r['name'] for r in records};assert len(after)==840 and all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        for r in records:
            d=np.load(T/(r['name']+'.npz'));mesh=bpy.data.objects[r['name']].data;assert np.array_equal(array(mesh.vertices,'co',3,np.float32),d['blender_vertices_m']) and np.array_equal(array(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3),d['triangles']) and np.array_equal(array(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3),d['corner_normals_blender'])
        write('source-before.json',before);write('source-readback.json',after);write('config.json',dict(candidate=target.name,source=str(source),immediate_parent_sha256=q['source_sha256'],selected_study=prefix,study_inputs={p.name:sha(p) for p in H.glob(prefix+'*') if p.is_file()},support=json.loads((H/'fine-geometry.json').read_text())['grid'],local_waterline_collar=dict(center_yz=screen['collar_center_yz'],inner_outer_radius_m=screen['collar_inner_outer_radius_m'],maximum_adjustment_m=screen['max_additional_x_m']),conditioning_distance_limit_m=.0005,normal_face_deviation_limit_degrees=14,scope='Bounded lower-wall candidate; saved/reopened only. Native qualification, broad visual acceptance and performance remain open.'))
        result=dict(result='REFINED61_CANDIDATE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,maximum_parent_reconstruction_error_m=screen['maximum_parent_reconstruction_error_m'],paired_boundary_edges=screen['paired_boundary_edges'],retained=False,native_accepted=False,full_AAA_complete=False,scope='Exact immediate-parent UV/material face lineage. Geometry conditioning reconstruction error is explicitly bounded below0.5mm. Old bookkeeping vertex indices remain unused but preserved; new refined61 face/barycentric arrays own current immediate59 lineage; conforming57 and broad59 arrays remain historical. Pair closed; no internal caps.')
        write('manifest.json',result);return result
    except Exception:
        write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
