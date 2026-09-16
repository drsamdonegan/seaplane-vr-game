"""Unsaved single-outcrop shape comparison: angular planes instead of a rounded bump."""
from pathlib import Path
import bpy,numpy as np,runpy,json,math,traceback
H=Path(__file__).parent;D=runpy.run_path(str(H/'diagnostic.py'));S=D['S'];B=D['B'];A=D['A'];SOURCE=D['SOURCE'];EXPECTED=D['EXPECTED']
def run():
    mode='prismatic';assert not (H/(mode+'.json')).exists() and not (H/(mode+'.png')).exists()
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and D['sha'](SOURCE)==EXPECTED
    result=dict(mode=mode,source_sha256=EXPECTED,unsaved_diagnostic_only=True,saved_candidate=False,native_acceptance=False)
    try:
        name='SM_Island02_Sector_04';d,base=D['arrays'](name);v=d['blender_vertices_m'];f=d['triangles'];m=bpy.data.objects[name].data
        assert np.array_equal(A(m.vertices,'co',3,np.float32),v)
        q=json.loads((S/'config.json').read_text());p=q['ledges'][3];assert p['z']==21.2
        e=runpy.run_path(str(S/'evaluator.py'));lf=runpy.run_path(str(S/'ledge-field.py'));ease=lf['ease']
        ref=d['before_vertices'];chart=d['stable_chart'];weight=e['diagnostic'](q,ref,d['top_values'],chart)['weight']
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        phase=p['phase'];mid=sum(p['u'])*.5;bed=p['z']+.12*np.sin(.8*u+phase)+.035*np.sin(1.9*u+phase)+p['dip']*(u-mid)
        width=p['width']*(.9+.1*np.sin(.58*u+phase));dz=z-bed
        old=ease(-1.2*width,-.05*width,dz)*(1-ease(.20*width,1.0*width,dz))*ease(0,p['end_fade_m'][0],u-p['u'][0])*ease(0,p['end_fade_m'][1],p['u'][1]-u)*(.75+.25*np.sin(.7*u+phase)**2)
        # Four irregular planar cuts bound a front plane. Min, not multiplication,
        # avoids the oval pillow-shaped front of the previous product profile.
        lower=(dz+1.2*width)/(.48*width);upper=(1.0*width-dz)/(.62*width)
        left=(u-p['u'][0])/(p['end_fade_m'][0]*1.25);right=(p['u'][1]-u)/(p['end_fade_m'][1]*.85)
        front=np.clip(np.minimum.reduce((lower,upper,left,right,np.ones(len(v)))),0,1)
        new=front*(1+.035*(u-mid)/3.65-.03*dz)
        delta=-p['amplitude']*(new-old)*weight**2
        orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        parent_inner=np.all(inner[d['before_triangles']],axis=1);wall=parent_inner[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
        allowed=np.zeros(len(v),bool);allowed[np.unique(f[wall])]=True;allowed[:orig]&=inner;delta[~allowed]=0
        ids=d['common_cap_vertex_ids'];join_u=float(np.median(u[ids[:int(d['cap_boundary_count'])]]));delta*=e['smooth'](*q['shared_join_ledge_break_m'],abs(u-join_u));delta[ids]=0
        nv=v.copy();nv[:,0]=(v[:,0].astype(float)+delta).astype(np.float32);m.vertices.foreach_set('co',nv.ravel());m.update()
        moved=np.any(nv!=v,axis=1);mask=np.any(moved[f],axis=1);assert moved.sum()>100
        assert np.array_equal(nv[ids],v[ids]) and np.array_equal(nv[:,1:],v[:,1:]) and np.max(abs(nv[:,0]-v[:,0]))<.5
        # Original geological creases stay sharp. Angular edges introduced by the
        # prism also remain sharp; the interior of each plane can shade smoothly.
        D['setup'](m,d,base,mask)
        edges=A(m.edges,'vertices',2,np.int32);flags=A(m.edges,'use_edge_sharp',1,np.bool_)
        n=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]
        ea=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);owner=np.tile(np.arange(len(f)),3);order=np.lexsort((ea[:,1],ea[:,0]));ea=ea[order];owner=owner[order].reshape(-1,2)
        structural=np.any(mask[owner],axis=1)&(D['angle'](n[owner[:,0]],n[owner[:,1]])>18.)
        creases={tuple(x) for x in ea[::2][structural]};flags|=np.array([tuple(sorted(x)) in creases for x in edges]);m.edges.foreach_set('use_edge_sharp',flags);m.update()
        area=np.linalg.norm(np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]),axis=1)/2
        assert area.min()>1e-10
        assert np.array_equal(A(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f) and np.array_equal(A(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['uv'])
        result.update(mesh=name,moved_vertices=int(moved.sum()),selected_faces=int(mask.sum()),maximum_added_displacement_m=float(np.max(abs(nv[:,0]-v[:,0]))),minimum_triangle_area_m2=float(area.min()),topology_uv_y_z_shared_cap_exact=True)
        aim=json.loads((H/'flat.json').read_text())['camera']['aim'];result['camera']=D['render'](mode,aim);result['image']=str(H/(mode+'.png'))
    except Exception:
        D['write'](H/(mode+'-failure.json'),dict(error=traceback.format_exc(),result=result));raise
    finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and D['sha'](SOURCE)==EXPECTED
    result.update(result='UNSAVED_PRISMATIC_DIAGNOSTIC_REOPENED_CLEAN',source_reopened_clean=True);D['write'](H/(mode+'.json'),result);return result
