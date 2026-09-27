"""Blender MCP: bake distant crown cards from the inspected native tree geometry."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,math
import numpy as np
from mathutils import Matrix,Vector
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def material(path,info):
    m=bpy.data.materials.new(path.split('/')[-1].split('.')[0]);m.use_nodes=True;m.surface_render_method='DITHERED'
    n=m.node_tree.nodes;l=m.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
    color=n.new('ShaderNodeTexImage');color.image=bpy.data.images.load(info['color'],check_existing=True)
    mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=info['tint'];l.new(color.outputs['Color'],mul.inputs[1])
    ao=n.new('ShaderNodeVertexColor');ao.layer_name='CrownShade';shade=n.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1;l.new(mul.outputs[0],shade.inputs[1]);l.new(ao.outputs['Color'],shade.inputs[2]);l.new(shade.outputs[0],em.inputs[0])
    if info['mask']:
        mask=n.new('ShaderNodeTexImage');mask.image=bpy.data.images.load(info['mask'],check_existing=True);mask.image.colorspace_settings.name='Non-Color';alpha=mask.outputs['Color']
    elif info['use_color_alpha']:alpha=color.outputs['Alpha']
    else:alpha=None
    if alpha:
        cut=n.new('ShaderNodeMath');cut.operation='GREATER_THAN';cut.inputs[1].default_value=.35;l.new(alpha,cut.inputs[0]);l.new(cut.outputs[0],mix.inputs[0])
    else:mix.inputs[0].default_value=1
    l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface']);return m

def clip(poly,axis,limit,less):
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ai=a[axis]<=limit+1e-8 if less else a[axis]>=limit-1e-8
        bi=b[axis]<=limit+1e-8 if less else b[axis]>=limit-1e-8
        if ai:result.append(a)
        if ai!=bi:result.append(a+(b-a)*((limit-a[axis])/(b[axis]-a[axis])))
    return result

def run(index=0,revision='v002'):
    C=read(H/'authoring-config.json');assert os.getpid()==C['owner']
    assert not bpy.data.is_dirty, 'Inspect unsaved Blender work before authoring'
    for p,d in C['texture_hashes'].items():assert sha(Path(p))==d
    out=H/('crown-%02d-%s'%(index,revision));out.mkdir(exist_ok=True);assert not (out/'source.json').exists()
    g=C['groups'][index];record=next(x for x in C['geometry'] if x['mesh']==g['mesh']);assert sha(H/record['file'])==record['sha256']
    raw=read_gzip(H/record['file']);slots=C['section_slots'][g['mesh']]
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    positions=[];faces=[];uvs=[];face_slots=[];shades=[]
    bounds=np.array([g['bounds_min'],g['bounds_max']],float)/100;bounds[:,1]*=-1;bounds=np.array([bounds.min(0),bounds.max(0)])
    center=(bounds[0]+bounds[1])/2;extent=bounds[1]-bounds[0];size=float(np.linalg.norm(extent)*1.06)
    for sec,slot in zip(raw['sections'],slots):
        p=np.array(sec['vertices'],float)*[.01,-.01,.01];tri=np.array(sec['triangles'],int).reshape(-1,3)[:,::-1]
        uv=np.array(sec['uvs'],float);uv[:,1]=1-uv[:,1];base=len(positions);positions.extend(p.tolist());faces.extend((tri+base).tolist());uvs.extend(uv.tolist());face_slots.extend([slot]*len(tri))
        q=(p-bounds[0])/extent;v=(q-[.5,.5,.72])/[.5,.5,.36]
        def smooth(a,b,x):
            t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
        shade=.62+.38*np.maximum(smooth(.25,1,np.linalg.norm(v,axis=1)),smooth(.66,.94,q[:,2])) if C['materials'][g['materials'][slot]]['leaf'] else np.ones(len(p))
        shades.extend(shade.tolist())
    mesh=bpy.data.meshes.new('AuthoredCrown');mesh.from_pydata(positions,[],faces);mesh.update()
    for path in g['materials']:mesh.materials.append(material(path,C['materials'][path]))
    layer=mesh.uv_layers.new(name='UVMap');colors=mesh.color_attributes.new(name='CrownShade',type='FLOAT_COLOR',domain='POINT')
    for i,c in enumerate(colors.data):c.color=(shades[i],shades[i],shades[i],1)
    for poly,slot in zip(mesh.polygons,face_slots):
        poly.material_index=slot
        for loop in poly.loop_indices:layer.data[loop].uv=uvs[mesh.loops[loop].vertex_index]
    # Each tile is an orthographic view of exactly the same crown, without lights.
    rotations=[];tile_centers=[]
    for i,v in enumerate(C['views']):
        rot=Matrix.Rotation(math.radians(v['tilt_deg']),3,'X')@Matrix.Rotation(math.radians(v['yaw_deg']),3,'Z');rotations.append(rot)
        cols=C['atlas_columns'];rows=C['atlas_rows']
        tile=Vector(((i%cols-(cols-1)/2)*size,0,((rows-1)/2-i//cols)*size));tile_centers.append(tile)
        obj=bpy.data.objects.new('CrownView_%02d'%i,mesh);bpy.context.collection.objects.link(obj)
        obj.rotation_euler=rot.to_euler();obj.location=tile-rot@Vector(center)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False
    scene.cycles.transparent_max_bounces=64;scene.render.film_transparent=True
    scene.render.resolution_x=C['atlas_tile']*C['atlas_columns'];scene.render.resolution_y=C['atlas_tile']*C['atlas_rows'];scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    cam_data=bpy.data.cameras.new('AtlasCamera');cam=bpy.data.objects.new('AtlasCamera',cam_data);bpy.context.collection.objects.link(cam)
    cam.location=(0,-size*5,0);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam_data.type='ORTHO';cam_data.ortho_scale=size*C['atlas_columns'];scene.camera=cam
    atlas=out/'CrownAtlas.png';scene.render.filepath=str(atlas)
    # Store an explicit authored source, render it, then add the derived card mesh.
    source=out/'HomeCrown.blend';bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.render.render(write_still=True)
    vertices=[];triangles=[];card_uv=[];card_sizes=[]
    for i,rot in enumerate(rotations):
        inv=rot.inverted();poly=[Vector(center)+inv@Vector((x,0,z)) for x,z in [(-size/2,-size/2),(size/2,-size/2),(size/2,size/2),(-size/2,size/2)]]
        for axis in range(3):
            poly=clip(poly,axis,bounds[0,axis],False);poly=clip(poly,axis,bounds[1,axis],True)
        base=len(vertices);vertices.extend([list(p) for p in poly]);card_sizes.append(len(poly))
        for p in poly:
            q=rot@(p-Vector(center));u=(q.x/size+.5+i%cols)/cols;v=(q.z/size+.5+(rows-1)-i//cols)/rows;card_uv.append([u,v])
        triangles.extend([[base,base+j,base+j+1] for j in range(1,len(poly)-1)])
    pm=bpy.data.meshes.new('CrownCards');pm.from_pydata(vertices,[],triangles);pm.update();uv=pm.uv_layers.new(name='UVMap')
    for loop in pm.loops:uv.data[loop.index].uv=card_uv[loop.vertex_index]
    proxy=bpy.data.objects.new('SM_HomeFarCrown_%02d'%index,pm);bpy.context.collection.objects.link(proxy)
    preview=bpy.data.materials.new('CrownAtlas');preview.use_nodes=True;n=preview.node_tree.nodes;l=preview.node_tree.links
    bs=n.get('Principled BSDF');tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(atlas));l.new(tex.outputs['Color'],bs.inputs['Base Color']);l.new(tex.outputs['Alpha'],bs.inputs['Alpha']);preview.surface_render_method='DITHERED';pm.materials.append(preview)
    proxy.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    report=dict(result='DISTANT_CROWN_SOURCE_AUTHORED',index=index,original_mesh=g['mesh'],source_triangles=len(faces),card_triangles=len(triangles),card_vertices=len(vertices),card_polygon_sizes=card_sizes,
        source=source.name,source_sha256=sha(source),atlas=atlas.name,atlas_sha256=sha(atlas),bounds_m=bounds.tolist(),tile_size_m=size,geometry_sha256=record['sha256'],materials_approximation='Existing base colour, mask and tint with soft crown interior shading; new far-only cards, not a close-material replacement.')
    (out/'source.json').write_text(json.dumps(report,indent=2));np.savez_compressed(out/'cards.npz',vertices=vertices,triangles=triangles,uv=card_uv)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
    return report

def read_gzip(p):return json.loads(gzip.decompress(p.read_bytes()))
