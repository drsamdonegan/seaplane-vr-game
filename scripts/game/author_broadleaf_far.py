"""Blender MCP source cycle 2: masked, normal-shaded distant crown cards.

Bake the inspected LOD0 without changing the accepted four-LOD source. The
five fixed projections preserve side and overhead coverage; this is a source
candidate, with no native quality or cost acceptance implied.
"""
from pathlib import Path
import hashlib, importlib.util, json, math, os
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'scripts/game/broadleaf_forest.json'
OUT = ROOT / 'artifacts/environment/coastal-crown-far-v1'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, value):
    p.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def bake_material(original, channel, clip):
    mat = original.copy()
    mat.name = original.name + '_Bake_' + channel
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    output = next(n for n in nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
    emission = nodes.new('ShaderNodeEmission')
    if channel == 'Base':
        ao = nodes.new('ShaderNodeAmbientOcclusion')
        ao.inputs['Distance'].default_value = .8
        ao.samples = 8
        # Retain a restrained, sun-independent occlusion cue, not fixed lighting.
        remap = nodes.new('ShaderNodeMapRange')
        links.new(ao.outputs['AO'], remap.inputs['Value'])
        remap.inputs['To Min'].default_value = .55
        remap.inputs['To Max'].default_value = 1
        mul = nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1
        links.new(bsdf.inputs['Base Color'].links[0].from_socket, mul.inputs[1])
        links.new(remap.outputs['Result'], mul.inputs[2])
        links.new(mul.outputs[0], emission.inputs['Color'])
    else:
        geo = nodes.new('ShaderNodeNewGeometry')
        normal = bsdf.inputs['Normal'].links[0].from_socket if bsdf.inputs['Normal'].is_linked else geo.outputs['Normal']
        encode = nodes.new('ShaderNodeVectorMath'); encode.operation = 'MULTIPLY_ADD'
        encode.inputs[1].default_value = (.5, .5, .5)
        encode.inputs[2].default_value = (.5, .5, .5)
        links.new(normal, encode.inputs[0]); links.new(encode.outputs['Vector'], emission.inputs['Color'])
    if bsdf.inputs['Alpha'].is_linked:
        cutoff = nodes.new('ShaderNodeMath'); cutoff.operation = 'GREATER_THAN'
        cutoff.inputs[1].default_value = clip
        links.new(bsdf.inputs['Alpha'].links[0].from_socket, cutoff.inputs[0])
        transparent = nodes.new('ShaderNodeBsdfTransparent')
        mix = nodes.new('ShaderNodeMixShader')
        links.new(cutoff.outputs[0], mix.inputs[0])
        links.new(transparent.outputs[0], mix.inputs[1]); links.new(emission.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], output.inputs['Surface'])
    else:
        links.new(emission.outputs[0], output.inputs['Surface'])
    return mat


