"""Blender MCP: conform one source pilot to measured native beach triangles."""
from pathlib import Path
import bpy,json,gzip,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/beach-stone-patch-conformed-v1'
CENTRE=(65,184)
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def prepare():
    assert not OUT.exists(),'Preserve previous pilot'
    source=ROOT/'artifacts/environment/beach-stone-patch-v1/BeachStonePatch.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    native=ROOT/'gates/mcp/beach-contact-inspect-1/meshes.json.gz'
    rows=json.loads(gzip.decompress(native.read_bytes()));row=next(r for r in rows if r['part']=='NavRuntime_SM_NAV_Beach')
    triangles=np.array(row['source_triangles'])[:,:,:3]*[.01,-.01,.01]
    verts=triangles.reshape(-1,3);faces=np.arange(len(verts)).reshape(-1,3)
    tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
    near=bpy.data.objects['SM_BeachStonePatch'].data;counts={}
    for p in near.polygons:
        for e in p.edge_keys:counts[e]=counts.get(e,0)+1
    boundary=sorted({i for e,n in counts.items() if n==1 for i in e})
    edge=np.array([near.vertices[i].co[:] for i in boundary]);plane=np.linalg.lstsq(np.column_stack((edge[:,:2],np.ones(len(edge)))),edge[:,2],rcond=None)[0]
    # Distances use original near-mesh boundary segments for all three levels.
    segments=np.array([[near.vertices[i].co[:2] for i in e] for e,n in counts.items() if n==1]);a=segments[:,0];d=segments[:,1]-a
    def distance(q):
        t=np.clip(np.sum((q-a)*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-20),0,1)
        return np.linalg.norm(q-a-d*t[:,None],axis=1).min()
    patches=list(bpy.data.objects);proof=[]
    for obj in patches:
        old=obj.data;xyz=np.array([v.co[:] for v in old.vertices]);new=xyz.copy();col=[];grounds=[]
        own_counts={}
        for p in old.polygons:
            for e in p.edge_keys:own_counts[e]=own_counts.get(e,0)+1
        own_boundary={i for e,n in own_counts.items() if n==1 for i in e}
        for i,v in enumerate(xyz):
            hit,_,_,_=tree.ray_cast(Vector((v[0]+CENTRE[0],v[1]+CENTRE[1],100)),Vector((0,0,-1)),200)
            assert hit is not None,'Pilot extends outside measured beach'
            ground=hit.z;grounds.append(ground);blend=float(smooth(.03,.4,distance(v[:2]))) if i not in own_boundary else 0
            relief=float(v[2]-np.dot([v[0],v[1],1],plane));new[i,2]=ground+blend*relief-(1-blend)*.015
            col.append((float(smooth(.025,.09,relief))*blend,0,0,blend))
        mesh=bpy.data.meshes.new(obj.name+'_Conformed');mesh.from_pydata(new.tolist(),[],[list(p.vertices) for p in old.polygons]);mesh.update()
        for mat in old.materials:mesh.materials.append(mat)
        for dst,p in zip(mesh.polygons,old.polygons):dst.use_smooth=p.use_smooth;dst.material_index=p.material_index
        for layer in old.uv_layers:
            uv=mesh.uv_layers.new(name=layer.name)
            for dst,src in zip(uv.data,layer.data):dst.uv=src.uv
        attr=mesh.color_attributes.new(name='StoneBlend',type='FLOAT_COLOR',domain='POINT')
        for c,value in zip(attr.data,col):c.color=value
        obj.data=mesh;obj.location=(*CENTRE,0)
        assert np.array_equal(xyz[:,:2],new[:,:2])
        assert all(abs(new[i,2]-grounds[i]+.015)<1e-6 for i in own_boundary)
        native_bounds=(new+[*CENTRE,0])*[100,-100,100]
        assert native_bounds[:,0].max()<7600,'Keep conservative dock approach exclusion'
        assert native_bounds[:,0].min()>2000,'Keep conservative departure exclusion'
        proof.append(dict(name=obj.name,triangles=len(mesh.polygons),boundary_vertices=len(own_boundary),boundary_burial_cm=1.5,ground_z_m=[min(grounds),max(grounds)],world_bounds_cm=[native_bounds.min(0).tolist(),native_bounds.max(0).tolist()],xy_and_uv_preserved=True,normals_recomputed=True))
    # Source comparison only: native candidate must reuse the complete current sand graph.
    material=patches[0].data.materials[0].copy();material.name='StoneGroundBlend_Source';n=material.node_tree.nodes;l=material.node_tree.links;bs=next(v for v in n if v.type=='BSDF_PRINCIPLED');old=bs.inputs['Base Color'].links[0].from_socket
    geo=n.new('ShaderNodeNewGeometry');xyz=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],xyz.inputs[0]);combine=n.new('ShaderNodeCombineXYZ')
    for axis,scale in [('X',1/3.9),('Y',-1/3.9)]:
        mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=scale;l.new(xyz.outputs[axis],mul.inputs[0]);l.new(mul.outputs[0],combine.inputs[axis])
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT/'artifacts/environment/beach-surface-v2/T_CoastSand_Base.png'));l.new(combine.outputs[0],tex.inputs['Vector'])
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.28,.28,.28,1);l.new(tex.outputs['Color'],tint.inputs[1])
    colour=n.new('ShaderNodeVertexColor');colour.layer_name='StoneBlend';channel=n.new('ShaderNodeSeparateXYZ');l.new(colour.outputs['Color'],channel.inputs[0])
    mix=n.new('ShaderNodeMixRGB');l.new(channel.outputs['X'],mix.inputs[0]);l.new(tint.outputs[0],mix.inputs[1]);l.new(old,mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
    for obj in patches:obj.data.materials[0]=material
    # Context comes from the inspected native beach; no production geometry is changed.
    keep=(triangles[:,:,0].max(1)>58)&(triangles[:,:,0].min(1)<72)&(triangles[:,:,1].max(1)>177)&(triangles[:,:,1].min(1)<191)
    context=triangles[keep].reshape(-1,3);mesh=bpy.data.meshes.new('MeasuredBeachContext');mesh.from_pydata(context.tolist(),[],np.arange(len(context)).reshape(-1,3).tolist());mesh.update()
    ground=bpy.data.objects.new('MeasuredBeachContext',mesh);bpy.context.scene.collection.objects.link(ground)
    gm=material.copy();gm.name='BeachContext_Source';gn=gm.node_tree.nodes;gl=gm.node_tree.links;gbs=next(v for v in gn if v.type=='BSDF_PRINCIPLED');gtint=gn[tint.name]
    gl.new(gtint.outputs[0],gbs.inputs['Base Color'])
    for link in list(gbs.inputs['Normal'].links)+list(gbs.inputs['Roughness'].links):gl.remove(link)
    gbs.inputs['Roughness'].default_value=.92;mesh.materials.append(gm)
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'BeachStonePatchConformed.blend'))
    result=dict(stage='CONFORMED_SOURCE_REVIEW',source_cycles_used=2,source_cycle_cap=3,native_cycles_used=0,centre_unreal_cm=[6500,-18400,0],source_ground_plane=plane.tolist(),meshes=proof,native_beach_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256((OUT/'BeachStonePatchConformed.blend').read_bytes()).hexdigest(),native_collision_clearance_accepted=False,source_material_note='Same sand base image,3.9m world scale and0.28 brightness; source preview omits full native sand graph and normal blending. Not native parity.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def review(output_name='conformed-source-1.png',source_directory=None):
    import runpy
    m=runpy.run_path(str(ROOT/'scripts/game/author_beach_stone_patch.py'))
    # Set up the same review rig without rendering at its old origin.
    s=bpy.context.scene;world=bpy.data.worlds.new('ConformedReview');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.4;s.world=world
    light=bpy.data.lights.new('ReviewSun','SUN');light.energy=3;light.angle=.08;o=bpy.data.objects.new('ReviewSun',light);s.collection.objects.link(o);o.rotation_euler=(.45,-.55,-.35)
    cam=bpy.data.cameras.new('ReviewCamera');o=bpy.data.objects.new('ReviewCamera',cam);s.collection.objects.link(o);s.camera=o;cam.lens=35;cam.clip_end=200;o.location=(69,179,3.5);o.rotation_euler=(Vector((65,184,1.2))-o.location).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=8;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
    s.render.filepath=str(ROOT/'gates/beach-scatter'/output_name);bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str((Path(source_directory) if source_directory else OUT)/'BeachStonePatchConformed.blend'),use_scripts=False,load_ui=False)
    return dict(render=str(ROOT/'gates/beach-scatter'/output_name),reopened_dirty=bpy.data.is_dirty)
