"""Paired local contact, beach, berth and route rays; restore the candidate exactly."""
import json
def run(N,s,H):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);p=json.loads((H.parent.with_name('massing-v035')/'runtime-config.json').read_text());c=U.find_object(None,s['component']);baseline=s['before']['actors'][s['actor']]['components'][s['component']];candidate=s['after']['actors'][s['actor']]['components'][s['component']]
 segments=[(r['start_local'],r['end_local']) for r in json.loads((H.parent/'contact-traces.json').read_text())['rows']]
 segments += [([x,y,12],[x,y,-30]) for x,y in [(-30,231),(-20,233),(-10,230),(0,230),(14,234),(25,232),(0,220),(5,211),(-5,211),(0,-350),(0,-250),(0,-150),(0,-75),(0,0),(0,75),(0,150),(0,190)]]
 rows=[]
 try:
  for state in [baseline,candidate]:
   c.set_static_mesh(U.load_asset(state['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in state['override_materials']]);hits=[]
   for start,end in segments:
    hit=U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,start),N.local_world(p,end),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);hits.append(P.hit_record(U,hit))
   rows.append(dict(mesh=state['mesh'],hits=hits))
 finally:
  c.set_static_mesh(U.load_asset(candidate['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in candidate['override_materials']]);V.C.equal(O.observe(U,V),s['after'],'Exact world after paired collision probes')
 def stable(r):return {k:v for k,v in r.items() if k not in ['face_index','element_index','serialized_hit_result']}
 for a,b in zip(rows[0]['hits'],rows[1]['hits']):V.C.equal(stable(a),stable(b),'Collision surface and physical material preserved')
 proof=dict(result='BEACH_FOOT2_STATIC_CONTACTS_EXACT',pairs=len(segments),segments=segments,rows=rows,scope='Complex PhysicsActor traces compare every reported field except remapped face/section identifiers and their serialization. Same-session baseline/candidate, exact restoration. Not flight/taxi/headset proof.');N.write(H/'collision-proof.json',proof);return dict(result=proof['result'],pairs=len(segments),scope=proof['scope'])
