"""Bounded X-only broken ledges, terminating before the qualified paired closure."""
from pathlib import Path
import numpy as np,json,runpy,math
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v024')

def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*t*(10+t*(-15+6*t))

def build():
    q=json.loads((H/'config.json').read_text());e=runpy.run_path(str(H/'evaluator.py'));ds={};records=[]
    for sector in q['sectors']:
        name=f'SM_Island02_Sector_{sector:02d}'
        with np.load(OLD/(name+'.npz')) as a:d={k:a[k] for k in a.files}
        v=d['blender_vertices_m'];ref=d['before_vertices'];chart=d['stable_chart'];weight=e['diagnostic'](q,ref,d['top_values'],chart)['weight']
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        ledge=np.zeros(len(v))
        for p in q['ledges']:
            phase=p['phase'];mid=sum(p['u'])*.5
            bed=p['z']+.12*np.sin(.8*u+phase)+.035*np.sin(1.9*u+phase)+p['dip']*(u-mid)
            thickness=p['width']*(.9+.1*np.sin(.58*u+phase));dz=z-bed
            # Continuous first and second derivatives remove the former sharp
            # profile knots; each fragment has a distinct dip, width and end taper.
            profile=ease(-1.2*thickness,-.05*thickness,dz)*(1-ease(.20*thickness,1.0*thickness,dz))
            extent=ease(0,p['end_fade_m'][0],u-p['u'][0])*ease(0,p['end_fade_m'][1],p['u'][1]-u)
            ledge+=p['amplitude']*profile*extent*(.75+.25*np.sin(.7*u+phase)**2)
        fade=q['perimeter_return_fraction']*4*weight*(1-weight)*(.65+.35*np.sin(.55*u+.47*z))
        delta=-ledge*weight**2-fade*(v[:,0]-ref[:,0])
        # The chart also describes upper/exterior points. Preserve the actual
        # authoring domain instead of treating every angular match as inner rock.
        orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool)
        inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        parent_inner=np.all(inner[d['before_triangles']],axis=1)
        wall_faces=parent_inner[d['parent_faces']];wall_faces[-int(d['common_cap_face_count']):]=False
        allowed=np.zeros(len(v),bool);allowed[np.unique(d['triangles'][wall_faces])]=True;allowed[:orig]&=inner
        delta[~allowed]=0
        ids=d['common_cap_vertex_ids'];nb=int(d['cap_boundary_count'])
        join_u=float(np.median(u[ids[:nb]]));distance=abs(u-join_u)
        delta*=e['smooth'](*q['shared_join_ledge_break_m'],distance)
        delta[ids]=0
        nv=v.copy();nv[:,0]=(v[:,0].astype(float)+delta).astype(np.float32);d['blender_vertices_m']=nv;ds[name]=d
        records.append(dict(name=name,wall_moved_vertices=int(np.any(nv!=v,axis=1).sum()),minimum_ledge_field_m=float(ledge.min()),maximum_ledge_field_m=float(ledge.max()),shared_join_chart_u_m=join_u))
    master=list(ds.values())[0];other=list(ds.values())[1];ids=master['common_cap_vertex_ids'];oid=other['common_cap_vertex_ids'];nb=int(master['cap_boundary_count']);old=np.load(OLD/'SM_Island02_Sector_04.npz')['blender_vertices_m'];ov=np.load(OLD/'SM_Island02_Sector_05.npz')['blender_vertices_m']
    assert np.array_equal(old[ids],ov[oid]) and np.array_equal(master['blender_vertices_m'][ids[:nb]],other['blender_vertices_m'][oid[:nb]])
    assert np.array_equal(master['blender_vertices_m'][ids],old[ids])
    assert np.array_equal(other['blender_vertices_m'][oid],ov[oid])
    assert np.array_equal(master['blender_vertices_m'][ids],other['blender_vertices_m'][oid])
    return ds,dict(ledges=q['ledges'],records=records,paired_cap_vertices=len(ids),paired_cap_boundary_vertices=nb,shared_cap_exact_to_cage24=True,shared_join_ledge_break_m=q['shared_join_ledge_break_m'],topology_uv_y_z_unchanged=True)
