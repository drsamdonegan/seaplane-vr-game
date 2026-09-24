"""Affected patch ray probes and static central-arch aircraft envelope sweeps."""
import json,math,itertools
def run(N,s,H):
 U=N.U;assert s['selected']=='LOCAL';world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());terrain=U.find_object(None,s['targets']['cliff']).get_owner();actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a!=terrain];probes=[]
 for row in json.loads((H/'collision-probes.json').read_text()):
  c=row['center_m'];n=row['normal'];a=N.local_world(cfg,[c[i]+.02*n[i] for i in range(3)]);b=N.local_world(cfg,[c[i]-.02*n[i] for i in range(3)]);expected=N.xyz(N.local_world(cfg,c));hits=[]
  for first,last in ((a,b),(b,a)):
   hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,first,last,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));hits.append(hit)
  errors=[math.dist(expected,h['impact_point_cm']) for h in hits if h['blocking_hit']];probes.append(dict(**row,hits=hits,error_cm=min(errors) if errors else None))
 root=json.loads((H.with_name('beach-remesh-v001')/'berth-design.json').read_text())['body_half_extent_m'];sweeps=[]
 for pitch,roll,heave in itertools.product((-6,0,6),(-8,0,8),(-.5,0,.5)):
  tr=U.Transform();tr.rotation=U.Rotator(pitch=pitch,yaw=90,roll=roll).quaternion();corners=[tr.transform_location(U.Vector(*[a*b for a,b in zip(root,sign)])) for sign in itertools.product((-1,1),repeat=3)];half=[max(abs(getattr(c,k)) for c in corners)+margin for k,margin in zip(('x','y','z'),(.75,.5,.5))]
  for y in range(50,170,10):
   for complex_trace in (False,True):
    hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,N.local_world(cfg,[0,y,1.265+heave]),N.local_world(cfg,[0,y+10,1.265+heave]),U.Vector(*[x*100 for x in half]),U.Rotator(pitch=0,yaw=cfg['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),complex_trace,[],U.DrawDebugTrace.NONE,False));sweeps.append(dict(y=y,pitch=pitch,roll=roll,heave=heave,complex=complex_trace,hit=hit))
 blocked=[r for r in sweeps if r['hit']['blocking_hit']];missing=[r for r in probes if r['error_cm'] is None or r['error_cm']>.1];r=dict(result='AFFECTED_PATCH_AND_ARCH_STATIC_PASS' if not blocked and not missing else 'COLLISION_REVIEW_REQUIRED',ray_probes=len(probes),failed_probes=len(missing),maximum_patch_error_cm=max([p['error_cm'] for p in probes if p['error_cm'] is not None],default=None),sweeps=len(sweeps),blocked_sweeps=len(blocked),probes=probes,sweep_rows=sweeps,scope='64 new-patch centroid rays against terrain plus648 fixed-attitude central arch box sweeps,y50–170m,pitch±6°,roll±8°,heave±.5m,measured body extent and design margins. Static editor diagnostics; not actual landing/taxi, dynamic water/jetty, escape turns or stereo acceptance.');N.write(H/'collision-proof.json',r);return {k:v for k,v in r.items() if k not in ('probes','sweep_rows')}
