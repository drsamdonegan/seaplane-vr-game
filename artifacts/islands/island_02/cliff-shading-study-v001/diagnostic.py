"""Official Blender MCP, unsaved normal-only diagnostic on a single existing outcrop."""
from pathlib import Path
import bpy,numpy as np,json,runpy,math,hashlib,traceback
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('cliff-cage-v026');B=H.with_name('cliff-cage-v024')
SOURCE=S/'DriftwoodCove_CliffCage.blend';EXPECTED='39f9894e0bce9c7092899cc31441bdfa5ed5644b036bcc9af09479b6bb525ce5'
A=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array']
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def angle(a,b):
    a=a.astype(float);b=b.astype(float);den=np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1)
    assert den.min()>.5
    return np.degrees(np.arccos(np.clip(np.sum(a*b,axis=-1)/den,-1,1)))
def arrays(name):
    with np.load(S/(name+'.npz')) as d:now={k:d[k] for k in d.files}
    with np.load(B/(name+'.npz')) as d:old={k:d[k] for k in d.files}
    return now,old
def setup(m,d,base,mask,original_method=False):
    f=d['triangles'];n=base['corner_normals_blender'].astype(float).mean(1);n/=np.linalg.norm(n,axis=1)[:,None]
    edges=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
    owner=np.tile(np.arange(len(f)),3);order=np.lexsort((edges[:,1],edges[:,0]));edges=edges[order];owner=owner[order]
    assert np.array_equal(edges[::2],edges[1::2]);pair=owner.reshape(-1,2);affected=np.any(mask[pair],axis=1)
    sharp=(angle(n[pair[:,0]],n[pair[:,1]])>=4.)
    if not original_method:sharp|=np.logical_xor(mask[pair[:,0]],mask[pair[:,1]])
    changes={tuple(e):bool(s) for e,s in zip(edges[::2][affected],sharp[affected])}
    me=A(m.edges,'vertices',2,np.int32);flags=A(m.edges,'use_edge_sharp',1,np.bool_)
    previous=flags.copy();flags=np.array([changes.get(tuple(sorted(e)),bool(flag)) for e,flag in zip(me,flags)])
    smooth=A(m.polygons,'use_smooth',1,np.bool_);smooth[mask]=True
    m.polygons.foreach_set('use_smooth',smooth);m.edges.foreach_set('use_edge_sharp',flags)
    packed=A(m.attributes['custom_normal'].data,'value',2,np.int32).reshape(-1,3,2)
    if original_method:m.normals_split_custom_set(np.zeros((len(m.loops),3),np.float32).tolist())
    else:
        packed[mask]=0;m.attributes['custom_normal'].data.foreach_set('value',packed.ravel())
    m.update()
    return dict(smooth_faces=int(mask.sum()),considered_edges=int(affected.sum()),changed_edge_flags=int(np.sum(previous!=flags)),crease_threshold_deg=4.)
