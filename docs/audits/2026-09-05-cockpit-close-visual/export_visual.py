"""Export five visual replacements through Blender MCP. Never exports collision or anchors."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np
from mathutils import Matrix

HERE=Path(__file__).resolve().parent
NAMES=('Stick','Throttle','Panel','CockpitWell','Seat')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')

def main(cycle='3'):
    out=HERE/('cycle-'+cycle);p=json.loads((out/'candidate.json').read_text());source=out/p['blend']
    assert sha(source)==p['blend_sha256'];folder=out/'exports';folder.mkdir(exist_ok=False);rows=[]
    for name in NAMES:
        bpy.ops.wm.open_mainfile(filepath=str(source));original=bpy.data.objects[name];original.data.calc_loop_triangles()
        vertices=np.array([list(v.co) for v in original.data.vertices],dtype=np.float64)
        faces=np.array([list(t.vertices) for t in original.data.loop_triangles],dtype=np.int32)
        normal=np.array([list(original.data.corner_normals[i].vector) for t in original.data.loop_triangles for i in t.loops],dtype=np.float64)
        material=np.array([original.data.polygons[t.polygon_index].material_index for t in original.data.loop_triangles],dtype=np.int32)
        smooth=np.array([original.data.polygons[t.polygon_index].use_smooth for t in original.data.loop_triangles],dtype=np.uint8)
        slots=list(original.data.materials);origin=list(original.matrix_world.translation)
        original.name=name+'_SOURCE'
        if bpy.data.meshes.get(name):bpy.data.meshes[name].name=name+'_ORIGINAL_UNUSED'
        scene=bpy.data.scenes.new('CloseCockpitExport');scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01;bpy.context.window.scene=scene
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices.tolist(),[],faces.tolist());mesh.update()
        for m in slots:mesh.materials.append(m)
        for i,f in enumerate(mesh.polygons):f.material_index=int(material[i]);f.use_smooth=bool(smooth[i])
        mesh.normals_split_custom_set(normal.tolist());mesh.update()
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);obj.matrix_world=Matrix.Identity(4)
        obj.select_set(True);bpy.context.view_layer.objects.active=obj;assert obj.name==name and mesh.name==name
        path=folder/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,
            apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,
            add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,
            path_mode='STRIP',embed_textures=False)
        record=folder/(name+'-expected.npz');np.savez_compressed(record,vertices_cm=vertices,triangles=faces,
            corner_normals=np.array([list(n.vector) for n in mesh.corner_normals],dtype=np.float64),material_indices=material,smooth=smooth)
        rows.append({'part':name,'file':'exports/'+path.name,'sha256':sha(path),'bytes':path.stat().st_size,
            'expected_arrays':'exports/'+record.name,'expected_arrays_sha256':sha(record),
            'model_geometry':name,'model_transform':'identity','geometry_space':'part-local centimetres, X forward Y left Z up',
            'source_root_origin_cm':origin,'unreal_root_origin_cm':[origin[0],-origin[1],origin[2]],
            'unreal_hull_origin_cm':[origin[0],-origin[1],origin[2]-15.000000953674316],
            'triangles':len(faces),'vertices':len(vertices),'material_slots':[m.name for m in slots],
            'used_material_sections':len(set(material.tolist())),'lod_count':1,'uv_channels':0,'collision':None})
    bpy.ops.wm.open_mainfile(filepath=str(source));assert sha(source)==p['blend_sha256']
    report={'schema':1,'status':'EXPORTED_REOPENED_VISUAL_SOURCE_UNCHANGED','acceptance_eligible':False,
        'candidate_json_sha256':sha(out/'candidate.json'),'source_blend_sha256':sha(source),'exporter_sha256':sha(__file__),
        'exports':rows,'material_values_source':'../source-versions/cycle-'+cycle+'-visual.json',
        'import_contract':['Separate derivative mesh packages; do not overwrite recovered or boarding baseline packages',
            'Import one exact part with identity importer transforms, bake_meshes=False/bake_pivot_meshes=False when configured per destination; verify canonical name and part-local cm bounds',
            'Use the existing part component transform: root-origin or Hull-relative-origin fields above explicitly name the frame',
            'Throttle already has left source Y+45cm / Unreal Y-45cm; never apply a second handedness offset',
            'All five replacements are noncolliding visuals; collision generation must be disabled',
            'Bind materials by the exact slot name and read used section count; reject unknown names',
            'Saved source has procedural Blender PBR materials; recreate named base color/metallic/roughness/variation in Unreal MCP, never claim FBX graph fidelity',
            'No lower LOD, UV, texture bake, runtime draw-call or stereo performance proof in this visual-source candidate']}
    write(out/'exports.json',report);return {'status':report['status'],'source_blend_sha256':sha(source),'exports':[{k:r[k] for k in ('part','file','sha256','triangles','used_material_sections')} for r in rows]}
