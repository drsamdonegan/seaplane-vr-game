"""Blender MCP source-scale study for a world-mapped scanned forest floor."""
from pathlib import Path
import hashlib, json, math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/forest-floor-v1'

def main():
    assert bpy.data.filepath.endswith('LagoonReshape.blend') and not bpy.data.is_dirty
    assert not OUT.exists();OUT.mkdir(parents=True)
    folder=ROOT/'artifacts/environment/forest-floor-source/forest_leaves_03'
    provenance=json.loads((folder/'provenance.json').read_text())
    for name,row in provenance['files'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==row['sha256']
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    scene=bpy.context.scene;scene.unit_settings.system='METRIC'
    mat=bpy.data.materials.new('ForestFloor_Physical230cm');mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links;bs=nodes.get('Principled BSDF')
    geo=nodes.new('ShaderNodeNewGeometry');uv=nodes.new('ShaderNodeVectorMath');uv.operation='SCALE';uv.inputs['Scale'].default_value=1/2.3;links.new(geo.outputs['Position'],uv.inputs[0])
    tex={}
    for name,row in provenance['files'].items():
        node=nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(folder/name));node.image.colorspace_settings.name='sRGB' if row['role']=='Diffuse' else 'Non-Color';node.image.pack();links.new(uv.outputs['Vector'],node.inputs['Vector']);tex[row['role']]=node
    links.new(tex['Diffuse'].outputs['Color'],bs.inputs['Base Color'])
    nm=nodes.new('ShaderNodeNormalMap');links.new(tex['nor_gl'].outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],bs.inputs['Normal']);nm.inputs['Strength'].default_value=.7
    sep=nodes.new('ShaderNodeSeparateColor');links.new(tex['arm'].outputs['Color'],sep.inputs[0]);links.new(sep.outputs['Green'],bs.inputs['Roughness'])
    bs.inputs['Specular IOR Level'].default_value=.25
    bpy.ops.mesh.primitive_plane_add(size=13.8);plane=bpy.context.object;plane.name='Preview_Only_13p8m';plane.data.materials.append(mat)
    # The source has 6 tiles across this plane; give the normal map the same UVs.
    for loop in plane.data.uv_layers.active.data:loop.uv=loop.uv*6
    source=ROOT/'artifacts/environment/coastal-crown-v1/CoastalCrown.blend'
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        assert 'SM_CoastalCrown_02' in src.objects;dst.objects=['SM_CoastalCrown_02']
    tree=dst.objects[0];scene.collection.objects.link(tree);tree.hide_render=False;tree.hide_viewport=False;tree.location=(1,1,0);tree.scale=(2.3,2.3,2.3)
    # Imported data may contain source-only collections; only the explicit tree is linked.
    world=bpy.data.worlds.new('Floor_Daylight');scene.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.22,.30,.42,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.55
    sun=bpy.data.lights.new('Daylight','SUN');sun.energy=3;sun.angle=math.radians(3);obj=bpy.data.objects.new('Daylight',sun);scene.collection.objects.link(obj);obj.rotation_euler=(math.radians(35),math.radians(-25),math.radians(-40))
    cam=bpy.data.cameras.new('Floor_Review');camera=bpy.data.objects.new('Floor_Review',cam);scene.collection.objects.link(camera);scene.camera=camera;cam.lens=28
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.resolution_x=1280;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.view_settings.exposure=0
    views=[('ground',(0,-3.5,1.7),(1,1,.6)),('overhead',(0,-1,10),(0,0,0))]
    for name,position,target in views:
        camera.location=position;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ForestFloor.blend'))
    r=dict(result='FLOOR_SOURCE_SAVED',source_cycles=1,tile_metres=2.3,plane_metres=13.8,normal_strength=.7,source_provenance=str(folder/'provenance.json'),preview_only_geometry=True,dirty=bpy.data.is_dirty,files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir() if f.is_file()})
    (OUT/'manifest.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');return r
