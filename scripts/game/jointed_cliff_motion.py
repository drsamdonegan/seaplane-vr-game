"""Finite editor-camera cliff approach; captured mono frames are not headset footage."""
from pathlib import Path
import importlib.util,json,os,time,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_deck_motion_binding',ROOT/'scripts/game/continuous_cliff_native.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
KEY='_seaplane_jointed_cliff_motion'

def camera(value):
    p,r=value;return [p.x,p.y,p.z,r.pitch,r.yaw,r.roll]

def main(mode,run_id):
    S.require(mode in ['START','STATUS','CANCEL'] and run_id in ['jointed7-motion-1','jointed8-motion-1','jointed9-motion-1','jointed10-motion-1','jointed15-motion-1','jointed16-motion-1','jointed19-motion-1','jointed20-motion-1','jointed21-motion-1','jointed22-motion-1','jointed25-motion-1','jointed26-motion-1','jointed28-motion-1','jointed30-motion-1','jointed31-motion-1','jointed32-motion-1','jointed33-motion-1','jointed34-motion-1','jointed36-motion-1','jointed38-motion-1','jointed40-motion-1','jointed41-motion-1','jointed42-motion-1','jointed43-motion-1','jointed44-motion-1'],'One final cliff approach review per selected source')
    state=getattr(U,KEY,{})
    if mode!='START':
        S.require(state and state['run_id']==run_id,'Known motion session')
        if mode=='CANCEL' and state['active']:state['finish']('Cancelled before finite route completed')
        return json.dumps(dict(active=state['active'],result=state['r']['result']))
    S.require(not state and not getattr(U,'_seaplane_jointed_cliff_cost',{}).get('active'),'Exclusive finite review')
    p=S.read(B.PROFILE);base=__import__('json').loads(__import__('gzip').decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));S.require(p['stage'] in ['PREVIEW','SAVED'],'Saved or preview cliff material required')
    before=B.verify(p,base);packages=A.packages();dirty=O.dirty_package_names(U)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    out=Path(p.get('motion_storage_root',ROOT/'gates/mcp'))/run_id;S.require(not out.exists(),'Fresh motion evidence');out.mkdir(parents=True)
    r=dict(result='RUNNING',pid=os.getpid(),scope='Continuous native editor-camera approach at standing eye height, sparse serial mono viewport captures; no playable collision, continuous video or stereo acceptance.',path_cm=p.get('motion_path_cm',[[4880.409,-18466.071,295],[5480.409,-18000.071,295]]),rotation_deg_start=p.get('motion_rotation_start',[14,-65,0]),rotation_deg_end=p.get('motion_rotation_end',[35,-65,0]),warmup_seconds=4,movement_seconds=30,hold_seconds=3,original_camera=camera(original),samples=[],AAA_accepted=False)
    state=dict(active=True,run_id=run_id,r=r,started=time.perf_counter(),handle=None,last_sample=-1,in_tick=False);setattr(U,KEY,state)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game)
            N.C.equal(camera(editor.get_level_viewport_camera_info()),camera(original),'Restore viewport camera')
            S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==packages and O.dirty_package_names(U)==dirty,'Preserve preview and saved bytes')
        except Exception as e:failures.append(str(e))
        r.update(result='JOINTED_CLIFF_MOTION_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)
    state['finish']=finish
    def tick(delta):
        if state['in_tick']:return
        state['in_tick']=True
        try:
            now=time.perf_counter()-state['started']
            if now>=37:finish();return
            t=max(0,min(1,(now-4)/30));pos=[a+(b-a)*t for a,b in zip(*r['path_cm'])];rot=[a+(b-a)*t for a,b in zip(r['rotation_deg_start'],r['rotation_deg_end'])];pose=(U.Vector(*pos),U.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))
            editor.set_level_viewport_camera_info(*pose);level.editor_invalidate_viewports()
            if now-state['last_sample']>=.2:r['samples'].append(dict(seconds=now,pose=camera(pose),engine_frame=U.SystemLibrary.get_frame_count()));state['last_sample']=now
        except Exception:finish(traceback.format_exc())
        finally:state['in_tick']=False
    level.editor_set_game_view(True);state['handle']=U.register_slate_post_tick_callback(tick);F.write(out/'result.json',r)
    return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
