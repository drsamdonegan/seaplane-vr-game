"""Read-only confirmation of the delivered boulders and current build selection."""
from pathlib import Path
import gzip, hashlib, json

H = Path(__file__).parent
R = H.parents[3]
C = H.with_name('camp-review-v001')
B = H.with_name('coastal-boulders-v001')
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
manifest = read(C / 'production-manifest.json')
map_file = R / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(map_file) == manifest['map_sha256']
world = json.loads(gzip.decompress((C / 'production-world.json.gz').read_bytes()))
names = {r['name'] for r in read(B / 'placements.json')['placements']}
rocks = {k: v for k, v in world['actors'].items() if v['label'] in names}
assert len(rocks) == len(names) == 15
assert all(not v['hidden'] for v in rocks.values())
selectors = read(C / 'launcher-selection.json')['selectors']
for row in selectors:
    config = Path(row['config'])
    assert sha(config) == row['after_sha256']
    assert read(config)['packaged_build'] == row['selected_package']
    assert (Path(row['selected_package']) / 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file()
result = dict(result='DELIVERED_COASTAL_ROCKS_RETAINED', rocks=15,
              map_sha256=manifest['map_sha256'], selectors=2,
              scope='Current map hash and saved actor inventory match delivered evidence; launcher selections unchanged. No fresh gameplay or complete archive revalidation.',
              whole_goal_accepted=False)
(H / 'coastal-retention.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
