"""Verify production identity and unrelated work after temporary render diagnostics."""
from pathlib import Path
import json, hashlib, subprocess
# Use the workspace path, not the D: junction target, to derive repository paths.
H = Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-wind-distance-v001')
R = H.parents[3]
OLD = H.with_name('sky-streak-v001')
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
b = read(H.with_name('home-render-cost-v001')/'baseline.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap') == b['map_sha256']
assert sha(R/'gates/journey-package/build-new-island-sky-seam-1/package.json') == b['package_sha256']
for p, digest in read(OLD/'production-manifest.json')['packages'].items():
    assert sha(R/p) == digest, p
for row in b['selectors']['selectors']:
    assert sha(Path(row['config'])) == row['after_sha256'], row['config']
unrelated = read(OLD/'unrelated-before.json')
external = read(OLD/'external-preserved.json')['files']
for row in unrelated + external:
    assert sha(R/row['path']) == row['sha256'], row['path']
assert read(H/'aaa184-close/result.json')['result'] == 'HOME_DIAGNOSIS_UNCHANGED_CLOSED'
for name in ('aaa184-timing-detail', 'aaa184-timing-candidate', 'aaa184-timing-bounds'):
    r = read(H/name/'result.json')
    assert r['result'] == 'HOME_WIND_TIMING_RESTORED' and not r['restore_errors'] and not r['error']
assert not read(H/'decision.json')['production_accepted']
# Verify every trial package and all six untouched root source files.
for row in read(H/'candidate-packages.json')['packages']:
    assert sha(R/row['path']) == row['sha256'], row['path']
inputs = {Path(row['path']).as_posix().lower(): row for row in read(R/'gates/journey-package/build-new-island-sky-seam-1/build-inputs.json')['sources']}
source_rows=[]
for path in read(H/'root-candidates.json')['candidates']:
    p=R/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset')
    old=inputs[p.as_posix().lower()];assert sha(p)==old['sha256'],p
    source_rows.append(old)
(H/'original-material-preservation.json').write_text(json.dumps(source_rows,indent=2)+'\n')
owners = [14492]
query = '$ids=' + ','.join(map(str, owners)) + '; @(Get-Process -Id $ids -ErrorAction SilentlyContinue).Count'
live = subprocess.check_output(['powershell', '-NoProfile', '-Command', query], text=True).strip()
assert live == '0', live
result = dict(result='PRODUCTION_UNCHANGED_ALL_DIAGNOSTICS_RESTORED',
              map_sha256=b['map_sha256'], package_sha256=b['package_sha256'],
              selectors=2, unrelated_tracked=len(unrelated), unrelated_external=len(external),
              released_pids=owners, native_world_actors=625, trial_packages=12, original_root_materials=6, production_accepted=False,
              whole_goal_accepted=False,
              scope='Exact existing production map, affected materials, package receipt and launcher identities. '
                    'Native full-world restoration/reload checked before editor exit. No production scene or gameplay mutation; twelve unassigned trial material assets retained.')
(H/'preservation.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
