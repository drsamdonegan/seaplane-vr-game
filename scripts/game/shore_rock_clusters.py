"""Review a smaller set of existing submerged rocks to restore sandy openings."""
from pathlib import Path
import copy,gzip,json,os,traceback
import unreal as U

def main(B,mode,run_id):
    S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
    profile=Path(__file__).resolve().parents[2]/'scripts/game/shore_rock_clusters.json'
    p=S.read(profile);out=Path(p['native_evidence_storage_root'])/run_id
    S.require(mode in ['PREVIEW','RESTORE','SAVE','AUDIT','CLOSE'] and not out.exists(),'Fresh cluster review action');out.mkdir()
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=Path(p['baseline']);world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));pins=S.read(base/'result.json')['packages']
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==S.MAP,'Production editor')
        S.require(A.packages()==p.get('saved_packages',pins),'Exact saved package checkpoint')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only declared preview dirt')
        def verify():
            now=O.observe(U,N);normal=copy.deepcopy(now)
            for g in p['groups']:
                row=normal['actors'][g['actor']]['components'][g['component']];old=world['actors'][g['actor']]['components'][g['component']]
                selected=p['stage'] in ['PREVIEW','SAVED'];indices=g['keep'] if selected else list(range(len(g['original'])))
                actual=row['instance_local_transforms'];S.require(len(actual)==len(indices),'Declared rock count')
                for t,i in zip(actual,indices):
                    e=g['original'][i];S.require(max(abs(a-b) for a,b in zip(t[:3]+t[7:],e[:3]+e[7:]))<.002 and abs(sum(a*b for a,b in zip(t[3:7],e[3:7])))>.999999,'Retained pose and scale unchanged')
                for k in ['instance_count','instance_local_transforms','instance_transforms_sha256']:row[k]=old[k]
            S.compare_world(normal,world,N.C);return now
        before=verify();F.world_file(out/'world-before.json.gz',before)
        def bind(selected):
            # Prepare every transform before touching native arrays.
            prepared=[]
            for g in p['groups']:
                c=U.load_object(None,g['component']);S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.cast_shadow,'Render-only submerged detail')
                S.require(before['actors'][g['actor']]['components'][g['component']]['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.],'World aligned existing owner')
                rows=[]
                for i in (g['keep'] if selected else range(len(g['original']))):
                    a=g['original'][i];t=U.Transform();t.translation=U.Vector(*a[:3]);t.rotation=U.Quat(*a[3:7]);t.scale3d=U.Vector(*a[7:]);rows.append(t)
                prepared.append((c,rows))
            for c,rows in prepared:
                c.modify();c.clear_instances();c.add_instances(rows,False,False,False);S.require(c.get_instance_count()==len(rows),'Selected native instances')
        if mode=='PREVIEW':
            S.require(p['stage']=='DEFINED','One bounded preview');bind(True);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview');bind(False);p['stage']='RESTORED';verify();S.require(level.save_current_level(),'Restore saved map');p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved'),'Inspected improvement required');verify();S.require(level.save_current_level(),'Explicit reviewed scene save');p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh editor persistence');level.editor_set_game_view(True)
        after=verify();F.world_file(out/'world-after.json.gz',after)
        current=A.packages();S.require(all(current[k]==v for k,v in pins.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap'),'Every non-map package unchanged')
        r.update(result='SHORE_ROCK_CLUSTERS_'+mode+'_PASS',packages=current,removed=sum(len(g['removed']) for g in p['groups']),retained=sum(len(g['keep']) for g in p['groups']),stage=p['stage'],dirty=O.dirty_package_names(U))
        F.write(profile,p)
        if mode=='CLOSE':
            S.require(not O.dirty_package_names(U),'Clean close');U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    return json.dumps(dict(result=r['result'],error=r.get('error'),receipt=str(out/'result.json')))
