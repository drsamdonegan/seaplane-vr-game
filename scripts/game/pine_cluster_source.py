"""Blender MCP: source-derived foliage cluster projection, no Unreal mutations."""
from pathlib import Path
import hashlib
import json
import math
import os
import time
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/pine_cluster_source.json'


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def write(p,value):
    p.write_text(json.dumps(value,indent=2),encoding='utf-8')


def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def settings(scene,p):
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=p['cycles_samples']
    scene.cycles.seed=p['seed']
    scene.cycles.use_denoising=False
    scene.cycles.transparent_max_bounces=p['transparent_bounces']
    scene.cycles.max_bounces=4
    scene.render.threads_mode='FIXED'
    scene.render.threads=p['cycles_threads']
    scene.render.use_persistent_data=True
    size=p['tile_size']-2*p['tile_padding']
    scene.render.resolution_x=scene.render.resolution_y=size
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    scene.world=None
    if hasattr(scene,'use_nodes'):
        scene.use_nodes=False


def emission_material(source):
    mat=source.copy()
    mat.name='ClusterBake_Unlit_Source'
    n,l=mat.node_tree.nodes,mat.node_tree.links
    # All channels originate in the inspected source graph. Original materials
    # and their image dependencies are left untouched.
    principled=n['Principled BSDF']
    assert principled.inputs['Base Color'].links[0].from_node.name=='Image Texture.001'
    assert principled.inputs['Normal'].links[0].from_node.name=='Normal Map'
    assert n['Mix Shader.001'].inputs[0].links[0].from_node.name=='Image Texture.004'
    emit=n.new('ShaderNodeEmission');emit.name='ClusterBakeEmission'
    transparent=n.new('ShaderNodeBsdfTransparent')
    mix=n.new('ShaderNodeMixShader')
    l.new(n['Image Texture.004'].outputs['Color'],mix.inputs[0])
    l.new(transparent.outputs[0],mix.inputs[1]);l.new(emit.outputs[0],mix.inputs[2])
    l.new(mix.outputs[0],n['Material Output'].inputs['Surface'])
    normal=n.new('ShaderNodeVectorMath');normal.operation='MULTIPLY_ADD';normal.name='ClusterNormalEncoded'
    l.new(n['Normal Map'].outputs['Normal'],normal.inputs[0])
    normal.inputs[1].default_value=(.5,.5,.5);normal.inputs[2].default_value=(.5,.5,.5)
    packed=n.new('ShaderNodeCombineXYZ');packed.name='ClusterPacked'
    l.new(n['Image Texture.005'].outputs['Color'],packed.inputs['X'])
    l.new(n['Image Texture.002'].outputs['Color'],packed.inputs['Y'])
    l.new(n['Image Texture.001'].outputs['Color'],emit.inputs['Color'])
    return mat


