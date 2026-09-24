"""Archive the completed native study and verify the closed canonical checkpoint."""
from pathlib import Path
import hashlib,json,shutil,struct,zipfile,zlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
CONTROL=ROOT/'gates/mcp/aaa04-shore-transition-native-1'
AUDIT=ROOT/'docs/audits/new-island/2026-09-16-shore-transition-study'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def png(p):
    b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;last=None
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0];kind=b[i+4:i+8];payload=b[i+8:i+8+n]
        assert zlib.crc32(kind+payload)&0xffffffff==struct.unpack('>I',b[i+8+n:i+12+n])[0]
        i+=12+n;last=kind
    assert last==b'IEND' and i==len(b) and struct.unpack('>II',b[16:24])==(1280,900)
    return dict(bytes=len(b),sha256=sha(p),dimensions=[1280,900])

def main():
    owners=read(CONTROL/'final-ownership.json');assert not owners['owners'] and not owners['listeners']
    restore=read(BASE/'aaa04-transition-cap-restore-1/result.json');assert restore['result']=='SHORE_CAP_EXACT_WORLD_RESTORED' and restore['canopy']['plants']==822
    close=Path('D:/SeaplaneVR-Authoring/new-island/native/aaa04-transition-close-1');assert read(close/'result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert 'LogExit: Exiting.' in (CONTROL/'editor.log').read_text(errors='replace')
    assert 'httpx.ReadError' in (CONTROL/'aaa04-transition-close-1-client.log').read_text(errors='replace')
    checks={
     'aaa04-transition-check-1':'SHORE_TRANSITION_CHECK_PASS',
     'aaa04-transition-cap-check-1':'SHORE_CAP_CHECK_PASS_UNSAVED',
     'aaa04-transition-depth-check-1':'SHORE_DEPTH_PREVIEW_CHECK_PASS',
     'aaa04-transition-restore-1':'SHORE_TRANSITION_RESTORED_TO_DEPTH_PREVIEW',
     'aaa04-transition-depth-old-1':'SHORE_DEPTH_OLD_BINDING_RESTORED',
    }
    for run,result in checks.items():
        row=read(BASE/run/'result.json');assert row['pid']==1388 and row['result']==result
    for run in ('aaa04-transition-motion-1','aaa04-transition-cost-close-1','aaa04-transition-cost-aerial-1'):
        r=read(BASE/run/'result.json');assert r['result']=='SHORE_REVIEW_PASS' and not r['restore_errors']
    prepared=read(HERE/'prepared.json');assets={}
    for config in (prepared,read(HERE.parent/'shore-depth-v001/prepared.json')):
        for name,digest in config['packages'].items():assert sha(ROOT/name)==digest;assets[name]=digest
    pins={
     'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e',
     'artifacts/islands/island_02/massing-v031/DriftwoodCove_Massing.blend':'269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348',
     'artifacts/islands/island_02/canopy-v022/DriftwoodCove_Canopy.blend':'f6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468',
     'artifacts/islands/island_02/shore-cap-v002/DriftwoodCove_ShoreCap.blend':'10c1e2a8e480c4591fdd9b5a962789e357fcf440017ee847dde168c425d7760f',
    }
    for name,digest in pins.items():assert sha(ROOT/name)==digest
    images={p.name:png(p) for p in sorted(AUDIT.glob('*.png'))};assert len(images)==11
    motion=read(BASE/'aaa04-transition-motion-1/result.json');assert len(motion['frames'])==4
    visual=dict(result='LOCAL_SUBMERGED_TRANSITION_VISUALLY_QUALIFIED',decision='INTEGRATE_QUALIFIED_CAP_DEPTH_AND_TRANSITION_NEXT',images=images,source_pins=pins,assets=assets,
      material_scope='Six slots on sectors03/04; original dry graph nodes/settings/parameters preserved; no geometry/plant/light/jetty edits.',
      observations=[
       'The long pale straight-edged underwater strip is removed locally in the east-flank image, including with water hidden.',
       'Beach view shows a softer local shore contact. Whole-island composition and plants remain intact; the aerial difference is subtle.',
       'Some foliage textures were still resolving in the first close baseline. This is not a pixel-exact dry-image comparison.',
       'Four sparse moving-camera frames show a coherent local transition at changing angles. Their 3.0..25.3 second samples do not establish continuous motion or played/stereo acceptance.',
       'Broad smooth cliff faces, repeated beds and uniform banks remain. The full environment is not yet AAA quality.'
      ],motion_frames=motion['frames'],motion_elapsed_seconds=motion['elapsed_seconds'],cost_analysis='cost-analysis.json',
      map_saved=False,canonical_restored=True,goal_complete=False,next='Follow integration-notes.md; preserve the qualified source/cap-normal fans, matching optical atlas, all822 approved plants and complete canonical recipe consistency.')
    write(HERE/'visual-review.json',visual)
    closed=dict(result='CLOSED_CANONICAL_CHECKPOINT_VERIFIED',owners=owners,pins=pins,assets=assets,restore=restore,close=read(close/'result.json'),pending_operations=[],candidate_map_saved=False)
    write(HERE/'closed-readback.json',closed)
    write(HERE/'work-in-progress.json',dict(phase='CLOSED_QUALIFIED_CANDIDATE',controller='gates/mcp/aaa04-shore-transition-native-1',unreal_pid=None,pending=None,canonical='V31/c22 unchanged',candidate='ShoreCap_V2 + ShoreDepth_V1 + ShoreTransition_V1',next='Integrate complete versioned terrain/canopy/water checkpoint from integration-notes.md, then continue broader shoreline/geology art.'))
    for name in ('visual-review.json','cost-analysis.json','closed-readback.json','prepared.json','integration-notes.md'):
        shutil.copy2(HERE/name,AUDIT/name)
    raw=AUDIT/'raw.zip';assert not raw.exists()
    rawrows=[]
    with zipfile.ZipFile(raw,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        groups=[(CONTROL,'controller'),(close,'close')]+[(p,'native/'+p.name) for p in sorted(BASE.glob('aaa04-transition-*')) if p.is_dir()]
        for folder,prefix in groups:
            for p in sorted(folder.rglob('*')):
                if not p.is_file() or '__pycache__' in p.parts:continue
                name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);rawrows.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert z.testzip() is None
        for row in rawrows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    payload={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(AUDIT.iterdir()) if p.is_file() and p.name!='manifest.json'}
    manifest=dict(result='SHORE_TRANSITION_EVIDENCE_VERIFIED',files=payload,raw_files=rawrows,images=11,native_pid=1388,canonical_pins=pins)
    write(AUDIT/'manifest.json',manifest)
    print(json.dumps(dict(result=manifest['result'],raw_files=len(rawrows),audit_files=len(payload),images=len(images),assets=len(prepared['packages']),owners=owners['owners'])))

if __name__=='__main__':main()
