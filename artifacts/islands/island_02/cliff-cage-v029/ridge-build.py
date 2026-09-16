"""Three bounded ridge-aligned outcrops, built through official Blender MCP."""
from pathlib import Path
import bpy,bmesh,numpy as np,runpy,json,math,hashlib,traceback
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('cliff-cage-v028');E=H.with_name('cliff-cage-v026')
A=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array']
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def build():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate']
    assert not (H/'build-result.json').exists()
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
    bm=None
    try:
        name='SM_Island02_Sector_04'
        with np.load(S/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
        v=d['blender_vertices_m'];f=d['triangles'];o=bpy.data.objects[name];oldmesh=o.data
        assert np.array_equal(A(oldmesh.vertices,'co',3,np.float32),v)
        e=runpy.run_path(str(E/'evaluator.py'));lf=runpy.run_path(str(E/'ledge-field.py'));ease=lf['ease']
        ref=d['before_vertices'];chart=d['stable_chart'];weight=e['diagnostic'](q,ref,d['top_values'],chart)['weight']
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        parent_inner=np.all(inner[d['before_triangles']],axis=1)
        closure=runpy.run_path(str(H/'shared-closure.py'));cap_masks=closure['masks'](name,d['before_triangles'])
        # Original cap triangles share the same column range as the inner wall.
        # Explicitly exclude them and a vertex ring so bisect cannot split any
        # edge incident to a protected cap while extending its infinite plane.
        cap_parent=cap_masks[0]|cap_masks[1];parent_inner[cap_parent]=False
        wall=parent_inner[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
        protected_vertices=np.zeros(len(v),bool);protected_vertices[np.unique(d['before_triangles'][cap_parent])]=True
        cutting=wall&~np.any(protected_vertices[f],axis=1)
        allowed=np.zeros(len(v),bool);allowed[np.unique(f[wall])]=True;allowed[:orig]&=inner
        ids=d['common_cap_vertex_ids'];join_u=float(np.median(u[ids[:int(d['cap_boundary_count'])]]));strength=weight**2*e['smooth'](*q['shared_join_ledge_break_m'],abs(u-join_u));strength[~allowed]=0;strength[ids]=0
        old_total=np.zeros(len(v));groups=[]
        for spec in q['ridge_group']:
            p=q['ledges'][spec['index']];phase=p['phase'];mid=sum(p['u'])*.5
            assert spec['index'] not in q['retained_ridge_indices']
            bed=p['z']+.12*np.sin(.8*u+phase)+.035*np.sin(1.9*u+phase)+p['dip']*(u-mid)
            width=p['width']*(.9+.1*np.sin(.58*u+phase));dz=z-bed
            old=ease(-1.2*width,-.05*width,dz)*(1-ease(.20*width,1.0*width,dz))*ease(0,p['end_fade_m'][0],u-p['u'][0])*ease(0,p['end_fade_m'][1],p['u'][1]-u)*(.75+.25*np.sin(.7*u+phase)**2)
            old_total+=p['amplitude']*old*strength
            w=p['width'];dip=p['dip'];offset=p['z']-dip*mid
            left=p['end_fade_m'][0]*spec['left'];right=p['end_fade_m'][1]*spec['right'];ls,rs=spec['end_shear'];fu,fz=spec['front_lean']
            branches=np.array([[-dip/(spec['lower']*w),1/(spec['lower']*w),(-offset+1.2*w)/(spec['lower']*w)],
                               [dip/(spec['upper']*w),-1/(spec['upper']*w),(offset+w)/(spec['upper']*w)],
                               [(1+ls*dip)/left,-ls/left,(-p['u'][0]+ls*offset)/left],
                               [(-1-rs*dip)/right,rs/right,(p['u'][1]-rs*offset)/right],
                               [fu,fz,1-fu*mid-fz*p['z']],[0,0,0]],float)
            lines=[]
            for i in range(6):
                for j in range(i):
                    line=branches[i]-branches[j];length=np.linalg.norm(line[:2])
                    if length>0:lines.append(line/length)
            # Entire nonzero profile lies inside these conservative cut bounds.
            margin=3*w*max(abs(ls),abs(rs))+.5;umin=p['u'][0]-margin;umax=p['u'][1]+margin
            beds=[offset+dip*umin,offset+dip*umax];zmin=min(beds)-1.4*w-.25;zmax=max(beds)+1.2*w+.25
            groups.append(dict(index=spec['index'],amplitude=p['amplitude'],branches=branches,lines=lines,bounds=[umin,umax,zmin,zmax]))
        bm=bmesh.new();bm.from_mesh(oldmesh);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        original=bm.verts.layers.float_vector.new('ridge_original');power=bm.verts.layers.float.new('ridge_weight');oldpush=bm.verts.layers.float.new('ridge_oldpush')
        parent=bm.faces.layers.int.new('ridge_parent');permit=bm.faces.layers.int.new('ridge_wall')
        canonical=bm.verts.layers.float_vector.new('canonical_reference');stable=bm.verts.layers.float_vector.new('stable_chart');top=bm.verts.layers.float.new('top_value')
        for i,face in enumerate(bm.faces):face[parent]=i;face[permit]=int(cutting[i])
        for i,vert in enumerate(bm.verts):
            vert[original]=v[i];vert[canonical]=ref[i];vert[stable]=chart[i];vert[top]=float(d['top_values'][i]);vert[power]=float(strength[i]);vert[oldpush]=float(old_total[i]);vert.co=(float(u[i]),float(z[i]),float(v[i,0]))
        oldverts=list(bm.verts);cuts=[]
        for group in groups:
            umin,umax,zmin,zmax=group['bounds'];counts=[]
            for a,b,c in group['lines']:
                faces=[face for face in bm.faces if face[permit] and max(x.co.x for x in face.verts)>umin and min(x.co.x for x in face.verts)<umax and max(x.co.y for x in face.verts)>zmin and min(x.co.y for x in face.verts)<zmax]
                edges={ed for face in faces for ed in face.edges};verts={x for face in faces for x in face.verts}
                hit=bmesh.ops.bisect_plane(bm,geom=list(verts)+list(edges)+faces,dist=1e-6,plane_co=Vector((-a*c,-b*c,0)),plane_no=Vector((a,b,0)),use_snap_center=False,clear_inner=False,clear_outer=False)
                counts.append(len(hit['geom_cut']))
            cuts.append(dict(index=group['index'],bounds=group['bounds'],plane_cut_counts=counts))
        for vert in bm.verts:
            uv=np.array([vert.co.x,vert.co.y,1.]);newpush=sum(g['amplitude']*max(0,min((g['branches']@uv)[:5])) for g in groups)
            pos=np.array(vert[original],float);pos[0]+=vert[oldpush]-newpush*vert[power];vert.co=pos
        assert all(np.array_equal(np.array(oldverts[int(i)].co,np.float32),v[int(i)]) for i in ids)
        original_set=set(oldverts);welds=[]
        for iteration in range(2):
            bm.verts.index_update();targets={}
            for vert in bm.verts:
                if vert in original_set:continue
                neighbours={ed.other_vert(vert) for ed in vert.link_edges}
                choices=[other for other in neighbours if (other in original_set or other.index<vert.index) and (vert.co-other.co).length<=2e-5 and (vert[original]-other[original]).length<=6e-5]
                if choices:targets[vert]=min(choices,key=lambda x:(x not in original_set,(x.co-vert.co).length,x.index))
            for drop in targets:
                keep=targets[drop]
                while keep in targets:keep=targets[keep]
                targets[drop]=keep;welds.append(dict(render_distance_m=float((drop.co-keep.co).length),reference_distance_m=float((drop[original]-keep[original]).length),kept_original=keep in original_set))
            assert len(welds)<=200 and all(x['render_distance_m']<=2e-5 and x['reference_distance_m']<=6e-5 for x in welds)
            if not targets:break
            bmesh.ops.weld_verts(bm,targetmap=targets)
        assert all(vert.is_valid for vert in oldverts)
        assert all(np.array_equal(np.array(oldverts[int(i)].co,np.float32),v[int(i)]) for i in ids)
        bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update();closed=all(ed.is_manifold and ed.is_contiguous for ed in bm.edges);bm.faces.ensure_lookup_table()
        bm.verts.index_update();assert all(vert.index==i for i,vert in enumerate(oldverts))
        parents=np.array([face[parent] for face in bm.faces]);mesh=bpy.data.meshes.new('OutcropGroupIntermediate')
        reference=np.array([tuple(x[canonical]) for x in bm.verts],float);reference[:len(v)]=ref
        chart_out=np.array([tuple(x[stable]) for x in bm.verts],float);chart_out[:len(v)]=chart
        top_out=np.array([x[top] for x in bm.verts]);top_out[:len(v)]=d['top_values'];volume=bm.calc_volume(signed=True)
        for mat in oldmesh.materials:mesh.materials.append(mat)
        bm.to_mesh(mesh);bm.free();bm=None;mesh.update()
        nv=A(mesh.vertices,'co',3,np.float32);nf=A(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3);xyz=nv.astype(float)
        cross=np.cross(xyz[nf[:,1]]-xyz[nf[:,0]],xyz[nf[:,2]]-xyz[nf[:,0]]);area=np.linalg.norm(cross,axis=1)*.5
        assert closed and volume>0 and area.min()>1e-10,(closed,volume,float(area.min()))
        order=np.argsort(parents,kind='stable');parents=parents[order];nf=nf[order]
        uv=A(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)[order];roles=A(mesh.polygons,'material_index',1,np.int32)[order];smooth=A(mesh.polygons,'use_smooth',1,np.bool_)[order]
        count=int(d['common_cap_face_count']);assert np.array_equal(nf[-count:],f[-count:])
        assert np.array_equal(nv[d['common_cap_vertex_ids']],v[d['common_cap_vertex_ids']])
        external=cap_masks[0][d['parent_faces']]
        assert np.array_equal(nf[external[parents]],f[external])
        assert np.array_equal(nv[np.unique(f[external])],v[np.unique(f[external])])
        # BMesh welding can interpolate corner attributes even when an original
        # face survives unchanged. An original corner has exact parent provenance:
        # retain its saved UV, while inserted corners keep edge interpolation.
        correspondence=nf[:,:,None]==f[parents,None,:]
        retained_corner=correspondence.any(2);source_corner=correspondence.argmax(2)
        inherited=d['uv'][parents[:,None],source_corner]
        uv_changed=retained_corner&np.any(uv!=inherited,axis=2)
        uv_restore=dict(corners=int(uv_changed.sum()),maximum_delta=float(abs(uv[retained_corner]-inherited[retained_corner]).max()),method='Exact source UV for original vertex corners of their parent face; inserted corners retain BMesh interpolation')
        uv[retained_corner]=inherited[retained_corner]
        same=(np.bincount(parents,minlength=len(f))[parents]==1)&np.all(nf==f[parents],axis=1)
        assert np.array_equal(uv[same],d['uv'][parents[same]])
        # The already accepted local28 ledge and all vertices outside the group remain exact.
        changed=np.any(nv[:len(v)]!=v,axis=1);group_mask=np.zeros(len(v),bool)
        for g in groups:
            lo,hi,zlo,zhi=g['bounds'];group_mask|=(u>=lo)&(u<=hi)&(z>=zlo)&(z<=zhi)
        assert not np.any(changed&~group_mask)
        retained=(u>-7.2)&(u<.5)&(z>19.7)&(z<22.5);assert not np.any(changed&retained)
        data=dict(d,blender_vertices_m=nv,triangles=nf,uv=uv,roles=roles,before_vertices=reference,stable_chart=chart_out,top_values=top_out,parent_faces=d['parent_faces'][parents])
        report=dict(result='RIDGE_ALIGNED_GROUP_BUILT',groups=cuts,vertices=len(nv),triangles=len(nf),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),added_vertices=len(nv)-len(v),added_triangles=len(nf)-len(f),inserted_corner_welds=welds,original_corner_uv_retention=uv_restore,uncut_face_uv_exact=int(same.sum()),shared_cap_exact=True,original_vertices_moved=int(changed.sum()),outside_group_original_vertices_exact=True,retained28_ledge_original_vertices_exact=True,maximum_additional_original_vertex_displacement_m=float(np.linalg.norm(nv[:len(v)]-v,axis=1).max()))
        bpy.data.meshes.remove(mesh);write(H/'build-result.json',report)
        return data,smooth,report
    except Exception:
        write(H/'ridge-build-failure.json',dict(error=traceback.format_exc()));raise
    finally:
        if bm is not None:bm.free()
