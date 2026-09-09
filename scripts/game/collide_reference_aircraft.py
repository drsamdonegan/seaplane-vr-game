"""Blender MCP: matching convex contacts, retaining the proven inner cockpit shell."""
from pathlib import Path
import json, hashlib, math
import bpy, bmesh
import numpy as np

ROOT=Path(__file__).resolve().parents[2];P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text());OUT=ROOT/P['output']

def main():
    source=OUT/'ReferenceFloatplane-finished.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    name='SM_Reference_Traversal';assert not bpy.data.objects.get(name)
    hulls=[]
    def convex(points,role):
        points=np.array(points,dtype=float)
        if len(points)>64:
            # Support sampling in normalized bounds caps contact cost; visual meshes
            # and the exact closed buoyancy boundary are unaffected.
            normalized=(points-points.mean(0))/np.maximum(np.ptp(points,axis=0),.01)
            directions=[(math.cos(p)*math.cos(a),math.cos(p)*math.sin(a),math.sin(p)) for p in np.radians([-60,-30,0,30,60]) for a in np.arange(8)*math.tau/8]+[(0,0,1),(0,0,-1)]
            ids=sorted(set(int(np.argmax(normalized@d)) for d in directions));points=points[ids]
        bm=bmesh.new()
        for v in points:bm.verts.new(v)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);res=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
        unused=list({g for g in res['geom_interior']+res['geom_unused'] if isinstance(g,bmesh.types.BMVert) and g.is_valid})
        if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
        bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));mesh=bpy.data.meshes.new('UCX_'+name+'_'+str(len(hulls)).zfill(2));bm.to_mesh(mesh);bm.free();mesh.update()
        assert len(mesh.vertices)<=64, 'Bound each convex contact to 64 vertices'
        ob=bpy.data.objects.new(mesh.name,mesh);bpy.context.scene.collection.objects.link(ob);ob['collision_role']=role;hulls.append(ob)
    def world_vertices(part):
        o=bpy.data.objects['SM_Reference_'+part];return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
    bpy.context.view_layer.update()
    for part in ['FloatL','FloatR']:
        row=next(r for r in json.loads((OUT/'buoyancy.json').read_text()) if r['part']==part);v=np.array(row['vertices_cm']);ring=len(v)//len(P['float_stations'])
        for i in range(len(P['float_stations'])-1):convex(v[i*ring:(i+2)*ring],part+' strip '+str(i))
    v=world_vertices('Hull')
    for low,high in [(-416,-250),(-250,-100),(-100,35),(206,278),(278,318)]:
        points=v[(v[:,0]>=low)&(v[:,0]<=high)];convex(points,'fuselage outside cockpit')
    for side in [-1,1]:
        v=np.concatenate([world_vertices(part) for part in ['Wing','AileronL','AileronR']]);convex(v[v[:,1]*side>55],'low wing')
    for part in ['Fin','Rudder','Stabiliser','Elevator','Nacelle','FloatStrutL','FloatStrutR','WindscreenGlass']:convex(world_vertices(part),part)
    # These three existing UCX components are already stored in the body frame.
    # Keep their vertices exactly: no new volume may occupy the working hand space.
    old=ROOT.parent/'seaplane-vr-game/artifacts/aircraft/fittings-v1/S21_Fittings.blend';oldsha=hashlib.sha256(old.read_bytes()).hexdigest();names=['UCX_SM_S21_CockpitTraversal_'+str(i) for i in [10,11,12]]
    with bpy.data.libraries.load(str(old),link=False) as (available,dest):
        assert all(n in available.objects for n in names);dest.objects=names
    preserved=[]
    for ob in dest.objects:
        points=[list(v.co) for v in ob.data.vertices];preserved.append(dict(source=ob.name,vertices_cm=points));convex(points,'unchanged cockpit '+ob.name);bpy.data.objects.remove(ob,do_unlink=True)
    vertices=[];faces=[]
    for ob in hulls:
        start=len(vertices);vertices.extend([list(v.co) for v in ob.data.vertices]);faces.extend([[start+i for i in f.vertices] for f in ob.data.polygons])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);owner=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(owner)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [owner]+hulls:ob.select_set(True)
    bpy.context.view_layer.objects.active=owner
    file=OUT/(name+'.fbx');bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    report=dict(name=name,convex_count=len(hulls),source_cockpit_sha256=oldsha,preserved=preserved,hulls=[dict(name=o.name,role=o['collision_role'],vertices_unreal_cm=[[v.co.x,-v.co.y,v.co.z] for v in o.data.vertices]) for o in hulls],owner_triangles=len(faces),file_sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    (OUT/'collision.json').write_text(json.dumps(report,indent=2)+'\n')
    for ob in [owner]+hulls:ob.hide_render=True;ob.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane-contact.blend'));return dict(result='CONTACT_EXPORTED',convex_count=len(hulls),triangles=len(faces))
