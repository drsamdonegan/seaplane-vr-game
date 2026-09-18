"""Compare actual native complex-collision surfaces with source shelf probes."""
from pathlib import Path
import json
H=Path(__file__).parent
def run(N,s,out):
 U=N.U;q=json.loads((H/'native-contact-config.json').read_text());m=json.loads((H/'export-manifest.json').read_text());assert q['source_sha256']==m['source_sha256'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a.get_path_name()!=s['actor']];rows=[]
 for x,y,before,expected in q['surface_samples']:
  hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,5]),N.local_world(p,[x,y,-55]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False);rec=P.hit_record(U,hit);actual=rec['impact_point_cm'][2]/100 if rec['blocking_hit'] else None;rows.append(dict(x=x,y=y,source=expected,native=actual,error=abs(actual-expected) if actual is not None else None))
 errors=[r['error'] for r in rows];N.write(out/'surface-contacts.json',rows);assert all(e is not None and e<=q['tolerance_m'] for e in errors),'Native/source collision mismatch'
 r=dict(result='BEACH_PROFILE2_NATIVE_SURFACES_PASS',source_sha256=m['source_sha256'],rays=len(rows),maximum_surface_error_m=max(errors),tolerance_m=q['tolerance_m'],scope='Actual complex collision against exact source BVH samples. Accepted cliff and all other actors ignored only for this surface-fidelity comparison; separate full-world route sweeps cover clearance.');N.write(H/'native-contacts.json',r);return r
