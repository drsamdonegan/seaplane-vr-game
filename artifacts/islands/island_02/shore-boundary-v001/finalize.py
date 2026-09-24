"""Retain completed transient diagnostics; do not change production assets."""
from pathlib import Path
import hashlib, json, shutil, subprocess
H = Path(__file__).parent
R = H.parents[3]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def write(p, value): p.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
b = read(H/'baseline.json')
runs = sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa140-*'))
assert len(runs) == 25, len(runs)
files = []
for run in runs:
    receipt = read(run/'result.json')
    assert receipt['result'] != 'FAIL' and 'error' not in receipt, run
    for p in sorted(run.iterdir()):
        if p.is_file():
            dest = H/(run.name+'-'+p.name)
            shutil.copyfile(p, dest)
            files.append(dict(source=str(p), retained=dest.name, sha256=sha(p)))
gate = R/'gates/mcp/aaa140-shore-boundary-native-1'
assert 'LogExit: Exiting.' in (gate/'editor.log').read_text(errors='replace')
for p in gate.iterdir():
    if p.is_file():
        dest = H/('native-'+p.name)
        shutil.copyfile(p, dest)
        files.append(dict(source=str(p), retained=dest.name, sha256=sha(p)))
assert read(H/'aaa140-restore-7-result.json')['result'] == 'SHORE_BOUNDARY_ORIGINAL_RESTORED'
assert read(H/'aaa140-close-1-result.json')['result'] == 'SHORE_BOUNDARY_RESTORED_CLOSED'
write(H/'raw-evidence.json', dict(result='NATIVE_DIAGNOSTICS_RETAINED', runs=25, files=files))
for name, digest in b['unrelated'].items(): assert sha(R/name) == digest, name
for row in b['external_files']: assert sha(R/row['path']) == row['sha256'], row['path']
for row in b['selectors']: assert sha(Path(row['config'])) == row['after_sha256']
s = b['saved']
for name, key in [('L_IslandJourney_V1.umap','map_sha256'), ('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:
    assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name) == s[key]
for name, digest in s['packages'].items(): assert sha(R/name) == digest, name
assert sha(Path(s['package'])) == s['package_sha256']
assert sha(Path(b['prior_full_package_check'])) == b['prior_full_package_check_sha256']
owners = subprocess.check_output(['pwsh','-NoProfile','-Command', "$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); if($p.Count){throw 'GPU owner remains'}; $l=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in 8000,9876}); if($l.Count){throw 'Listener remains'}; 'OWNERS_RELEASED'"], text=True).strip()
assert owners == 'OWNERS_RELEASED'
write(H/'preservation.json', dict(result='READ_ONLY_REVIEW_PRESERVATION_PASS', map=s['map_sha256'], selected_packages=23, unrelated=19, external=31, selectors_exact=2, prior_archive_verification=b['prior_full_package_check'], scope='Fresh map/BuiltData, selected packages, package receipt, unrelated/external files and selectors checked. Prior full archive audit linked, not rerun.', owners=owners, whole_goal_accepted=False))
preview = H.with_name('shore-review-v001')
assert sha(preview/'cliff-caustics-preview.gif') == read(preview/'preview.json')['sha256']
write(H/'findings.json', dict(result='DIAGNOSIS_COMPLETE_NO_PRODUCTION_CHANGE', defect='NI-AAA-SHORE-TRANSITION139', native_views=8, native_views_inspected=True, restored=True, current_caustics_delivered=True, whole_goal_accepted=False, next='Broader lower-only curved bathymetric grade across the local Y199 bank, with protected berth depth and actual native visual review.'))
block = '''**AAA140 — underwater boundary diagnosis complete; current caustics delivered; NI-AAA ACTIVE.**
H140=artifacts/islands/island_02/shore-boundary-v001; read REVIEW.md and findings.json.
Eight native beach-back diagnostic views inspected. Water-hidden retains the band;
neutral beach slots1/3 remove it, neutral deeper-volume slot4 does not. It lies within
the beach material, rather than at its join to the deeper volume. Transient no-depth
and soft-depth600 tests washed out the shallows and were rejected as fixes.
Retained source profiles show a steep bank beginning near straight localY199;
continuous faces steepen up to35 degrees. Depth tint accentuates the bank. The graph
multiplies absorption tint into textured bed; it does not simply erase the texture.
NEXT trial a broader curved, lower-only underwater grade beyond that old authoring
boundary, preserving berth depth and route clearance; judge native views before
promotion. Do not repeat AAA133 narrow retreat or conflate the separate arch edge.
No source/asset/map/package/launcher changes. All transient overrides restored;
editor8828 exited cleanly, listeners released. Mapd4d8b1da,23selected packages,
19unrelated/31external files and2selectors verified. Prior full archive audit linked.
Both launchers retain canopy-distance-1. The requested flowing cliff caustics are
already delivered; shore-review-v001/cliff-caustics-preview.gif is a retained native
motion preview of the effect, not a newly captured view of all current environment art.
Final user visual acceptance, played arrival/berth and stereo performance remain open.

'''
p = R/'docs/goals/GAME-STATE.md'
t = p.read_text(encoding='utf-8'); i = t.index('**AAA140'); j = t.index('**AAA139',i)
p.write_bytes((t[:i]+block+t[j:]).encode('utf-8'))
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode('utf-8'))
print('Diagnostics retained, production preserved, owners released, caustics preview verified.')
