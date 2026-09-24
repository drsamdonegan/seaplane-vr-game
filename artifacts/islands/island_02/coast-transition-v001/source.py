"""Inspect and author a connected submerged outer shelf through official Blender MCP."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
P=H.with_name('shoreline-form-v001')
SOURCE=P/'DriftwoodCove_ShorelineForm01.blend'
EXPECTED='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def inspect():
    assert sha(SOURCE)==EXPECTED
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data
    assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
    v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);f=f.reshape(-1,3)
    d=np.load(P/'native-expectations.npz')
    assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles'])
    bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());rows=[]
    for i in range(720):
        angle=i*2*np.pi/720;dx,dy=np.cos(angle),np.sin(angle);hits=[]
        for z in [-1.6,-4,-6,-10,-20,-35]:
            co,n,idx,dist=bv.ray_cast(Vector((dx*230,-(168+dy*230),z)),Vector((-dx,dy,0)),230)
            hits.append(None if co is None else dict(x=co.x,y=-co.y,z=co.z,radius=230-dist,normal=list(n)))
        rows.append(dict(angle=float(angle),hits=hits))
    write('coast-profiles.json',rows)
    bpy._aaa70_coast=dict(object=o,bvh=bv,rows=rows)
    r=dict(result='COAST_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=EXPECTED,vertices=len(v),triangles=len(f),native_export_exact=True,materials=[m.name for m in o.data.materials],angles=720,depths=[-1.6,-4,-6,-10,-20,-35],missing_by_depth=[sum(row['hits'][j] is None for row in rows) for j in range(6)],clean=not bpy.data.is_dirty)
    write('source-inspection.json',r);return r
def close():
    assert not bpy.data.is_dirty
    r=dict(result='COAST_SOURCE_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('source-closed.json',r)
    from bl_ext.user_default.mcp import mcp_to_blender_server
    mcp_to_blender_server.stop();return r

def author():
    state=bpy._aaa70_coast;assert not bpy.data.is_dirty and sha(SOURCE)==EXPECTED
    target=H/'DriftwoodCove_CoastShelf02.blend';assert not target.exists()
    bv=state['bvh'];rows=state['rows'];n=len(rows);steps=64
    angles=np.array([r['angle'] for r in rows]);radius=np.array([r['hits'][0]['radius'] if r['hits'][0] else np.nan for r in rows])
    valid=np.isfinite(radius);radius=np.interp(angles,angles[valid],radius[valid],period=2*np.pi)
    points=[];contacts=[]
    for i,a in enumerate(angles):
        dx,dy=np.cos(a),np.sin(a)
        distance=abs((a-1.5*np.pi+np.pi)%(2*np.pi)-np.pi)
        t=np.clip((distance-.22)/.22,0,1);strength=t*t*(3-2*t)
        start_z=-46+44.4*strength
        co,normal,idx,dist=bv.ray_cast(Vector((dx*230,-(168+dy*230),start_z)),Vector((-dx,dy,0)),230)
        anchor=(230-dist if co is not None else radius[i])-2
        width=38+10*np.sin(a*3+.6)+6*np.sin(a*7-1.1)+3*np.cos(a*13)
        contacts.append(dict(angle=float(a),strength=float(strength),wall_radius=230-dist if co is not None else None,inner_radius=float(anchor),height=float(start_z)))
        for j in range(steps+1):
            u=j/steps;r=anchor+width*u
            x=dx*r;y=168+dy*r
            # Continuous shallow limestone benches, with uneven fractured ledges.
            # First 30% remains within clear water; steeper outer slope terminates at46m.
            shallow=-1.6-2.8*(u/.30)**1.2
            outer=-4.4-41.6*((max(u-.30,0)/.70)**1.15)
            base=shallow if u<=.30 else outer
            edge=np.clip(u/.06,0,1)*np.clip((1-u)/.06,0,1)
            phase=x*.32+y*.18+.42*np.sin(x*.081-y*.14)
            bedding=.28*np.sin(phase)+.13*np.sin(phase*2.9)
            fracture=.29*np.sin(x*.67-y*.39)*np.cos(y*.41+x*.23)
            relief=(bedding+fracture)*edge*min(u/.12,1)
            z=-46+(base+46+relief)*strength
            points.append((x,-y,z))
    points=np.asarray(points,np.float32);faces=[]
    for i in range(n):
        for j in range(steps):
            a=i*(steps+1)+j;b=((i+1)%n)*(steps+1)+j;c=a+1;d=b+1
            faces.extend([(a,b,c),(c,b,d)])
    faces=np.asarray(faces,np.int32)
    # Blender XY reverses local Y: keep upward-facing surface winding.
    normals=np.cross(points[faces[:,1]]-points[faces[:,0]],points[faces[:,2]]-points[faces[:,0]])
    if np.median(normals[:,2])<0:faces=faces[:,[0,2,1]]
    assert points[:,2].max()<=-1.5 and np.all(points[steps::steps+1,2]==-46)
    assert all(c['wall_radius'] is not None for c in contacts if c['strength']>0)
    # The new shelf may never rise into the open entrance / centre taxi corridor.
    corridor=(abs(points[:,0])<24)&(-points[:,1]<105)
    assert points[corridor,2].max()<-12,float(points[corridor,2].max())
    material=state['object'].data.materials[0];scene=bpy.data.scenes.new('CoastShelf02')
    name='SM_Island02_CoastShelf02';mesh=bpy.data.meshes.new(name);mesh.from_pydata(points.tolist(),[],faces.tolist());mesh.materials.append(material);mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    for poly in mesh.polygons:poly.use_smooth=True
    uv=mesh.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',(points[faces.reshape(-1),:2]/8).astype(np.float32).ravel())
    bpy.context.window.scene=scene
    for old in list(bpy.data.scenes):
        if old!=scene:bpy.data.scenes.remove(old)
    for old in list(bpy.data.objects):
        if old!=obj:bpy.data.objects.remove(old,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    obj=bpy.data.objects[name];m=obj.data
    vv=np.array([p.co[:] for p in m.vertices],np.float32);ff=np.array([p.vertices[:] for p in m.polygons],np.int32)
    nn=np.array([q.vector[:] for q in m.corner_normals],np.float32).reshape(-1,3,3);uu=np.array([q.uv[:] for q in m.uv_layers.active.data],np.float32).reshape(-1,3,2)
    np.savez_compressed(H/'native-expectations.npz',vertices_cm=vv*np.array([100,-100,100],np.float32),triangles=ff,normals=nn*np.array([1,-1,1],np.float32),corner_uv=uu,material_indices=np.zeros(len(ff),np.int32))
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    fbx=H/(name+'.fbx');assert not fbx.exists()
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    write('contact-proof.json',dict(contacts=contacts,underlap_m=2,entrance_maximum_height_m=float(points[corridor,2].max()),outer_edge_height_m=-46,scope='720 radial source wall contacts; not full triangle volume or gameplay collision proof.'))
    r=dict(result='COAST_SHELF_SOURCE_SAVED_REOPENED_EXPORTED',pid=os.getpid(),source=str(target),source_sha256=sha(target),fbx=str(fbx),fbx_sha256=sha(fbx),expectations_sha256=sha(H/'native-expectations.npz'),vertices=len(vv),triangles=len(ff),bounds_cm=[(vv*np.array([100,-100,100])).min(0).tolist(),(vv*np.array([100,-100,100])).max(0).tolist()],original_source_sha256=sha(SOURCE),clean=not bpy.data.is_dirty,native_accepted=False)
    write('source-manifest.json',r);return r
