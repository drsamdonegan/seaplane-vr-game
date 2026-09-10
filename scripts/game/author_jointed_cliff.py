"""Blender MCP: a continuous jointed face with the entire open edge buried in the wall."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math,heapq
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/continuous-cliff-v6'

def main(revision=6):
    global OUT
    assert revision in [6,7]
    OUT=ROOT/('artifacts/environment/continuous-cliff-v'+str(revision))
    assert not OUT.exists(), 'Preserve previous source'
    assert Path(bpy.data.filepath).resolve()==(ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend').resolve()
    wall=bpy.data.objects['SM_NAV_InteriorCliff_02_B'];scan=bpy.data.objects['namaqualand_cliff_02_LOD1']
    assert len(scan.data.polygons)==97039
    angles=np.radians(np.arange(-5,44.51,.25));radii=[];fits=[]
    for a in angles:
        direction=Vector((math.cos(a),math.sin(a),0));row=[]
        for z in range(2,40 if revision==7 else 25):
            hit,p,n,f=wall.ray_cast(Vector((0,100,z)),direction,distance=300)
            if hit:row.append((z,math.hypot(p.x,p.y-100)*.7))
        assert len(row)>10
        coef=np.polyfit(np.array(row)[:,0],np.array(row)[:,1],1);fits.append(coef);radii.append(np.polyval(coef,7))
    radii=np.array(radii);fits=np.array(fits)
    xy=radii[:,None]*np.stack((np.cos(angles),np.sin(angles)),axis=1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    start=float(np.interp(math.radians(-3 if revision==7 else 4),angles,arc));scale=4.5 if revision==7 else 2.;depth_scale=1.5
    candidate=scan.copy();candidate.data=scan.data.copy();candidate.name='SM_ContinuousCliff_02B';bpy.context.scene.collection.objects.link(candidate)
    bm=bmesh.new();bm.from_mesh(candidate.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(candidate.data);bm.free()
    m=candidate.data;original=np.array([tuple(v.co) for v in m.vertices]);xmin,xmax=original[:,0].min(),original[:,0].max()
    if revision==7:scale=min(scale,(arc[-1]-start-2)/(xmax-xmin))
    assert start+(xmax-xmin)*scale<arc[-1]
    # Geodesic distance from the open scan perimeter makes the whole outline
    # disappear into the actual underlying surface, not only the two X cuts.
    edges={};adj=[[] for _ in original]
    for p in m.polygons:
        for e in p.edge_keys:edges[e]=edges.get(e,0)+1
    for (a,b),count in edges.items():
        weight=float(np.linalg.norm((original[a]-original[b])*[scale,depth_scale,scale]));adj[a].append((b,weight));adj[b].append((a,weight))
    boundary={v for e,count in edges.items() if count==1 for v in e};assert boundary
    distance=np.full(len(original),np.inf);queue=[]
    for v in boundary:distance[v]=0;heapq.heappush(queue,(0,v))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distance[i]:continue
        for j,w in adj[i]:
            if d+w<distance[j]:distance[j]=d+w;heapq.heappush(queue,(d+w,j))
    transformed=[];buried=[]
    for i,(x,y,z) in enumerate(original):
        s=start+(x-xmin)*scale;a=float(np.interp(s,arc,angles));height=z*scale+.5
        slope=float(np.interp(a,angles,fits[:,0]));intercept=float(np.interp(a,angles,fits[:,1]));fitted=slope*height+intercept
        # Remove only the scan's gross backward inclination; retain its relief.
        radius=fitted+(y-.6*z+.5)*depth_scale-1.5
        hit,p,n,f=wall.ray_cast(Vector((0,100,height)),Vector((math.cos(a),math.sin(a),0)),distance=300)
        old_radius=math.hypot(p.x,p.y-100)*.7 if hit else fitted
        t=float(np.clip(distance[i]/4.,0,1));t=t*t*(3-2*t)
        radius=radius*t+(old_radius+.4)*(1-t)
        transformed.append((radius*math.cos(a)/.7,100+radius*math.sin(a)/.7,height))
        if i in boundary and hit:buried.append(radius-old_radius)
    assert buried and min(buried)>.399
    candidate.data.vertices.foreach_set('co',np.asarray(transformed).ravel())
    for key in ['custom_normal','sharp_edge']:
        attr=candidate.data.attributes.get(key)
        if attr:candidate.data.attributes.remove(attr)
    if True:
        # The X-to-arc, Y-to-radius bend has negative determinant. Reverse
        # winding once so the source front remains the visible cove face.
        bm=bmesh.new();bm.from_mesh(candidate.data)
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(candidate.data);bm.free()
    for p in candidate.data.polygons:p.use_smooth=True
    candidate.data.update()
    # The native diagnostic uses only this mesh. Retain the source scene for
    # placement inspection, but never rewrite its accepted source file.
    OUT.mkdir(parents=True)
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ContinuousCliff.blend'))
    m=candidate.data;out=OUT/'native-export';out.mkdir()
    normals=np.array([tuple(n.vector) for n in m.corner_normals],dtype=np.float32)
    np.savez_compressed(out/'source.npz',vertices=np.asarray(transformed,dtype=np.float32),faces=np.array([tuple(p.vertices) for p in m.polygons],dtype=np.int32),normals=normals)
    dup=candidate.copy();dup.data=m.copy();dup.name='Export_ContinuousCliff';bpy.context.scene.collection.objects.link(dup)
    for v in dup.data.vertices:v.co*=100
    dup.data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel());dup.data.update()
    bpy.ops.object.select_all(action='DESELECT');dup.select_set(True);bpy.context.view_layer.objects.active=dup
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=out/'SM_ContinuousCliff_02B.fbx'
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    result=dict(triangles=len(m.polygons),vertices=len(m.vertices),face_scale=scale,depth_scale=depth_scale,source_inclination_removed=.6,boundary_vertices=len(boundary),boundary_burial_min_m=min(buried),edge_blend_m=4,measured_arc_m=[start,start+(xmax-xmin)*scale],winding_corrected=True,placement='Unbound continuous jointed cliff comparison; collision untouched',fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((OUT/'ContinuousCliff.blend').read_bytes()).hexdigest(),uv_channels=len(m.uv_layers),compact_transform=[.7,.7,1],bounds_source=[np.min(transformed,axis=0).tolist(),np.max(transformed,axis=0).tolist()])
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'ContinuousCliff.blend'),use_scripts=False,load_ui=False)
    return result
