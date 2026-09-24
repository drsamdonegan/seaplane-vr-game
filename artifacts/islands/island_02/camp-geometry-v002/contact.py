"""Focused native contact/collision inspection, never a played-route claim."""
import json
def run(N,s,H):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);probe=N.module('probe_journey_spawn');layout=N.config();world=ed.get_editor_world()
 actors=[U.find_object(None,p).get_owner() for p in s['targets'].values()]
 rows=[]
 for p in json.loads((H.with_name('arrival-camp-v001')/'placements.json').read_text())['contacts']:
  q=N.local_world(layout,p['position']);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,q+U.Vector(0,0,300),q-U.Vector(0,0,600),U.Name('PhysicsActor'),True,actors,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=hit['impact_point_cm'][2]-p['ground']*100;assert abs(error)<.1,error;rows.append(dict(source=p,hit=hit,source_ground_error_cm=error))
 # Preserved source polygons may receive different diagonals during FBX triangulation.
 # Compare their unique vertices and triangle count; retain area/signature differences.
 preserved=[]
 for key,cp in s['targets'].items():
  c=U.find_object(None,cp);oldpath=s['before']['actors'][c.get_owner().get_path_name()]['components'][cp]['mesh'];old=U.load_asset(oldpath);new=c.static_mesh
  for prop in ('collision_trace_flag','double_sided_geometry'):assert new.get_editor_property('body_setup').get_editor_property(prop)==old.get_editor_property('body_setup').get_editor_property(prop)
  if key=='TENT':
   for section in range(2,6):
    a=U.ProceduralMeshLibrary.get_section_from_static_mesh(old,0,section);b=U.ProceduralMeshLibrary.get_section_from_static_mesh(new,0,section)
    def signatures(v):
     return sorted(tuple(sorted(tuple(round(n,3) for n in (v[0][idx].x,v[0][idx].y,v[0][idx].z)) for idx in v[1][i:i+3])) for i in range(0,len(v[1]),3))
    def vertices(v):return sorted(set(tuple(round(n,3) for n in (p.x,p.y,p.z)) for p in v[0]))
    def area(v):return sum(U.Vector.cross(v[0][v[1][i+1]]-v[0][v[1][i]],v[0][v[1][i+2]]-v[0][v[1][i]]).length()*.5 for i in range(0,len(v[1]),3))
    row=dict(section=section,old_triangles=len(a[1])//3,new_triangles=len(b[1])//3,triangle_signatures_equal=signatures(a)==signatures(b),unique_vertices_equal=vertices(a)==vertices(b),old_area_cm2=area(a),new_area_cm2=area(b));preserved.append(row);N.write(H/'support-diagnostic.json',preserved)
    assert row['unique_vertices_equal'],row
    assert row['old_triangles']==row['new_triangles'],row
  # One vertical hit on the actual prop; sample from current mesh surface vertex.
  v=U.ProceduralMeshLibrary.get_section_from_static_mesh(new,0,0)[0];point=max(v,key=lambda p:p.z);q=c.get_world_transform().transform_location(point);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,q+U.Vector(0,0,20),q-U.Vector(0,0,50),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==c.get_owner().get_path_name(),(key,hit);rows.append(dict(prop=key,collision_hit=hit))
 result=dict(result='CAMP04_FOCUSED_CONTACT_PASS',peg_samples=6,prop_collision_samples=2,preserved_supports=preserved,rows=rows,scope='Peg seating, unchanged unique floor/pole/guy/peg vertices at .001cm quantization and triangle counts, copied collision flags and two prop collision samples. Support triangulation is not identical; area differences retained. Does not certify navigation, motion, performance or headset play.')
 N.write(H/'contact-check.json',result);return result
