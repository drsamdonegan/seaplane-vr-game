"""Record only native integration/reopened views actually inspected in this turn."""
from pathlib import Path
import hashlib,json,sys
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
mode=sys.argv[1];assert mode in ('integration','reopened')
views=[('wide','whole_lagoon.png'),('flank','shore_flank.png')] if mode=='integration' else [('wide','whole_lagoon.png'),('aerial','whole_island.png')]
rows=[]
for view,name in views:
    label=('reopened-' if mode=='reopened' else '')+view;run='aaa04-cove-retain-'+label+'-1';p=B/run/name
    assert read(p.parent/'result.json')['result']=='CAPTURE_REQUESTED'
    assert p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    rows.append(dict(run=run,path=str(p),audit=label+'.png',sha256=sha(p),viewed=True))
if mode=='integration':
    assert read(B/'aaa04-cove-retain-check-1/result.json')['result']=='V35_CHECK_PASS'
    result=dict(decision='RETAIN_QUALIFIED_COMPACT_SHORE_COVE',images=rows,qualification_sha256=sha(H.with_name('shoreline-cove-v002')/'qualification.json'),findings=['Canonical wide and flank views preserve the smaller beach and direct cliff-water contact of the qualified source.','The V2 inward collar avoids the earlier angular role patches; the deep basin retains its earlier appearance.','Thin wet-line/reflection streaks, cliff fragments and sparse crest transitions remain unfinished. All822 approved plants stay exact.'],full_AAA_complete=False)
    target=H/'integration-review.json'
else:
    assert read(H/'retention.json')['result']=='V35_C26_SAVED_REOPENED'
    result=dict(result='REOPENED_COMPACT_SHORE_VISUALLY_PRESERVED',images=rows,finding='Reopened wide and aerial retain the reviewed shore and all approved vegetation. Existing cliff/crest/lighting/jetty defects remain open.',full_AAA_complete=False)
    target=H/'reopened-review.json'
assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n');print(target.name+' saved')
