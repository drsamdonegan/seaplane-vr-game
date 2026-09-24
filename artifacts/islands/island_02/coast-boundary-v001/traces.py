import json
def run(N,s,H,out):
 U=N.U;P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);eye,rotation=ed.get_level_viewport_camera_info();rows=[]
 def hit(a,b):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
 for row in json.loads((H/'pixel-probes.json').read_text()):
  p=U.Vector(**row['world']);direction=(p-eye);end=eye+direction*1.001;surface=eye+direction*(eye.z/(eye.z-p.z));a=U.Vector(surface.x,surface.y,5);b=U.Vector(surface.x,surface.y,-5000)
  trace=hit(eye,end);column=hit(a,b);d=surface-U.Vector(234000,312000,0)
  rows.append(dict(pixel=row['pixel'],view_hit=trace,column_hit=column,water_surface_cm=[surface.x,surface.y,surface.z],water_local_m=[(.8*d.x-.6*d.y)/100,(.6*d.x+.8*d.y)/100],view_ray_m=(p-surface).length()/100,scene_vertical_m=-p.z/100))
 N.write(H/'native-boundary-traces.json',dict(camera=str(eye),rows=rows));return dict(result='BOUNDARY_TRACED',rows=rows)