def prepare(p):
    source=ROOT/p['source_blend'];work=ROOT/p['work_directory'];out=ROOT/p['candidate_directory']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert sha(source)==p['source_sha256'] and (not out.exists() or not any(out.iterdir()))
    assert not (work/'bake-work.blend').exists()
    scene=bpy.context.scene;src=bpy.data.objects[p['source_object']];mesh=src.data
    assert len(mesh.polygons)==21942 and len(mesh.vertices)==39120
    assert [m.name for m in mesh.materials]==['pine_tree_01_bark','pine_tree_01_trunk_b','pine_tree_01_twig','pine_tree_01_dead_branches']
    leaves=[f for f in mesh.polygons if f.material_index==p['source_leaf_role']]
    assert len(leaves)==6665 and all(len(f.vertices)==4 for f in leaves)
    centres=np.asarray([tuple(f.center) for f in leaves]);low,high=centres.min(0),centres.max(0)
    ids=np.minimum((centres-low)/(high-low)*p['grid'],np.asarray(p['grid'])-.00001).astype(int)
    keys=sorted(set(tuple(row) for row in ids));assert len(keys)==p['cluster_count']
    for obj in bpy.data.objects:
        obj.hide_render=True
    mat=emission_material(mesh.materials[p['source_leaf_role']])
    rows=[]
    for index,key in enumerate(keys):
        selected=[f for f,k in zip(leaves,ids) if tuple(k)==key]
        vertices=[];faces=[];uvs=[];normals=[]
        for face in selected:
            offset=len(vertices)
            vertices.extend(tuple(mesh.vertices[i].co) for i in face.vertices)
            faces.append(tuple(range(offset,offset+4)))
            uvs.extend(tuple(mesh.uv_layers[0].data[i].uv) for i in face.loop_indices)
            normals.extend(tuple(mesh.corner_normals[i].vector) for i in face.loop_indices)
        data=bpy.data.meshes.new('ClusterBake_%02d'%index)
        data.from_pydata(vertices,[],faces);data.update();data.materials.append(mat)
        data.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uvs,dtype=np.float32).ravel())
        data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.asarray(normals,dtype=np.float32).ravel())
        for face in data.polygons:
            face.use_smooth=False
        data.update()
        # Grouping retains every source quad, UV and explicit corner normal.
        assert np.max(np.abs(np.asarray([tuple(v.co) for v in data.vertices])-vertices))<1e-7
        assert np.max(np.abs(np.asarray([tuple(v.uv) for v in data.uv_layers[0].data])-uvs))<1e-7
        normal_error=float(np.max(np.abs(np.asarray([tuple(n.vector) for n in data.corner_normals])-normals)))
        assert normal_error<.002
        obj=bpy.data.objects.new(data.name,data);scene.collection.objects.link(obj);obj.hide_render=True
        xyz=np.asarray(vertices);lo,hi=xyz.min(0),xyz.max(0);center=(lo+hi)/2
        projections=[]
        for axis_id,axis in enumerate(p['axes']):
            axis=Vector(axis);rotation=(-axis).to_track_quat('-Z','Y')
            right=rotation@Vector((1,0,0));up=rotation@Vector((0,1,0))
            # Square camera/quad projection avoids ambiguous aspect-fit rules.
            local=xyz-center
            size=max(np.ptp(local@np.asarray(right)),np.ptp(local@np.asarray(up)))*p['projection_margin']
            projections.append(dict(tile=index*3+axis_id,axis_id=axis_id,axis=list(axis),right=list(right),up=list(up),
                center=center.tolist(),size_m=float(size),camera_location=(center+np.asarray(axis)*10).tolist()))
        rows.append(dict(index=index,key=[int(x) for x in key],object=obj.name,source_faces=[f.index for f in selected],
            source_quads=len(selected),normal_max_error=normal_error,bounds_m=[lo.tolist(),hi.tolist()],projections=projections))
    assert sum(row['source_quads'] for row in rows)==6665
    camera_data=bpy.data.cameras.new('ClusterBakeCamera');camera_data.type='ORTHO';camera_data.clip_start=.01;camera_data.clip_end=100
    camera=bpy.data.objects.new('ClusterBakeCamera',camera_data);scene.collection.objects.link(camera);scene.camera=camera
    settings(scene,p)
    out.mkdir(parents=True,exist_ok=True)
    assert not (work/'tiles').exists() or not any((work/'tiles').iterdir())
    (work/'tiles').mkdir(exist_ok=True)
    plan=dict(result='SOURCE_CLUSTER_PLAN',pid=os.getpid(),source_sha256=sha(source),profile=p,clusters=rows,
        source_leaf_quads_preserved=6665,proposed_leaf_planes=len(rows)*3,proposed_leaf_triangles=len(rows)*6,
        close_source_unchanged=True,complete_BSDF_equivalence_claimed=False)
    write(work/'plan.json',plan)
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'bake-work.blend'))
    assert sha(source)==p['source_sha256'] and not bpy.data.is_dirty
    return dict(result='SOURCE_CLUSTER_PREPARED',clusters=len(rows),leaf_quads=6665,work_file=str(work/'bake-work.blend'))


def bake(p,first,count):
    work=ROOT/p['work_directory'];plan=read(work/'plan.json')
    assert Path(bpy.data.filepath).resolve()==(work/'bake-work.blend').resolve()
    assert sha(ROOT/p['source_blend'])==p['source_sha256']
    assert 0<=first<p['cluster_count'] and 1<=count<=8 and first+count<=p['cluster_count']
    scene=bpy.context.scene;camera=scene.camera;mat=bpy.data.materials['ClusterBake_Unlit_Source']
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    records=[]
    for row in plan['clusters'][first:first+count]:
        obj=bpy.data.objects[row['object']]
        assert not any(o.hide_render is False for o in bpy.data.objects if o.type=='MESH')
        obj.hide_render=False
        try:
            for projection in row['projections']:
                camera.location=projection['camera_location']
                camera.rotation_euler=(-Vector(projection['axis'])).to_track_quat('-Z','Y').to_euler()
                camera.data.ortho_scale=projection['size_m']
                for channel,node,socket in [('base','Image Texture.001','Color'),('normal','ClusterNormalEncoded','Vector'),('packed','ClusterPacked','Vector')]:
                    file=work/'tiles'/('%02d-%s.png'%(projection['tile'],channel))
                    assert not file.exists(),'Retain completed tile; inspect before resuming'
                    links.new(nodes[node].outputs[socket],nodes['ClusterBakeEmission'].inputs['Color'])
                    scene.view_settings.view_transform='Standard' if channel=='base' else 'Raw'
                    scene.render.filepath=str(file)
                    start=time.monotonic();bpy.ops.render.render(write_still=True)
                    assert file.is_file()
                    records.append(dict(tile=projection['tile'],channel=channel,file=file.relative_to(ROOT).as_posix(),
                        sha256=sha(file),seconds=time.monotonic()-start))
        finally:
            obj.hide_render=True
    result=dict(result='SOURCE_CLUSTER_TILES',pid=os.getpid(),first=first,count=count,tiles=records,source_unchanged=sha(ROOT/p['source_blend'])==p['source_sha256'])
    write(work/('bake-%02d-%02d.json'%(first,count)),result)
    return dict(result=result['result'],rendered_images=len(records),seconds=sum(x['seconds'] for x in records))


