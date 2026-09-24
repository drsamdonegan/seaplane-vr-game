"""Publish the evidence index only after canonical save/reopen and clean shutdown."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;Q=H.with_name('shoreline-cove-v002');P=H.with_name('canopy-v026');B=Path('D:/SeaplaneVR-Authoring/new-island');O=ROOT/'docs/audits/new-island/2026-09-16-shoreline-retained'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
retained=read(H/'retention.json');assert retained['result']=='V35_C26_SAVED_REOPENED'
assert read(B/'art-native/aaa04-cove-retain-audit-1/result.json')['result']=='V35_C26_RETENTION_AUDIT_PASS'
assert read(B/'native/aaa04-cove-retain-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
closed=read(ROOT/'gates/mcp/aaa04-cove-retention-native-1/closed-readback.json');assert not closed['owners'] and not closed['listeners']
images=[]
for name in ('integration-review.json','reopened-review.json'):
    for row in read(H/name)['images']:
        source=Path(row['path']);assert sha(source)==row['sha256'];shutil.copy2(source,O/row['audit']);images.append(row)
for label,file in [('before-wide','before-wide.png'),('before-aerial','restored-aerial.png')]:
    source=ROOT/'docs/audits/new-island/2026-09-16-shoreline-cove'/file;shutil.copy2(source,O/(label+'.png'))
for i in (0,27,52):
    name='native-'+format(i,'03d')+'.png';source=B/'art-native/aaa04-cove2-motion-1'/name;shutil.copy2(source,O/('motion-'+format(i,'03d')+'.png'))
result=dict(result='COMPACT_SHORE_V35_C26_COMPLETE_PROGRESS',retained=retained,qualified_review_sha256=sha(Q/'qualification.json'),reopened_review_sha256=sha(H/'reopened-review.json'),source_sha256=read(H/'manifest.json')['source_sha256'],canopy_sha256=read(P/'manifest.json')['source_sha256'],images=images,full_AAA_complete=False,public_package_changed=False)
(H/'completion.json').write_text(json.dumps(result,indent=2)+'\n')
(O/'completion.json').write_text(json.dumps(result,indent=2)+'\n')
(O/'README.md').write_text(f'''# Compact shoreline retained in V35 / c26

The saved production scene now uses the reviewed smaller beach pocket, lowered side
shore and connected submerged material blend. All 822 approved plants and their poses
remain exact. This is progress toward NI-AAA; the cliffs, lighting, jetty/camp, performance
and playable delivery remain unfinished.

| Previous saved scene | Saved and reopened V35 |
|---|---|
| ![Earlier broad pale banks](before-wide.png) | ![Compact beach and direct cliff-water contact](reopened-wide.png) |
| ![Earlier island](before-aerial.png) | ![Retained island and approved plants](reopened-aerial.png) |

The comparison uses actual Unreal captures at matching camera definitions. Water animation
varies. The original source and rejected broad material blend remain in the
[preceding review](../2026-09-16-shoreline-cove/README.md).

## Moving view and measured cost

53 native frames cover a 26 m camera move beside the lagoon at 2 m above water. Seven
samples (0, 9, 18, 27, 36, 45, 52) were visually inspected. The blend stays continuous
in those samples; no prior angular substrate boundary or obvious texture swimming was
observed. These sparse mono captures are not full-speed gameplay or stereo approval.

| Start | Middle | End |
|---|---|---|
| ![Start](motion-000.png) | ![Middle](motion-027.png) | ![End](motion-052.png) |

Each cost test alternates six baseline/candidate stages using the same geometry, depth,
camera and settings, with four seconds of warm-up and six seconds of samples per stage.

| View | Candidate minus baseline GPU medians, three pairs | Candidate GPU medians |
|---|---|---|
| Close shore | +0.17655, +0.03470, +0.06955 ms | 11.27785, 11.13090, 11.15030 ms |
| Wide lagoon | +0.23740, +0.30770, +0.33230 ms | 10.98660, 10.89640, 10.90660 ms |

The first wide pair also recorded +5 draw calls and +0.25 MB; remaining pairs recorded
zero differences in those counters. The added local cost is accepted for the visible
shore correction and remains part of later optimization. These D3D11 SM5 desktop editor
measurements do not pass a VR frame budget. All CSV data and exact stage order are retained.

## Source and integration checks

- V35 contains 18 closed meshes and 1,981,118 triangles. Shared boundaries match at
  9,269 compared positions. Source checks pass 15 passage rays, nine arch contacts,
  19 depths and the jetty attachment.
- Complete c26 saves and reopens with 840 objects, 822 identical plant poses and all
  original root-support/protected-prism checks passing. Existing crown-overlap decisions
  remain explicit; no new scatter threshold is introduced.
- All 18 native meshes match exported coordinates/topology. The 16 changed meshes have
  exact qualified positions, normals, UVs, tangents and handedness. Two unchanged exports
  remain exact V34 copies.
- The optical PNG and arrays match the qualified complete geometry byte for byte.
  SurfaceV9 ground remains. The V2 collar is bound to exactly 52 inspected shore roles.
- Native collision, plant, route, jetty, water, protected-home and full-world checks pass.
  Saving and reopening preserves the selected world, followed by a retention audit and
  actual reopened wide/aerial review.
- Map SHA256: `{retained['map_sha256']}`.
  Terrain source: `{retained['source_sha256']}`.
  Complete canopy source: `{retained['canopy_source_sha256']}`.

## Limits and next work

Thin triangular cliff fragments, repetitive strata, pale crests, the narrow wet-line and
reflected streaks remain visible. The source and views do not establish final AAA quality.
The public launcher still uses `lagoon-ripples1-1`; no new package was delivered here.
Continue reference-led cliff correction from the current saved V35 scene, preserving
the selected shore and all approved vegetation. Then complete the remaining lighting,
jetty/camp and performance/delivery stages.

[GAME-STATE](../../../goals/GAME-STATE.md) owns the live queue. `raw.zip` contains native
and Blender receipts, executed helpers, logs, all motion frames and original captures.
Blender 9080 and Unreal 5760/7432 closed normally, with no pending callbacks or owners.
The goal remains active.
''',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('images','retained')}))
