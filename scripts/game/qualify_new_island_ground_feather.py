"""Pin the reviewed limited soil-edge correction; configure retention after native inspection."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island');NATIVE=BASE/'art-native'
OUT=BASE/'aaa05-ground-feather-qualification-1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    if '--configure' in sys.argv:
        q=read(OUT/'qualification.json');r=read(NATIVE/'aaa05-ground-feather-retain-inspect-1/result.json')
        assert r['result']=='GROUND_RETAIN_INSPECT_PASS' and r['qualification_sha256']==sha(OUT/'qualification.json')
        for path,digest in q['pins'].items():assert sha(path)==digest,path
        settings=dict(feature_id='island_02',revision=7,native_directory='/Game/SeaplaneVR/Islands/Island02/Surface_V7',
          inspection_receipt=str(NATIVE/'aaa05-ground-feather-retain-inspect-1/existing-limestone.json'),materials={},parent_code_edits={},
          intent='Retain the qualified 2..7m soil fade at actual V25 ground boundaries; reuse unchanged V6 rock and qualified GroundFeatherV1 ground parents.')
        for row in r['materials']:
            for path,digest in row['source_packages'].items():assert sha(ROOT/path)==digest,path
            settings['materials'][row['role']]=dict(source=row['instance'],name='MI_Island02_Limestone' if row['role']=='rock' else 'MI_Island02_RockyRidge',
              source_packages=row['source_packages'],source_parent_signature=row['source_parent_signature'])
        target=ROOT/'scripts/game/new_island_surfaces_v7.json';assert not target.exists()
        target.write_text(json.dumps(settings,indent=2)+'\n');print('Versioned recipe prepared; canonical unchanged.');return
    assert not OUT.exists();pins={}
    def pin(path):pins[str(path)]=sha(path)
    source=ROOT/'artifacts/islands/island_02/ground-feather-v001';manifest=read(source/'manifest.json')
    assert manifest['packed_image_reopen_verified'] and sha(Path(manifest['source']))==manifest['source_sha256']
    assert sha(source/'GroundBoundaryDistance.png')==manifest['texture_sha256']
    reopened=read(BASE/'aaa05-ground-feather-source-1/retain-image-result.json')['structuredContent']['result']
    assert reopened['result']=='GROUND_PACKED_IMAGE_REOPEN_PASS' and not reopened['dirty'] and reopened['packed'] and reopened['fake_user']
    for path in [Path(manifest['source']),source/'manifest.json',source/'GroundBoundaryDistance.png',BASE/'aaa05-ground-feather-source-1/retain-image-result.json']:pin(path)
    for path,digest in manifest['source_pins'].items():assert sha(path)==digest;pin(Path(path))
    prepared=NATIVE/'aaa05-ground-feather-prepare-1/result.json';r=read(prepared);candidate=r['targets']['EDGE']
    assert r['source_sha256']==manifest['source_sha256'] and candidate['compile_errors']==[];pin(prepared)
    for path,digest in candidate['packages'].items():assert sha(ROOT/path)==digest;pin(ROOT/path)
    reviews=[]
    for run,view in [('aaa05-ground-feather-baseline-1','cliff_crown_transition'),('aaa05-ground-feather-view-1','cliff_crown_transition'),
      ('aaa05-ground-feather-aerial-baseline-1','whole_island'),('aaa05-ground-feather-aerial-1','whole_island')]:
        file=NATIVE/run/(view+'.png');assert file.stat().st_size>100000;pin(file);pin(NATIVE/run/'result.json');reviews.append(str(file))
    for run in ('aaa05-ground-feather-view-1','aaa05-ground-feather-aerial-1','aaa05-ground-feather-cost-1','aaa05-ground-feather-motion-1'):
        file=NATIVE/run/'result.json';r=read(file)
        assert r['result'] in ('GROUND_DIAGNOSTIC_RESTORED','SHORE_DIAGNOSTIC_PASS') and r['error'] is None and r['restore_errors']==[]
        assert r.get('dirty_after',[])==[];pin(file)
    cost=NATIVE/'aaa05-ground-feather-cost-1/performance.json';performance=read(cost);assert performance['result']=='GROUND_COST_ANALYZED';pin(cost)
    for profile in performance['profiles']:
        file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/profile['file'];assert sha(file)==profile['sha256'];pin(file)
    motion=NATIVE/'aaa05-ground-feather-motion-1';frames=sorted(motion.glob('native-*.png'));assert len(frames)==56
    for file in frames:pin(file)
    for i in (0,18,36,55):reviews.append(str(motion/f'native-{i:03d}.png'))
    result=dict(result='GROUND_BOUNDARY_QUALIFIED_LIMITED',candidate=candidate,pins=pins,reviewed_images=reviews,
      visual_finding='Long straight brown streaks recede in matched close/aerial images; interior soil remains. Four sampled lateral frames show no conspicuous new soil seam or swimming.',
      limitation='Limited monoscopic editor review and affected cost, not all-view, played, packaged, headset or AAA acceptance. Bare slopes, repetitive cliffs,589 coarse plants, shore/water/jetty/lighting gaps remain.',
      cost=performance['candidate_minus_baseline'],performance_finding='No reliable overall GPU improvement; zero draw-call delta. Allocation delta zero is not proof of no added texture memory.',
      motion_frames=56,retention_scope='17 ground slots; preserve all geometry,822 plant poses, home island, water, real arch and jetty.')
    OUT.mkdir();(OUT/'qualification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(result=result['result'],pins=len(pins),reviewed_images=len(reviews))))
if __name__=='__main__':main()
