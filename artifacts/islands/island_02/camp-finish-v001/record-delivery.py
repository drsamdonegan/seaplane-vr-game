from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-camp-cloth'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='CAMP_FINISH_PRESERVATION_PASS'
p=read(H/'package-reverified.json');s=read(H/'saved-manifest.json');e=read(A/'evidence-manifest.json');m=read(R/'gates/journey-package/runtime-camp-cloth-review-1/metrics.json')
times='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
block=f'''**Delivered AAA55 — camp canvas finish; NI-AAA remains active.**
Cloth02 removes the broad padded-looking bump and visible weave interference. Subtle
directional creases remain. Exactly one camp canvas binding changed across the 593-actor
world; geometry, collision, other materials, home island and combat are unchanged.
Cloth01 was rejected as too flat and remains unassigned. Source 0 / native 2 of 3.
The user's half-length rickety jetty from AAA54 is retained exactly.
[Review/evidence](../audits/new-island/2026-09-20-camp-cloth/README.md).
Read camp-finish-v001/AUTHORING.md. Six peg ground checks match source within 0.001106 cm;
129 tent hem points are buried 1.538–2.054 cm in the current beach. No seating edit needed.
48 moving native frames retained, three inspected. Same-camera 600-frame ABAB GPU medians
7.20155 / 7.2245 / 7.34325 / 7.1035 ms, 429 draws each; no overall speedup claim.
Native 19284 and fresh 21668 saved/reopened and closed. 266 protected / 31 external files exact.
Map {s['map_sha256']}; BuiltData 148e438f… unchanged.
Both launchers select **D:/SeaplaneVR-Builds/new-island-camp-cloth-2/archive/Windows**.
Package SHA {p['package_sha256']}; full source/cook/archive and startup verified.
Packaged 600-frame mono views: {times}.
{len(e['entries'])} raw evidence records / {len(e['viewed_images'])} actually viewed images retained.
Raised seams, bedroll ends and overall tent silhouette remain simplified at close range.
This pass does not establish final AAA quality, played arrival or headset acceptance.
All owners released. Scoped commit proof: gates/mcp/aaa55-camp-finish-checkpoint/checkpoint-head-verified.json.

**Next:** Continue AAA-07/08 with an integrated moving arrival review of the arch, water,
wooded rim, beach and shortened jetty. Compare the largest remaining visible differences
against the compact references before choosing another bounded art revision. Preserve
accepted cliffs and the current jetty. Close camp geometry remains a documented secondary
defect; avoid another tiny cloth shader iteration without new visual evidence.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**In progress AAA55:**');z=t.index('**Delivered AAA52',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA54 shorter rickety jetty delivered; NI-AAA active.','Priority: NI-AAA; AAA55 camp canvas delivered; NI-AAA active.');t=t.replace('The current AAA54 archive below','The current AAA55 archive below');t=t.replace('Both launchers select **D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows**.','At the AAA54 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows**.');state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Use official Blender MCP / serial Unreal MCP, one GPU owner. Inspect current state, preserve unrelated work, and do not mark the full goal complete.\n')
(H/'AUTHORING.md').write_text('''# Camp canvas — AAA55

Parent checkpoint: 0ecbfd814ee1ae81068cbfd850925228cde515a8 (delivered AAA54).
Use serial official Unreal MCP, prefix ART_ROCK_PATCH_CAMP_FINISH1_. No Blender source
or geometry changed. Original materials and all other world fields are preserved.

INSPECT records the current camp components, geometry and material graphs. PREPARE creates
Cloth01 as an isolated copy; REFINE creates Cloth02. Selection changes only one canvas
slot. SAVE writes an exact map rollback, then the level; LOAD_SAVED in a new editor checks
the complete world and all new package bytes. Do not rerun a used destination or run
INSPECT against the already-selected saved candidate; begin another versioned study.

Cloth01 removes the old round bump and filters subpixel threads, but looks too flat.
Cloth02 uses subtle elongated creases with independently filtered thread axes. It keeps
the original palette, roughness, specular, seams and all other shader outputs/settings.
No new textures or WPO. prepare.py/refine.py retain exact shader code and graph proofs.

visual-review.json lists actual images inspected and one capture-order limitation: the
ground view requested under Cloth01 may have completed after selection changed. It is
used only for unchanged geometry contact, never a fabric A/B claim.

'''+block.replace('../audits/new-island/','../../../../docs/audits/new-island/'))
(A/'README.md').write_text(f'''# Camp canvas finish

The original canvas had broad cellular bump shading and visible fine interference bands.
Cloth02 replaces these with restrained lengthwise creases and filtered thread detail.
Cloth01 was rejected because it looked too smooth. Only one material slot changed;
the user's shortened, rickety jetty and all other scene fields remain intact.

![Packaged camp](runtime-camp-cloth-review-1-camp_close.png)

The ground checks found no floating tent hem: 129 samples sit 1.538–2.054 cm into the sand.
Six peg terrain heights differ from their source by at most 0.001106 cm. Geometry and
collision did not need changing. Both material copies compiled without errors.

Saved in editor 19284, reopened and verified in fresh editor 21668. Map SHA
{s['map_sha256']}. 266 protected files and 31 unrelated/combat files remain exact.
No C++ or Blueprint change. Full current package source/cook/archive integrity and normal
player/aircraft/gangway/rival startup passed. Both launchers select new-island-camp-cloth-2.
Package SHA {p['package_sha256']}.

Four 600-frame editor phases measured GPU medians 7.20155/7.2245/7.34325/7.1035 ms,
429 draws each. Packaged 1600×900 monoscopic views: {times}. These are local observations,
not a 90 Hz or headset claim. Three samples of the 48 moving native frames were inspected.

{len(e['entries'])} raw records and {len(e['viewed_images'])} actually viewed images are retained in
evidence-manifest.json and the hash-verified raw-evidence.zip. The ground still has an
explicit capture-order limitation in visual-review.json; it is not a material comparison.

This is a local improvement, not completed AAA acceptance. Raised seams, simple bedroll
ends and the overall tent silhouette need further judgment in the integrated arrival.
Next inspect the arch, lagoon, vegetation, beach and short jetty together in motion.
''')
for file in (state,R/'docs/goals/NEW-ISLAND-PROMPT.md',H/'AUTHORING.md',A/'README.md'):
 file.write_text(file.read_text().rstrip()+'\n')
print('Delivery state, resume prompt, authoring notes and audit written.')
