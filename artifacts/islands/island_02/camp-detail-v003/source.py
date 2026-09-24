"""Tent construction details; execute only through the official Blender MCP."""
from pathlib import Path
import bpy, json, hashlib, os, math, textwrap
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent; P=H.with_name('camp-geometry-v002')
SOURCE=P/'DriftwoodCove_CampGeometry04.blend'
SOURCE_SHA='9911413eb3744a5ba76d6837de73de7791c9594824007d34ef83d9631cc9aa01'
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def signature(o):
    m=o.data; uv=m.uv_layers.active
    data=dict(vertices=[list(v.co) for v in m.vertices],faces=[list(p.vertices) for p in m.polygons],materials=[m.name for m in m.materials],indices=[p.material_index for p in m.polygons],uv=[list(x.uv) for x in uv.data],smooth=[p.use_smooth for p in m.polygons],matrix=[list(r) for r in o.matrix_world])
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
def inspect():
    assert sha(SOURCE)==SOURCE_SHA
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    rows=[]
    for o in bpy.context.scene.objects:
        o.data.calc_loop_triangles()
        rows.append(dict(name=o.name,sha256=signature(o),vertices=len(o.data.vertices),triangles=len(o.data.loop_triangles),materials=[m.name for m in o.data.materials],custom_normals=o.data.has_custom_normals,matrix=[list(r) for r in o.matrix_world]))
    r=dict(result='CAMP_DETAIL_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=SOURCE_SHA,objects=rows)
    write('source-inspection.json',r);return r
def author():
    import numpy as np,bmesh
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    original=json.loads((H/'source-inspection.json').read_text());assert original['pid']==os.getpid()
    assert sha(SOURCE)==SOURCE_SHA
    target=H/'DriftwoodCove_CampDetail03.blend';assert not target.exists()
    old=bpy.data.objects['Island02_Camp_SM_CoveCamp_Tent02'];m=old.data
    assert not m.has_custom_normals
    protected={o.name:signature(o) for o in bpy.context.scene.objects if o!=old}
    # Original roof coordinates are sampled directly, without reauthoring its sag,
    # ground contact, guys, pegs, floor or supports.
    roof_faces=[list(p.vertices) for p in m.polygons if m.materials[p.material_index].name=='CoveCamp_canvas' and all(abs(m.vertices[i].co.y)<1.859 for i in p.vertices)]
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],roof_faces,all_triangles=True)
    def surface(side,t,v,lift=.004):
        x=side*1.56*(1-t); y=-(2*v-1)*1.86
        p,n,i,d=tree.ray_cast(Vector((x,y,4)),Vector((0,0,-1)),6)
        assert p is not None,(side,t,v)
        if n.z<0:n=-n
        p+=n*lift
        return (p.x,-p.y,p.z)
    collection=bpy.data.collections.new('Tent03 construction details');bpy.context.scene.collection.children.link(collection)
    anchor=[old.location.x,-old.location.y,old.location.z]
    mats={mat.name.removeprefix('CoveCamp_'):mat for mat in m.materials}
    repair=bpy.data.materials.new('CoveCamp_canvas_repair');repair.use_nodes=True
    repair.diffuse_color=(.40,.31,.17,1)
    bs=repair.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=repair.diffuse_color;bs.inputs['Roughness'].default_value=.94
    mats['canvas_repair']=repair
    raw=(H.with_name('arrival-camp-v001')/'source.py').read_text()
    builder=raw[raw.index(' class Builder:'):raw.index(" tent=Builder('SM_CoveCamp_Tent01')")]
    ns=dict(bpy=bpy,math=math,Vector=Vector,collection=collection,anchor=anchor,mats=mats)
    exec(textwrap.dedent(builder),ns);B=ns['Builder'];detail=B('SM_CoveCamp_Tent03_Details')
    features=[]
    def strip(side,a,b,width=.006,role='canvas_seam',lift=.005):
        # Width is measured in roof parameter space. Triangulated ribbon follows
        # the existing cloth rather than appearing as a rigid rod.
        da=Vector((b[0]-a[0],b[1]-a[1]));perp=Vector((-da.y,da.x)).normalized()*width
        detail.grid(lambda t,u:surface(side,a[0]+(b[0]-a[0])*t+(u-.5)*perp.x,a[1]+(b[1]-a[1])*t+(u-.5)*perp.y,lift),12,1,role)
    def stitches(side,a,b,spacing=.028,lift=.008):
        pa=Vector(surface(side,*a));pb=Vector(surface(side,*b));count=max(2,round((pb-pa).length/spacing))
        for i in range(count):
            t=(i+.25)/count;u=(i+.65)/count
            p=surface(side,a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,lift)
            q=surface(side,a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,lift)
            detail.tube([p,q],.00125,'canvas',4)
    for side in (-1,1):
        for y in (-1.35,1.35):
            v=(y/1.86+1)/2
            a=(.155,v);b=(.34,v-.052);c=(.34,v+.052)
            verts=[];faces=[];uv=[];steps=8
            for j in range(steps+1):
                f=j/steps
                for k in range(j+1):
                    q=k/max(j,1);t=a[0]*(1-f)+(b[0]*(1-q)+c[0]*q)*f;z=a[1]*(1-f)+(b[1]*(1-q)+c[1]*q)*f
                    verts.append(surface(side,t,z));uv.append((t,z))
            for j in range(steps):
                i0=j*(j+1)//2;i1=(j+1)*(j+2)//2
                for k in range(j+1):
                    faces.append((i0+k,i1+k,i1+k+1))
                    if k<j:faces.append((i0+k,i1+k+1,i0+k+1))
            detail.piece(verts,faces,'canvas_repair',[[uv[i] for i in f] for f in faces])
            for p,q in ((a,b),(b,c),(c,a)):
                strip(side,p,q);stitches(side,p,q)
            # Small metal eyelet surrounds the existing guy attachment. Its
            # position follows the roof; no physical support point is moved.
            t=.18; center=Vector(surface(side,t,v,.011));at=Vector(surface(side,t+.01,v,.011))-center;av=Vector(surface(side,t,v+.01,.011))-center;at.normalize();av=(av-at*av.dot(at)).normalized()
            pts=[tuple(center+.015*(at*math.cos(i*math.tau/16)+av*math.sin(i*math.tau/16))) for i in range(17)]
            detail.tube(pts,.0032,'steel',6)
            features.append(dict(kind='reinforced_guy_gusset_eyelet',side=side,y=y))
    # One irregular sewn repair on the visible roof: about 45 x 35 cm.
    side=1;a=(.48,.47);b=(.64,.473);c=(.631,.565);d=(.475,.56)
    def patch(t,v):
        left=Vector(a).lerp(Vector(d),v);right=Vector(b).lerp(Vector(c),v);p=left.lerp(right,t)
        return surface(side,p.x,p.y,.0045+.0009*math.sin(t*math.pi)*math.sin(v*math.pi))
    detail.grid(patch,12,10,'canvas_repair')
    for p,q in ((a,b),(b,c),(c,d),(d,a)):strip(side,p,q,width=.004,lift=.006);stitches(side,p,q,lift=.009)
    features.append(dict(kind='single_sewn_roof_repair',size_m=[.45,.35]))
    obj,roles=detail.finish();dm=obj.data
    # Correct all new surface windings independently. Original tent faces remain
    # byte-for-byte ordered and are not passed through a remesh/normal repair.
    bm=bmesh.new();bm.from_mesh(dm);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='BEAUTY')
    for f in bm.faces:
        if f.material_index in [roles.index('canvas_repair'),roles.index('canvas_seam')] and f.normal.z<0:f.normal_flip()
    bm.to_mesh(dm);bm.free();dm.update()
    old_verts=[v.co[:] for v in m.vertices];old_faces=[p.vertices[:] for p in m.polygons];old_uv=[v.uv[:] for v in m.uv_layers.active.data]
    verts=old_verts+[v.co[:] for v in dm.vertices];faces=old_faces+[tuple(i+len(old_verts) for i in p.vertices) for p in dm.polygons]
    mesh=bpy.data.meshes.new('SM_CoveCamp_Tent03');mesh.from_pydata(verts,[],faces);mesh.update()
    slots=list(m.materials)+[repair]
    for mat in slots:mesh.materials.append(mat)
    layer=mesh.uv_layers.new(name='UVMap')
    for p,q in zip(mesh.polygons[:len(old_faces)],m.polygons):
        p.material_index=q.material_index;p.use_smooth=q.use_smooth
        for li,oi in zip(p.loop_indices,q.loop_indices):layer.data[li].uv=old_uv[oi]
    for p,q in zip(mesh.polygons[len(old_faces):],dm.polygons):
        p.material_index=slots.index(dm.materials[q.material_index]);p.use_smooth=True
        for li,oi in zip(p.loop_indices,q.loop_indices):layer.data[li].uv=dm.uv_layers.active.data[oi].uv
    old.data=mesh;old.name='Island02_Camp_SM_CoveCamp_Tent03';bpy.data.objects.remove(obj,do_unlink=True)
    mesh.calc_loop_triangles()
    assert [v.co[:] for v in mesh.vertices[:len(old_verts)]]==old_verts
    assert [p.vertices[:] for p in mesh.polygons[:len(old_faces)]]==old_faces
    assert [v.uv[:] for v in mesh.uv_layers.active.data[:len(old_uv)]]==old_uv
    bad=[p.index for p in mesh.polygons if p.area<1e-12];assert not bad,bad[:10]
    assert {o.name:signature(o) for o in bpy.context.scene.objects if o!=old}==protected
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False)
    before=signature(old);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);old=bpy.data.objects['Island02_Camp_SM_CoveCamp_Tent03'];assert signature(old)==before
    mesh=old.data;mesh.calc_loop_triangles()
    coords=np.array([v.co[:] for v in mesh.vertices],dtype=np.float32);tris=np.array([t.vertices[:] for t in mesh.loop_triangles],dtype=np.int32)
    uv=np.array([[mesh.uv_layers.active.data[i].uv[:] for i in t.loops] for t in mesh.loop_triangles],dtype=np.float32);mi=np.array([t.material_index for t in mesh.loop_triangles],dtype=np.int32)
    np.savez_compressed(H/'SM_CoveCamp_Tent03.npz',vertices_cm=coords*np.array([100,-100,100],dtype=np.float32),triangles=tris,material_indices=mi,corner_uv=uv)
    bpy.ops.object.select_all(action='DESELECT');old.select_set(True);bpy.context.view_layer.objects.active=old;loc=old.location.copy();old.location=(0,0,0);mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01
    fbx=H/'SM_CoveCamp_Tent03.fbx'
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    # Reload the verified saved source, discarding temporary FBX export transforms.
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);old=bpy.data.objects['Island02_Camp_SM_CoveCamp_Tent03'];assert signature(old)==before
    assert {o.name:signature(o) for o in bpy.context.scene.objects if o!=old}==protected
    assert sha(SOURCE)==SOURCE_SHA
    r=dict(result='CAMP_DETAIL_SOURCE_SAVED_REOPENED_EXPORTED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=SOURCE_SHA,fbx=str(fbx),fbx_sha256=sha(fbx),vertices=len(coords),triangles=len(tris),original_triangles=27068,original_vertices_faces_uv_materials_preserved=True,other_objects_exact=protected,material_slots=[mat.name for mat in old.data.materials],features=features,production_promoted=False,whole_goal_accepted=False)
    write('source-manifest.json',r);return r
def close():
    assert not bpy.data.is_dirty;assert sha(SOURCE)==SOURCE_SHA
    r=dict(result='CAMP_DETAIL_SOURCE_CLOSED',pid=os.getpid(),source=str(bpy.data.filepath),clean=True);write('source-closed.json',r)
    from bl_ext.user_default.mcp import mcp_to_blender_server
    mcp_to_blender_server.stop();return r
