"""Read-only Blender source measurements for the compact lagoon and true rock arch."""
from pathlib import Path
import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[2]

def main(config_name):
    p=json.loads((ROOT/'scripts/game'/config_name).read_text());out=ROOT/p['source_directory']
    manifest=json.loads((out/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==Path(manifest['source']).resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==manifest['source_sha256']
    trees={};coords={}
    for row in manifest['meshes']:
        m=bpy.data.objects[row['name']].data
        v=[(q.co.x,-q.co.y,q.co.z) for q in m.vertices]
        coords[row['name']]=np.array(v)
        trees[row['name']]=BVHTree.FromPolygons(v,[f.vertices[:] for f in m.polygons],all_triangles=True)
    def ray(start,end):
        start=Vector(start);delta=Vector(end)-start;hits=[]
        for name,tree in trees.items():
            point,normal,index,distance=tree.ray_cast(start,delta.normalized(),delta.length)
            if point is not None:hits.append(dict(mesh=name,point=list(point),normal=list(normal),distance=distance))
        return min(hits,key=lambda h:h['distance']) if hits else None
    all_v=np.concatenate(list(coords.values()));dry=all_v[all_v[:,2]>=0]
    rays=[]
    for x in (-8,-5.25,0,5.25,8):
        for z in (.2,4,8):
            start=[x,-90,z];end=[x,135,z]
            rays.append(dict(start=start,end=end,hit=ray(start,end)))
    assert all(r['hit'] is None for r in rays),'Blocked source passage'
    contacts=[]
    for y in (55,65,75):
        for label,start,end in [('roof',[0,y,8],[0,y,80]),('left',[0,y,8],[-50,y,8]),('right',[0,y,8],[50,y,8])]:
            h=ray(start,end)
            assert h and h['mesh']==p['arch']['name'],'Actual roof and both sides must exist'
            contacts.append(dict(label=label,y=y,**h))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        h=ray([x,y,1],[x,y,-60]);depth=-h['point'][2] if h else 60
        assert depth>=p['route_local_m']['depth_required'],'Source channel too shallow'
        depths.append(dict(x=x,y=y,depth_or_clear_to_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910502)<.003
    # Compare every retained terrain coordinate to the explicit affine change.
    previous=ROOT/p['compact']['source_blend'];old=previous.parent;errors=[]
    for name,vertices in coords.items():
        if name==p['arch']['name']:continue
        a=np.load(old/(name+'.npz'))['blender_vertices_m'].astype(float)*np.array([1,-1,1])
        c=p['compact'];a[:,0]*=c['xy_scale'];a[:,1]=c['pivot_y_m']+(a[:,1]-c['pivot_y_m'])*c['xy_scale']
        z=c['retained_shore_z_m'];a[:,2]=np.where(a[:,2]>z,z+(a[:,2]-z)*c['height_scale'],a[:,2])
        assert a.shape==vertices.shape
        error=float(np.max(np.abs(a-vertices)));assert error<.00003
        errors.append(dict(name=name,maximum_transform_error_m=error))
    arch=coords[p['arch']['name']];kd=KDTree(len(arch))
    for i,q in enumerate(arch):kd.insert(q,i)
    kd.balance();g=p['geology'];width=4+g['inner_rows']+4+g['outer_rows'];seams=[]
    for name,offset in [('SM_Island02_Sector_00',0),('SM_Island02_Sector_15',p['terrain']['steps_per_sector']*width)]:
        distances=[kd.find(q)[2] for q in coords[name][offset:offset+width]]
        assert len(distances)==width and max(distances)<.00005,'Arch shoulder seam mismatch'
        seams.append(dict(name=name,controls=len(distances),maximum_error_m=max(distances)))
    result=dict(result='COMPACT_SOURCE_AUDIT_PASS',source_sha256=manifest['source_sha256'],
                bounds_dry_m=[dry.min(axis=0).tolist(),dry.max(axis=0).tolist()],dimensions_dry_m=np.ptp(dry,axis=0).tolist(),
                passage_rays=rays,arch_contacts=contacts,depths=depths,shore_hinge=hinge,terrain_transform=errors,seams=seams,
                scope='Source geometry only. Native complete-volume sweeps, material/pixel and played checks remain separate.')
    (out/'compact-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],dimensions_dry_m=result['dimensions_dry_m'],clear_rays=len(rays),arch_contacts=len(contacts),depth_samples=len(depths),seam_controls=sum(s['controls'] for s in seams),hinge_z=hinge['point'][2])
