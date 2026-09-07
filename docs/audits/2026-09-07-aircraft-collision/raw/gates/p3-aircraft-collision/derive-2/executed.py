"""Derive bounded, enclosing convex collision through Blender MCP; preserve source."""
from pathlib import Path
import itertools,json,hashlib,os,re,traceback
import bpy,bmesh
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def directions():
    rows=[]
    for a,b in ((0,1),(0,2),(1,2)):
        for t in np.arange(16)*np.pi/8:
            v=np.zeros(3);v[a]=np.cos(t);v[b]=np.sin(t);rows.append(v)
    rows.extend(np.array(v)/np.sqrt(3) for v in itertools.product((-1,1),repeat=3))
    n=np.unique(np.round(rows,12),axis=0)
    ids=np.array(list(itertools.combinations(range(len(n)),3)))
    matrices=n[ids];good=np.abs(np.linalg.det(matrices))>1e-8
    return n,ids[good],np.linalg.inv(matrices[good])

NORMALS,TRIPLES,INVERSES=directions()

def slab_points(vertices,triangles,axis,lo,hi):
    points=[]
    for face in triangles:
        poly=[v.copy() for v in vertices[face]]
        for cut,sign in ((lo,1),(hi,-1)):
            if not poly:break
            clipped=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                da=sign*(a[axis]-cut);db=sign*(b[axis]-cut)
                if da>=0:clipped.append(a)
                if (da<0)!=(db<0):clipped.append(a+(b-a)*(da/(da-db)))
            poly=clipped
        points.extend(poly)
    return np.unique(np.round(points,7),axis=0)

def fit(points,padding):
    support=np.max(points@NORMALS.T,axis=0)+padding
    possible=np.einsum('nij,nj->ni',INVERSES,support[TRIPLES])
    keep=np.all(possible@NORMALS.T<=support+1e-5,axis=1)
    vertices=np.unique(np.round(possible[keep],5),axis=0)
    bm=bmesh.new()
    for v in vertices:bm.verts.new(tuple(v))
    bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    unused=[v for v in bm.verts if not v.link_faces]
    if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    vertices=np.array([list(v.co) for v in bm.verts])
    faces=np.array([[v.index for v in f.verts] for f in bm.faces])
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    volume=bm.calc_volume(signed=True);bm.free();assert volume>0
    # The authored planes enclose every clipped source triangle, not just a downsample.
    assert np.max(points@NORMALS.T-support)<=1e-7
    tri=vertices[faces];normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    distances=points@normals.T-np.einsum('ij,ij->i',normals,tri[:,0])
    before=float(distances.max())
    # BMesh can merge near-coplanar support vertices into a face that cuts the
    # source by a few hundredths of a millimetre. Enlarge the actual exported
    # vertices about an interior point, then recheck the same containment bound.
    center=vertices.mean(0);radii=np.einsum('ij,ij->i',normals,tri[:,0]-center)
    assert radii.min()>1e-6
    required=((points-center)@normals.T).max(0)+.002
    scale=max(1.,float(np.max(required/radii)))
    displacement=float(np.linalg.norm(vertices-center,axis=1).max()*(scale-1))
    assert displacement<=.1,('Numerical inflation exceeds1mm',displacement)
    vertices=(vertices-center)*scale+center;tri=vertices[faces]
    assert np.max(points@normals.T-np.einsum('ij,ij->i',normals,tri[:,0]))<=.002,'Float convex no longer encloses source'
    return vertices,faces,float(volume*scale**3),dict(initial_cut_cm=before,max_numerical_inflation_cm=displacement)

def exterior_error(vertices,faces,tree,axis,lo,hi,full_lo,full_hi):
    maximum=0.;tested=0
    for f in faces:
        tri=vertices[f];normal=np.cross(tri[1]-tri[0],tri[2]-tri[0]);normal/=np.linalg.norm(normal)
        center=tri.mean(0)
        # Internal partition caps are inside the source solid, not exterior approximation.
        if abs(normal[axis])>.99999:
            if lo>full_lo+1e-4 and abs(center[axis]-lo)<.1:continue
            if hi<full_hi-1e-4 and abs(center[axis]-hi)<.1:continue
        for i in range(5):
            for j in range(5-i):
                point=tri[0]*(i/4)+tri[1]*(j/4)+tri[2]*((4-i-j)/4)
                near,_,_,distance=tree.find_nearest(Vector(point))
                assert near is not None
                maximum=max(maximum,float(distance));tested+=1
    return maximum,tested