def main():
    p = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert p['stage'] == 'SAVED' and p['source_cycles_used'] == 1
    assert p['native_visual_cycles_used'] == 2
    sourcefile = ROOT / p['source_directory'] / 'CoastalCrown.blend'
    assert Path(bpy.data.filepath) == sourcefile and not bpy.data.is_dirty
    assert sha(sourcefile) == '8bf55648b16716196eeed66fb7b0212b9443eb93523a464064ddeffc61da0e97'
    assert not OUT.exists()
    OUT.mkdir(parents=True)
    p['source_cycles_used'] = 2
    spec = dict(stage='AUTHORING',source_cycle=2,source=str(sourcefile),source_sha256=sha(sourcefile),
                tile_pixels=512,atlas_tiles=[4,2],grid=16,source_alpha_clip=p['leaf_alpha_clip'],
                views=['side0','side45','side90','side135','top'],far_only=True)
    p['far_canopy'] = spec
    write(PROFILE,p)
    source = bpy.data.objects['SM_CoastalCrown_02']
    original_materials = list(source.data.materials)
    source.data = source.data.copy()  # Original near meshes/materials remain intact in the derived blend.
    scene, camera = bpy.context.scene, bpy.context.scene.camera
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
    scene.cycles.samples = 24; scene.cycles.use_denoising = False
    scene.cycles.transparent_max_bounces = 32
    scene.render.threads_mode = 'FIXED'; scene.render.threads = 12
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100; scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '16'
    scene.view_settings.look = 'None'; scene.view_settings.exposure = 0; scene.view_settings.gamma = 1
    camera.data.type = 'ORTHO'
    xyz = np.array([v.co[:] for v in source.data.vertices]); center = (xyz.min(0)+xyz.max(0))*.5
    projections=[]
    for angle in [0,45,90,135]:
        a=math.radians(angle); direction=Vector((math.sin(a),-math.cos(a),0))
        q=(-direction).to_track_quat('-Z','Y'); right=q @ Vector((1,0,0)); up=q @ Vector((0,1,0))
        projections.append(dict(name='side'+str(angle),direction=list(direction),right=list(right),up=list(up)))
    direction=Vector((0,0,1));q=(-direction).to_track_quat('-Z','Y')
    projections.append(dict(name='top',direction=list(direction),right=list(q@Vector((1,0,0))),up=list(q@Vector((0,1,0)))))
    radius=max(float(np.linalg.norm(v-center)) for v in xyz); extent=radius*2*1.04
    camera.data.ortho_scale=extent
    arrays={}; paths={}
    for channel in ['Base','Normal']:
        mats=[bake_material(m,channel,p['leaf_alpha_clip']) for m in original_materials]
        for i,m in enumerate(mats):source.data.materials[i]=m
        scene.view_settings.view_transform='Standard' if channel=='Base' else 'Raw'
        tiles=[]
        for view in projections:
            camera.location=Vector(center)+Vector(view['direction'])*10
            camera.rotation_euler=(-Vector(view['direction'])).to_track_quat('-Z','Y').to_euler()
            file=OUT/(view['name']+'-'+channel+'.png');scene.render.filepath=str(file)
            bpy.ops.render.render(write_still=True)
            img=bpy.data.images.load(str(file),check_existing=False)
            if channel=='Normal':img.colorspace_settings.name='Non-Color'
            rgba=np.empty(512*512*4,dtype=np.float32);img.pixels.foreach_get(rgba)
            tiles.append(rgba.reshape(512,512,4));bpy.data.images.remove(img)
        atlas=np.zeros((1024,2048,4),dtype=np.float32)
        for i,tile in enumerate(tiles):atlas[(i//4)*512:(i//4+1)*512,(i%4)*512:(i%4+1)*512,:]=tile
        img=bpy.data.images.new('CrownFar_'+channel,width=2048,height=1024,alpha=True,float_buffer=True)
        img.colorspace_settings.name='Linear Rec.709' if channel=='Base' else 'Non-Color'
        img.pixels.foreach_set(atlas.ravel());img.filepath_raw=str(OUT/('CrownFar_'+channel+'.png'));img.file_format='PNG'
        img.save_render(img.filepath_raw,scene=scene);paths[channel]=img.filepath_raw
        arrays[channel]=tiles
    for i,m in enumerate(original_materials):source.data.materials[i]=m
    # Remove empty tile cells while leaving the true leaf silhouettes to the mask.
    verts=[];faces=[];uvs=[];cell_counts=[]
    for i,view in enumerate(projections):
        right,up=Vector(view['right']),Vector(view['up']);count=0
        for y in range(16):
            for x in range(16):
                if arrays['Base'][i][max(0,y*32-2):min(512,(y+1)*32+2),max(0,x*32-2):min(512,(x+1)*32+2),3].max()<.02:continue
                corners=[(x/16,y/16),((x+1)/16,y/16),((x+1)/16,(y+1)/16),(x/16,(y+1)/16)]
                base=len(verts)
                for u,v in corners:verts.append(tuple(Vector(center)+right*((u-.5)*extent)+up*((v-.5)*extent)))
                faces.append(tuple(range(base,base+4)));uvs.append([((i%4+u)/4,(i//4+v)/2) for u,v in corners]);count+=1
        cell_counts.append(count)
    mesh=bpy.data.meshes.new('SM_CoastalCrown_02_Far');mesh.from_pydata(verts,[],faces)
    layer=mesh.uv_layers.new(name='UVMap')
    for face,uv in zip(mesh.polygons,uvs):
        for loop,value in zip(face.loop_indices,uv):layer.data[loop].uv=value
    mesh.update();obj=bpy.data.objects.new(mesh.name,mesh);scene.collection.objects.link(obj)
    mat=bpy.data.materials.new('M_CrownFar_Source');mat.use_nodes=True;nodes,links=mat.node_tree.nodes,mat.node_tree.links
    bsdf=nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.82;bsdf.inputs['Specular IOR Level'].default_value=.25
    images={}
    for channel,path in paths.items():
        img=bpy.data.images.load(path,check_existing=False);img.colorspace_settings.name='sRGB' if channel=='Base' else 'Non-Color'
        node=nodes.new('ShaderNodeTexImage');node.image=img;images[channel]=node
    links.new(images['Base'].outputs['Color'],bsdf.inputs['Base Color'])
    cutoff=nodes.new('ShaderNodeMath');cutoff.operation='GREATER_THAN';cutoff.inputs[1].default_value=.42
    links.new(images['Base'].outputs['Alpha'],cutoff.inputs[0]);links.new(cutoff.outputs[0],bsdf.inputs['Alpha'])
    decode=nodes.new('ShaderNodeVectorMath');decode.operation='MULTIPLY_ADD'
    decode.inputs[1].default_value=(2,2,2);decode.inputs[2].default_value=(-1,-1,-1)
    links.new(images['Normal'].outputs['Color'],decode.inputs[0])
    transform=nodes.new('ShaderNodeVectorTransform');transform.vector_type='NORMAL';transform.convert_from='OBJECT';transform.convert_to='WORLD'
    links.new(decode.outputs['Vector'],transform.inputs['Vector']);links.new(transform.outputs['Vector'],bsdf.inputs['Normal']);mesh.materials.append(mat)
    scene.render.resolution_x=1100;scene.render.resolution_y=1100
    scene.render.film_transparent=False;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.color_depth='8';scene.cycles.use_denoising=True;camera.data.type='PERSP';camera.data.lens=45
    views=[]
    review=p['review']['views']+[dict(name='reverse',eye=[-5,7,5],target=[0,-.6,2.3])]
    for kind,visible in [('near',source),('far',obj)]:
        source.hide_render=visible!=source;obj.hide_render=visible!=obj
        for view in review:
            camera.location=view['eye'];camera.rotation_euler=(Vector(view['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
            name=kind+'-'+view['name'];scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True);views.append(name)
    source.hide_render=False;obj.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CoastalCrownFar.blend'))
    result=dict(result='FAR_CROWN_SOURCE_SAVED',pid=os.getpid(),dirty_after_save=bpy.data.is_dirty,triangles=len(faces)*2,
                projection_cells=cell_counts,extent=extent,center=center.tolist(),projections=projections,views=views,
                source_preserved=sha(sourcefile)==spec['source_sha256'],files={f.name:sha(f) for f in OUT.iterdir() if f.is_file()})
    spec.update(stage='SOURCE_REVIEW',triangles=result['triangles'],directory=OUT.relative_to(ROOT).as_posix())
    write(PROFILE,p);write(OUT/'manifest.json',result)
    return result
