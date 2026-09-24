"""Sculpt broader connected limestone masses before the final volumetric rebuild."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'sculpted-exterior.npz').exists();t=time.monotonic();report=dict(pid=os.getpid(),source_saved=False,native_accepted=False)
    parent=json.loads((H/'clean-geometry-review.json').read_text());assert parent['result']=='RAW67_GEOMETRY_PASS_PENDING_SUPPORT_AND_SCOPE'
    q=json.loads((H/'sculpt-config.json').read_text());lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));lib['deform'].__globals__['H']=H;ramp=lib['ramp'];sample=lib['sample']
    try:
        d=np.load(H/'clean-exterior.npz');ref=d['vertices'];f=d['triangles'];env=dict(np.load(H.with_name('cliff-cage-v064')/'radial-envelope.npz'))
        # Reuse the verified existing CC0 loader/filter; no new third-party assets.
        lib['deform'](ref[:1],env,'scan-beds',[]);field=env['rock_scan']
        xy=ref[:,:2].astype(float)*[1,-1]-q['center_xy_native_m'];radius=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);z=ref[:,2].astype(float)
        base=sample(env['smoothed'],theta,z);original=sample(np.where(np.isfinite(env['raw']),env['raw'],env['smoothed']),theta,z)
        arc=np.arctan2(np.sin(theta-np.deg2rad(q['support_center_degrees'])),np.cos(theta-np.deg2rad(q['support_center_degrees'])))
        lo,inner,upper,hi=q['height_limits_m'];weight=ramp((np.deg2rad(q['support_halfwidth_degrees'])-abs(arc))/np.deg2rad(q['support_edge_fade_degrees']))*ramp((z-lo)/(inner-lo))*ramp((hi-z)/(hi-upper))
        a,b=q['radial_outer_fade_m'];weight*=ramp((original+b-radius)/(b-a));active=np.flatnonzero(weight>0)
        plants=[np.array(o.location) for o in bpy.data.objects if o.name.startswith('Island02_Tree_')];points=ref[active].astype(float);guard0,guard1=q['root_guard_m'];bounds=[points.min(0)-guard1,points.max(0)+guard1]
        for p in plants:
            if np.any(p<bounds[0]) or np.any(p>bounds[1]):continue
            weight[active]*=ramp((np.linalg.norm(points-p,axis=1)-guard0)/(guard1-guard0))
        del points
        s=theta*q['arc_radius_m'];sy=s+.75*np.sin(z*.21)+.35*np.sin(s*.055+z*.12);sz=z+.5*np.sin(s*.11)+.22*np.sin(s*.29)
        def scan(u,v):
            px=(u%1)*field.shape[1];py=(v%1)*field.shape[0];ix=np.floor(px).astype(int);iy=np.floor(py).astype(int);a=px-ix;b=py-iy
            return (1-a)*(1-b)*field[iy,ix]+a*(1-b)*field[iy,(ix+1)%field.shape[1]]+(1-a)*b*field[(iy+1)%field.shape[0],ix]+a*b*field[(iy+1)%field.shape[0],(ix+1)%field.shape[1]]
        first=scan(sy/q['primary_scan_period_m'][0],sz/q['primary_scan_period_m'][1]);second=scan((sy+q['secondary_scan_offset_m'][0])/q['secondary_scan_period_m'][0],(sz+q['secondary_scan_offset_m'][1])/q['secondary_scan_period_m'][1]);blend=q['secondary_blend'][0]+q['secondary_blend'][1]*np.sin(s*.038+z*.067)
        relief=-q['scan_relief_amplitude_m']*((1-blend)*first+blend*second-env['rock_center']);plane=np.interp(s+.6*np.sin(z*.25),q['joint_knots_arc_m'],q['joint_plane_offsets_m']);lo,inner,upper,hi=q['toe_height_band_m'];toe=q['toe_recess_m']*ramp((z-lo)/(inner-lo))*ramp((hi-z)/(hi-upper))
        target=base+relief+plane+toe;limit=q['maximum_radial_change_m'];change=weight*limit*np.tanh(q['target_strength']*(target-radius)/limit)
        new=ref.copy();new[:,:2]=((xy*((radius+change)/np.maximum(radius,1e-9))[:,None]+q['center_xy_native_m'])*[1,-1]).astype(np.float32);new[weight==0]=ref[weight==0]
        np.savez_compressed(H/'sculpted-exterior.npz',vertices=new,triangles=f,reference_vertices=ref,weight=weight)
        report.update(result='BROAD67_SCULPTED_VISUAL_PROTOTYPE',vertices=len(new),triangles=len(f),changed_vertices=int(np.any(new!=ref,axis=1).sum()),maximum_displacement_m=float(np.linalg.norm(new-ref,axis=1).max()),z_exact=bool(np.array_equal(new[:,2],ref[:,2])),scope='Intentionally stronger all-wall radial target; not qualified geometry or root support. Final remesh required before source acceptance.')
    except Exception:report.update(result='BROAD67_SCULPT_ERROR',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;report.update(source63_restored_clean=True,elapsed=time.monotonic()-t);write('sculpt-review.json',report)
    return report