def main(run_id):
    assert re.fullmatch(r'derive-[123]',run_id)
    out=ROOT/'gates/p3-aircraft-collision'/run_id;out.mkdir(exist_ok=False)
    cfg=json.loads((ROOT/'scripts/game/collision/profile.json').read_text(encoding='utf-8'))
    source=ROOT/cfg['source_blend']
    assert Path(bpy.data.filepath)==source and not bpy.data.is_dirty and len(bpy.data.objects)==86
    assert sha(source)==cfg['source_sha256']
    datum=np.array(json.loads((ROOT/cfg['datum_profile']).read_text(encoding='utf-8'))['traversal']['physics_reference']['origin_source_root_cm'])
    report=dict(schema=cfg['schema'],pid=os.getpid(),run_id=run_id,result='RUNNING',parts=[],hulls=[],attempted_fits=[],
        script_sha256=sha(__file__),profile_sha256=sha(ROOT/'scripts/game/collision/profile.json'),source_sha256=sha(source),whole_game_acceptance=False)
    def write(): (out/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    write()
    try:
        for name in cfg['parts']:
            obj=bpy.data.objects[name];assert obj.type=='MESH' and not obj.modifiers and not obj.constraints
            obj.data.calc_loop_triangles()
            v=np.array([list(obj.matrix_world@p.co) for p in obj.data.vertices])-datum;v[:,1]*=-1
            f=np.array([list(t.vertices) for t in obj.data.loop_triangles])[:,[0,2,1]]
            tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
            axis=int(np.argmax(np.ptp(v,axis=0)));full_lo=float(v[:,axis].min());full_hi=float(v[:,axis].max())
            queue=[(full_lo,full_hi,0)];start=len(report['hulls'])
            while queue:
                lo,hi,depth=queue.pop(0)
                report['pending_fit']=dict(part=name,axis=axis,lo_cm=lo,hi_cm=hi,depth=depth);write()
                points=slab_points(v,f,axis,lo,hi)
                vertices,faces,volume,numerical=fit(points,cfg['support_padding_cm'])
                error,tested=exterior_error(vertices,faces,tree,axis,lo,hi,full_lo,full_hi)
                report['attempted_fits'].append(dict(part=name,axis=axis,lo_cm=lo,hi_cm=hi,depth=depth,vertices=len(vertices),exterior_error_cm=error,samples=tested,numerical=numerical));write()
                if error>cfg['max_exterior_error_cm']:
                    assert depth<cfg['max_split_depth'],(name,'exterior fit depth exhausted',error,lo,hi)
                    mid=(lo+hi)*.5;queue[0:0]=[(lo,mid,depth+1),(mid,hi,depth+1)];continue
                assert len(vertices)<=cfg['max_vertices_per_hull'],(name,'vertex budget',len(vertices))
                assert len(report['hulls'])<cfg['max_hulls'],'Hull budget exhausted'
                report['hulls'].append(dict(part=name,axis=axis,lo_cm=lo,hi_cm=hi,vertices_body_cm=vertices.tolist(),triangles=faces.tolist(),volume_cm3=volume,max_exterior_error_cm=error,exterior_samples=tested))
                write()
            report['parts'].append(dict(name=name,source_vertices=len(v),hulls=len(report['hulls'])-start));write()
        # Save a separate source copy containing the original scene plus collision
        # objects; export only those objects and reload the unchanged original.
        objects=[];combined_v=[];combined_f=[]
        for index,h in enumerate(report['hulls']):
            v=np.array(h['vertices_body_cm']);v[:,1]*=-1
            f=np.array(h['triangles'])[:,[0,2,1]]
            mesh=bpy.data.meshes.new('S21_Convex_'+str(index));mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
            obj=bpy.data.objects.new('UCX_'+cfg['asset_name']+'_'+str(index).zfill(3),mesh)
            bpy.context.scene.collection.objects.link(obj);objects.append(obj)
            offset=len(combined_v);combined_v.extend(v.tolist());combined_f.extend((f+offset).tolist())
        mesh=bpy.data.meshes.new(cfg['asset_name']);mesh.from_pydata(combined_v,[],combined_f);mesh.update()
        body=bpy.data.objects.new(cfg['asset_name'],mesh);bpy.context.scene.collection.objects.link(body);objects.insert(0,body)
        for obj in objects:obj.matrix_world=Matrix.Identity(4)
        bpy.context.scene.unit_settings.scale_length=.01
        library=out/'S21_PhysicsBody.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(library),copy=True)
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:obj.select_set(True)
        bpy.context.view_layer.objects.active=body
        fbx=out/'S21_PhysicsBody.fbx'
        bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
            use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',
            use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        report.update(result='DERIVED_UNAPPLIED',hull_count=len(report['hulls']),vertices=len(combined_v),triangles=len(combined_f),
            library_sha256=sha(library),fbx_sha256=sha(fbx))
    except Exception as error:
        report.update(result='FAIL',error=str(error),traceback=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source))
        report['source_preserved']=sha(source)==cfg['source_sha256'] and not bpy.data.is_dirty and len(bpy.data.objects)==86
        write()
    return {k:v for k,v in report.items() if k not in ('hulls','attempted_fits')}
