"""Prepare licensed coastal tree geometry through the Blender MCP authoring session."""
from pathlib import Path
import hashlib, json
import bpy, bmesh, numpy as np

ROOT = Path(__file__).resolve().parents[2]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=json.loads((ROOT/'scripts/game/environment_coastal_trees.json').read_text(encoding='utf-8'))
    out=ROOT/p['source_directory'];assert not out.exists(),'Preserve prior authoring candidate'
    assert not bpy.data.filepath and set(bpy.data.objects.keys())=={'Camera','Cube','Light','island_tree_01_LOD0','island_tree_01_LOD1'}
    source=bpy.data.objects[p['source_object']]; mats=list(source.data.materials)
    assert [m.name for m in mats]==['island_tree_01','island_tree_01_leaves','island_tree_01_branches']
    out.mkdir(parents=True)
    bm=bmesh.new();bm.from_mesh(source.data);uv=bm.loops.layers.uv.active
    seen=set();leaves=[];errors=[]
    for v in bm.verts:
        if v in seen:continue
        todo=[v];seen.add(v);faces=set()
        while todo:
            a=todo.pop();faces.update(a.link_faces)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen:seen.add(b);todo.append(b)
        if {f.material_index for f in faces}!={1}:continue
        loops=[l for f in faces for l in f.loops]
        coords=np.asarray([tuple(l.vert.co) for l in loops]);uvs=np.asarray([tuple(l[uv].uv) for l in loops])
        basis=np.column_stack([uvs,np.ones(len(uvs))]);fit=np.linalg.lstsq(basis,coords,rcond=None)[0]
        errors.append(float(np.max(np.linalg.norm(basis@fit-coords,axis=1))))
        lo=uvs.min(0);hi=uvs.max(0)
        corners=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]])
        xyz=np.column_stack([corners,np.ones(4)])@fit
        n=sum((np.array(tuple(f.normal))*f.calc_area() for f in faces),np.zeros(3))
        if np.dot(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]),n)<0:xyz=xyz[::-1];corners=corners[::-1]
        leaves.append((xyz,corners))
    bm.free();assert leaves and np.percentile(errors,99)<.04,'Leaf fit distorted source foliage'
    made=[];rows=[]
    for lod in range(4):
        # Keep the source wood UVs, simplifying its fine branching separately from leaves.
        obj=source.copy();obj.data=source.data.copy();bpy.context.scene.collection.objects.link(obj)
        mesh=obj.data;wood=bmesh.new();wood.from_mesh(mesh)
        bmesh.ops.delete(wood,geom=[f for f in wood.faces if f.material_index==1],context='FACES')
        loose=[v for v in wood.verts if not v.link_faces]
        bmesh.ops.delete(wood,geom=loose,context='VERTS');wood.to_mesh(mesh);wood.free()
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Wood reduction','DECIMATE');mod.ratio=p['wood_reduction'][lod]
        bpy.ops.object.modifier_apply(modifier=mod.name)
        mesh=obj.data;verts=[tuple(v.co) for v in mesh.vertices];faces=[tuple(f.vertices) for f in mesh.polygons]
        roles=[f.material_index for f in mesh.polygons]
        uvs=[[tuple(mesh.uv_layers.active.data[i].uv) for i in f.loop_indices] for f in mesh.polygons]
        wood_tris=sum(len(f)-2 for f in faces)
        for index,(xyz,tex) in enumerate(leaves):
            # Multiplicative hash avoids thinning contiguous source branch groups.
            if ((index*2654435761)&0xffffffff)%p['leaf_stride'][lod]:continue
            xyz=(xyz-xyz.mean(0))*p['leaf_size'][lod]+xyz.mean(0)
            offset=len(verts);verts.extend(xyz.tolist());faces.append(tuple(range(offset,offset+4)));roles.append(1);uvs.append(tex.tolist())
        name=p['asset_name']+('_LOD'+str(lod) if lod else '')
        final=bpy.data.meshes.new(name);final.from_pydata(verts,[],faces);final.update()
        for m in mats:final.materials.append(m)
        layer=final.uv_layers.new(name='UVMap')
        for f,role,tex in zip(final.polygons,roles,uvs):
            f.material_index=role;f.use_smooth=role!=1
            for loop,value in zip(f.loop_indices,tex):layer.data[loop].uv=value
        old=obj.data;obj.data=final;bpy.data.meshes.remove(old);obj.name=name;final.name=name
        final.calc_loop_triangles();xyz=np.asarray(verts)*[100,-100,100]
        rows.append({'name':name,'lod':lod,'triangles':len(final.loop_triangles),'wood_triangles':wood_tris,'leaf_cards':sum(r==1 for r in roles),'bounds_unreal_cm':[xyz.min(0).tolist(),xyz.max(0).tolist()]})
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    # Relink external textures so the authoring file remains reviewable.
    textures=(ROOT/p['source_blend']).parent/'textures'
    for img in bpy.data.images:
        path=textures/Path(img.filepath).name
        if path.is_file():img.filepath=str(path);img.reload()
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    for obj in made:obj.hide_render=obj!=made[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CoastalTree.blend'))
    for obj,row in zip(made,rows):
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        for v in obj.data.vertices:v.co*=100
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(row['name']+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:v.co*=.01
    result={'result':'BLENDER_COASTAL_TREE_SAVED','source_sha256':sha(ROOT/p['source_blend']),'leaf_fit_error_m_p99':float(np.percentile(errors,99)),'source_leaf_count':len(leaves),'lods':rows,'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()},'AAA_accepted':False}
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    bpy.ops.wm.open_mainfile(filepath=str(out/'CoastalTree.blend'),use_scripts=False)
    return result
