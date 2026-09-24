"""Four connected shoreline formations; large waterline feet and grouped smaller stones."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,math,traceback,time,gzip,copy
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa04-shore-blocks-source-2'
S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend';T=H/'DriftwoodCove_ShoreBlocks.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not T.exists()
    assert json.loads((H/'source-inspection.json').read_text())['result']=='BLOCKS2_PARENT_AND_REUSED_ASSETS_INSPECTED'
    start=time.monotonic();G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];expected=json.loads((S.parent/'source-readback.json').read_text());cache={}
    def sig(o):
        key=o.data.as_pointer()
        if key not in cache:cache[key]=G['signature'](o)
        s=copy.deepcopy(cache[key]);s['matrix']=[list(r) for r in o.matrix_world];return json.loads(json.dumps(s))
    def scene():
        cache.clear();return {x.name:sig(x) for x in bpy.data.objects}
    before=scene();assert before==json.loads((H.with_name('shore-blocks-v001')/'source-readback.json').read_text())['original_signatures'];assert snapshot(sig)==expected['plant_signatures'];assert sha(S)=='52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726'
    o=bpy.data.objects['SM_Island02_Continuous69'];v=arr(o.data.vertices,'co',3,np.float32);f=arr(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3);bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    profile=json.loads((R/'scripts/game/shore_rock_lightmaps.json').read_text());assets={};made=[];rng=np.random.default_rng(39147)
    r=dict(result='SHORE_BLOCKS_AUTHORING',pid=os.getpid(),parent_source=str(S),parent_sha256=sha(S),source_saved=False,native_accepted=False,revision='Four grouped waterline formations replacing rejected sparse placement, not cumulative addition.')
    try:
        for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
            p=R/profile['candidate_directory']/(name+'.blend');assert sha(p)==profile['candidate_source_sha256'][name]
            with bpy.data.libraries.load(str(p),link=False) as (src,dst):dst.objects=[name]
            template=dst.objects[0];mesh=template.data;xyz=arr(mesh.vertices,'co',3,np.float32);counts={}
            for poly in mesh.polygons:
                vs=list(poly.vertices)
                for a,b in zip(vs,vs[1:]+vs[:1]):key=tuple(sorted((a,b)));counts[key]=counts.get(key,0)+1
            boundary=sorted({i for edge,n in counts.items() if n==1 for i in edge});base=np.array(boundary if boundary else np.flatnonzero(xyz[:,2]<np.quantile(xyz[:,2],.13)),dtype=np.int32)
            assets[name]=dict(mesh=mesh,vertices=xyz,base=base,template=template,source=str(p),sha256=sha(p),geometry_signature=json.loads(json.dumps(G['signature'](template))),closed=not boundary)
        # Composition at metre scale, with overlapping masses and a short downslope tail.
        clusters=[('inner',167.5),('inner',194),('outer',153),('outer',184)]
        layout=[('L',0,-.40,3.1),('B',3.8,-.50,3.2),('B',-4.5,-.65,2.4),('B',7,-1.0,1.7),('L',-2.7,-1.3,1.3),('B',1.7,-1.8,1.0),('B',5,-2.5,.75)]
        for ci,(zone,cy) in enumerate(clusters):
            for piece,(kind,dy,target_depth,scale) in enumerate(layout):
                name='SM_ShoreLedge_01' if kind=='L' else 'SM_ShoreBoulder_01';a=assets[name];y=cy+dy+float(rng.uniform(-.25,.25));lo,hi=(38,58) if zone=='inner' else (89,121);candidates=[]
                for x in np.arange(lo,hi,.05):
                    hit,n,fi,d=bvh.ray_cast(Vector((float(x),-y,.35)),Vector((0,0,-1)),12)
                    if hit is not None and -.18>hit.z>-4.0 and n.z>.20:candidates.append((abs(hit.z-target_depth),hit,n,fi))
                assert candidates,(zone,y);_,hit,n,fi=min(candidates,key=lambda x:x[0]);scale*=float(rng.uniform(.94,1.08));yaw=float(rng.uniform(0,360));rot=np.asarray(Matrix.Rotation(-math.radians(yaw),3,'Z'));scale3=np.array([scale*float(rng.uniform(.91,1.12)),scale,scale*float(rng.uniform(.94,1.07))]);local=(rot@(a['vertices']*scale3).T).T;origin=np.array(hit);base=local[a['base']];push=np.array(n,dtype=float);push/=np.linalg.norm(push);total=0.
                for iteration in range(30):
                    distances=[]
                    for p in base+origin:
                        near,normal,index,d=bvh.find_nearest(Vector(p));distances.append(float((Vector(p)-near).dot(normal)))
                    residual=max(distances)
                    if residual<=-.045:break
                    step=min(.35,max(.05,residual+.06));origin-=push*step;total+=step
                world=local+origin;native=world*[1,-1,1];top=float(world[:,2].max());axis=float(abs(native[:,0]).min());guard=float(np.max(abs(native[:,:2]-[0,161]),axis=1).min())
                record=dict(zone=zone,cluster=ci,piece=piece,mesh=name,location_native_m=(origin*[1,-1,1]).tolist(),yaw_native_deg=yaw,scale=scale3.tolist(),surface_anchor_native_m=[hit.x,-hit.y,hit.z],surface_normal_native=[n.x,-n.y,n.z],base_vertices=len(base),maximum_base_signed_distance_m=residual,embedding_m=total,bounds_native_m=[native.min(0).tolist(),native.max(0).tolist()],top_m=top,minimum_abs_x_m=axis,turn_square_guard_m=guard)
                assert residual<=-.04 and total<2.7*scale,(ci,piece,residual,total);assert top<4 and axis>35 and guard>34,(ci,piece,top,axis,guard)
                obj=bpy.data.objects.new(f'Island02_ShoreBlock2_{len(made):03d}',a['mesh']);bpy.context.scene.collection.objects.link(obj);obj.location=origin;obj.rotation_euler=(0,0,-math.radians(yaw));obj.scale=scale3;obj['island_id']='island_02';obj['shore_block_source']=name;record['object']=obj.name;made.append(record)
            write('author-progress.json',dict(cluster=ci,placed=len(made),elapsed=time.monotonic()-start))
        bpy.context.view_layer.update()
        for a in assets.values():bpy.data.objects.remove(a['template'])
        after=scene();assert len(after)==823+len(made)
        assert {k:after[k] for k in before}==before;assert snapshot(sig)==expected['plant_signatures']
        assert sum(x['top_m']>.15 for x in made)>=4,'No sufficient waterline presence'
        write('placements.json',dict(parent_sha256=r['parent_sha256'],assets={n:{k:v for k,v in a.items() if k in ('source','sha256','geometry_signature','closed')} for n,a in assets.items()},instances=made,scope='Four grouped scan formations; original source unchanged. Base distances are sampled evidence, not exhaustive collision qualification.'))
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;reopened=scene();assert reopened==after;assert snapshot(sig)==expected['plant_signatures']
        (H/'source-readback.json.gz').write_bytes(gzip.compress(json.dumps(dict(original_signatures=before,new_signatures={x['object']:after[x['object']] for x in made})).encode()))
        r.update(result='SHORE_BLOCKS_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,placements=len(made),all_original823_objects_exact=True,all822_plants_exact=True,terrain_exact=True,emergent_pieces=sum(x['top_m']>0 for x in made),maximum_top_m=max(x['top_m'] for x in made),maximum_base_signed_distance_m=max(x['maximum_base_signed_distance_m'] for x in made),minimum_axis_distance_m=min(x['minimum_abs_x_m'] for x in made),minimum_turn_square_guard_m=min(x['turn_square_guard_m'] for x in made),source_assets={n:a['sha256'] for n,a in assets.items()})
    except Exception:r.update(result='SHORE_BLOCKS_AUTHOR_FAILED',error=traceback.format_exc(),attempted=made);raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(parent_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return r