def atlas(p,channel):
    work=ROOT/p['work_directory'];out=ROOT/p['candidate_directory']/'textures'
    out.mkdir(exist_ok=True)
    size,cell,pad=p['atlas_size'],p['tile_size'],p['tile_padding']
    pixels=np.zeros((size,size,4),dtype=np.float32)
    for tile in range(p['cluster_count']*3):
        file=work/'tiles'/('%02d-%s.png'%(tile,channel))
        image=bpy.data.images.load(str(file),check_existing=False)
        image.colorspace_settings.name='sRGB' if channel=='base' else 'Non-Color'
        values=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(values)
        values=values.reshape(cell-2*pad,cell-2*pad,4)
        # Extend RGB only beneath transparent texels. Preserve baked alpha
        # exactly; this prevents dark filter fringes without enlarging crowns.
        valid=values[:,:,3]>1/255
        for _ in range(8):
            old=valid.copy();colour=values[:,:,:3].copy()
            for axis,shift in [(0,1),(0,-1),(1,1),(1,-1)]:
                neighbour=np.roll(old,shift,axis=axis)
                if axis==0: neighbour[0 if shift==1 else -1,:]=False
                else: neighbour[:,0 if shift==1 else -1]=False
                take=~valid & neighbour
                values[:,:,:3][take]=np.roll(colour,shift,axis=axis)[take];valid[take]=True
        block=np.pad(values,((pad,pad),(pad,pad),(0,0)),mode='edge')
        x,y=(tile%(size//cell))*cell,(tile//(size//cell))*cell
        pixels[y:y+cell,x:x+cell]=block
        bpy.data.images.remove(image)
    file=out/('T_PineCluster_'+channel+'.png');assert not file.exists()
    image=bpy.data.images.new('T_PineCluster_'+channel,width=size,height=size,alpha=True)
    image.colorspace_settings.name='sRGB' if channel=='base' else 'Non-Color'
    image.alpha_mode='STRAIGHT';image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw=str(file);image.file_format='PNG';image.save()
    loaded=bpy.data.images.load(str(file),check_existing=False)
    loaded.colorspace_settings.name=image.colorspace_settings.name
    actual=np.empty(len(loaded.pixels),dtype=np.float32);loaded.pixels.foreach_get(actual)
    error=float(np.max(np.abs(actual.reshape(size,size,4)-pixels)))
    assert error<.009,'Atlas serialization exceeds one sRGB8 step'
    bpy.data.images.remove(image)
    return loaded,dict(file=file.relative_to(ROOT).as_posix(),sha256=sha(file),max_encoded_float_error=error)


def cluster_material(images,source):
    mat=bpy.data.materials.new('pine_tree_01_twig_cluster');mat.use_nodes=True
    n,l=mat.node_tree.nodes,mat.node_tree.links;n.clear()
    output=n.new('ShaderNodeOutputMaterial');bsdf=n.new('ShaderNodeBsdfPrincipled')
    original=source.node_tree.nodes['Principled BSDF']
    for key in ['IOR','Specular IOR Level','Metallic']:
        bsdf.inputs[key].default_value=original.inputs[key].default_value
    tex={}
    for channel,image in images.items():
        node=n.new('ShaderNodeTexImage');node.image=image;node.name='Cluster_'+channel;tex[channel]=node
    l.new(tex['base'].outputs['Color'],bsdf.inputs['Base Color'])
    packed=n.new('ShaderNodeSeparateXYZ');l.new(tex['packed'].outputs['Color'],packed.inputs[0])
    l.new(packed.outputs['Y'],bsdf.inputs['Roughness'])
    decode=n.new('ShaderNodeVectorMath');decode.operation='MULTIPLY_ADD'
    l.new(tex['normal'].outputs['Color'],decode.inputs[0]);decode.inputs[1].default_value=(2,2,2);decode.inputs[2].default_value=(-1,-1,-1)
    normalize=n.new('ShaderNodeVectorMath');normalize.operation='NORMALIZE';l.new(decode.outputs[0],normalize.inputs[0])
    world=n.new('ShaderNodeVectorTransform');world.vector_type='NORMAL';world.convert_from='OBJECT';world.convert_to='WORLD'
    l.new(normalize.outputs[0],world.inputs[0]);l.new(world.outputs[0],bsdf.inputs['Normal'])
    transmission=n.new('ShaderNodeVectorMath');transmission.operation='SCALE'
    l.new(tex['base'].outputs['Color'],transmission.inputs[0])
    strength=n.new('ShaderNodeMath');strength.operation='MULTIPLY';l.new(packed.outputs['X'],strength.inputs[0]);strength.inputs[1].default_value=.4
    l.new(strength.outputs[0],transmission.inputs['Scale'])
    translucent=n.new('ShaderNodeBsdfTranslucent');l.new(transmission.outputs[0],translucent.inputs['Color']);l.new(world.outputs[0],translucent.inputs['Normal'])
    add=n.new('ShaderNodeAddShader');l.new(bsdf.outputs[0],add.inputs[0]);l.new(translucent.outputs[0],add.inputs[1])
    alpha=n.new('ShaderNodeMath');alpha.operation='GREATER_THAN';alpha.name='ClusterAlphaClip';alpha.inputs[1].default_value=.33
    l.new(tex['base'].outputs['Alpha'],alpha.inputs[0])
    transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
    l.new(alpha.outputs[0],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(add.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],output.inputs['Surface'])
    return mat


def far_mesh(p,plan,source,lod,materials):
    mesh=source.data
    # Retain whole source bark branches, avoiding the earlier decimation fault.
    wood=[f for f in mesh.polygons if f.material_index!=2]
    if lod==3:
        by_vertex={}
        for face in wood:
            if face.material_index==0:
                for vertex in face.vertices: by_vertex.setdefault(vertex,set()).add(face.index)
        remaining={f.index for f in wood if f.material_index==0};groups=[]
        while remaining:
            group=set();todo=[min(remaining)]
            while todo:
                i=todo.pop()
                if i in group: continue
                group.add(i);remaining.discard(i)
                todo.extend(j for v in mesh.polygons[i].vertices for j in by_vertex[v] if j not in group)
            xyz=np.asarray([tuple(mesh.vertices[v].co) for i in group for v in mesh.polygons[i].vertices])
            groups.append((float(np.linalg.norm(xyz.max(0)-xyz.min(0))),min(group),group))
        assert len(groups)==12
        groups.sort(key=lambda x:(-x[0],x[1]));keep=set().union(*(row[2] for row in groups[:4]))
        wood=[f for f in wood if f.material_index!=0 or f.index in keep]
    vertices=[];faces=[];roles=[];uv0=[];uv1=[];normals=[];smooth=[]
    for face in wood:
        offset=len(vertices);vertices.extend(tuple(mesh.vertices[i].co) for i in face.vertices)
        faces.append(tuple(range(offset,len(vertices))));roles.append(face.material_index);smooth.append(face.use_smooth)
        uv0.extend(tuple(mesh.uv_layers[0].data[i].uv) for i in face.loop_indices)
        uv1.extend(tuple(mesh.uv_layers[1].data[i].uv) for i in face.loop_indices)
        normals.extend(tuple(mesh.corner_normals[i].vector) for i in face.loop_indices)
    retained_corners=len(normals)
    for row in plan['clusters']:
        lo,hi=np.asarray(row['bounds_m'])
        for pr in row['projections']:
            right,up,center=np.asarray(pr['right']),np.asarray(pr['up']),np.asarray(pr['center'])
            half_right=float(np.abs(right)@(hi-lo)/2);half_up=float(np.abs(up)@(hi-lo)/2)
            offset=len(vertices)
            columns=p['atlas_size']//p['tile_size']
            x,y=(pr['tile']%columns)*p['tile_size'],(pr['tile']//columns)*p['tile_size']
            for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                point=center+sx*half_right*right+sy*half_up*up
                assert np.all(point>=lo-1e-6) and np.all(point<=hi+1e-6)
                vertices.append(point.tolist())
                u,v=.5+sx*half_right/pr['size_m'],.5+sy*half_up/pr['size_m']
                inner=p['tile_size']-2*p['tile_padding']
                uv0.append(((x+p['tile_padding']+u*inner)/p['atlas_size'],(y+p['tile_padding']+v*inner)/p['atlas_size']))
                uv1.append((0,0));normals.append(pr['axis'])
            faces.append(tuple(range(offset,offset+4)));roles.append(4);smooth.append(False)
    name='SM_PineCluster_B_LOD'+str(lod);data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces);data.update()
    for material in materials:data.materials.append(material)
    for face,role,sm in zip(data.polygons,roles,smooth):face.material_index=role;face.use_smooth=sm
    for name_uv,values in [('UVMap',uv0),('SourceBlendUV',uv1)]:data.uv_layers.new(name=name_uv).data.foreach_set('uv',np.asarray(values,dtype=np.float32).ravel())
    data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.asarray(normals,dtype=np.float32).ravel());data.update()
    error=float(np.max(np.abs(np.asarray([tuple(n.vector) for n in data.corner_normals])[:retained_corners]-np.asarray(normals)[:retained_corners])))
    assert error<.002
    obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);obj.hide_render=True
    data.calc_loop_triangles()
    return obj,dict(lod=lod,triangles=len(data.loop_triangles),leaf_planes=roles.count(4),wood_polygons=len(wood),wood_normal_max_error=error,
        bounds_m=[np.min(vertices,axis=0).tolist(),np.max(vertices,axis=0).tolist()],roles_present=sorted(set(roles)))


