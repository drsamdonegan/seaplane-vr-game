"""One measured aircraft berth translation; unchanged assets, gangway and dock floors."""
from pathlib import Path
import copy,gzip,json,os,re,shutil
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/environment-gates/native/beachprofile1-fresh-close-1')
STATE=ROOT/'scripts/game/lagoon_berth_clearance.json'
DX=25.

def main(B,mode,run_id):
    assert re.fullmatch(r'[a-z0-9-]{1,80}',run_id)
    S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id;out.mkdir(exist_ok=False)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    assert not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==S.MAP
    old=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));pins=S.read(BASE/'result.json')['packages']
    before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
    path=next(k for k in old['actors'] if 'BP_S21_JourneyFixture_C_0' in k)
    p=S.read(STATE) if STATE.exists() else dict(stage='DEFINED',delta_cm=[DX,0,0],actor=path)
    assert p['actor']==path and p['delta_cm']==[DX,0,0]
    def verify(shift):
        after=O.observe(U,N);normal=copy.deepcopy(after);a=normal['actors'][path];original=old['actors'][path]
        def normalize(actual,expected):
            wanted=list(expected);wanted[0]+=shift
            assert max(abs(x-y) for x,y in zip(actual,wanted))<.001,(actual,wanted)
            return copy.deepcopy(expected)
        a['transform']=normalize(a['transform'],original['transform'])
        for cp,c in a['components'].items():
            if 'world_transform' in c:c['world_transform']=normalize(c['world_transform'],original['components'][cp]['world_transform'])
            if cp.endswith('.PhysicsBody') and 'relative_transform' in c:c['relative_transform']=normalize(c['relative_transform'],original['components'][cp]['relative_transform'])
        S.compare_world(normal,old,N.C);return after
    assert A.packages()==p.get('saved_packages',pins),'Exact saved content'
    verify(DX if p['stage'] in ['PREVIEW','SAVED'] else 0)
    if mode=='PREVIEW':
        assert p['stage']=='DEFINED' and not O.dirty_package_names(U)
        analysis=S.read(ROOT/'gates/environment-art-next/lagoon-player1-ramp-analysis-shift25.0.json');assert analysis['berth_dx_cm']==DX and len(analysis['angles'])==182 and not analysis['hits']
        target=U.load_object(None,path);position=target.get_actor_location();position.x+=DX
        target.modify();assert target.set_actor_location(position,False,True)
        p.update(stage='PREVIEW',preview_pid=os.getpid());F.write(STATE,p)
    elif mode=='SAVE':
        assert p['stage']=='PREVIEW' and p.get('boarding_and_full_ramp_verified') and p.get('visual_reviewed')
        verify(DX);mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        shutil.copy2(mapfile,out/'map-before.umap');assert level.save_current_level()
        p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages());F.write(STATE,p)
        assert {k:v for k,v in p['saved_packages'].items() if not k.endswith('Maps/L_IslandJourney_V1.umap')}=={k:v for k,v in pins.items() if not k.endswith('Maps/L_IslandJourney_V1.umap')}
    elif mode=='AUDIT':assert p['stage']=='SAVED' and p['save_pid']!=os.getpid() and not O.dirty_package_names(U)
    elif mode!='INSPECT':raise RuntimeError('Declared berth operation required')
    after=verify(DX if p['stage'] in ['PREVIEW','SAVED'] else 0);F.world_file(out/'world-after.json.gz',after)
    r=dict(result='BERTH_'+mode+'_PASS',pid=os.getpid(),stage=p['stage'],delta_cm=p['delta_cm'],packages=A.packages(),dirty=O.dirty_package_names(U),scope='Single aircraft world translation; all component relative frames and other scene state preserved. Native boarding and ramp movement required.')
    F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
