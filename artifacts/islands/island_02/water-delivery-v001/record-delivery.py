from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-water-delivery'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(H/'preservation.json')['result']=='WATER_DELIVERY_PRESERVATION_PASS'
p=read(H/'package-reverified.json');s=read(H/'saved-manifest.json');e=read(A/'evidence-manifest.json');m=read(R/'gates/journey-package/runtime-water-exterior-review-1/metrics.json')
times='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in m['views'])
block=f'''**Delivered AAA58 — exterior entrance reflections; NI-AAA active.**
Validated the existing Exterior04Live prototype without adding another art revision.
The frontal entrance now reflects cliffs instead of the pale engine-sky strip. The
sea material binding is the only change across593actors; all geometry/collision,
home island, accepted cliffs, shorter rickety jetty, foliage and combat are preserved.
Read water-delivery-v001/AUTHORING.md and [review](../audits/new-island/2026-09-20-water-delivery/README.md).
Native8984 and fresh21204 verified/saved/reopened and closed.268protected/31external exact.
Fresh home/arch/aerial/oblique/exit pairs and150motion frames reviewed in selected samples.
First candidate home frame was shader-not-ready; warmed repeats are the comparison.
600frame entrance ABAB GPU14.4766/14.39205/14.3964/14.5249ms;830median draws each.
Translucency0.2336/0.2457/0.2335/0.2468ms. Both materials resident; no incremental-memory,
speedup or90Hz/headset claim. Full shader history remains source0/controls5/exterior4.
Map{s['map_sha256']}; BuiltData148e438f… unchanged.
Both launchers select **D:/SeaplaneVR-Builds/new-island-water-exterior-1/archive/Windows**.
Package SHA{p['package_sha256']}; full source/cook/archive and startup verified.
Packaged600frame mono views: {times}.
{len(e['entries'])}raw records/{len(e['viewed_images'])}actually viewed images retained; all owners released.
Ten older asset directories relocated byte-exact to D with editors closed; original
logical paths preserved by junctions. See storage-before/after receipts. No asset edits there.
NI-V57-EXIT-01 persists: rectangular sky reflection through arch, with a dark candidate
wedge outside opening. Side-coast shelf bands remain. No final water/AAA/user acceptance.
Scoped proof: gates/mcp/aaa58-water-delivery-checkpoint/checkpoint-head-verified.json.

**Next:** Diagnose NI-V57-EXIT-01 using the delivered Exterior04Live baseline: inspect
the interior cube/arch-opening projection and masked joins in paired exit motion before
one bounded revision. Preserve the exterior improvement and all accepted cliffs/jetty.
Then tackle NI-V56-CANOPY-01 dotted upper foliage edges/pale slopes by distinguishing
LOD/temporal coverage from actual placement, and NI-V56-BED-01 connected seabed structure.
No repeat of failed foam/normal/refraction fixes for the exterior band, no reset of prior
candidate counts. Full played arrival/turning/escape, performance and user visual criteria
remain open. NI-AAA ACTIVE.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**In progress AAA58');z=t.index('**Delivered AAA52',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA55 camp canvas delivered; NI-AAA active.','Priority: NI-AAA; AAA58 entrance water delivered; NI-AAA active.').replace('The current AAA55 archive below','The current AAA58 archive below');t=t.replace('Both launchers select **D:/SeaplaneVR-Builds/new-island-camp-cloth-2/archive/Windows**.','At the AAA55 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-camp-cloth-2/archive/Windows**.');t=t.replace('AAA55 map/build remain authoritative.','AAA55 map/build remained authoritative at the AAA57 checkpoint; AAA58 below supersedes it.');state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Use official Blender MCP / serial Unreal MCP, one GPU owner. Preserve unrelated work; do not mark the full goal complete.\n')
t=(H/'AUTHORING.md').read_text();a=t.index('Current owner21204');t=t[:a]+'Both owners are closed. Fresh21204 verified persistence and rendered the saved entrance.\n\n'+block;(H/'AUTHORING.md').write_text(t)
(A/'README.md').write_text('''# Entrance water reflections

The saved Exterior04Live material replaces the pale sky strip in front of the arch with
local cliff reflections. Only the sea material assignment changes; the half-length,
rickety jetty and all geometry remain intact. No new art revision was authored in AAA58.

![Before](aaa58-freshpairs-original-arch-arch.png)
![Packaged entrance](runtime-water-exterior-review-1-arch.png)

The home comparison required warm repeats: the first candidate screenshot was taken
before the water shader was ready. That invalid frame remains in the archive. The
same-camera warm repeats show the original home water appearance is preserved.

![Original home](aaa58-home-original-warm-2-home_water.png)
![Candidate home](aaa58-home04-warm-1-home_water.png)

The moving approach retained the improved reflection through the earlier proxy boundary.
150 editor motion frames retained; only the nine specifically listed samples inspected.
This is camera evidence, not a flown/taxied passage or a stereo test.

![Approach](aaa58-04-approach-1-native-029.png)

Known remaining defect NI-V57-EXIT-01: the reflected sky forms a conspicuous rectangle
through the arch in the original and candidate. The candidate adds a dark wedge just
outside the opening. This remains the next water correction. Side/rear coast shelf bands,
upper foliage fragmentation and continuous seabed structure also remain unfinished.

![Exit limitation](runtime-water-exterior-review-1-exit.png)

'''+block+'\nExact recipes, preservation checks, native CSVs and all inspected-image hashes are in\nwater-delivery-v001 and evidence-manifest.json/raw-evidence.zip.\n')
print('Persisted delivery and exact next action')
