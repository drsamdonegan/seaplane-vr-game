"""Blender MCP: fit licensed scanned rock faces to the existing lagoon landform."""
from pathlib import Path
import hashlib, json, math
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def h(i,j=0):return (math.sin(i*127.1+j*311.7+17.3)*43758.5453)%1

def main():
    p=json.loads((ROOT/'scripts/game/environment_scanned_cliffs.json').read_text(encoding='utf-8'))
    out=ROOT/p['source_directory'];assert not out.exists(),'Preserve prior candidate';out.mkdir(parents=True)
    # Only the inspected dedicated scene may be authored.
    expected={'Camera','Cube','Light'}|{'mountainside_LOD'+str(i) for i in range(4)}|{
        'SM_NAV_InteriorCliff_01','SM_NAV_InteriorCliff_02_A','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04'}
    assert not bpy.data.filepath and {o.name for o in bpy.data.objects}==expected
    hashes={k:sha(ROOT/p[k]) for k in ['source_blend','navigation_blend']}
    scan=bpy.data.objects[p['source_lod']];scan.data.calc_loop_triangles()
    xyz=np.asarray([tuple(v.co) for v in scan.data.vertices]);lo=xyz.min(0);hi=xyz.max(0)
    originals=[o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_')]
    verts=[];faces=[]
    for obj in originals:
        base=len(verts);verts.extend(obj.matrix_world@v.co for v in obj.data.vertices);obj.data.calc_loop_triangles()
        faces.extend(tuple(base+i for i in t.vertices) for t in obj.data.loop_triangles)
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    def radius(angle,z):
        hit,n,idx,d=tree.ray_cast(Vector((0,80,z)),Vector((math.cos(angle),math.sin(angle),0)),400)
        return d if hit is not None else None
    made=[];placements=[]
    for row,angles in enumerate([p['lower_angles_deg'],p['upper_angles_deg']]):
        for index,degree in enumerate(angles):
            i=index+row*31;theta=math.radians(degree);zbase=p['lower_z_m'] if row==0 else p['upper_z_m']
            width=p['width_range_m'][0]+h(i,1)*(p['width_range_m'][1]-p['width_range_m'][0])
            height=p['height_range_m'][0]+h(i,2)*(p['height_range_m'][1]-p['height_range_m'][0])
            rbase=radius(theta,zbase+3)
            if rbase is None:continue
            mesh=scan.data.copy();obj=bpy.data.objects.new('ScanPatch_'+str(row)+'_'+str(index),mesh)
            bpy.context.scene.collection.objects.link(obj)
            outside=0
            for vertex,co in zip(mesh.vertices,xyz):
                x=(co[0]-(lo[0]+hi[0])*.5)/(hi[0]-lo[0])*width
                angle=theta+x/rbase
                z=zbase+(co[2]-lo[2])/(hi[2]-lo[2])*height
                r=radius(angle,z)
                if r is None:
                    # Tuck the scan edge into the last real face below the ridge.
                    outside+=1
                    for dz in [1,2,4,8,12,16,24]:
                        r=radius(angle,max(zbase,z-dz))
                        if r is not None:z=max(zbase,z-dz);break
                if r is None:r=rbase
                r+=co[1]*p['depth_scale']-p['front_offset_m']
                vertex.co=(math.cos(angle)*r,80+math.sin(angle)*r,z)
            mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
            for face in mesh.polygons:face.use_smooth=True
            made.append(obj);placements.append({'name':obj.name,'angle_deg':degree,'row':row,'width_m':width,'height_m':height,'ridge_tucked_vertices':outside})
    # Three spatial chunks keep distance LODs useful and the scene easy to review.
    chunks=[[],[],[]]
    for obj,record in zip(made,placements):chunks[int(((record['angle_deg']+90)%360)/120)].append(obj)
    objects=[];assets=[]
    for index,group in enumerate(chunks):
        if not group:continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in group:o.select_set(True)
        bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join()
        obj=group[0];obj.name='SM_ScannedLagoon_'+str(index+1).zfill(2);objects.append(obj)
        obj.data.calc_loop_triangles();ue=np.asarray([tuple(v.co) for v in obj.data.vertices])*[100,-100,100]
        np.savez_compressed(out/(obj.name+'.npz'),vertices_unreal_cm=ue,triangles=np.asarray([tuple(t.vertices) for t in obj.data.loop_triangles],dtype=np.int32))
        assets.append({'name':obj.name,'triangles':len(obj.data.loop_triangles),'bounds_unreal_cm':[ue.min(0).tolist(),ue.max(0).tolist()]})
    assert sum(a['triangles'] for a in assets)<=p['max_total_triangles']
    for obj in list(bpy.data.objects):
        if obj not in objects:bpy.data.objects.remove(obj,do_unlink=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    blend=out/'ScannedLagoon.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        for v in obj.data.vertices:v.co*=100
        obj.matrix_world=Matrix.Identity(4);bpy.context.scene.unit_settings.scale_length=.01
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:v.co/=100
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
    assert not bpy.data.is_dirty and all(sha(ROOT/p[k])==v for k,v in hashes.items())
    report={'result':'BLENDER_SCANNED_CLIFFS_SAVED','assets':assets,'placements':placements,'parameters':p,'source_sha256':hashes,'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()},'AAA_accepted':False}
    (out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
