from pathlib import Path
import os,json,gzip,math,runpy,traceback
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001');KEY='_aaa216_rim_geology'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode in ('OPEN','INSPECT'):
  w=O.observe(U,V);expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()));assert stable(w)==stable(expected)
  if mode=='OPEN':
   assert s is None;s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0))
  else:assert s and stable(w)==stable(s['before'])
  rows=[]
  for ap,a in w['actors'].items():
   for cp,c in a['components'].items():
    if any(n in (c.get('mesh') or '') for n in ['HomeRimJoin_','HomeCrest_Plateau','HomeCoastFaired']):
     comp=U.find_object(None,cp);m=comp.static_mesh;rows.append(dict(actor=ap,label=a['label'],component=cp,facts=c,triangles=m.get_num_triangles(0)))
  originals=read(P/'original-assets.json');originals.update(read(P/'saved-manifest.json')['packages'])
  for p,d in originals.items():assert N.sha(N.ROOT/p)==d,p
  N.write(H/'original-assets.json',originals);N.write(H/'inspection.json',rows);r.update(result='CURRENT_HOME_UPPER_COAST_INSPECTED',components=rows)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READONLY_RIM_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 assert stable(O.observe(U,V))==stable(s['before']);N.write(H/(run_id+'.json'),r);return json.dumps(r)
