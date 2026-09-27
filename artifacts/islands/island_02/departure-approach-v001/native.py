"""Read-only native geometry review of complete proposed departure paths."""
from pathlib import Path
import gzip,importlib.util,itertools,json,math,os,re,traceback

def main(N,mode,run_id):
 try:return run(N,mode,run_id)
 except Exception:
    N.write(N.ROOT/'artifacts/islands/island_02/departure-approach-v001'/(run_id+'-error.json'),dict(result='NATIVE_REVIEW_ERROR',error=traceback.format_exc()))
    raise

def run(N,mode,run_id):
 H=N.ROOT/'artifacts/islands/island_02/departure-approach-v001';U=N.U
 owner=json.loads((N.ROOT/'gates/aaa196-departure-approach-1/editor-process.json').read_text(encoding='utf-8-sig'))
 assert os.getpid()==owner['pid']==15616
 before=json.loads((H/'before.json').read_text());key='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
 assert N.sha(N.ROOT/key)==before['files'][key]
 if mode in ('PILOT_STAGE','PILOT_CURVE'):
    file=H/'pilot.py';spec=importlib.util.spec_from_file_location('_aaa196_pilot',file);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.run(N,H,run_id,'staging' if mode=='PILOT_STAGE' else 'curve')
 if mode=='BERTH':
    file=H/'berth-watch.py';spec=importlib.util.spec_from_file_location('_aaa196_berth',file);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.run(N,H,run_id)
 world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world() if mode=='LIVE_SCAN' else N.clean_world()
 if mode=='LIVE_SCAN':
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    assert not getattr(U,'_island02_pilot_active',False)
 if mode in ('WORLD','CLOSE'):
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');actual=O.observe(U,V);data=json.dumps(actual)
    baseline=gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes()).decode()
    norm=lambda t:json.loads(re.sub(r'0x[0-9a-fA-F]+','ADDR',t));assert norm(data)==norm(baseline)
    (H/(run_id+'-world.json.gz')).write_bytes(gzip.compress(data.encode()))
    r=dict(result='CURRENT_WORLD_EXACT',pid=os.getpid(),actors=len(actual['actors']),map_sha256=N.sha(N.ROOT/key));N.write(H/(run_id+'.json'),r)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR')
    return json.dumps(r)
 assert mode in ('SCAN','ARRIVAL','COMBINED','STAGING','LIVE_SCAN')
 (H/(run_id+'-source.py')).write_bytes(Path(__file__).read_bytes())
 planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft);assert len(planes)==1
 plane=planes[0];body=plane.get_editor_property('physics_body');bt=body.get_world_transform();data=plane.get_editor_property('data')
 # The body binds its compound mesh during BeginPlay. This editor-only survey
 # reads the exact saved DataAsset binding, also recorded in the played trials.
 mesh=data.get_editor_property('physics_collision_mesh');assert mesh
 parts=[];floats=[]
 def bounds(name,vertices):parts.append((name,[min(v[k] for v in vertices) for k in range(3)],[max(v[k] for v in vertices) for k in range(3)]))
 for i,e in enumerate(mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems')):
    value=e.export_text();assert 'Transform=(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))' in value
    vertices=[list(map(float,v)) for v in re.findall(r'\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\)',value.split(',IndexData=')[0])]
    bounds('hull_'+str(i),vertices);_,low,high=parts[-1]
    if high[2]<-80 and (high[1]<-80 or low[1]>80):floats.extend(vertices)
 gangways=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneGangway);assert len(gangways)==1;gangway=gangways[0]
 for component in plane.get_components_by_class(U.StaticMeshComponent):
    if not component.static_mesh or component.static_mesh==mesh:continue
    if component.get_name()=='GunTracers':
        assert isinstance(component,U.InstancedStaticMeshComponent) and component.get_instance_count()==0 and component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
        continue
    box=component.static_mesh.get_bounding_box();ct=component.get_world_transform()
    bounds(component.get_name(),[N.xyz(bt.inverse_transform_location(ct.transform_location(U.Vector(*v)))) for v in itertools.product(*zip(N.xyz(box.min),N.xyz(box.max)))])
 N.write(H/(run_id+'-parts.json'),dict(parts=parts,float_vertices=floats))
 # Runtime GunTracers is an empty, noncolliding projectile ISM at rest.
 # Its source-sphere bounds were redundantly included by earlier PIE surveys.
 # Match the other named components explicitly, not just a relaxed count.
 prior=json.loads(Path('D:/SeaplaneVR-Authoring/new-island/jetty-native/aaa192-aircraft-envelope-1/aircraft-geometry.json').read_text())
 tracers=[c for c in prior['components'] if c['path'].endswith('.GunTracers')];assert len(tracers)==1
 assert tracers[0]['extent_cm']==[0,0,0] and 'NO_COLLISION' in tracers[0]['collision']
 names={c['path'].rsplit('.',1)[1] for c in prior['components'] if c['mesh']!=prior['collision_mesh'] and not c['path'].endswith('.GunTracers')}
 assert {p[0] for p in parts[38:]}==names
 assert len(parts)==73 and len(floats)==400, str((len(parts),len(floats)))
 J=N.module('new_island_jetty_native');jetty=J.owned_actors(world)[0];deck=jetty.get_editor_property('floating_deck');dt=deck.get_world_transform()
 rubber=[]
 for index,slot in enumerate(deck.static_mesh.get_editor_property('static_materials')):
    if str(slot.get_editor_property('material_slot_name'))=='Island02Jetty_rubber':rubber.extend(N.xyz(v) for v in U.ProceduralMeshLibrary.get_section_from_static_mesh(deck.static_mesh,0,index)[0])
 assert rubber
 rubber=list(set(tuple(v) for v in rubber));floats=list(set(tuple(v) for v in floats))
 data=plane.get_editor_property('data');spec=importlib.util.spec_from_file_location('_aaa195_design',N.ROOT/'scripts/game/mass_properties/unreal_mass.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 assert M.design(data)==json.loads((H.with_name('departure-model-v001')/'aircraft-data.json').read_text())
 settings=dict(data=data.get_path_name(),angular_damping=body.get_angular_damping(),linear_damping=body.get_linear_damping(),gyroscopic=body.get_editor_property('body_instance').get_editor_property('gyroscopic_torque_enabled'))
 assert abs(settings['angular_damping']-.05)<1e-6 and settings['linear_damping']==0 and not settings['gyroscopic']
 plan_path=H/'curve-plan.json' if mode=='LIVE_SCAN' else H/'staging-plan.json' if mode=='STAGING' else H/'arrival-plan.json' if mode in ('ARRIVAL','COMBINED') else H.with_name('departure-model-v001')/'turn-plan.json'
 plan=json.loads(plan_path.read_text());trajectory=plan['chosen']['trajectory'];cfg=json.loads((N.ROOT/'scripts/game/new_island.json').read_text());P=N.module('probe_journey_spawn')
 (H/(run_id+'-plan.json')).write_bytes(plan_path.read_bytes())
 def qmul(a,b):
    x,y,z,w=a;X,Y,Z,W=b
    return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
 def transform(row,start,heading):
    c,s=math.cos(heading),math.sin(heading);q=qmul([0,0,math.sin(heading/2),math.cos(heading/2)],row[4:8]);t=U.Transform();uq=U.Quat()
    for k,v in zip(('x','y','z','w'),q):uq.set_editor_property(k,v)
    t.rotation=uq;t.translation=U.Vector(start.x+100*(c*row[1]-s*row[2]),start.y+100*(s*row[1]+c*row[2]),100*row[3]);return t
 summaries=[];blocked=[]
 candidates=[dict(offset=90,start_local=[-4.8,216.8],role='departure')]
 if mode in ('ARRIVAL','STAGING'):candidates=[dict(offset=plan['heading_offset_deg'],start_local=plan['start_local_m'],role='staging' if mode=='STAGING' else 'arrival')]
 if mode=='LIVE_SCAN':candidates=[dict(offset=plan['heading_offset_deg'],start_local=plan['start_local_m'],role=plan['role'])]
 if mode=='COMBINED':
    candidates=[];delta=plan['chosen']['final_state'][:2];turn=plan['chosen']['final_angle_deg']
    for offset,target in [(a,[-4.8,217.8]) for a in (60,65,70)]+[(65,[-4.8,217.6])]:
        theta=math.radians(90+offset-turn);c,s=math.cos(theta),math.sin(theta)
        start=[target[0]-(c*delta[0]-s*delta[1]),target[1]-(s*delta[0]+c*delta[1])]
        candidates.extend([dict(offset=offset-turn,start_local=start,role='arrival',berth_offset=offset,berth=target),dict(offset=offset,start_local=target,role='departure',berth_offset=offset,berth=target)])
 for candidate_id,candidate in enumerate(candidates):
    offset=candidate['offset'];start_local=candidate['start_local'];role=candidate['role']
    start=N.local_world(cfg,[*start_local,0]);heading=math.radians(cfg['world_transform']['yaw_deg']+90+offset)
    poses=[transform(row,start,heading) for row in trajectory];first=poses[-1] if role in ('arrival','staging') else poses[0]
    actual=[N.xyz(dt.inverse_transform_location(first.transform_location(U.Vector(*v)))) for v in floats]
    lower=min(v[0] for v in rubber)-max(v[0] for v in actual)
    upper=math.sqrt(min(sum((a[k]-b[k])**2 for k in range(3)) for a in actual for b in rubber))
    rows=[];queries=0
    for index,(a,b) in enumerate(zip(poses,poses[1:])):
        qa,qb=a.rotation,b.rotation;va=[qa.x,qa.y,qa.z,qa.w];vb=[qb.x,qb.y,qb.z,qb.w];dot=sum(x*y for x,y in zip(va,vb))
        if dot<0:vb=[-v for v in vb];dot=-dot
        middle=[x+y for x,y in zip(va,vb)];length=math.sqrt(sum(v*v for v in middle));middle=[v/length for v in middle]
        rotation=U.Quat()
        for k,v in zip(('x','y','z','w'),middle):rotation.set_editor_property(k,v)
        tm=U.Transform();tm.rotation=rotation;tm.translation=U.Vector();angle=2*math.acos(min(1,max(-1,dot)))
        for name,lo,hi in parts:
            centre=[(x+y)/2 for x,y in zip(lo,hi)];far=math.sqrt(sum(max(abs(x),abs(y))**2 for x,y in zip(lo,hi)))
            padding=50+2*far*math.sin(angle/4);shift=tm.transform_location(U.Vector(*centre));extent=U.Vector(*[(y-x)/2+padding for x,y in zip(lo,hi)])
            hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,a.translation+shift,b.translation+shift,extent,rotation.rotator(),U.Name('PhysicsActor'),False,[plane,gangway],U.DrawDebugTrace.NONE,False));queries+=1
            if hit['blocking_hit']:rows.append(dict(segment=index,time_s=trajectory[index][0],part=name,hit={k:hit[k] for k in ('blocking_hit','initial_overlap','time','actor','component','impact_point_cm','impact_normal')}))
    summaries.append(dict(candidate_id=candidate_id,role=role,candidate=candidate,start_local_m=start_local,heading_offset_deg=offset,gap_lower_cm=lower,gap_upper_cm=upper,queries=queries,blocked_queries=len(rows)))
    blocked.extend(dict(candidate_id=candidate_id,heading_offset_deg=offset,**r) for r in rows)
 r=dict(result='PREDICTED_'+mode+'_SWEEP',pid=os.getpid(),settings=settings,parts=len(parts),plan_sha256=N.sha(plan_path),path_duration_s=trajectory[-1][0],gap_at='arrival/staging end / departure start',candidates=summaries,blocked=blocked,
    scope='Read-only complete90s empirical-startup/model path, including coast.38 collision hull boxes +35 saved mesh component boxes; empty noncolliding runtime GunTracers omitted explicitly. Fixed home gangway remains home.50cm base padding plus intersample rotation bound; model/10Hz interpolation/wave/animated-visual uncertainty is not exhaustively bounded. Hypothetical starting gap uses separating X plane and native vertex pairs. No actors moved; no actual arrival/departure or gameplay pass.')
 N.write(H/(run_id+'.json'),r);return json.dumps({k:v for k,v in r.items() if k!='blocked'})
