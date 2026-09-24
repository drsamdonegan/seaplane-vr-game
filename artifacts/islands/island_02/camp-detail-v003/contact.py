"""Focused checks for the revised tent; not a played-route certification."""
import json,collections
def run(N,s,H):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);probe=N.module('probe_journey_spawn');layout=N.config();world=ed.get_editor_world();c=U.find_object(None,s['cp']);actor=c.get_owner()
 rows=[]
 for p in json.loads((H.with_name('arrival-camp-v001')/'placements.json').read_text())['contacts']:
  q=N.local_world(layout,p['position']);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,q+U.Vector(0,0,300),q-U.Vector(0,0,600),U.Name('PhysicsActor'),True,[actor],U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=hit['impact_point_cm'][2]-p['ground']*100;assert abs(error)<.1;rows.append(dict(kind='peg_ground',hit=hit,error_cm=error))
 old=U.load_asset(s['before']['actors'][actor.get_path_name()]['components'][s['cp']]['mesh']);new=c.static_mesh;flags={}
 for prop in ('collision_trace_flag','double_sided_geometry'):
  a=old.get_editor_property('body_setup').get_editor_property(prop);b=new.get_editor_property('body_setup').get_editor_property(prop);assert a==b;flags[prop]=str(b)
 def triangles(v):return collections.Counter(tuple(sorted(tuple(round(n,3) for n in (v[0][idx].x,v[0][idx].y,v[0][idx].z)) for idx in v[1][i:i+3])) for i in range(0,len(v[1]),3))
 supports=[]
 for section in range(2,6):
  a=triangles(U.ProceduralMeshLibrary.get_section_from_static_mesh(old,0,section));b=triangles(U.ProceduralMeshLibrary.get_section_from_static_mesh(new,0,section));assert not (a-b)
  if section<5:assert a==b
  supports.append(dict(section=section,original_triangles=sum(a.values()),new_triangles=sum(b.values()),every_original_triangle_retained=True))
 vertices=U.ProceduralMeshLibrary.get_section_from_static_mesh(new,0,0)[0];point=min(vertices,key=lambda p:abs(p.x-80)+abs(p.y));q=c.get_world_transform().transform_location(point)
 hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,q+U.Vector(0,0,30),q-U.Vector(0,0,50),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==actor.get_path_name();rows.append(dict(kind='roof_collision',hit=hit))
 r=dict(result='CAMP03_FOCUSED_CONTACT_PASS',peg_samples=6,prop_collision_samples=1,supports=supports,flags=flags,rows=rows,scope='Six unchanged peg-ground samples; original floor/pole/rope/steel triangles retained, additional eyelets only in steel; one roof collision hit. Not whole-route or headset acceptance.');N.write(H/'contact-check.json',r);return r
