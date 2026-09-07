"""Blender MCP: fixed pier deck render derivatives within existing physical bounds."""
from pathlib import Path
import hashlib,json,math,random
import bpy,bmesh,numpy as np
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=json.loads((ROOT/'scripts/game/environment_pier_finish.json').read_text())
    assert not bpy.data.filepath and set(bpy.data.objects.keys())=={'Camera','Cube','Light'}
    out=ROOT/p['source_directory'];assert not out.exists();out.mkdir(parents=True)
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    wood=bpy.data.materials.new('PierWood');wood.diffuse_color=(.16,.10,.05,1)
    metal=bpy.data.materials.new('PierIron');metal.diffuse_color=(.035,.035,.03,1)
    rows=[];objects=[]
    for row in p['parts']:
        source=ROOT/p['navigation_source']/('persisted/'+row['original_mesh']+'.npz')
        old=np.load(source)['verts'];lo=old.min(0);hi=old.max(0)
        # The ramp top is an affine plane; neck and apron are horizontal.
        slope=(max(v[2] for v in old if abs(v[1]-hi[1])<1e-4)-max(v[2] for v in old if abs(v[1]-lo[1])<1e-4))/(hi[1]-lo[1])
        top=max(v[2] for v in old if abs(v[1]-lo[1])<1e-4)
        count=math.ceil((hi[1]-lo[1])/p['plank_pitch_m']);pitch=(hi[1]-lo[1])/count
        for lod in (0,1):
            verts=[];faces=[];roles=[]
            def box(a,b):
                n=len(verts);x,y,z=a;X,Y,Z=b
                verts.extend([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
                faces.extend([tuple(n+i for i in q) for q in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]]);roles.extend([0]*6)
            if lod==0:
                for i in range(count):
                    y=lo[1]+i*pitch;gap=p['gap_m']/2
                    box((lo[0],y+(gap if i else 0),top-.06),(hi[0],y+pitch-(gap if i<count-1 else 0),top))
                for x in [lo[0]+.14,hi[0]-.30]:box((x,lo[1],top-.18),(x+.16,hi[1],top-.06))
            else:box((lo[0],lo[1],top-.18),(hi[0],hi[1],top))
            name=row['name']+('_LOD1' if lod else '')
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
            if lod==0:
                bm=bmesh.new();bm.from_mesh(mesh)
                bmesh.ops.bevel(bm,geom=list(bm.edges),offset=p['bevel_m'],segments=1,affect='EDGES',clamp_overlap=True)
                bm.to_mesh(mesh);bm.free()
            # Small flush nail heads remain below the original top plane.
            verts=[tuple(v.co) for v in mesh.vertices];faces=[tuple(f.vertices) for f in mesh.polygons];roles=[0]*len(faces)
            if lod==0:
                for i in range(count):
                    y=lo[1]+(i+.5)*pitch
                    for x in [lo[0]+.18,hi[0]-.18]:
                        n=len(verts)
                        for j in range(8):
                            a=2*math.pi*j/8;verts.append((x+.005*math.cos(a),y+.005*math.sin(a),top-.00015))
                        faces.append(tuple(range(n,n+8)));roles.append(1)
            bpy.data.meshes.remove(mesh);mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(wood);mesh.materials.append(metal)
            uv=mesh.uv_layers.new(name='UVMap');colour=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
            for f,role in zip(mesh.polygons,roles):
                f.material_index=role
                i=max(0,min(count-1,int((f.center.y-lo[1])/pitch)));rng=random.Random(1701+i)
                value=rng.uniform(.86,1.12);strip=(i*3)%5
                for loop in f.loop_indices:
                    v=mesh.vertices[mesh.loops[loop].vertex_index].co
                    if lod==1 and abs(f.normal.z)>.5:
                        u=(v.y-lo[1])/1.5;w=(v.x-lo[0])/1.5
                    elif abs(f.normal.z)>.5:
                        u=(strip+.07+.86*max(0,min(1,(v.y-lo[1]-i*pitch)/pitch)))/5
                        w=(v.x-lo[0])/1.5+(i*.372)%1
                    else:u=(v.z-top)/1.5;w=(v.x+v.y)/1.5
                    uv.data[loop].uv=(u,w);colour.data[loop].color=(value,value,value,1)
            for v in mesh.vertices:v.co.z+=slope*(v.co.y-lo[1])
            mesh.update()
            bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
            mesh.update();mesh.calc_loop_triangles()
            obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj);objects.append(obj)
            xyz=np.asarray([tuple(v.co) for v in mesh.vertices]);native=xyz*[100,-100,100]
            assert np.all(xyz.min(0)>=lo-.0001) and np.all(xyz.max(0)<=hi+.0001)
            # Every top/edge/fastener remains below the actual ramp/deck plane.
            assert np.max(xyz[:,2]-(top+slope*(xyz[:,1]-lo[1])))<.0001
            rows.append({'name':name,'part':row['name'],'lod':lod,'planks':count if not lod else 0,'triangles':len(mesh.loop_triangles),'bounds_unreal_cm':[native.min(0).tolist(),native.max(0).tolist()],'source_npz_sha256':sha(source)})
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'PierFinish.blend'))
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        for v in obj.data.vertices:v.co*=100
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:v.co*=.01
    report={'result':'BLENDER_PIER_FINISH_SAVED','assets':rows,'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()},'physical_surfaces_changed':False}
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(out/'PierFinish.blend'),use_scripts=False)
    return report
