"""Blender MCP: assemble intact scanned rock masses around the east lagoon wall."""
from pathlib import Path
import hashlib,json,math,os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=json.loads((ROOT/'scripts/game/coastal_wall.json').read_text())
    assert p['stage']=='INTACT_ROCK_ASSEMBLY_FINAL_DEFINED' and p['source_cycles_used']==2
    assert Path(bpy.data.filepath)==ROOT/'artifacts/environment/rock-face-review/RockFaceReview.blend'
    assert sorted(o.name for o in bpy.data.objects if o.type=='MESH')==['rock_face_01','rock_face_02']
    for asset in ['rock_face_01','rock_face_02']:
        folder=ROOT/'artifacts/environment/rock-face-source'/asset
        provenance=json.loads((folder/'provenance.json').read_text())
        for name,entry in provenance['files'].items():assert sha(folder/name)==entry['sha256'],name
    assert sha(ROOT/p['backing_blend'])==p['backing_sha256']
    a=p['assembly'];out=ROOT/a['output'];assert not out.exists() or not any(out.iterdir());out.mkdir(parents=True,exist_ok=True)
    with bpy.data.libraries.load(str(ROOT/p['backing_blend']),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in n]
    backing=dst.objects;assert len(backing)==5
    for o in backing:bpy.context.scene.collection.objects.link(o)
    vertices=[];faces=[]
    for obj in backing:
        obj.data.calc_loop_triangles();base=len(vertices);vertices.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        faces.extend(tuple(base+i for i in tri.vertices) for tri in obj.data.loop_triangles)
    tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    materials={};source={}
    for asset in ['rock_face_01','rock_face_02']:
        obj=bpy.data.objects[asset];source[asset]=obj;obj.hide_render=True
        mat=obj.data.materials[0].copy();mat.name='Limestone_'+asset;nodes,links=mat.node_tree.nodes,mat.node_tree.links
        bsdf=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
        incoming=list(bsdf.inputs['Base Color'].links);assert len(incoming)==1
        previous=incoming[0].from_socket;links.remove(incoming[0]);hue=nodes.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=a['material_saturation'];links.new(previous,hue.inputs['Color'])
        mult=nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=a['material_gain']
        links.new(hue.outputs['Color'],mult.inputs[1]);links.new(mult.outputs[0],bsdf.inputs['Base Color']);materials[asset]=mat
    records=[]
    for i,spec in enumerate(a['modules']):
        original=source[spec['asset']];obj=original.copy();obj.data=original.data.copy();obj.name=f'SM_EastWall_Rock_{i+1:02}';bpy.context.scene.collection.objects.link(obj);obj.hide_render=False
        angle=math.radians(spec['angle_deg']);direction=Vector((math.cos(angle),math.sin(angle),0))
        hit,normal,face,distance=tree.ray_cast(Vector((*p['center_m'],10)),direction,400);assert hit is not None
        radius=distance-spec['inset_m'];obj.location=(p['center_m'][0]+radius*direction.x,p['center_m'][1]+radius*direction.y,spec['base_z_m'])
        obj.rotation_euler=(math.radians(a['pitch_deg']),0,angle-math.pi/2+math.radians(spec['yaw_offset_deg']));obj.scale=(spec['scale'],)*3
        obj.data.materials.clear();obj.data.materials.append(materials[spec['asset']]);bpy.context.view_layer.update()
        mesh=obj.data;mesh.calc_loop_triangles();xyz=np.asarray([tuple(v.co) for v in mesh.vertices],dtype=np.float32)
        uv=np.asarray([tuple(v.uv) for v in mesh.uv_layers.active.data],dtype=np.float32);normals=np.asarray([tuple(v.vector) for v in mesh.corner_normals],dtype=np.float32)
        tris=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32);world=np.asarray([tuple(obj.matrix_world@v.co) for v in mesh.vertices])
        assert np.array_equal(xyz,np.asarray([tuple(v.co) for v in original.data.vertices],dtype=np.float32))
        assert np.array_equal(normals,np.asarray([tuple(v.vector) for v in original.data.corner_normals],dtype=np.float32))
        np.savez_compressed(out/(obj.name+'.npz'),vertices=xyz,triangles=tris,uvs=uv,normals=normals,matrix=np.asarray(obj.matrix_world),world_vertices=world)
        records.append(dict(name=obj.name,source=spec['asset'],triangles=len(tris),matrix=[list(row) for row in obj.matrix_world],bounds_m=[world.min(0).tolist(),world.max(0).tolist()],source_geometry_normals_unchanged=True))
    clay=bpy.data.materials.new('Backing_Context_Only');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=p['preview_backing_color'];clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    for obj in backing:obj.data.materials.clear();obj.data.materials.append(clay)
    scene=bpy.context.scene;scene.render.resolution_x=1500;scene.render.resolution_y=900
    camera=scene.camera;camera.data.clip_end=2000
    for view in a['views']:
        camera.location=view['eye'];camera.rotation_euler=(Vector(view['target'])-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=view['lens']
        scene.render.filepath=str(out/(view['name']+'.png'));bpy.ops.render.render(write_still=True)
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'EastWallRockAssembly.blend'))
    result=dict(result='INTACT_ROCK_ASSEMBLY_SOURCE_SAVED',pid=os.getpid(),dirty_after_save=bpy.data.is_dirty,parameters=a,assets=records,native_scene_changed=False,clearance_accepted=False,files={f.name:sha(f) for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
