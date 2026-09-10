"""Blender MCP: measured relief at near-original scale on the saved connected wall."""
from pathlib import Path
import bpy,math,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-physical-relief-v1'
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'


def prepare():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists(),'Preserve prior source trials'
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];m=o.data
    old=np.array([v.co[:] for v in m.vertices]);faces=np.array([p.vertices[:] for p in m.polygons]);normals=np.array([v.vector[:] for v in m.corner_normals])
    angles=np.arctan2(old[:,1]-100,old[:,0]);u=angles*100;z=old[:,2];r=np.hypot(old[:,0],old[:,1]-100)
    lo,hi=math.radians(55)*100,math.radians(69)*100;bottom,top=2.2,10.2
    def smooth(v):
        t=np.clip(v,0,1);return t*t*(3-2*t)
    weight=smooth((u-lo)/1.25)*smooth((hi-u)/1.25)*smooth((z-bottom)/1.25)*smooth((top-z)/1.25)
    weight*=((r>75)&(r<180)&(old[:,0]<94))
    field=np.load(ROOT/'artifacts/environment/cliff-scan-surface-v2/surface.npz')['y'].astype(float)
    yy,xx=np.indices(field.shape);uu=xx/(field.shape[1]-1);vv=yy/(field.shape[0]-1)
    fit=np.column_stack((uu[::16,::16].ravel(),vv[::16,::16].ravel(),np.ones(uu[::16,::16].size)))
    plane=np.linalg.lstsq(fit,field[::16,::16].ravel(),rcond=None)[0];field-=plane[0]*uu+plane[1]*vv+plane[2]
    # Filter in physical source metres, not the formerly enlarged wall extent.
    for axis,extent in [(1,24),(0,7)]:
        sigma=.10/extent*(field.shape[axis]-1);radius=math.ceil(sigma*3);q=np.arange(-radius,radius+1);kernel=np.exp(-.5*(q/sigma)**2);kernel/=kernel.sum()
        field=np.apply_along_axis(lambda row:np.convolve(np.pad(row,(radius,radius),mode='edge'),kernel,mode='valid'),axis,field)
    x=np.clip((hi-u)/(hi-lo),0,1)*(field.shape[1]-1);y=np.clip((z-bottom)/(top-bottom),0,1)*(field.shape[0]-1)
    ix=np.minimum(x.astype(int),field.shape[1]-2);iy=np.minimum(y.astype(int),field.shape[0]-2);fx=x-ix;fy=y-iy
    depth=(1-fx)*((1-fy)*field[iy,ix]+fy*field[iy+1,ix])+fx*((1-fy)*field[iy,ix+1]+fy*field[iy+1,ix+1])
    delta=np.clip(depth*.8,-1,1)*weight;new=old.copy();new[:,0]+=(old[:,0]/r)*delta;new[:,1]+=((old[:,1]-100)/r)*delta
    fixed=weight==0;assert np.array_equal(old[fixed],new[fixed])
    changed=np.abs(delta)>1e-8;affected=np.any(changed[faces],axis=1)
    def crosses(v):return np.cross(v[faces[:,1]]-v[faces[:,0]],v[faces[:,2]]-v[faces[:,0]])
    oc=crosses(old);nc=crosses(new);ol=np.linalg.norm(oc,axis=1);nl=np.linalg.norm(nc,axis=1)
    valid=affected&(ol>1e-9);cos=np.sum(oc*nc,axis=1)/np.maximum(ol*nl,1e-30)
    centre=new[faces].mean(axis=1);toward=np.column_stack((-centre[:,0],100-centre[:,1],np.zeros(len(centre))));front=np.sum(nc*toward,axis=1);oldfront=np.sum(oc*toward,axis=1)
    assert np.min(nl[valid]/ol[valid])>.25 and np.min(nl[valid])>1e-10 and not np.any(valid&(front*oldfront<=0)), 'Preserve area and inward-facing surface orientation'

    for v,co in zip(m.vertices,new):v.co=co
    m.normals_split_custom_set([(0,0,0)]*len(m.loops));m.update()
    fresh=np.array([n.vector[:] for n in m.corner_normals]);loop_changed=np.repeat(affected,3);fresh[~loop_changed]=normals[~loop_changed];m.normals_split_custom_set(fresh.tolist());m.update()
    OUT.mkdir();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffPhysicalRelief.blend'))
    np.savez_compressed(OUT/'deformation.npz',before=old,after=new,faces=faces,weight=weight,delta=delta)
    result=dict(source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256((OUT/'CliffPhysicalRelief.blend').read_bytes()).hexdigest(),vertices=len(old),triangles=len(faces),changed_vertices=int(changed.sum()),changed_faces=int(affected.sum()),max_displacement_m=float(np.max(np.abs(delta))),mean_changed_displacement_m=float(np.mean(np.abs(delta[changed]))),min_face_cosine=float(np.min(cos[valid])),radial_face_flips=0,min_area_ratio=float(np.min(nl[valid]/ol[valid])),topology_unchanged=True,uv_and_masks_unchanged=True,unaffected_coordinates_and_normals_preserved=True,source_extent_m=[24,7],wall_extent_m=[hi-lo,top-bottom],relief_gain=.8,filter_sigma_source_m=.1,domain_degrees_z=[55,69,2.2,10.2],seam_blend_m=1.25,AAA_accepted=False,visual_review='PENDING',native_import=False,collision_verified=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2));return result


def review():
    from mathutils import Vector
    assert Path(bpy.data.filepath).resolve()==(OUT/'CliffPhysicalRelief.blend').resolve()
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.render.threads_mode='FIXED';s.render.threads=8
    s.render.resolution_x=1600;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.view_layers[0].material_override=bpy.data.materials.get('StructuralNeutralClay')
    assert s.view_layers[0].material_override is not None
    out=OUT/'review';assert not out.exists();out.mkdir()
    views={'close':((48.80409,184.66071,2.95),(52.185,191.911,8)), 'beach':((79.65,190,2.95),(39,229,8))}
    for name,(eye,target) in views.items():
        s.camera.location=eye;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
    return dict(views=list(views),folder=str(out),native_evidence=False)
