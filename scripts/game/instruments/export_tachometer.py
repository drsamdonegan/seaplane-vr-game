"""Export only the new tachometer Panel and Needle_RPM through Blender MCP, at local cm."""
import hashlib
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[3]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    export_pass='1'
    folder=ROOT/'artifacts/aircraft/tachometer-v1/cycle-1'
    candidate=json.loads((folder/'candidate.json').read_text())
    source=ROOT/candidate['blend'];assert sha(source)==candidate['blend_sha256']
    assert set(candidate['parts']) == {'Panel','Needle_RPM'}
    assert candidate['blend_sha256']=='491bf41248f47881e28204bd1d48a7e4e1b2488daaa5095de7333ddcf749fe1e'
    export=folder/('exports-'+export_pass);export.mkdir(exist_ok=False)
    rows=[]
    for name,part in candidate['parts'].items():
        bpy.ops.wm.open_mainfile(filepath=str(source))
        original=bpy.data.objects[name];original.data.calc_loop_triangles()
        vertices=np.array([list(v.co) for v in original.data.vertices],dtype=np.float64)
        faces=np.array([list(t.vertices) for t in original.data.loop_triangles],dtype=np.int32)
        normals=np.array([list(original.data.corner_normals[i].vector) for t in original.data.loop_triangles for i in t.loops])
        roles=np.array([original.data.polygons[t.polygon_index].material_index for t in original.data.loop_triangles],dtype=np.int32)
        slots=list(original.data.materials)
        original.name=name+'_SOURCE'
        if bpy.data.meshes.get(name): bpy.data.meshes[name].name=name+'_SOURCE_MESH'
        scene=bpy.data.scenes.new('InstrumentExport');scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01
        bpy.context.window.scene=scene
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices.tolist(),[],faces.tolist())
        for material in slots: mesh.materials.append(material)
        for i,face in enumerate(mesh.polygons): face.material_index=int(roles[i]);face.use_smooth=False
        mesh.normals_split_custom_set(normals.tolist());mesh.update()
        # Explicit metric face UVs produce a valid tangent basis for every
        # nondegenerate face. Overlap is intentional: these flat PBR role materials
        # have no texture atlas; this is not a unique lightmap/paint atlas.
        uv=mesh.uv_layers.new(name='MetricFaceUV')
        for face in mesh.polygons:
            n=face.normal.normalized()
            ref=Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0))
            tangent=ref.cross(n).normalized();bitangent=n.cross(tangent).normalized()
            for loop_id in face.loop_indices:
                vertex=mesh.vertices[mesh.loops[loop_id].vertex_index].co
                uv.data[loop_id].uv=(vertex.dot(tangent)*.1,vertex.dot(bitangent)*.1)
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);obj.matrix_world=Matrix.Identity(4)
        obj.select_set(True);bpy.context.view_layer.objects.active=obj
        fbx=export/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,
            apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,
            add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,
            path_mode='STRIP',embed_textures=False)
        expected=export/(name+'-expected.npz')
        np.savez_compressed(expected,vertices_cm=vertices,triangles=faces,corner_normals=normals,material_indices=roles,
                            uv0=np.array([list(v.uv) for v in uv.data]))
        ue_vertices=vertices*np.array([1,-1,1])
        rows.append(dict(part,name=name,file=str(fbx.relative_to(ROOT)),sha256=sha(fbx),
            expected_arrays=str(expected.relative_to(ROOT)),expected_arrays_sha256=sha(expected),
            triangles=len(faces),material_slots=[m.name for m in slots],used_sections=len(set(roles.tolist())),
            bounds_unreal_cm=[ue_vertices.min(axis=0).tolist(),ue_vertices.max(axis=0).tolist()],
            geometry_space='part-local cm; X forward; Blender Y reflected exactly once by Unreal FBX import',
            collision='None',lods=1,uv_channels=1,uv_contract='Metric face projection,10cm/tile; overlaps intentional, no baked atlas'))
    bpy.ops.wm.open_mainfile(filepath=str(source))
    assert sha(source)==candidate['blend_sha256']
    report={'schema':1,'status':'EXPORTED_REOPENED_SOURCE_UNCHANGED','acceptance_eligible':False,
            'candidate_sha256':sha(folder/'candidate.json'),'blend_sha256':sha(source),
            'exporter_sha256':sha(__file__),'exports':rows}
    manifest=folder/('exports-'+export_pass+'.json')
    manifest.write_text(json.dumps(report,indent=2)+'\n')
    return {'status':report['status'],'triangles':sum(r['triangles'] for r in rows),'meshes':len(rows),
            'manifest':str(manifest),'sha256':sha(manifest)}
