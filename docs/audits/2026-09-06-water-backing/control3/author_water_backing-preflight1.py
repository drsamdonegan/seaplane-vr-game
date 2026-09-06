"""Blender MCP author/export of one deterministic plane derived from native UVs."""
from pathlib import Path
import hashlib
import json
import os
import traceback

ROOT=Path(__file__).resolve().parents[2]


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value): Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def require(value,message):
    if not value: raise RuntimeError(message)


def main():
    import bpy
    import numpy as np
    from mathutils import Matrix
    p=read(ROOT/'scripts/game/water_backing_grid.json')
    out=ROOT/p['source_directory']
    require(not out.exists(),'Retain earlier candidate source; no overwrite')
    out.mkdir(parents=True)
    report={'schema':'water-backing-grid-blender-v1','result':'FAIL','pid':os.getpid(),
            'profile_sha256':sha(ROOT/'scripts/game/water_backing_grid.json'),'script_sha256':sha(__file__)}
    try:
        require(not bpy.data.filepath and not bpy.data.is_dirty and sorted(o.name for o in bpy.data.objects)==['Camera','Cube','Light'],
                'Inspected clean dedicated default scene required')
        original=read(ROOT/'gates/mcp/p3-water-grid-preflight-1/result.json')
        require(original['result']=='PREFLIGHT_VERIFIED','Native original plane preflight required')
        g=original['original_geometry'];v=np.asarray(g['vertices']);uv=np.asarray(g['uvs'])
        affine=np.linalg.lstsq(np.column_stack((v[:,0],v[:,1],np.ones(len(v)))),uv,rcond=None)[0]
        require(np.max(np.abs(np.column_stack((v[:,0],v[:,1],np.ones(len(v))))@affine-uv))<1e-6,'Original UVs must be affine')
        side=p['side_metres'];n=p['subdivisions']
        vertices=[((i/n-.5)*side,(j/n-.5)*side,0) for j in range(n+1) for i in range(n+1)]
        faces=[]
        for j in range(n):
            for i in range(n):
                a=j*(n+1)+i;b=a+1;c=a+n+2;d=a+n+1
                faces.extend(((a,b,c),(a,c,d)))
        ue=np.asarray(vertices)*[100,-100,100]
        expected_uv=np.column_stack((ue[:,0],ue[:,1],np.ones(len(ue))))@affine
        bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
        mesh=bpy.data.meshes.new(p['name']);mesh.from_pydata(vertices,[],faces);mesh.update()
        obj=bpy.data.objects.new(p['name'],mesh);bpy.context.scene.collection.objects.link(obj)
        mat=bpy.data.materials.new('MI_DeepOcean');mesh.materials.append(mat)
        layer=mesh.uv_layers.new(name='UVMap')
        for loop in mesh.loops:
            value=expected_uv[loop.vertex_index];layer.data[loop.index].uv=(float(value[0]),float(1-value[1]))
        for polygon in mesh.polygons: polygon.use_smooth=False
        obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
        require(len(mesh.vertices)==(n+1)**2 and len(mesh.polygons)==2*n*n,'Authoring counts differ')
        require(all(poly.normal.z>.999 for poly in mesh.polygons),'Source face winding is not up')
        blend=out/(p['name']+'.blend');fbx=out/(p['name']+'.fbx')
        require('FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend)),'Source blend save failed')
        write(out/'expected.json',{'vertices_unreal_cm':ue.tolist(),'uvs_unreal':expected_uv.tolist(),'triangles':faces,
                                  'native_original_uv_affine':affine.tolist(),'source_blender_normals':[0,0,1]})
        for vertex in mesh.vertices: vertex.co*=100
        obj.matrix_world=Matrix.Identity(4);bpy.context.scene.unit_settings.scale_length=.01
        require('FINISHED' in bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},
            global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,
            mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',
            use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False),'FBX export failed')
        require(fbx.stat().st_size>1000,'FBX output is empty')
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        obj=bpy.data.objects[p['name']]
        require(not bpy.data.is_dirty and len(bpy.data.objects)==1 and abs(obj.dimensions.x-side)<1e-6 and abs(obj.dimensions.y-side)<1e-6,
                'Saved metre source did not reopen unchanged')
        report.update(result='BLENDER_EXPORTED',source_vertices=len(vertices),triangles=len(faces),native_original_uv_affine=affine.tolist(),
                      files={f.relative_to(ROOT).as_posix():sha(f) for f in (blend,fbx,out/'expected.json')},
                      source_reopened_clean=True,source_units='metres',export_units='centimetres',native_correspondence='PENDING')
    except Exception as error: report.update(error=str(error),traceback=traceback.format_exc())
    write(out/'manifest.json',report)
    require(report['result']=='BLENDER_EXPORTED',report.get('error','Blender asset creation failed'))
    return report
