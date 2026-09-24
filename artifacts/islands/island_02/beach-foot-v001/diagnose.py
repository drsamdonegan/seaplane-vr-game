import json
def run(N,s,H,out):
 U=N.U;p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');rows=[]
 for x in [-28,-26,-24,-22]:
  for z in [1.7,2.0,2.3,2.6,3.0]:
   start=N.local_world(p,[x,231,z]);end=N.local_world(p,[x,240,z]);hit=U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);r=P.hit_record(U,hit)
   if r['blocking_hit']:
    a,b,z0=r['impact_point_cm'];dx=a-234000;dy=b-312000;r['island_local_m']=[(.8*dx-.6*dy)/100,(.6*dx+.8*dy)/100,z0/100]
    c=U.find_object(None,r['component'])
    if hasattr(c,'get_material_from_collision_face_index'):
     value=c.get_material_from_collision_face_index(r['face_index']);r['face_material']=N.module('probe_production_water').encode(value)
   rows.append(dict(start_local=[x,231,z],end_local=[x,240,z],hit=r))
 receipt=dict(result='BEACH_FOOT1_NATIVE_CONTACT_RAYS',rows=rows);N.write(H/'contact-traces.json',receipt);return dict(result=receipt['result'],rays=len(rows))
