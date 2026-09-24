"""Unsaved outcrop prototype: align triangle edges to the new piecewise-planar profile."""
from pathlib import Path
import bpy,bmesh,numpy as np,runpy,json,math,traceback
from mathutils import Vector
H=Path(__file__).parent;D=runpy.run_path(str(H.with_name('cliff-shading-study-v001')/'diagnostic.py'));S=D['S'];A=D['A'];SOURCE=D['SOURCE'];EXPECTED=D['EXPECTED']
def build():
    mode='ridge-build';assert not (H/'build-result.json').exists()
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and D['sha'](SOURCE)==EXPECTED
    result=dict(mode=mode,source_sha256=EXPECTED,unsaved_diagnostic_only=True,saved_candidate=False,native_acceptance=False)
    bm=None
    try:
        name='SM_Island02_Sector_04';d,base=D['arrays'](name);v=d['blender_vertices_m'];f=d['triangles'];o=bpy.data.objects[name];oldmesh=o.data
        assert np.array_equal(A(oldmesh.vertices,'co',3,np.float32),v)
        q=json.loads((S/'config.json').read_text());p=q['ledges'][3];assert p['z']==21.2
        e=runpy.run_path(str(S/'evaluator.py'));lf=runpy.run_path(str(S/'ledge-field.py'));ease=lf['ease']
        ref=d['before_vertices'];chart=d['stable_chart'];weight=e['diagnostic'](q,ref,d['top_values'],chart)['weight']
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        phase=p['phase'];mid=sum(p['u'])*.5;bed=p['z']+.12*np.sin(.8*u+phase)+.035*np.sin(1.9*u+phase)+p['dip']*(u-mid)
        width=p['width']*(.9+.1*np.sin(.58*u+phase));dz=z-bed
        old=ease(-1.2*width,-.05*width,dz)*(1-ease(.20*width,1.0*width,dz))*ease(0,p['end_fade_m'][0],u-p['u'][0])*ease(0,p['end_fade_m'][1],p['u'][1]-u)*(.75+.25*np.sin(.7*u+phase)**2)
        orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        parent_inner=np.all(inner[d['before_triangles']],axis=1);wall=parent_inner[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
        allowed=np.zeros(len(v),bool);allowed[np.unique(f[wall])]=True;allowed[:orig]&=inner
        ids=d['common_cap_vertex_ids'];join_u=float(np.median(u[ids[:int(d['cap_boundary_count'])]]));strength=weight**2*e['smooth'](*q['shared_join_ledge_break_m'],abs(u-join_u));strength[~allowed]=0;strength[ids]=0
        # Each branch is affine in (chart u, z); all pairwise equality lines are
        # explicit mesh cuts, so no output triangle straddles an analytic ridge.
        w=p['width'];dip=p['dip'];offset=p['z']-dip*mid
        branches=np.array([[-dip/(.48*w),1/(.48*w),(-offset+1.2*w)/(.48*w)],
                           [dip/(.62*w),-1/(.62*w),(offset+w)/(.62*w)],
                           [1/(1.25*p['end_fade_m'][0]),0,-p['u'][0]/(1.25*p['end_fade_m'][0])],
                           [-1/(.85*p['end_fade_m'][1]),0,p['u'][1]/(.85*p['end_fade_m'][1])],
                           [0,0,1],[0,0,0]],float)
        lines=[]
        for i in range(6):
            for j in range(i):
                line=branches[i]-branches[j];length=np.linalg.norm(line[:2])
                if length>0:lines.append(line/length)
        bm=bmesh.new();bm.from_mesh(oldmesh);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        original=bm.verts.layers.float_vector.new('diagnostic_original');power=bm.verts.layers.float.new('diagnostic_weight');oldpush=bm.verts.layers.float.new('diagnostic_oldpush')
        parent=bm.faces.layers.int.new('diagnostic_parent');permit=bm.faces.layers.int.new('diagnostic_wall')
        canonical=bm.verts.layers.float_vector.new('canonical_reference');stable=bm.verts.layers.float_vector.new('stable_chart');top=bm.verts.layers.float.new('top_value')
        for i,face in enumerate(bm.faces):face[parent]=i;face[permit]=int(wall[i])
        for i,vert in enumerate(bm.verts):
            vert[original]=v[i];vert[canonical]=d['before_vertices'][i];vert[stable]=d['stable_chart'][i];vert[top]=float(d['top_values'][i]);vert[power]=float(strength[i]);vert[oldpush]=float(p['amplitude']*old[i]*strength[i]);vert.co=(float(u[i]),float(z[i]),float(v[i,0]))
        oldverts=list(bm.verts);cuts=[]
        for a,b,c in lines:
            faces=[face for face in bm.faces if face[permit] and max(x.co.x for x in face.verts)>-7.2 and min(x.co.x for x in face.verts)<.5 and max(x.co.y for x in face.verts)>19.7 and min(x.co.y for x in face.verts)<22.5]
            edges={ed for face in faces for ed in face.edges};verts={x for face in faces for x in face.verts}
            hit=bmesh.ops.bisect_plane(bm,geom=list(verts)+list(edges)+faces,dist=1e-6,plane_co=Vector((-a*c,-b*c,0)),plane_no=Vector((a,b,0)),use_snap_center=False,clear_inner=False,clear_outer=False)
            cuts.append(len(hit['geom_cut']))
        for vert in bm.verts:
            uv=np.array([vert.co.x,vert.co.y,1.]);profile=max(0,min((branches@uv)[:5]));pos=np.array(vert[original],float);pos[0]+=vert[oldpush]-p['amplitude']*profile*vert[power];vert.co=pos
        assert all(np.array_equal(np.array(oldverts[int(i)].co,np.float32),v[int(i)]) for i in ids)
        original_set=set(oldverts);welds=[]
        # Only inserted near-corner intersections can be merged, and only to
        # an existing linked neighbour. Preserve every original vertex and use
        # the established60um reference /20um render correspondence bounds.
        for iteration in range(2):
            bm.verts.index_update();targets={}
            for vert in bm.verts:
                if vert in original_set:continue
                neighbours={ed.other_vert(vert) for ed in vert.link_edges}
                choices=[other for other in neighbours if (other in original_set or other.index<vert.index) and (vert.co-other.co).length<=2e-5 and (vert[original]-other[original]).length<=6e-5]
                if choices:
                    keep=min(choices,key=lambda x:(x not in original_set,(x.co-vert.co).length,x.index));targets[vert]=keep
            for drop in targets:
                keep=targets[drop]
                while keep in targets:keep=targets[keep]
                targets[drop]=keep
                welds.append(dict(render_distance_m=float((drop.co-keep.co).length),reference_distance_m=float((drop[original]-keep[original]).length),kept_original=keep in original_set))
            assert len(welds)<=200 and all(x['render_distance_m']<=2e-5 and x['reference_distance_m']<=6e-5 for x in welds)
            if not targets:break
            bmesh.ops.weld_verts(bm,targetmap=targets)
        assert all(vert.is_valid for vert in oldverts)
        assert all(np.array_equal(np.array(oldverts[int(i)].co,np.float32),v[int(i)]) for i in ids)
        bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update();closed=all(ed.is_manifold and ed.is_contiguous for ed in bm.edges);bm.faces.ensure_lookup_table()
        bm.verts.index_update();assert all(vert.index==i for i,vert in enumerate(oldverts))
        parents=np.array([face[parent] for face in bm.faces]);mesh=bpy.data.meshes.new('OutcropRidgeCutIntermediate')
        reference=np.array([tuple(x[canonical]) for x in bm.verts],float);reference[:len(v)]=d['before_vertices']
        chart_out=np.array([tuple(x[stable]) for x in bm.verts],float);chart_out[:len(v)]=d['stable_chart']
        top_out=np.array([x[top] for x in bm.verts]);top_out[:len(v)]=d['top_values']
        volume=bm.calc_volume(signed=True)
        for mat in oldmesh.materials:mesh.materials.append(mat)
        bm.to_mesh(mesh);bm.free();bm=None;mesh.update()
        nv=A(mesh.vertices,'co',3,np.float32);nf=A(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3);xyz=nv.astype(float)
        cross=np.cross(xyz[nf[:,1]]-xyz[nf[:,0]],xyz[nf[:,2]]-xyz[nf[:,0]]);area=np.linalg.norm(cross,axis=1)*.5
        assert closed and volume>0 and area.min()>1e-10,(closed,volume,float(area.min()))
        order=np.argsort(parents,kind='stable');parents=parents[order];nf=nf[order]
        uv=A(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)[order]
        roles=A(mesh.polygons,'material_index',1,np.int32)[order];smooth=A(mesh.polygons,'use_smooth',1,np.bool_)[order]
        count=int(d['common_cap_face_count']);assert np.array_equal(nf[-count:],f[-count:])
        assert np.array_equal(nv[d['common_cap_vertex_ids']],v[d['common_cap_vertex_ids']])
        # Uncut faces outside the modified area retain their original UV values.
        same=(np.bincount(parents,minlength=len(f))[parents]==1)&np.all(nf==f[parents],axis=1)
        assert np.array_equal(uv[same],d['uv'][parents[same]])
        data=dict(d,blender_vertices_m=nv,triangles=nf,uv=uv,roles=roles,before_vertices=reference,stable_chart=chart_out,top_values=top_out,parent_faces=d['parent_faces'][parents])
        report=dict(result='RIDGE_ALIGNED_OUTCROP_BUILT',vertices=len(nv),triangles=len(nf),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),added_vertices=len(nv)-len(v),added_triangles=len(nf)-len(f),inserted_corner_welds=welds,uncut_face_uv_exact=int(same.sum()),shared_cap_exact=True)
        bpy.data.meshes.remove(mesh)
        D['write'](H/'build-result.json',report)
        return data,smooth,report
    except Exception:
        D['write'](H/(mode+'-failure.json'),dict(error=traceback.format_exc(),result=result));raise
    finally:
        if bm is not None:bm.free()
