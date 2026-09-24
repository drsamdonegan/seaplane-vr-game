"""Blender MCP: fit one continuous Coastal Cliff 04 section to measured coast arc length."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/continuous-cliff-v1'

def main(revision=1):
    global OUT
    assert revision in [1,2,3,4,5]
    OUT=ROOT/('artifacts/environment/continuous-cliff-v'+str(revision))
    assert not OUT.exists(),'Keep prior reviews'
    assert Path(bpy.data.filepath).resolve()==(ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend').resolve()
    wall=bpy.data.objects['SM_NAV_InteriorCliff_02_B'];scan=bpy.data.objects['coastal_cliff_04_LOD1']
    assert len(wall.data.polygons)==75451 and len(scan.data.polygons)==768962
    # Measured centreline in compact world metres. Arc length is Euclidean,
    # rather than the previous angle*100 chart approximation.
    angles=np.radians(np.arange(-5,44.51 if revision==5 else 45.01,.25));radii=[]
    for a in angles:
        hit,p,n,f=wall.ray_cast(Vector((0,100,2.5 if revision==5 else 20)),Vector((math.cos(a),math.sin(a),0)),distance=300)
        assert hit,'Continuous measured wall required'
        radii.append(math.hypot(p.x,p.y-100)*.7)
    radii=np.array(radii);radii=np.convolve(np.pad(radii,8,mode='edge'),np.ones(17)/17,mode='valid')
    xy=radii[:,None]*np.stack((np.cos(angles),np.sin(angles)),axis=1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    start_angle=18 if revision>=4 else 2
    start=float(np.interp(math.radians(start_angle),angles,arc));scale=2.5 if revision>=4 else 3.2
    xmin,xmax=(-27.,-9.) if revision>=4 else (-44.,-24.)
    bottom=3.8 if revision>=4 else .8
    depth_scale=1.25 if revision>=4 else scale*(.4 if revision>=3 else 1)
    anchor=3 if revision>=4 else 6
    assert start+(xmax-xmin)*scale<arc[-1]
    candidate=scan.copy();candidate.data=scan.data.copy();candidate.name='SM_ContinuousCliff_02B';bpy.context.scene.collection.objects.link(candidate)
    bm=bmesh.new();bm.from_mesh(candidate.data)
    for co,no in [((xmin,0,0),(1,0,0)),((xmax,0,0),(-1,0,0))]:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=co,plane_no=no,clear_inner=True,clear_outer=False)
    if revision>=3:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,bottom),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(candidate.data);bm.free()
    original=np.array([tuple(v.co) for v in candidate.data.vertices]);transformed=[]
    for x,y,z in original:
        s=start+(x-xmin)*scale;a=float(np.interp(s,arc,angles));r=float(np.interp(s,arc,radii))
        # Preserve the declared face/depth scales; bury the two cropped ends.
        edge=min(x-xmin,xmax-x);t=float(np.clip(edge,0,1));t=t*t*(3-2*t)
        radial=(y-anchor)*depth_scale-(.8 if revision>=4 else 1.5)
        radial=radial*t+(max(radial,1.0))*(1-t)
        world_r=r+radial
        height=(z-bottom)*scale+.5 if revision>=4 else z*scale-2
        transformed.append((world_r*math.cos(a)/.7,100+world_r*math.sin(a)/.7,height))
    candidate.data.vertices.foreach_set('co',np.asarray(transformed).ravel())
    for key in ['custom_normal','sharp_edge']:
        attr=candidate.data.attributes.get(key)
        if attr:candidate.data.attributes.remove(attr)
    if revision>=2:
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
    result=dict(winding_corrected=revision>=2,triangles=len(m.polygons),vertices=len(m.vertices),face_scale=scale,depth_scale=depth_scale,bottom_cut_source_z=bottom if revision>=3 else None,crop_x=[xmin,xmax],measured_arc_m=[start,start+(xmax-xmin)*scale],angles_degrees=[start_angle,float(np.degrees(np.interp(start+(xmax-xmin)*scale,arc,angles)))],placement='Unbound continuous lower-wall overlay; original scene/collision untouched',fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((OUT/'ContinuousCliff.blend').read_bytes()).hexdigest(),uv_channels=len(m.uv_layers),compact_transform=[.7,.7,1],bounds_source=[np.min(transformed,axis=0).tolist(),np.max(transformed,axis=0).tolist()])
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'ContinuousCliff.blend'),use_scripts=False,load_ui=False)
    return result
