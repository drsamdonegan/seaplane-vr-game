"""Retain verified optical experiments; keep production and full goal intact."""
from pathlib import Path
H=Path(__file__).parent;R=H.parents[3];prior=H.with_name('coast-substrate-v001');A=R/'docs/audits/new-island/2026-09-21-coast-boundary'
s=(prior/'finalize.py').read_text(encoding='utf-8').replace('AAA77','AAA79').replace('aaa77','aaa79').replace('coast-substrate','coast-boundary').replace('COAST_SUBSTRATE','COAST_BOUNDARY')
s=s.replace("asset-verification-1856.json", "asset-verification-final-24136.json").replace("asset-verification-23520.json", "asset-verification-final-7764.json").replace("asset-hashes.json", "asset-hashes-final.json")
s=s.replace("for path in directory.glob('*.png'):","for path in directory.glob('*.png'):\n  if '-motion' in directory.name and path.name not in ('native-008.png','native-025.png','native-045.png'):continue")
s='\n'.join(line for line in s.splitlines() if 'arch-sections.png' not in line)+'\n'
s=s.replace('assert len(viewed)==10',"assert len(viewed)==26\nshutil.copy2(H/'original-viewport.png',A/'original-viewport.png');viewed.append(dict(source=str(H/'original-viewport.png'),file='original-viewport.png',sha256=sha(H/'original-viewport.png'),actually_viewed=True))")
s=s.replace("for row in entries:assert hashlib.sha256(z.read(row['file'])).hexdigest()==row['sha256']", "for row in entries:\n  with z.open(row['file']) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']")
(H/'finalize.py').write_text(s,encoding='utf-8')
s=(prior/'checkpoint.py').read_text(encoding='utf-8').replace('aaa77','aaa79').replace('coast-substrate','coast-boundary').replace('COAST_SUBSTRATE','COAST_BOUNDARY').replace('CoastSubstrate_V1Trial','CoastBoundary_V1Trial').replace('asset-verification-1856.json','asset-verification-final-24136.json').replace('asset-hashes.json','asset-hashes-final.json').replace('Isolate submerged arch corners and preserve guarded recess proposal','Trace coastal boundary and retain refracted water comparison trials')
s=s.replace(";assert not git('diff','--cached','--name-only')",'').replace("git('add','--',*names);", "assert set(git('diff','--cached','--name-only').splitlines()).issubset(set(names))\ngit('add','--',*names);")
(H/'checkpoint.py').write_text(s,encoding='utf-8')
state='''**AAA79 — optical path trials saved; NI-AAA ACTIVE / PROGRESS.**
Previous AAA78 rejected the deep arch recess; this pass traced the actual visible
boundary. Six native2038x788/FOV90 pixel rays hit Continuous69 while columns at
their sea-surface intersections hit EntranceApron01. Viewing paths10.97–37.15m
differ from columns11.81–13.96m. Existing shader mixes these measurements.

Eight new assets retain four trials: OpticalPath12, RefractedPath13, ClearDepth14,
Transmission15. The last uses a16-step/five-bisection refracted bathymetry path for
scattering and the longer actual/refracted path for absorption. Its arch approach
is smoother, but outer angular colour joins remain and near-beach/jetty clarity
regresses. Saved comparison candidate only; NOT promoted. Keep ColumnShelf03 and
AAA75 integrated-2 production selected. No source geometry, C++/Blueprint or map
change. Jetty remains18.5m/82uneven split boards; do not shorten it again.

Twenty stills plus actual viewport inspected; one unsettled PassageHit10 image has
absent water and is rejected as comparison evidence. Two16s editor approaches:
53images each, samples008/025/045 inspected from each. No played/stereo/complete
temporal acceptance. ABAB600frames: GPU medians12.503/12.4999/12.458/12.64315ms;
translucency.1895/.2171/.1894/.2181ms (about.028ms added here). First baseline
frame-time653.104ms hitch retained. No desktop timings claimed as VR90 proof.

Serial Unreal7764 and fresh24136 verify18packages (eight new), exact graphs,
parents and bytes; both restore the607-actor production world, reload and close.
All owners/listeners released.541pins/31external/19unrelated/two selectors exact.
Transient missing-BedTex warnings during graph construction resolved after wiring;
fresh owner reports no new trial failure. Existing engine CustomDepthWorldUnits
D3D11 debug-shader errors remain. No fresh gameplay/home-view/package claim.

**Next:** use coast-boundary-v001/AUTHORING.md and Transmission15 as a comparison.
Recover near-beach/jetty transmission without reintroducing the arch edge: measure
shallow columns and distinguish refracted scattering from grazing background-ray
opacity; assess a smooth depth-dependent transmission treatment. Do not accept
opaque shallows, redo deep arch deformation or blindly tune global tint. The
background image still uses pixel-normal offset, not the new refracted ray.
Outer collar, close canopy, beach/camp, actual arrival/taxi and final reference/
stereo remain open. Evidence:docs/audits/new-island/2026-09-21-coast-boundary.

'''
for name in ('GAME-STATE.md','NEW-ISLAND-PROMPT.md'):
 p=R/'docs/goals'/name;t=p.read_text(encoding='utf-8');start=t.index('**AAA78 —');end=t.index('**AAA76 —',start);p.write_text(t[:start]+state+t[end:],encoding='utf-8')
(A/'README.md').write_text((H/'AUTHORING.md').read_text(encoding='utf-8')+'\nFresh verification:7764 and24136,18packages including eight new. Both owners\nrestored607actors and closed. Preservation and archive hashes are recorded.\n',encoding='utf-8')
p=R/'.gitattributes';t=p.read_text();t+='\n# AAA79 native optical-path review\n'
for folder,exts in [('artifacts/islands/island_02/coast-boundary-v001',['png','csv']),('docs/audits/new-island/2026-09-21-coast-boundary',['png','zip'])]:
 for ext in exts:t+=f'{folder}/*.{ext} filter=lfs diff=lfs merge=lfs -text\n'
p.write_text(t)
print('Current state and retention scripts prepared')
