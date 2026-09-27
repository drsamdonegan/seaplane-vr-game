from pathlib import Path
import json,math
H=Path(__file__).parent

def main(N,s,world):
 U=N.U;Q=N.module('probe_journey_spawn');actors=U.get_editor_subsystem(U.EditorActorSubsystem);allowed={row['actor'] for t in s['targets'] for row in t['matches'] if 'COLQ' in row['label']};ignored=[a for a in actors.get_all_level_actors() if a.get_path_name() not in allowed];inputs=json.loads((H/'root-support17.json').read_text());allroots=[]
 for ap,a in s['before']['actors'].items():
  for cp,c in a['components'].items():
   if c.get('observable_render_eligible') and any('HomeRoot' in m for m in c.get('materials',[]) if m):
    allroots.extend((cp,i,tr[:3]) for i,tr in enumerate(c['instance_local_transforms']))
 def ground(x,y):
  hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,10000),U.Vector(x,y,-1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
  return hit if hit.get('blocking_hit') and hit['impact_normal'][2]>.90 else None
 rows=[];failed=[];chosen=[]
 for item in inputs['rows']:
  cp=item['component'];idx=item['instance'];old=item['transform'];x,y,z=old[:3];rad=math.hypot(x,y+19525);ux=x/rad;uy=(y+19525)/rad;original_hit=next((r['old_height_m']*100 for r in item['changes'] if r['offset']==[0,0]),z);offset=max(-25,min(25,z-original_hit));choices=[]
  for distance in [0,150,300,450,600,800,1000,1300,1600,2000]:
   for tangent in [0,-150,150,-300,300]:
    if distance==0 and tangent!=0:continue
    px=x-ux*distance-uy*tangent;py=y-uy*distance+ux*tangent;points=[]
    for dx,dy in [(0,0),(80,0),(-80,0),(0,80),(0,-80)]:
     hit=ground(px+dx,py+dy)
     if hit is None:break
     points.append(hit['impact_point_cm'])
    if len(points)!=5:continue
    heights=[p[2] for p in points]
    if max(heights)-min(heights)>45:continue
    nearest=min((math.hypot(px-p[0],py-p[1]) for oc,oi,p in allroots if (oc,oi)!=(cp,idx)),default=1e10)
    nearest=min(nearest,min((math.hypot(px-p[0],py-p[1]) for p in chosen),default=1e10))
    if nearest<100:continue
    pz=min(heights)+offset
    if pz<z-150:continue # Keep rim trees near the wooded crest, not a lower rock shelf.
    score=distance**2+tangent**2+.10*(pz-z)**2;choices.append((score,[px,py,pz],points,nearest))
   if choices and distance>=min(math.hypot(c[1][0]-x,c[1][1]-y) for c in choices)+300:break
  if not choices:failed.append(dict(component=cp,instance=idx));continue
  score,new,points,nearest=min(choices);chosen.append(new);rows.append(dict(component=cp,actor=item['actor'],instance=idx,old_transform=old,new_transform=new+old[3:],support_points_cm=points,neighbor_clearance_cm=nearest,translation_cm=math.dist(old[:3],new)))
 result=dict(result='ROOT_RESEATING_PROPOSAL',rows=rows,failed=failed,affected=len(inputs['rows']),maximum_translation_cm=max((r['translation_cm'] for r in rows),default=0),source_persistence_required=True,visual_review_required=True);(H/'root-proposal.json').write_text(json.dumps(result,indent=2));return dict(result=result['result'],proposed=len(rows),failed=len(failed),maximum_translation_cm=result['maximum_translation_cm'])
