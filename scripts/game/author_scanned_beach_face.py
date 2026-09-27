"""Blender MCP: retain a real three-dimensional scan at the lower beach wall."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):
    x=float(np.clip(x,0,1));return x*x*(3-2*x)

def inspect():
    p=json.loads((ROOT/'scripts/game/beach_scan75.json').read_text());folder=ROOT/p['previous_directory'];file=folder/'CliffMass.blend'
    expected=json.loads((folder/'native-export/manifest.json').read_text())['source_sha256']
    assert sha(file)==expected and sha(ROOT/p['scan_file'])==p['scan_sha256'] and not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False)
    wall=bpy.data.objects['SM_CliffMass_Beach02A'];m=wall.data
    result=dict(result='BEACH_SCAN_TARGET_INSPECTED',source=str(file),sha256=expected,object=wall.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers))
    (ROOT/'gates/environment-art-next/cliff75-target-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def main(revision=75):
    p=json.loads((ROOT/f'scripts/game/beach_scan{revision}.json').read_text());folder=ROOT/p['previous_directory'];out=ROOT/p['source_directory']
    proof=json.loads((ROOT/'gates/environment-art-next/cliff75-target-inspection.json').read_text())
    assert Path(bpy.data.filepath).resolve()==(folder/'CliffMass.blend').resolve() and not bpy.data.is_dirty and not out.exists()
    assert sha(folder/'CliffMass.blend')==proof['sha256'] and sha(ROOT/p['scan_file'])==p['scan_sha256']
    wall=bpy.data.objects[proof['object']];assert len(wall.data.polygons)==proof['triangles']
    with bpy.data.libraries.load(str(ROOT/p['scan_file']),link=False) as (src,dst):dst.objects=[p['scan_object']]
    scan=dst.objects[0];bpy.context.scene.collection.objects.link(scan)
    assert np.allclose(np.array(scan.matrix_world),np.eye(4)) and np.allclose(np.array(wall.matrix_world),np.eye(4)), 'Local source frames must match'
    bm=bmesh.new();bm.from_mesh(scan.data)
    xmin,xmax=p['crop_x_m'];zmin,zmax=p['crop_z_m']
    for co,no in [((xmin,0,0),(1,0,0)),((xmax,0,0),(-1,0,0)),((0,0,zmin),(0,0,1)),((0,0,zmax),(0,0,-1))]:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=co,plane_no=no,clear_inner=True,clear_outer=False)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(scan.data);bm.free();scan.data.update()
    q=np.array([v.co[:] for v in scan.data.vertices]);normal=np.array([v.normal[:] for v in scan.data.vertices])
    front=normal[:,1]<-.25;assert front.sum()>1000
    design=np.stack([q[:,0],q[:,2],np.ones(len(q))],axis=1);mask=front.copy()
    for _ in range(3):
        fit=np.linalg.lstsq(design[mask],q[mask,1],rcond=None)[0];residual=q[:,1]-design@fit
        threshold=np.quantile(abs(residual[front]),.8);mask=front&(abs(residual)<=threshold)
    gain=min(p['maximum_depth_gain'],p['maximum_relief_m']/max(float(np.ptp(residual)) if p.get('outward_blend') else abs(residual).max(),1e-6))
    # A true arc-length chart at physical world scale, rather than angle*radius.
    angles=np.radians(np.arange(p['target_angle_range_deg'][0],p['target_angle_range_deg'][1]+.01,.25));radii=[];zmid=(zmin+zmax)/2
    for a in angles:
        hit,point,n,f=wall.ray_cast(Vector((0,100,zmid)),Vector((math.cos(a),math.sin(a),0)),distance=350)
        assert hit; radii.append(math.hypot(point.x,point.y-100)*.7)
    xy=np.array(radii)[:,None]*np.stack([np.cos(angles),np.sin(angles)],axis=1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    centre=float(np.interp(math.radians(p['centre_angle_deg']),angles,arc));start=centre-(xmax-xmin)/2
    assert start>arc[0]+1 and start+xmax-xmin<arc[-1]-1
    ray_edge_fallbacks=[]
    def old_radius(a,z,known_vertex_radius=None):
        for da,dz in [(0,0),(-1e-7,0),(1e-7,0),(0,1e-5),(0,-1e-5)]:
            hit,point,n,f=wall.ray_cast(Vector((0,100,float(z+dz))),Vector((math.cos(a+da),math.sin(a+da),0)),distance=350)
            if hit:
                if da or dz:ray_edge_fallbacks.append([a,float(z),da,dz])
                return math.hypot(point.x,point.y-100)
        # Only an actual original mesh vertex may supply an edge-hit fallback.
        assert known_vertex_radius is not None,(a,z)
        ray_edge_fallbacks.append([a,float(z),'original vertex',known_vertex_radius]);return known_vertex_radius
    def weight(s,z):
        if p.get('outward_blend'):
            u=s-start
            lower=zmin+.35+.25*math.sin(u*.71)+.1*math.sin(u*1.83)
            upper=zmax-.35+.22*math.sin(u*.53+1.4)+.12*math.sin(u*1.39)
            side=.35+.22*math.sin(z*1.17)
            return smooth((min(u,xmax-xmin-u)-side)/p['edge_blend_m'])*smooth(min(z-lower,upper-z)/p['edge_blend_m'])
        return smooth(min(s-start,start+xmax-xmin-s)/p['edge_blend_m'])*smooth(min(z-zmin,zmax-z)/p['edge_blend_m'])
    transformed=[]
    for (x,y,z),detail in zip(q,residual):
        s=start+x-xmin;a=float(np.interp(s,arc,angles));r=old_radius(a,z);w=weight(s,z)
        offset=(.03*(1-w)+(gain*(detail-float(residual.max()))-.03)*w) if p.get('outward_blend') else .2*(1-w)+(gain*detail+p['face_offset_m'])*w
        r+=offset/.7;transformed.append((r*math.cos(a),100+r*math.sin(a),z))
    scan.data.vertices.foreach_set('co',np.asarray(transformed).ravel())
    bm=bmesh.new();bm.from_mesh(scan.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    collapsed=[f for f in bm.faces if f.calc_area()<=1e-10]
    for face in collapsed:
        embedded=[]
        for v in face.verts:
            a=math.atan2(v.co.y-100,v.co.x);s=float(np.interp(a,angles,arc))
            if weight(s,v.co.z)<.01:embedded.append(v.co.copy())
        assert len(embedded)>=2 and min((a-b).length for i,a in enumerate(embedded) for b in embedded[i+1:])<1e-5,'Only coincident embedded perimeter vertices may collapse'
    collapsed_count=len(collapsed)
    bmesh.ops.delete(bm,geom=collapsed,context='FACES');bm.to_mesh(scan.data);bm.free()
    candidate=wall.copy();candidate.data=wall.data.copy();candidate.name=f'SM_ScannedBeachFace_{revision}';bpy.context.scene.collection.objects.link(candidate)
    before=np.array([v.co[:] for v in candidate.data.vertices]);after=before.copy();changed=0
    for i,(x,y,z) in enumerate(before):
        if not zmin<z<zmax or not p['backing_retreat_m']:continue
        a=math.atan2(y-100,x);s=float(np.interp(a,angles,arc));w=weight(s,z)
        if not w:continue
        r=math.hypot(x,y-100);old=old_radius(a,z,r)
        if r>old+1:continue
        new=r+p['backing_retreat_m']*w/.7;after[i,:2]=(x*new/r,100+(y-100)*new/r);changed+=1
    candidate.data.vertices.foreach_set('co',after.ravel());candidate.data.update()
    assert (changed>100 if p['backing_retreat_m'] else np.array_equal(before,after)) and np.array_equal(before[:,2],after[:,2])
    # Same dry material; scan UV0 retained and padded UV sets match the old mesh.
    scan.data.materials.clear();scan.data.materials.append(candidate.data.materials[0])
    for uv in list(scan.data.uv_layers)[1:]:scan.data.uv_layers.remove(uv)
    scan.data.uv_layers[0].name=candidate.data.uv_layers[0].name
    for uv in list(candidate.data.uv_layers)[1:]:scan.data.uv_layers.new(name=uv.name)
    bpy.ops.object.select_all(action='DESELECT');candidate.select_set(True);scan.select_set(True);bpy.context.view_layer.objects.active=candidate;bpy.ops.object.join()
    mesh=candidate.data
    for name in ['custom_normal','sharp_edge']:
        if mesh.attributes.get(name):mesh.attributes.remove(mesh.attributes[name])
    for face in mesh.polygons:face.use_smooth=True
    mesh.update();assert all(len(f.vertices)==3 and f.area>1e-10 for f in mesh.polygons)
    for obj in list(bpy.data.objects):
        if obj not in {wall,candidate}:bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,scan_original=q,scan_transformed=np.array(transformed))
    result=dict(result='SOURCE_CANDIDATE',previous_object=wall.name,candidate_object=candidate.name,source=str(folder/'CliffMass.blend'),source_sha256=proof['sha256'],scan_sha256=p['scan_sha256'],vertices=len(mesh.vertices),triangles=len(mesh.polygons),uv_channels=len(mesh.uv_layers),changed_backing_vertices=changed,scan_triangles=len(mesh.polygons)-proof['triangles'],physical_face_scale=1,depth_gain=gain,removed_scan_plane=fit.tolist(),arc_start_m=start,arc_end_m=start+xmax-xmin,angle_bounds_deg=np.degrees(np.interp([start,start+xmax-xmin],arc,angles)).tolist(),material_sections=[sum(f.material_index==i for f in mesh.polygons) for i in range(len(mesh.materials))],scope='One embedded full-3D scan crop; existing face retreated locally. Native visual review and collision integration pending.',settings=p)
    result.update(embedded_perimeter_degenerate_faces_removed=collapsed_count,source_ray_edge_fallbacks=ray_edge_fallbacks)
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result
