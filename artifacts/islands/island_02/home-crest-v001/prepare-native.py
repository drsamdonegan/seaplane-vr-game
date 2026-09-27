"""Install the bounded integration modes after fresh inspection and source review."""
from pathlib import Path
H=Path(__file__).parent;P=H.with_name('home-rim-v001');Q=H.with_name('home-lagoon-unify-v001')
p=H/'native.py';t=p.read_text();assert "elif mode=='APPLY'" not in t
t=t.replace('OWNER=19168','OWNER=24700').replace(",'PlateauQ':'NavRuntime_COLQ_SM_NAV_Plateau_R','PlateauV':'NavRuntime_COLV_SM_NAV_Plateau_R'",'')
verify=(Q/'native.py').read_text();verify=verify[verify.index('def verify(s,w):'):verify.index('def main(')]
i=verify.index(" if s.get('cleaned'):");j=verify.index(" if s.get('water'):",i)
roots=(P/'native.py').read_text();roots=roots[roots.index(" if s.get('roots_applied'):"):roots.index(" if s.get('water'):")]
verify=verify[:i]+roots+verify[j:]
a=verify.index(' return dict(');verify=verify[:a]+" return dict(actors=len(w['actors']),mesh_bindings=sum(len(t['matches']) for t in s['targets']) if s.get('applied') else 0,root_translations=len(s['roots']) if s.get('roots_applied') else 0,water_material_bindings=1 if s.get('water') else 0,all_other_fields_exact=True)\n\n"
t=t.replace('def main(',verify+'def main(')
t=t.replace("s=dict(before=before,targets=targets,", "s=dict(before=before,targets=targets,meshes={},roots=read(H/'root-adjustments.json')['rows'],")
t=t.replace("assert stable(O.observe(U,V))==stable(s['before']);N.write", "verify(s,O.observe(U,V));N.write")
previous=(Q/'native.py').read_text();start=previous.index(" elif mode.startswith('IMPORT_'):");end=previous.index(" elif mode=='CLEANUP_INSPECT':",start);extra=previous[start:end]
start=extra.index('  if exists:');end=extra.index("  I=N.module('import_navigation_runtime')",start);extra=extra[:start]+"  assert not exists\n"+extra[end:]
extra=extra.replace('key!=\'Backing\'','key!=\'Backing\'')
rootmode=(P/'native.py').read_text();rootmode=rootmode[rootmode.index(" elif mode=='ROOTS':"):rootmode.index(" elif mode=='CONTACT':")]
extra+=rootmode.replace('RIDGE_PLANTS_FOLLOW_THEIR_ORIGINAL_SUPPORT','CREST_PLANTS_FOLLOW_THEIR_ORIGINAL_SUPPORT')
contact=''' elif mode=='CONTACT':
  assert s.get('applied') and s.get('roots_applied');Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');errors=[];reversed_rays=0
  for t in s['targets']:
   for row in t['matches']:
    c=U.find_object(None,row['component'])
    if c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION:continue
    target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target];samples=list(rays[t['key']])
    for plant in s['roots']:
     if plant['key']!=t['key']:continue
     p=U.Vector(*plant['support_cm']);n=U.Vector(*plant['support_normal_native']);samples.append(dict(start_cm=N.xyz(p+n*8),end_cm=N.xyz(p-n*8),expected_cm=N.xyz(p)))
    for ray in samples:
     start=U.Vector(*ray['start_cm']);end=U.Vector(*ray['end_cm']);hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
     if not hit['blocking_hit'] or math.dist(hit['impact_point_cm'],ray['expected_cm'])>=.2:
      hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,end,start,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));reversed_rays+=1
     assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit);error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error,ray,hit);errors.append(error)
  s['contacts']=True;r.update(result='CREST_TERRAIN_AND_PLANT_STATIC_CONTACTS_PASS',rays=len(errors),max_error_cm=max(errors),reverse_rays=reversed_rays,flight_tests=False)
'''
extra+=contact
reflection=(P/'native.py').read_text();reflection=reflection[reflection.index(" elif mode=='REFLECTION_INSPECT':"):reflection.index(" elif mode.startswith('POSE_'):")]
reflection=reflection.replace('HomeLagoonUnited_V1','HomeRim_V1')
for stem in ['HomeLagoon','HomeWater']:reflection=reflection.replace(stem+'06',stem+'07').replace(stem+'05',stem+'06')
reflection=reflection.replace('OfflineCapture208','OfflineCapture209').replace('HomeWoodedRim.blend','HomeNaturalCrest.blend').replace('HOME_WOODED_RIM_SAVED_REOPENED','HOME_NATURAL_CREST_SAVED_REOPENED').replace('SAVED_HOME_RIM_SESSION_CLOSED','SAVED_HOME_CREST_SESSION_CLOSED')
extra+=reflection
t=t.replace(" elif mode.startswith('GEOMETRY_'):",extra+" elif mode.startswith('GEOMETRY_'):")
# The original slots and material references are retained for every component.
t=t.replace("result='SIX_SHARED_CLIFF_AND_BACKING_MESHES_APPLIED'","result='FOUR_CREST_TERRAIN_ASSETS_APPLIED'")
p.write_text(t)
print('Four-asset crest integration prepared.')
