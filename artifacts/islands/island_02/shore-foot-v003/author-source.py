"""Reshape two bounded waterline strips into continuous asymmetric limestone feet."""
from pathlib import Path
import bpy
import numpy as np
import json,runpy,hashlib,time,os,traceback
from mathutils.kdtree import KDTree

H=Path(__file__).parent
q=json.loads((H/'config.json').read_text())
S=H.parent/q['parent_source']
T=H/q['source_name']

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def write(name,value):
    (H/name).write_text(json.dumps(value,indent=2)+'\n')

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def profile(x,knots,values):
    knots=np.asarray(knots);values=np.asarray(values)
    i=np.clip(np.searchsorted(knots,x,side='right')-1,0,len(knots)-2)
    return values[i]+(values[i+1]-values[i])*smooth(knots[i],knots[i+1],x)

def displacement(p):
    result=np.zeros(len(p));x,y,z=p.T
    height=profile(z,q['height_profile_m'],q['height_projection_weight'])
    for patch in q['patches']:
        xa,xb,xc,xd=patch['x_fade_m'];ya,yb,yc,yd=patch['y_fade_m']
        mask=smooth(xa,xb,x)*(1-smooth(xc,xd,x))*smooth(ya,yb,y)*(1-smooth(yc,yd,y))
        local=np.zeros(len(p))
        for centre,width,amplitude in zip(patch['centres_y_m'],patch['widths_m'],patch['projection_m']):
            lateral=(y-centre-q['height_lateral_lean']*z)/width
            local+=amplitude*profile(lateral,q['lateral_knots'],q['lateral_weights'])
        result+=patch['direction']*mask*height*local
    return result

