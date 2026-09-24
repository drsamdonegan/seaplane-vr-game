"""Bounded X-only broken ledges, terminating before the qualified paired closure."""
from pathlib import Path
import numpy as np,json,runpy,math
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v024')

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
            bed=p['z']+.1*np.sin(.4*u+phase)+.05*np.sin(1.1*u+phase)+.009*(u-mid)
            t=(z-bed)/p['width'];profile=np.interp(t,[-1.6,-.35,0,.55,.82,1.3],[0,.1,.78,1,.96,0],left=0,right=0)
            extent=e['smooth'](0,q['ledge_end_fade_m'],u-p['u'][0])*e['smooth'](0,q['ledge_end_fade_m'],p['u'][1]-u)
            ledge+=p['amplitude']*profile*extent*(.92+.08*np.sin(.7*u+phase))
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
        records.append(dict(name=name,wall_moved_vertices=int(np.any(nv!=v,axis=1).sum()),maximum_ledge_field_m=float(ledge.max()),shared_join_chart_u_m=join_u))
    master=list(ds.values())[0];other=list(ds.values())[1];ids=master['common_cap_vertex_ids'];oid=other['common_cap_vertex_ids'];nb=int(master['cap_boundary_count']);old=np.load(OLD/'SM_Island02_Sector_04.npz')['blender_vertices_m'];ov=np.load(OLD/'SM_Island02_Sector_05.npz')['blender_vertices_m']
    assert np.array_equal(old[ids],ov[oid]) and np.array_equal(master['blender_vertices_m'][ids[:nb]],other['blender_vertices_m'][oid[:nb]])
    assert np.array_equal(master['blender_vertices_m'][ids],old[ids])
    assert np.array_equal(other['blender_vertices_m'][oid],ov[oid])
    assert np.array_equal(master['blender_vertices_m'][ids],other['blender_vertices_m'][oid])
    return ds,dict(ledges=q['ledges'],records=records,paired_cap_vertices=len(ids),paired_cap_boundary_vertices=nb,shared_cap_exact_to_cage24=True,shared_join_ledge_break_m=q['shared_join_ledge_break_m'],topology_uv_y_z_unchanged=True)