def render(mode,aim):
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
    for o in bpy.data.objects:
        if o.name.startswith('Island02_Tree_'):o.hide_render=True
    mat=bpy.data.materials.new('ShadeDiagnosticNeutral');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
    world=bpy.data.worlds.new('ShadeDiagnosticWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
    light=bpy.data.lights.new('ShadeDiagnosticSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
    data=bpy.data.cameras.new('ShadeDiagnosticCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=52;data.clip_end=3000
    pos=np.array(aim)+[-13,7,-4.8];camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(H/(mode+'.png'));bpy.ops.render.render(write_still=True)
    return dict(position=pos.tolist(),aim=list(aim),lens=52)
def run(mode):
    assert mode in ('flat','automatic','weighted','encode-diagnose','encode-original')
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==EXPECTED
    assert not (H/(mode+'.json')).exists() and not (H/(mode+'.png')).exists()
    result=dict(mode=mode,source_sha256=EXPECTED,unsaved_diagnostic_only=True,saved_candidate=False,native_acceptance=False)
    try:
        name='SM_Island02_Sector_04';d,base=arrays(name);v=d['blender_vertices_m'];f=d['triangles'];m=bpy.data.objects[name].data
        assert np.array_equal(A(m.vertices,'co',3,np.float32),v) and np.array_equal(A(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f)
        original=A(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.array_equal(original,d['corner_normals_blender'])
        chart=d['stable_chart'];q=json.loads((S/'config.json').read_text());xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        center=v[f].mean(1);uc=u[f].mean(1);curved=np.any(np.any(v!=base['blender_vertices_m'],axis=1)[f],axis=1);curved[-int(d['common_cap_face_count']):]=False
        mask=curved&(uc>-8)&(uc<1.3)&(center[:,2]>18.8)&(center[:,2]<23.6)
        assert mask.sum()>100
        aim=np.median(center[mask],axis=0).astype(float);result.update(mesh=name,selected_faces=int(mask.sum()),selected_chart_u_m=[-8,1.3],selected_z_m=[18.8,23.6])
        if mode in ('automatic','weighted'):
            result['setup']=setup(m,d,base,mask)
            if mode=='weighted':
                bpy.ops.object.select_all(action='DESELECT');o=bpy.data.objects[name];o.select_set(True);bpy.context.view_layer.objects.active=o
                mod=o.modifiers.new('DiagnosticAreaNormals','WEIGHTED_NORMAL');mod.mode='FACE_AREA';mod.weight=50;mod.keep_sharp=True;mod.thresh=.000001;mod.use_face_influence=False
                bpy.ops.object.modifier_apply(modifier=mod.name,merge_customdata=False);m=o.data
            actual=A(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
            result['selected_normal_change_deg']=float(angle(actual[mask],original[mask]).max())
            result['outside_normal_change_deg']=float(angle(actual[~mask],original[~mask]).max())
        elif mode.startswith('encode-'):
            # Reproduce the failed setter stage and retain the worst actual loop values;
            # this is a diagnosis, not a relaxation or a qualifying author operation.
            setup(m,d,base,curved,original_method=mode=='encode-original')
            bpy.ops.object.select_all(action='DESELECT');o=bpy.data.objects[name];o.select_set(True);bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new('DiagnosticAreaNormals','WEIGHTED_NORMAL');mod.mode='FACE_AREA';mod.weight=50;mod.keep_sharp=True;mod.thresh=.000001;mod.use_face_influence=False
            bpy.ops.object.modifier_apply(modifier=mod.name,merge_customdata=False);m=o.data
            weighted=A(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);wanted=original.copy();wanted[curved]=weighted[curved]
            flat=d['explicit_flat_normal_faces'];flat=flat[~curved[flat]];xyz=v.astype(float);norm=np.cross(xyz[f[flat,1]]-xyz[f[flat,0]],xyz[f[flat,2]]-xyz[f[flat,0]]);norm/=np.linalg.norm(norm,axis=1)[:,None];wanted[flat]=norm[:,None,:]
            flags=A(m.edges,'use_edge_sharp',1,np.bool_);m.normals_split_custom_set(wanted.reshape(-1,3).tolist());m.update();actual=A(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);err=angle(actual,wanted)
            worst=np.argsort(np.where(curved[:,None],err,-1).ravel())[-20:][::-1];loops=A(m.loops,'edge_index',1,np.int32).reshape(-1,3);afterflags=A(m.edges,'use_edge_sharp',1,np.bool_)
            result.update(curved_max_encoding_deg=float(err[curved].max()),all_max_encoding_deg=float(err.max()),setter_changed_sharp_edges=int(np.sum(flags!=afterflags)),worst=[])
            for idx in worst:
                face,corner=divmod(int(idx),3);vid=int(f[face,corner]);p=v[f[face]].astype(float)
                result['worst'].append(dict(face=face,corner=corner,vertex=vid,position=v[vid].tolist(),area_m2=float(np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))/2),error_deg=float(err[face,corner]),wanted=wanted[face,corner].tolist(),actual=actual[face,corner].tolist(),edge_sharp_before=flags[loops[face]].tolist(),edge_sharp_after=afterflags[loops[face]].tolist(),incident_faces=int(np.any(f==vid,axis=1).sum())))
        assert np.array_equal(A(m.vertices,'co',3,np.float32),v) and np.array_equal(A(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f)
        assert np.array_equal(A(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['uv']) and np.array_equal(A(m.polygons,'material_index',1,np.int32),d['roles'])
        result['geometry_uv_roles_exact']=True
        if not mode.startswith('encode-'):result['camera']=render(mode,aim);result['image']=str(H/(mode+'.png'))
    except Exception:
        write(H/(mode+'-failure.json'),dict(error=traceback.format_exc(),result=result));raise
    finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(SOURCE)==EXPECTED
    result.update(result='UNSAVED_DIAGNOSTIC_REOPENED_CLEAN',source_reopened_clean=True);write(H/(mode+'.json'),result);return result