def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty
    assert sha(S)==q['parent_sha256'] and not T.exists()
    assert json.loads((H/'source-inspection.json').read_text())['result']=='SHORE3_PARENT_PATCHES_INSPECTED'
    start=time.monotonic()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))
    arr=G['array'];sig=G['signature']
    snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot']
    expected=json.loads((S.parent/'source-readback.json').read_text())
    obj=bpy.data.objects[q['object']];old=obj.data
    assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature']
    assert snapshot(sig)==expected['plant_signatures'] and len(bpy.data.objects)==823
    v=arr(old.vertices,'co',3,np.float32)
    f=arr(old.loops,'vertex_index',1,np.int32).reshape(-1,3)
    roles=arr(old.polygons,'material_index',1,np.int32)
    uv=arr(old.uv_layers.active.data,'uv',2,np.float32)
    normals=arr(old.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
    r=dict(result='SHORE3_AUTHORING',pid=os.getpid(),source_saved=False,parent_sha256=q['parent_sha256'],native_accepted=False)
    try:
        p=v.astype(float)*[1,-1,1]
        d=displacement(p)
        nonrock=np.unique(f[roles!=0]);boundary=np.intersect1d(np.unique(f[roles==0]),nonrock)
        tree=KDTree(len(boundary))
        for i,index in enumerate(boundary):tree.insert(v[index],i)
        tree.balance()
        candidates=np.flatnonzero(abs(d)>1e-8)
        distances=np.array([tree.find(v[i])[2] for i in candidates])
        d[candidates]*=smooth(0,q['material_boundary_fade_m'],distances)
        d[nonrock]=0
        assert abs(d).max()<=q['maximum_projection_m']
        new=v.copy();new[:,0]+=d.astype(np.float32)
        moved=np.any(new!=v,axis=1);affected=moved[f].any(1)
        assert moved.any() and not moved[nonrock].any()
        assert np.array_equal(new[:,1:],v[:,1:])
        assert np.min(abs(new[moved,0]))>q['axis_guard_m']
        turn=np.max(abs(new[moved,:2]*[1,-1]-q['turn_center_native_m']),axis=1)
        assert turn.min()>q['turn_square_guard_m']
        # Rotate each authored corner basis by its face deformation. This preserves
        # the existing <=8 degree normal deviation instead of leaving old lighting
        # on new geometry. Unchanged faces retain exact original corner normals.
        updated=normals.copy();max_angle=0.;min_area=float('inf');min_ratio=float('inf');max_ratio=0.
        indices=np.flatnonzero(affected)
        for offset in range(0,len(indices),80000):
            ids=indices[offset:offset+80000]
            a=v[f[ids]].astype(float);b=new[f[ids]].astype(float)
            an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
            aa=np.linalg.norm(an,axis=1);ba=np.linalg.norm(bn,axis=1)
            assert np.all(aa>1e-12) and np.all(ba>1e-12) and np.isfinite(ba).all()
            an/=aa[:,None];bn/=ba[:,None]
            cosine=np.clip((an*bn).sum(1),-1,1)
            assert (cosine>0).all(),'Face changed orientation by more than90 degrees'
            max_angle=max(max_angle,float(np.degrees(np.arccos(cosine)).max()))
            min_area=min(min_area,float(ba.min()/2));min_ratio=min(min_ratio,float((ba/aa).min()));max_ratio=max(max_ratio,float((ba/aa).max()))
            axis=np.cross(an,bn)[:,None,:];n=normals[ids].astype(float)
            cross=np.cross(axis,n)
            n=n+cross+np.cross(axis,cross)/(1+cosine)[:,None,None]
            n/=np.linalg.norm(n,axis=2)[:,:,None]
            deviation=np.degrees(np.arccos(np.clip((n*bn[:,None]).sum(2),-1,1)))
            assert deviation.max()<q['normal_clamp_degrees']+.01
            updated[ids]=n.astype(np.float32)
        assert np.array_equal(updated[~affected],normals[~affected])
        write('author-progress.json',dict(stage='geometry_and_normals_checked',moved_vertices=int(moved.sum()),affected_faces=int(affected.sum()),max_face_rotation_deg=max_angle,area_ratio=[min_ratio,max_ratio],elapsed=time.monotonic()-start))
        mesh=old.copy();mesh.name='SM_Island02_ShoreFoot03'
        mesh.vertices.foreach_set('co',new.ravel())
        mesh.attributes['custom_normal'].data.foreach_set('vector',updated.ravel())
        mesh.update();obj.data=mesh;bpy.data.meshes.remove(old)
        actual=arr(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
        assert np.max(abs(actual-updated))<1e-6
        assert np.array_equal(arr(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3),f)
        assert np.array_equal(arr(mesh.uv_layers.active.data,'uv',2,np.float32),uv)
        assert np.array_equal(arr(mesh.polygons,'material_index',1,np.int32),roles)
        signature=json.loads(json.dumps(sig(obj)));assert snapshot(sig)==expected['plant_signatures']
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True
        bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and json.loads(json.dumps(sig(bpy.data.objects[q['object']])))==signature
        assert snapshot(sig)==expected['plant_signatures']
        np.savez_compressed(H/'candidate.npz',vertices=new,triangles=f,material_indices=roles,corner_uv=uv.reshape(-1,3,2),normals=updated,moved_vertices=moved,affected_faces=affected)
        write('source-readback.json',dict(terrain_signature=signature,plant_signatures=expected['plant_signatures']))
        r.update(result='SHORE_FOOT_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,candidate_sha256=sha(H/'candidate.npz'),vertices=len(v),triangles=len(f),moved_vertices=int(moved.sum()),affected_triangles=int(affected.sum()),maximum_projection_m=float(abs(d).max()),maximum_face_rotation_deg=max_angle,minimum_area_m2=min_area,affected_area_ratio=[min_ratio,max_ratio],minimum_axis_m=float(abs(new[moved,0]).min()),minimum_turn_square_guard_m=float(turn.min()),all822_plants_exact=True,all_elevations_exact=True,all_topology_uv_materials_exact=True,unaffected_corner_normals_exact=True,beach_seabed_vertices_exact=True,upper_cliffs_above7m_exact=True,scope='Local continuous exposed and submerged foot only; no new props. Full native correspondence/contact/optics and actual visual acceptance remain pending.')
    except Exception:
        r.update(result='SHORE_FOOT_SOURCE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and sha(S)==q['parent_sha256']
        r.update(parent_source2_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return r
