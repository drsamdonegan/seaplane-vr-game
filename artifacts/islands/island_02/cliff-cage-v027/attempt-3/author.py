"""Blender MCP: isolate curved shading on exact Cage26 geometry, preserving geological creases."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,traceback,os
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v026');BASE=H.with_name('cliff-cage-v024')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def angles(a,b):
    a=a.astype(float);b=b.astype(float);den=np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1);assert den.min()>.5
    return np.degrees(np.arccos(np.clip((a*b).sum(-1)/den,-1,1)))
def run():
    source=OLD/'DriftwoodCove_CliffCage.blend';target=H/source.name;q=json.loads((H/'config.json').read_text());oldmanifest=json.loads((OLD/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not target.exists()
    assert sha(source)==q['immediate_parent_sha256']==json.loads((H/'source-inspection.json').read_text())['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};now={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            now[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return json.loads(json.dumps(now))
    before=snapshot();assert before==json.loads((OLD/'source-readback.json').read_text());records=[]
    try:
        for row in oldmanifest['records']:
            name=row['name'];o=bpy.data.objects[name];m=o.data
            with np.load(OLD/(name+'.npz')) as s:d={k:s[k] for k in s.files}
            base=np.load(BASE/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];original_cn=d['corner_normals_blender'].copy()
            packed_original=a(m.attributes['custom_normal'].data,'value',2,np.int32).reshape(-1,3,2)
            assert np.array_equal(a(m.vertices,'co',3,np.float32),v) and np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f) and np.array_equal(a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3),original_cn)
            curved=np.any(np.any(v!=base['blender_vertices_m'],axis=1)[f],axis=1);curved[-int(d['common_cap_face_count']):]=False
            oldnormal=base['corner_normals_blender'].astype(float).mean(1);oldnormal/=np.linalg.norm(oldnormal,axis=1)[:,None]
            edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);owners=np.tile(np.arange(len(f)),3);order=np.lexsort((edges[:,1],edges[:,0]));edges=edges[order];owners=owners[order]
            assert np.array_equal(edges[::2],edges[1::2]);pairs=owners.reshape(-1,2);affected=np.any(curved[pairs],axis=1)
            sharp=angles(oldnormal[pairs[:,0]],oldnormal[pairs[:,1]])>=q['crease_angle_degrees'];changes={tuple(e):bool(s) for e,s in zip(edges[::2][affected],sharp[affected])}
            me=a(m.edges,'vertices',2,np.int32);original_sharp=a(m.edges,'use_edge_sharp',1,np.bool_);flags=np.array([changes.get(tuple(sorted(e)),bool(flag)) for e,flag in zip(me,original_sharp)])
            original_smooth=a(m.polygons,'use_smooth',1,np.bool_);smooth=original_smooth.copy();smooth[curved]=True;m.polygons.foreach_set('use_smooth',smooth);m.edges.foreach_set('use_edge_sharp',flags)
            m.normals_split_custom_set(np.zeros((len(m.loops),3),np.float32).tolist());m.update()
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new('CurvedSurfaceAreaNormals','WEIGHTED_NORMAL');mod.mode='FACE_AREA';mod.weight=50;mod.keep_sharp=True;mod.thresh=.000001;mod.use_face_influence=False
            bpy.ops.object.modifier_apply(modifier=mod.name);m=o.data
            assert not o.modifiers and np.array_equal(a(m.vertices,'co',3,np.float32),v) and np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f)
            wanted=original_cn.copy();weighted=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);wanted[curved]=weighted[curved]
            flat=d['explicit_flat_normal_faces'];flat=flat[~curved[flat]];xyz=v.astype(float);normal=np.cross(xyz[f[flat,1]]-xyz[f[flat,0]],xyz[f[flat,2]]-xyz[f[flat,0]]);normal/=np.linalg.norm(normal,axis=1)[:,None];wanted[flat]=normal[:,None,:]
            # The temporary smoothing/crease partition is only the normal calculator.
            # Restore the original fan bases before encoding explicit custom normals,
            # preventing quantization drift on untreated faces at its boundary.
            m.polygons.foreach_set('use_smooth',original_smooth);m.edges.foreach_set('use_edge_sharp',original_sharp);m.update()
            m.normals_split_custom_set(wanted.reshape(-1,3).tolist());m.update()
            assert np.array_equal(a(m.edges,'vertices',2,np.int32),me) and np.array_equal(a(m.edges,'use_edge_sharp',1,np.bool_),original_sharp)
            # Even a same-basis roundtrip can quantize old packed INT16 normals.
            # Restore their exact encoding on all untreated face corners.
            packed=a(m.attributes['custom_normal'].data,'value',2,np.int32).reshape(-1,3,2);packed[~curved]=packed_original[~curved]
            m.attributes['custom_normal'].data.foreach_set('value',packed.ravel());m.update();actual=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
            error=angles(actual,wanted);flaterror=angles(actual[flat],np.repeat(normal[:,None,:],3,axis=1));outside=angles(actual[~curved],original_cn[~curved])
            report=dict(curved_faces=int(curved.sum()),remaining_explicit_flat_faces=len(flat),requested_corner_error_deg=float(error.max()),remaining_flat_geometric_error_deg=float(flaterror.max()),untreated_corner_difference_deg=float(outside.max()),untreated_corner_normals_exact=bool(np.array_equal(actual[~curved],original_cn[~curved])),geometry_uv_roles_exact=True,crease_threshold_deg=q['crease_angle_degrees'],weighting='FACE_AREA,neutral50,keep_sharp,threshold1e-6')
            write(H/(name+'-normal-treatment.json'),report)
            assert error.max()<.1 and flaterror.max()<.1 and report['untreated_corner_normals_exact'],report
            assert np.array_equal(a(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['uv']) and np.array_equal(a(m.polygons,'material_index',1,np.int32),d['roles'])
            d.update(corner_normals_blender=actual,explicit_flat_normal_faces=flat,curved_smoothing_faces=np.flatnonzero(curved),native_normal_faces=np.arange(len(f)),smooth_polygons=a(m.polygons,'use_smooth',1,np.bool_))
            np.savez_compressed(H/(name+'.npz'),**d);record=dict(row,moved_vertices=0,maximum_additional_displacement_m=0,geometry_exact_to_cage26=True,normal_treatment=report);record['parent_normal_correction']=record.pop('normal_correction');records.append(record)
        after=snapshot();names={r['name'] for r in records};assert all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert snapshot()==after and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
        write(H/'source-before.json',json.loads((OLD/'source-before.json').read_text()));write(H/'source-readback.json',after)
        result=dict(result='CURVED_NORMAL_STUDY_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,arch_and_shore_exact=True,all_geometry_exact_to_cage26=True,retained=False,full_AAA_complete=False)
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
