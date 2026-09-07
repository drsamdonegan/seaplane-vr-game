"""Blender MCP: coherent terrain/collision derivatives; original bundles remain untouched."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=read(ROOT/'scripts/game/navigation_profiles/lagoon_steepening_v1.json')
    spec=importlib.util.spec_from_file_location('_reshape_field',ROOT/'scripts/game/lagoon_reshape_field.py');F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
    out=ROOT/p['source_directory'];assert not out.exists(),'Use a new candidate directory';out.mkdir(parents=True)
    nav=read(ROOT/'scripts/game/navigation_profiles/island_nav_runtime_v1.json');navdir=ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1'
    affected=[]
    for name,row in nav['assets'].items():
        v=np.load(navdir/row['lods'][0]['arrays'])['verts']
        if np.max(np.linalg.norm(F.points(p,v)-v,axis=1))>.001:affected.append(name)
    assert not bpy.data.filepath,'Inspect the loaded project before authoring'
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    names=[name+('_LOD'+str(i) if i else '') for name in affected for i in range(len(nav['assets'][name]['lods']))]
    with bpy.data.libraries.load(str(navdir/'Island_Navigable_Runtime.blend'),link=False) as (src,dst):
        assert set(names)<=set(src.objects);dst.objects=names
    objects=list(dst.objects)
    scan=ROOT/'artifacts/environment/scanned-cliffs-v2/ScannedLagoon.blend'
    with bpy.data.libraries.load(str(scan),link=False) as (src,dst):dst.objects=list(src.objects)
    objects+=list(dst.objects);rows=[]
    for obj in objects:
        bpy.context.scene.collection.objects.link(obj)
        assert np.max(np.abs(np.asarray(obj.matrix_world)-np.eye(4)))<1e-8,'World-baked source required'
        mesh=obj.data;v=np.empty((len(mesh.vertices),3));mesh.vertices.foreach_get('co',v.ravel());w=F.points(p,v)
        assert np.array_equal(v[v[:,2]<=p['fixed_height_m']],w[v[:,2]<=p['fixed_height_m']]),'Shoreline vertices moved'
        assert np.array_equal(v[:,2],w[:,2]),'Height changed'
        normals=None
        if mesh.has_custom_normals:
            normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals]);indices=np.asarray([l.vertex_index for l in mesh.loops])
            jac=np.empty((len(v),3,3))
            for axis in range(3):
                d=np.zeros(3);d[axis]=.001;jac[:,:,axis]=(F.points(p,v+d)-F.points(p,v-d))/.002
            transformed=np.einsum('nij,nj->ni',np.linalg.inv(jac).transpose(0,2,1)[indices],normals)
            transformed/=np.maximum(np.linalg.norm(transformed,axis=1)[:,None],1e-12)
        mesh.vertices.foreach_set('co',w.ravel());mesh.update()
        if normals is not None:mesh.normals_split_custom_set(transformed.tolist())
        name=obj.name;part=name.split('_LOD')[0];lod=int(name.rsplit('_LOD',1)[1]) if '_LOD' in name else 0
        mesh.calc_loop_triangles();faces=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles]);native=w*[100,-100,100]
        role=nav['assets'][part]['role'] if part in nav['assets'] else 'scanned_cliff'
        row={'name':name,'part':part,'lod':lod,'role':role,'vertices':len(v),'triangles':len(faces),'uv_channels':len(mesh.uv_layers),'color_layers':len(mesh.color_attributes),'bounds_unreal_cm':[native.min(0).tolist(),native.max(0).tolist()],'max_shift_m':float(np.linalg.norm(w-v,axis=1).max())}
        if lod==0:
            np.savez_compressed(out/(name+'.npz'),original_verts=v,verts=w,faces=faces)
            if 'InteriorCliff' in name and role=='render':
                def flatness(x):
                    t=x[faces];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(n,axis=1);mask=t[:,:,2].mean(1)>2
                    return float(area[mask&(np.abs(n[:,2])>.9*area)].sum()/area[mask].sum())
                row['near_horizontal_area_fraction_before']=flatness(v);row['near_horizontal_area_fraction_after']=flatness(w)
        rows.append(row)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'LagoonReshape.blend'))
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        coordinates=np.empty(len(obj.data.vertices)*3);obj.data.vertices.foreach_get('co',coordinates);obj.data.vertices.foreach_set('co',coordinates*100);obj.data.update()
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=len(obj.data.uv_layers)>0,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        obj.data.vertices.foreach_set('co',coordinates);obj.data.update()
    result={'result':'BLENDER_LAGOON_RESHAPE_SAVED','assets':rows,'parameters':p,'source_blends':{str(f.relative_to(ROOT)):sha(f) for f in [navdir/'Island_Navigable_Runtime.blend',scan]},'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()}}
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(out/'LagoonReshape.blend'),use_scripts=False)
    return {'result':result['result'],'objects':len(objects),'parts':len(affected)+3,'receipt':str(out/'manifest.json'),'saved_scene':bpy.data.filepath}
