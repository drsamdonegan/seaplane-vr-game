"""Blender MCP: separate jointed limestone faces fitted to the accepted cliff source."""
from pathlib import Path
import hashlib, json, math
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def h(a,b=0): return (math.sin(a*127.1+b*311.7+19.3)*43758.5453)%1

def main():
    assert not bpy.data.filepath and not bpy.data.is_dirty, 'Inspected clean dedicated Blender scene required'
    p=json.loads((ROOT/'scripts/game/environment_cliff_finish.json').read_text())
    source=ROOT/p['source_blend'];source_hash=sha(source)
    out=ROOT/p['source_directory'];assert not out.exists() or not any(out.iterdir()),'Preserve earlier source candidate';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    with bpy.data.libraries.load(str(source),link=False) as (a,b):
        assert set(p['source_objects'])<=set(a.objects)
        b.objects=list(p['source_objects'])
    originals=[];verts=[];faces=[];owners=[];source_facts={}
    for obj in b.objects:
        bpy.context.scene.collection.objects.link(obj);originals.append(obj)
        base=len(verts);verts.extend(tuple(obj.matrix_world@v.co) for v in obj.data.vertices)
        obj.data.calc_loop_triangles()
        faces.extend(tuple(base+i for i in t.vertices) for t in obj.data.loop_triangles)
        owners.extend([obj.name]*len(obj.data.loop_triangles))
        source_facts[obj.name]={'vertices':len(obj.data.vertices),'triangles':len(obj.data.loop_triangles),
                               'matrix':[list(row) for row in obj.matrix_world]}
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    origin=Vector((*p['ray_origin_blender_xy_m'],0))
    buffers={name:{'vertices':[],'faces':[],'colours':[],'blocks':0} for name in p['source_objects']}
    def ray(theta,z):
        direction=Vector((math.cos(theta),math.sin(theta),0))
        hit,normal,idx,dist=tree.ray_cast(Vector((origin.x,origin.y,z)),direction,p['max_ray_distance_m'])
        if hit is None or dist<45: return None
        return float(dist),owners[idx]
    z=p['min_height_m'];course=0;accepted=0;rejected=0
    while z<p['max_height_m']:
        height=p['course_height_range_m'][0]+h(course,3)*(p['course_height_range_m'][1]-p['course_height_range_m'][0])
        ztop=min(z+height,p['max_height_m'])
        theta=h(course,7)*.07;idx=0
        while theta<math.tau:
            sample=ray(theta,(z+ztop)*.5)
            width=p['block_width_range_m'][0]+h(course,idx+21)*(p['block_width_range_m'][1]-p['block_width_range_m'][0])
            radius=sample[0] if sample else 190
            step=width/radius
            if sample:
                left=theta+p['joint_gap_m']/(2*radius);right=theta+step-p['joint_gap_m']/(2*radius)
                low=z+p['joint_gap_m']*.5;high=ztop-p['joint_gap_m']*.5
                samples=[ray(t,zz) for t,zz in [(left,low),(right,low),(right,high),(left,high)]]
                if all(v and v[1]==sample[1] for v in samples) and max(v[0] for v in samples)-min(v[0] for v in samples)<p['max_radial_slope_change_m']:
                    rs=[v[0] for v in samples];relief=p['relief_range_m'][0]+h(course+idx,43)*(p['relief_range_m'][1]-p['relief_range_m'][0])
                    bundle=p['min_height_m']+math.floor((z-p['min_height_m'])/p['bundle_height_m'])*p['bundle_height_m']
                    bundle_rays=[ray(theta+step*.5,bundle+p['bundle_height_m']*t) for t in [.1,.5,.9]]
                    nearest=min(rs+[v[0] for v in bundle_rays if v and v[1]==sample[1]])
                    bx=min(.14,p['edge_cut_m']/width);by=min(.16,p['edge_cut_m']/height)
                    ring=[(bx,0),(1-bx,0),(1,by),(1,1-by),(1-bx,1),(bx,1),(0,1-by),(0,by)]
                    buf=buffers[sample[1]];start=len(buf['vertices'])
                    for layer in range(3):
                        for u,v in ring:
                            # A chipped perimeter joins the front face to a closed embedded back.
                            uu=bx+(1-2*bx)*u if layer==0 else u
                            vv=by+(1-2*by)*v if layer==0 else v
                            t=left+(right-left)*uu;zz=low+(high-low)*vv
                            rr=(1-u)*(1-v)*rs[0]+u*(1-v)*rs[1]+u*v*rs[2]+(1-u)*v*rs[3]
                            front=max(rr-p['max_projection_m'],nearest+(rr-nearest)*p['profile_compression']-relief)
                            rr=front if layer==0 else front+p['edge_cut_m'] if layer==1 else rr+p['back_embed_m']
                            buf['vertices'].append((origin.x+math.cos(t)*rr,origin.y+math.sin(t)*rr,zz))
                    local=[tuple(reversed(range(8))),tuple(range(16,24))]
                    for layer in range(2):
                        for j in range(8):
                            k=(j+1)%8;a=8*layer
                            local.append((a+j,a+k,a+8+k,a+8+j))
                    shade=.76+h(course,idx+61)*.30
                    buf['faces'].extend(tuple(start+i for i in face) for face in local)
                    buf['colours'].extend([(shade,shade*(.97+h(course,idx+83)*.05),shade*.94,1)]*24)
                    buf['blocks']+=1;accepted+=1
                else: rejected+=1
            theta+=step;idx+=1
        z=ztop;course+=1
    assert accepted>500, 'Insufficient wall coverage'
    for obj in originals: bpy.data.objects.remove(obj,do_unlink=True)
    material=bpy.data.materials.new('MAT_Limestone_Finish');material.diffuse_color=(.55,.51,.42,1)
    objects=[];manifest=[];total_triangles=0
    for source_name,buf in buffers.items():
        name=source_name.replace('SM_NAV_','SM_Finish_');mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(buf['vertices'],[],buf['faces']);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        mesh.materials.append(material);obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj);objects.append(obj)
        uv=mesh.uv_layers.new(name='UVMap')
        for poly in mesh.polygons:
            poly.use_smooth=False
            normal=poly.normal;axis=max(range(3),key=lambda i:abs(normal[i]));axes=[i for i in range(3) if i!=axis]
            for li in poly.loop_indices:
                v=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/5,v[axes[1]]/5)
        colours=mesh.color_attributes.new(name='RockTint',type='FLOAT_COLOR',domain='POINT')
        for i,value in enumerate(buf['colours']): colours.data[i].color=value
        mesh.calc_loop_triangles();total_triangles+=len(mesh.loop_triangles)
        xyz=np.asarray([tuple(v.co) for v in mesh.vertices]);ue=xyz*[100,-100,100]
        np.savez_compressed(out/(name+'.npz'),vertices_unreal_cm=ue,
                            triangles=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32))
        manifest.append({'name':name,'source':source_name,'blocks':buf['blocks'],'vertices':len(mesh.vertices),
                         'triangles':len(mesh.loop_triangles),'bounds_unreal_cm':[ue.min(0).tolist(),ue.max(0).tolist()]})
    assert total_triangles<=p['max_total_triangles'], 'Geometry budget exceeded'
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    blend=out/'CliffLimestone.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        for v in obj.data.vertices:v.co*=100
        obj.matrix_world=Matrix.Identity(4);bpy.context.scene.unit_settings.scale_length=.01
        fbx=out/(obj.name+'.fbx')
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},
            global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,
            mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',
            use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:v.co/=100
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    assert not bpy.data.is_dirty and sha(source)==source_hash
    report={'result':'BLENDER_CLIFF_FACES_SAVED','parameters':p,'source_sha256':source_hash,'source_facts':source_facts,
            'recipe_sha256':sha(__file__),'profile_sha256':sha(ROOT/'scripts/game/environment_cliff_finish.json'),
            'assets':manifest,'total_blocks':accepted,'rejected_spans':rejected,'total_triangles':total_triangles,
            'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()},'source_preserved':True,
            'native_collision_and_clearance':'PENDING','visual_review':'PENDING'}
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
