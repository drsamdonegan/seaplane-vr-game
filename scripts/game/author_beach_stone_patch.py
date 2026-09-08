"""Blender MCP: source-faithful, measured detail reduction for one beach scan."""
from pathlib import Path
import bpy,bmesh,json,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/polyhaven-source/sand_rocks_small_01'
OUT=ROOT/'artifacts/environment/beach-stone-patch-v1'

def prepare():
    assert not OUT.exists(),'Preserve prior candidate'
    pins=json.loads((SOURCE/'provenance.json').read_text())['files']
    for name,row in pins.items():assert hashlib.sha256((SOURCE/name).read_bytes()).hexdigest()==row['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'sand_rocks_small_01_4k.blend'),use_scripts=False,load_ui=False)
    original=bpy.data.objects['sand_rocks_small_01_LOD3']
    deps=bpy.context.evaluated_depsgraph_get()
    base=bpy.data.meshes.new_from_object(original.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    reference=bpy.data.objects['sand_rocks_small_01_LOD0']
    sample=[reference.data.vertices[i].co.copy() for i in range(0,len(reference.data.vertices),37)]
    made=[];rows=[]
    for lod,count in enumerate([20000,6000,1500]):
        name='SM_BeachStonePatch'+('' if lod==0 else '_LOD'+str(lod))
        obj=bpy.data.objects.new(name,base.copy());bpy.context.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Measured reduction','DECIMATE');mod.ratio=count/len(base.polygons);mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        mesh=obj.data;mesh.calc_loop_triangles();verts=[v.co.copy() for v in mesh.vertices];faces=[tuple(t.vertices) for t in mesh.loop_triangles]
        tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
        distances=np.array([tree.find_nearest(v)[3] for v in sample])
        bm=bmesh.new();bm.from_mesh(mesh);boundary=[e for e in bm.edges if e.is_boundary];boundary_z=[v.co.z for e in boundary for v in e.verts];nonmanifold=sum(not e.is_manifold and not e.is_boundary for e in bm.edges);bm.free()
        uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data]);xyz=np.array(verts);tri=np.array(faces)
        area=np.linalg.norm(np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]]),axis=1)/2
        assert np.isfinite(xyz).all() and np.isfinite(uv).all() and area.min()>1e-12 and nonmanifold==0
        assert len(mesh.materials)==1 and mesh.materials[0].name=='sand_rocks_small_01'
        rows.append(dict(lod=lod,name=name,triangles=len(faces),vertices=len(verts),bounds_m=[xyz.min(0).tolist(),xyz.max(0).tolist()],boundary_edges=len(boundary),boundary_z_m=[min(boundary_z),max(boundary_z)],uv_layers=list(mesh.uv_layers.keys()),source_to_derivative_distance_m={str(q):float(np.quantile(distances,q)) for q in [.5,.95,.99,1]},distance_samples=len(sample),minimum_triangle_area_m2=float(area.min())))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        path=SOURCE/'textures'/Path(image.filepath.replace('\\','/')).name
        if path.is_file():image.filepath=str(path);image.reload()
    for obj in made:obj.hide_render=obj!=made[0]
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'BeachStonePatch.blend'))
    proof=dict(stage='PREPARED_FOR_SOURCE_REVIEW',source_cycle=1,source_cycle_cap=3,native_cycles=0,source='sand_rocks_small_01',source_sha256=pins['sand_rocks_small_01_4k.blend']['sha256'],candidate_sha256=hashlib.sha256((OUT/'BeachStonePatch.blend').read_bytes()).hexdigest(),lods=rows,source_uv_material_preserved=True,ground_conformed=False,native_imported=False,scope='One connected stone/sand patch at publisher scale; lower detail meshes measured against sampled LOD0 points. Distances are one-way samples, not complete Hausdorff or texture-distortion proof.')
    (OUT/'manifest.json').write_text(json.dumps(proof,indent=2)+'\n');return proof

def review():
    scene=bpy.context.scene
    world=bpy.data.worlds.new('StoneReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.4;scene.world=world
    light=bpy.data.lights.new('ReviewSun','SUN');light.energy=3;light.angle=.08;o=bpy.data.objects.new('ReviewSun',light);scene.collection.objects.link(o);o.rotation_euler=(.45,-.55,-.35)
    cam=bpy.data.cameras.new('ReviewCamera');o=bpy.data.objects.new('ReviewCamera',cam);scene.collection.objects.link(o);scene.camera=o;cam.lens=35;cam.clip_end=200;o.location=(4,-5,2.2);o.rotation_euler=(Vector((0,0,.1))-o.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
    scene.render.filepath=str(ROOT/'gates/beach-scatter/optimized-source-1.png');bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'BeachStonePatch.blend'),use_scripts=False,load_ui=False)
    return dict(render=str(ROOT/'gates/beach-scatter/optimized-source-1.png'),reopened_dirty=bpy.data.is_dirty)
