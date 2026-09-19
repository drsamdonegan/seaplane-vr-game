"""Paired physical route/beach surfaces and current source shelf heights."""
import json
def run(N,s,H,observe):
 U=N.U;V=N.module('make_navigation_scene');P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());group=s['group'];c=U.find_object(None,group['component']);base=s['before']['actors'][group['actor']]['components'][group['component']];candidate=s['after']['actors'][group['actor']]['components'][group['component']];assert s['selected']=='Fairing01'
 protected=[(x,y) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[(-30,231),(-20,233),(-10,230),(0,230),(14,234),(25,232),(0,220),(5,211),(-5,211)]
 target=[dict(x=row['x'],y=sample['y'],z=sample['after']) for row in json.loads((H/'proposal-profiles.json').read_text()) for sample in row['samples'][::5] if sample['after'] is not None]
 def hit(x,y,z,depth):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,z]),N.local_world(p,[x,y,z-depth]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
 paired=[]
 try:
  for state in (base,candidate):
   assert c.set_static_mesh(U.load_asset(state['mesh']));paired.append([hit(x,y,12,50) for x,y in protected])
  shelf=[]
  for row in target:
   h=hit(row['x'],row['y'],.01,5.01);assert h['blocking_hit'] and h['component']==group['component'];error=abs(h['impact_point_cm'][2]-row['z']*100);assert error<.15,(row,h,error);shelf.append(dict(source=row,native=h,height_error_cm=error))
 finally:
  c.set_static_mesh(U.load_asset(candidate['mesh']));assert c.static_mesh.get_path_name()==candidate['mesh'];V.C.equal(observe(),s['after'],'Exact scene after paired physical shelf traces')
 def stable(row):return {k:v for k,v in row.items() if k not in ('face_index','element_index','serialized_hit_result')}
 for a,b in zip(*paired):V.C.equal(stable(a),stable(b),'Protected route/beach physical surface exact')
 proof=dict(result='SHELF_FAIRING1_COLLISION_PASS',protected_pairs=len(protected),source_shelf_rays=len(shelf),maximum_source_height_error_cm=max(row['height_error_cm'] for row in shelf),protected_xy=protected,paired_hits=paired,shelf=shelf,scope='Complex PhysicsActor vertical traces; route/berth/dry-beach controls exact, local changed shelf matches Blender within0.15cm. Full world restored. Not a flown or headset test.');N.write(H/'collision-proof.json',proof);return {k:v for k,v in proof.items() if k not in ('protected_xy','paired_hits','shelf')}
