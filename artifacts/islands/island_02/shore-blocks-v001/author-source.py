"""Ground reused scanned rock clusters on source2; preserve original scene exactly."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,math,traceback,time
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend';T=H/'DriftwoodCove_ShoreBlocks.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert os.getpid()==14668 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not T.exists()
    expected=json.loads((S.parent/'source-readback.json').read_text());G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr,sig=G['array'],G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];o=bpy.data.objects['SM_Island02_Continuous69'];assert json.loads(json.dumps(sig(o)))==expected['terrain_signature'] and snapshot(sig)==expected['plant_signatures'];assert sha(S)=='52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726'
    before={x.name:json.loads(json.dumps(sig(x))) for x in bpy.data.objects};m=o.data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    profile=json.loads((R/'scripts/game/shore_rock_lightmaps.json').read_text());assets={};made=[];attempts=[];start=time.monotonic();rng=np.random.default_rng(39146)
    r=dict(result='SHORE_BLOCKS_AUTHORING',pid=os.getpid(),parent_source=str(S),parent_sha256=sha(S),source_saved=False,native_accepted=False)
    try:
        for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
            p=R/profile['candidate_directory']/(name+'.blend');assert sha(p)==profile['candidate_source_sha256'][name]
            with bpy.data.libraries.load(str(p),link=False) as (src,dst):dst.objects=[name]
            template=dst.objects[0];mesh=template.data;mesh.calc_loop_triangles();xyz=arr(mesh.vertices,'co',3,np.float32);edges=arr(mesh.edges,'vertices',2,np.int32);counts={}
            for poly in mesh.polygons:
                vs=list(poly.vertices)
                for a,b in zip(vs,vs[1:]+vs[:1]):key=tuple(sorted((a,b)));counts[key]=counts.get(key,0)+1
            boundary=sorted({i for edge,n in counts.items() if n==1 for i in edge})
            base=np.array(boundary if boundary else np.flatnonzero(xyz[:,2]<np.quantile(xyz[:,2],.13)),dtype=np.int32)
            assets[name]=dict(mesh=mesh,vertices=xyz,base=base,template=template,source=str(p),sha256=sha(p),geometry_signature=json.loads(json.dumps(sig(template))),closed=not boundary)
        # Each short cluster has a leader and two smaller pieces farther down the shelf.
        # Nonuniform spacing and surveyed contours avoid a row/grid of identical props.
        clusters=[('inner',151),('inner',166.2),('inner',181.4),('inner',194.5),('inner',203),('outer',147),('outer',157.2),('outer',165.5),('outer',176.4),('outer',187)]
        for ci,(zone,cy) in enumerate(clusters):
            for piece,(target_depth,scale) in enumerate([(-1.1,1.15),(-2.6,.85),(-4.4,.48)]):
                name='SM_ShoreLedge_01' if piece==0 and ci%2==0 else 'SM_ShoreBoulder_01';asset=assets[name];y=cy+(0 if piece==0 else float(rng.uniform(-2.1,2.1)));lo,hi=(38,54) if zone=='inner' else (89,117);candidates=[]
                for x in np.arange(lo,hi,.075):
                    hit,n,fi,d=bvh.ray_cast(Vector((float(x),-y,.35)),Vector((0,0,-1)),12)
                    # Positive-facing upper shelf, not the inside/bottom of the land mass.
                    if hit is not None and -.45>hit.z>-6.3 and n.z>.25:candidates.append((abs(hit.z-target_depth),hit,n,fi))
                assert candidates,(zone,y);_,hit,n,fi=min(candidates,key=lambda x:x[0]);scale*=float(rng.uniform(.87,1.22));yaw=float(rng.uniform(0,360));rot=Matrix.Rotation(-math.radians(yaw),3,'Z');scale3=np.array([scale*float(rng.uniform(.87,1.18)),scale,scale*float(rng.uniform(.85,1.05))]);xyz=asset['vertices'];local=(np.asarray(rot)@(xyz*scale3).T).T;origin=np.array(hit);base=local[asset['base']];push=np.array(n,dtype=float);push/=np.linalg.norm(push);total=0.;residual=0.
                for iteration in range(12):
                    distances=[]
                    for p in base+origin:
                        near,normal,index,d=bvh.find_nearest(Vector(p));distances.append(float((Vector(p)-near).dot(normal)))
                    residual=max(distances)
                    if residual<=-.045:break
                    step=min(.23,max(.04,residual+.06));origin-=push*step;total+=step
                world=local+origin;top=float(world[:,2].max());extent=world[:,:2]*[1,-1];minimum_axis=float(abs(extent[:,0]).min());guard=float(np.max(abs(extent-[0,161]),axis=1).min());record=dict(zone=zone,cluster=ci,piece=piece,mesh=name,location_native_m=(origin*[1,-1,1]).tolist(),yaw_native_deg=yaw,scale=scale3.tolist(),surface_anchor_native_m=[hit.x,-hit.y,hit.z],surface_normal_native=[n.x,-n.y,n.z],base_vertices=len(base),maximum_base_signed_distance_m=residual,embedding_m=total,bounds_native_m=[(world*[1,-1,1]).min(0).tolist(),(world*[1,-1,1]).max(0).tolist()],top_m=top,minimum_abs_x_m=minimum_axis,turn_square_guard_m=guard)
                # Fail the candidate rather than leave open scan rims floating.
                assert residual<=-.04,(ci,piece,residual,total);assert total<2.7*scale,(ci,piece,total);assert top<.5 and minimum_axis>35 and guard>34,(ci,piece,top,minimum_axis,guard)
                obj=bpy.data.objects.new(f'Island02_ShoreBlock_{len(made):03d}',asset['mesh']);bpy.context.scene.collection.objects.link(obj);obj.location=origin;obj.rotation_euler=(0,0,-math.radians(yaw));obj.scale=scale3;obj['island_id']='island_02';obj['shore_block_source']=name;record['object']=obj.name;made.append(record);attempts.append(record)
            write('author-progress.json',dict(cluster=ci,placed=len(made),elapsed=time.monotonic()-start))
        bpy.context.view_layer.update()
        for a in assets.values():bpy.data.objects.remove(a['template'])
        assert len(bpy.data.objects)==823+len(made)
        for name,signature in before.items():assert json.loads(json.dumps(sig(bpy.data.objects[name])))==signature,name
        assert snapshot(sig)==expected['plant_signatures'];new_signatures={x['object']:json.loads(json.dumps(sig(bpy.data.objects[x['object']]))) for x in made};write('placements.json',dict(parent_sha256=r['parent_sha256'],assets={n:{k:v for k,v in a.items() if k in ('source','sha256','geometry_signature','closed')} for n,a in assets.items()},instances=made,scope='Source transforms of existing guarded scanned rocks; no original object changes. Base-distance evidence is signed nearest-surface sampling, not exhaustive collision qualification.'))
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
        for name,signature in {**before,**new_signatures}.items():assert json.loads(json.dumps(sig(bpy.data.objects[name])))==signature,name
        write('source-readback.json',dict(original_signatures=before,new_signatures=new_signatures));r.update(result='SHORE_BLOCKS_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,placements=len(made),all_original823_objects_exact=True,all822_plants_exact=True,terrain_exact=True,maximum_base_signed_distance_m=max(x['maximum_base_signed_distance_m'] for x in made),minimum_axis_distance_m=min(x['minimum_abs_x_m'] for x in made),minimum_turn_square_guard_m=min(x['turn_square_guard_m'] for x in made),source_assets={n:a['sha256'] for n,a in assets.items()})
    except Exception:r.update(result='SHORE_BLOCKS_AUTHOR_FAILED',error=traceback.format_exc(),attempted=attempts);raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(parent_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return r
