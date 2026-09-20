"""Paired protected controls and changed beach rays against saved source."""
import json
def run(N,s,H,observe):
 U=N.U;V=N.module('make_navigation_scene');P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());g=s['group'];c=U.find_object(None,g['component']);base=s['before']['actors'][g['actor']]['components'][g['component']];candidate=s['after']['actors'][g['actor']]['components'][g['component']];assert s['selected']=='ShorelineForm01'
 protected=[(x,y) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[(x,y) for x in (-5,0,5) for y in (215,220,225,230,235,240)]
 target=[dict(x=row['x'],y=a['y'],z=a['after']) for row in json.loads((H/'proposal-profiles.json').read_text()) for a in row['samples'][::10] if a['after'] is not None and abs(a['before']-a['after'])>.01]
 def hit(x,y,z,depth):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,z]),N.local_world(p,[x,y,z-depth]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
 paired=[]
 try:
  for state in (base,candidate):
   c.set_static_mesh(U.load_asset(state['mesh']));assert c.static_mesh.get_path_name()==state['mesh'];paired.append([hit(x,y,12,50) for x,y in protected])
  shore=[]
  for row in target:
   h=hit(row['x'],row['y'],4,12);assert h['blocking_hit'] and h['component']==g['component'];error=abs(h['impact_point_cm'][2]-row['z']*100);assert error<.15,(row,h,error);shore.append(dict(source=row,native=h,height_error_cm=error))
 finally:
  c.set_static_mesh(U.load_asset(candidate['mesh']));assert c.static_mesh.get_path_name()==candidate['mesh'];V.C.equal(observe(),s['after'],'Exact scene after paired collision probes')
 def stable(row):return {k:v for k,v in row.items() if k not in ('face_index','element_index','serialized_hit_result')}
 for a,b in zip(*paired):V.C.equal(stable(a),stable(b),'Protected route and central jetty surfaces exact')
 proof=dict(result='SHORELINE_FORM1_COLLISION_PASS',protected_pairs=len(protected),source_shore_rays=len(shore),maximum_source_height_error_cm=max(row['height_error_cm'] for row in shore),protected_xy=protected,paired_hits=paired,shore=shore,scope='Paired complex PhysicsActor vertical traces. Navigation/central beach controls unchanged; changed beach matches Blender within0.15cm. Not a flown or headset test.');N.write(H/'collision-proof.json',proof);return {k:v for k,v in proof.items() if k not in ('protected_xy','paired_hits','shore')}
