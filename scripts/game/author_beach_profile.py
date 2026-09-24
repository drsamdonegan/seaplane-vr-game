"""Blender MCP: derive all beach render/query/volume meshes with one smooth field."""
from pathlib import Path
import importlib.util,json,hashlib
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]

def array(items,key,width,dtype=np.float32):
    a=np.empty((len(items),width),dtype=dtype);items.foreach_get(key,a.ravel());return a

def main():
    p=json.loads((ROOT/'scripts/game/beach_profile.json').read_text());out=ROOT/p['source_directory']
    assert not out.exists() and not bpy.data.filepath and not bpy.data.is_dirty,'Fresh inspected dedicated source scene'
    for k,digest in p['source_sha256'].items():assert hashlib.sha256((ROOT/p[k]).read_bytes()).hexdigest()==digest
    spec=importlib.util.spec_from_file_location('_beach_profile_field',ROOT/'scripts/game/beach_profile_field.py');F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    render=['SM_NAV_Beach'+('_LOD'+str(i) if i else '') for i in range(4)];collision=['COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach'];objects=[]
    for key,names in [('render_source',render),('collision_source',collision)]:
        with bpy.data.libraries.load(str(ROOT/p[key]),link=False) as (src,dst):
            assert set(names)<=set(src.objects);dst.objects=names
        for o in dst.objects:bpy.context.scene.collection.objects.link(o);objects.append(o)
    out.mkdir(parents=True);records=[]
    for o in objects:
        assert not o.modifiers and np.max(np.abs(np.asarray(o.matrix_world)-np.eye(4)))<1e-8
        m=o.data;v=array(m.vertices,'co',3);loops=array(m.loops,'vertex_index',1,np.int32).ravel();normal=array(m.corner_normals,'vector',3);uv=[array(layer.data,'uv',2) for layer in m.uv_layers];material=array(m.polygons,'material_index',1,np.int32)
        assert all(len(face.vertices)==3 for face in m.polygons)
        w=F.source_points(p,v).astype(np.float32);assert np.array_equal(w[:,:2],v[:,:2])
        tri=loops.reshape(-1,3);edges=np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True);boundary=np.unique(unique[count==1]);assert np.array_equal(w[boundary],v[boundary]),'All joining boundaries fixed'
        jac=np.empty((len(v),3,3))
        for axis in range(3):
            d=np.zeros(3);d[axis]=.001;jac[:,:,axis]=(F.source_points(p,v+d)-F.source_points(p,v-d))/.002
        active=np.max(np.abs(jac-np.eye(3)),axis=(1,2))>1e-8
        transformed=normal.astype(np.float64).copy();idx=active[loops]
        transformed[idx]=np.einsum('nij,nj->ni',np.linalg.inv(jac[loops[idx]]).transpose(0,2,1),normal[idx]);transformed[idx]/=np.maximum(np.linalg.norm(transformed[idx],axis=1)[:,None],1e-12)
        m.vertices.foreach_set('co',w.ravel());m.update();m.normals_split_custom_set(transformed.tolist());m.update()
        for i,a in enumerate(uv):assert np.array_equal(a,array(m.uv_layers[i].data,'uv',2)),'UV preserved'
        assert np.array_equal(loops,array(m.loops,'vertex_index',1,np.int32).ravel()) and np.array_equal(material,array(m.polygons,'material_index',1,np.int32))
        persisted=array(m.corner_normals,'vector',3);dot=np.clip(np.sum(persisted*transformed,axis=1),-1,1)
        assert np.min(dot)>.99999,'Transported smooth normal direction'
        data=dict(original_vertices=v,vertices=w,faces=tri,original_normals=normal,normals=persisted,materials=material,boundary_vertices=boundary)
        data.update({'uv'+str(i):a for i,a in enumerate(uv)});np.savez_compressed(out/(o.name+'.npz'),**data)
        records.append(dict(name=o.name,vertices=len(v),triangles=len(tri),uv_channels=len(uv),color_layers=len(m.color_attributes),changed_vertices=int(np.any(v!=w,axis=1).sum()),maximum_shift_cm=float(np.abs(w-v).max()*100),boundary_vertices=len(boundary),boundary_exact=True,topology_materials_uv_exact=True,normal_min_dot=float(dot.min())))
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'BeachProfile.blend'))
    for o in objects:
        bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
        m=o.data;coords=array(m.vertices,'co',3);m.vertices.foreach_set('co',(coords*100).ravel());m.update();bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=len(m.uv_layers)>0,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        m.vertices.foreach_set('co',coords.ravel());m.update()
    bpy.ops.wm.open_mainfile(filepath=str(out/'BeachProfile.blend'),use_scripts=False,load_ui=False)
    for row in records:
        m=bpy.data.objects[row['name']].data;d=np.load(out/(row['name']+'.npz'));assert np.array_equal(array(m.vertices,'co',3),d['vertices'])
        for i in range(row['uv_channels']):assert np.array_equal(array(m.uv_layers[i].data,'uv',2),d['uv'+str(i)])
    result=dict(result='BEACH_PROFILE_SOURCE_PASS',assets=records,profile=p,source_reopened=True,files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],assets=len(records),receipt=str(out/'manifest.json'),saved_path=bpy.data.filepath,dirty=bpy.data.is_dirty)
