"""Read-only editor-world collision sweeps; not a played taxi acceptance test."""
import math,json,itertools

def run(N,s,H,out):
 U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());design=json.loads((H.with_name('beach-remesh-v001')/'berth-design.json').read_text());root=design['body_half_extent_m'];rows=[];poses=[];radius=math.sqrt(sum(x*x for x in root));padding_xy=.15
 def path(y,side):
  t=(y-170)/43;dx=side*8*6*t*(1-t)/43
  return [side*8*t*t*(3-2*t),y],90-math.degrees(math.atan(dx))
 def bounds(yaw,pitch,roll):
  tr=U.Transform();tr.rotation=U.Rotator(pitch=pitch,yaw=yaw,roll=roll).quaternion();v=[tr.transform_location(U.Vector(*[a*b for a,b in zip(root,sign)])) for sign in itertools.product((-1,1),repeat=3)]
  return [max(abs(getattr(p,k)) for p in v) for k in ('x','y','z')]
 # Midpoint-oriented AABB plus15cm XY inflation encloses endpoint yaw variation
 # and the cubic-path/chord deviation for each1m segment. Vertical attitudes are
 # fixed during each sweep; +/-0.5m heave positions are tested separately.
 for side in (-1,1):
  for i in range(43):
   a,ya=path(170+i,side);b,yb=path(171+i,side);mid,ym=path(170.5+i,side);chord=[(a[k]+b[k])/2 for k in range(2)];sag=math.dist(mid,chord);angle=math.radians(max(abs(ya-ym),abs(yb-ym)));required=2*radius*math.sin(angle/2)+sag
   assert required<=padding_xy
   for pitch,roll,heave in itertools.product((-6,0,6),(-8,0,8),(-.5,0,.5)):
    half=bounds(ym,pitch,roll);half=[(half[0]+.75+padding_xy)*100,(half[1]+.5+padding_xy)*100,(half[2]+.5)*100]
    for complex in (False,True):
     hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,N.local_world(cfg,[*a,1.265+heave]),N.local_world(cfg,[*b,1.265+heave]),U.Vector(*half),U.Rotator(pitch=0,yaw=cfg['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),complex,[],U.DrawDebugTrace.NONE,False))
     rows.append(dict(side=side,segment=i,body_yaw_deg=ym,pitch_deg=pitch,roll_deg=roll,heave_m=heave,trace_complex=complex,half_size_cm=half,interpolation_bound_m=required,hit=hit))
 controls=[]
 for x in (-30,30):
  hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,N.local_world(cfg,[x,30,1.265]),N.local_world(cfg,[x,100,1.265]),U.Vector(600,500,250),U.Rotator(pitch=0,yaw=cfg['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));controls.append(dict(x=x,hit=hit))
 blocked=[r for r in rows if r['hit']['blocking_hit']]
 r=dict(result='EDITOR_BERTH_ENVELOPE_CLEAR' if not blocked and all(x['hit']['blocking_hit'] for x in controls) else 'EDITOR_BERTH_CONTACT_REVIEW',selected=s['selected'],world=world.get_path_name(),sweeps=len(rows),blocked_sweeps=len(blocked),positive_control_hits=sum(x['hit']['blocking_hit'] for x in controls),positive_controls=controls,maximum_interpolation_bound_m=max(x['interpolation_bound_m'] for x in rows),padding_xy_m=padding_xy,blocked=blocked,rows=rows,scope='Native editor collision over a cubic43m taxi shift to either outer jetty berth, measured aircraft-root union AABBs, stated margins, sampled attitudes and heave. Static editor geometry only; not actual flown/taxied travel, dynamic jetty contact, boarding, physical-water coherence, package or headset acceptance.',whole_goal_accepted=False)
 N.write(H/('berth-'+s['selected']+'.json'),r);N.write(out/'berth.json',r);return {k:v for k,v in r.items() if k not in ('rows','blocked','positive_controls')}
