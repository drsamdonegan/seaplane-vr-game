"""Prepare this study's bounded review and preservation helpers, without editor edits."""
from pathlib import Path
import json
H=Path(__file__).parent;P=H.with_name('woodland-delivery-v001');R=H.parents[3]
motion=(P/'motion.py').read_text(encoding='utf-8').replace('WOODLAND_DELIVERY1','LAGOON_SURFACE1').replace('woodland camera motion','lagoon surface camera motion')
(H/'motion.py').write_text(motion,encoding='utf-8')
capture=(P/'capture-motion.py').read_text(encoding='utf-8').replace('WOODLAND_DELIVERY1','LAGOON_SURFACE1').replace("('close',)","('waterline',)")
(H/'capture-motion.py').write_text(capture,encoding='utf-8')
(H/'motion-config.json').write_text(json.dumps(dict(waterline=dict(first=[-16,143,1.4],last=[14,193,1.4],aim=[0,238,22])),indent=2)+'\n',encoding='utf-8')
path=H/'native-pilot.py';s=path.read_text(encoding='utf-8');needle="   elif mode=='TIMING_START':"
assert s.count(needle)==1 and 'MOTION_START_WATERLINE' not in s
s=s.replace(needle,"   elif mode=='MOTION_START_WATERLINE':\n    s['motion_kind']='waterline';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)\n"+needle)
path.write_text(s,encoding='utf-8')
pres=(P/'verify-preservation.py').read_text(encoding='utf-8').replace("read(H/'production-manifest.json')['map_sha256']","b['saved']['map_sha256']").replace("'aaa91-woodland-checkpoint/head-verified.json')","'aaa91-woodland-checkpoint/head-verified.json','aaa92-woodland-checkpoint/head-verified.json')")
# Memoize hashes within this one run; overlapping preservation manifests read the
# same immutable file repeatedly. This does not omit any expected digest comparison.
pres=pres.replace('def sha(p):','cache={}\ndef sha(p):\n if str(p) in cache:return cache[str(p)]').replace("with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()","with p.open('rb') as f:cache[str(p)]=hashlib.file_digest(f,'sha256').hexdigest()\n return cache[str(p)]")
(H/'verify-preservation.py').write_text(pres,encoding='utf-8')
note='''**AAA93 — sheltered lagoon surface study IN PROGRESS; NI-AAA ACTIVE.**
AAA92 remains the delivered production map/package. Candidate LagoonSurface01 is
saved separately: six wave bands become calmer/coarser inside the lagoon, with
bounded roughness feeding both reflection paths. Graph/compile checks passed.
Waterline/jetty still comparisons show less fine reflection noise. No production
save or package promotion yet. Outer coast retains all15 giant limestone rocks.
Unreal15440 owns gates/mcp/aaa93-lagoon-surface-1; sea preview may be candidate or
original. Read lagoon-surface-v001 native receipts before changing selection.
Next: home/entrance/aerial review, moving waterline and ABAB cost, restore/close,
fresh asset reopen and persisted decision. No replay of PREPARE. Candidate assets
saved; production map a8a6b779/BuiltData148e438f and AAA92 launchers unchanged.
Whole-goal acceptance and NI-V56-BED-01 remain open.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA92 ',start)
p.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA93 sheltered lagoon surface study in progress.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
print('REVIEW_HELPERS_READY')