def assemble(p):
    work=ROOT/p['work_directory'];out=ROOT/p['candidate_directory'];plan=read(work/'plan.json')
    assert Path(bpy.data.filepath).resolve()==(work/'bake-work.blend').resolve()
    assert sha(ROOT/p['source_blend'])==p['source_sha256'] and len(list((work/'tiles').glob('*.png')))==p['cluster_count']*9
    images={};textures={}
    for channel in ['base','normal','packed']:images[channel],textures[channel]=atlas(p,channel)
    source=bpy.data.objects[p['source_object']];material=cluster_material(images,source.data.materials[2])
    materials=list(source.data.materials)+[material]
    made=[];reports=[]
    for lod in [0,1]:
        original=bpy.data.objects[p['source_object']+('_LOD1' if lod else '')]
        obj=original.copy();obj.data=original.data.copy();bpy.context.scene.collection.objects.link(obj)
        obj.name='SM_PineCluster_B'+('_LOD1' if lod else '');obj.data.name=obj.name;obj.data.materials.append(material)
        obj.hide_render=True;obj.data.calc_loop_triangles();made.append(obj)
        assert [(tuple(v.co)) for v in obj.data.vertices]==[tuple(v.co) for v in original.data.vertices]
        reports.append(dict(lod=lod,triangles=len(obj.data.loop_triangles),geometry_uvs_normals_copied_exactly=True))
    for lod in [2,3]:
        obj,row=far_mesh(p,plan,bpy.data.objects[p['source_object']+'_LOD3'],lod,materials);made.append(obj);reports.append(row)
    assert reports[0]['triangles']==36184 and reports[1]['triangles']==24234
    assert reports[2]['triangles']==1872+6*p['cluster_count'] and reports[3]['triangles']==782+6*p['cluster_count']
    assert reports[2]['triangles']<2200 if p['cluster_count']==18 else reports[2]['triangles']==2352
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    scene=bpy.context.scene;scene.camera=None;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    path=out/'PineClusterSource.blend';assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    result=dict(result='SOURCE_CLUSTER_DRAFT_SAVED',pid=os.getpid(),profile=p,source_sha256=sha(ROOT/p['source_blend']),
        source_blend=path.relative_to(ROOT).as_posix(),blend_sha256=sha(path),textures=textures,lods=reports,
        material_slots=[m.name for m in materials],native_material_note='Fifth slot is derived clustered foliage; original four slots preserve near geometry inputs. Object-space normals require RGB linear storage, not tangent-space normal compression.',
        accepted=False,native_imported=False)
    write(out/'manifest.json',result)
    return dict(result=result['result'],lods=reports,blend=str(path))


def main(mode,first=0,count=1):
    p=read(PROFILE)
    assert p['phase']=='SOURCE_PREPARATION' and not p['native_scene_mutations_allowed']
    if mode=='PREPARE':
        return prepare(p)
    if mode=='BAKE':
        return bake(p,first,count)
    if mode=='ASSEMBLE':
        return assemble(p)
    raise ValueError('Fixed source mode required')
