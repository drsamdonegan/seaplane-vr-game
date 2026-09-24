"""Persist the bounded cliffside candidate and its actual review evidence."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-cliffside-growth';N=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
A.mkdir(exist_ok=True)
reviewed=['aaa102-whole-1/whole_island.png','aaa102-beach-water-1/beach_to_water.png','aaa102-inner-1/inner_wall.png','aaa102-ledge-1/ledge_close.png','aaa102-inner-stunted-1/inner_wall.png','aaa102-ledge-stunted-1/ledge_close.png','aaa102-whole-stunted-1/whole_island.png','aaa102-fitted-ledge-1/ledge_close.png','aaa102-fitted-inner-1/inner_wall.png','aaa102-fitted-whole-1/whole_island.png','aaa102-fitted-motion-1/native-003.png','aaa102-fitted-motion-1/native-020.png','aaa102-fitted-motion-1/native-036.png']
write(H/'visual-review.json',dict(result='RETAIN_SMALLER_CLIFFSIDE_GROWTH_FOR_INTEGRATION',actually_inspected=[dict(path=str(N/p),sha256=sha(N/p)) for p in reviewed],observations=['The original narrow inner ledges carry mature crowns/trunks that dominate their planting pockets.','23 trees scaled to55percent have a more credible stunted cliffside silhouette; the wooded rim is unchanged.','Aerial and waterline views preserve the accepted enclosure, beach, jetty and reflected cliff light.','Fresh fitted close view and motion samples003/020/036 show roots seated on the ledges. Only these three of38 motion images were actually inspected.','The remaining distribution still reads as isolated repeated tree forms rather than the reference clustered scrub. This candidate is an improvement in scale, not completion of vegetation quality.'],production_promoted=False,whole_goal_accepted=False))
copies={'inner-before.png':reviewed[2],'inner-candidate.png':reviewed[8],'ledge-before.png':reviewed[3],'ledge-candidate.png':reviewed[7],'whole-candidate.png':reviewed[9],'motion-003.png':reviewed[10],'motion-020.png':reviewed[11],'motion-036.png':reviewed[12]}
for name,path in copies.items():shutil.copyfile(N/path,A/name)
m=read(H/'source-manifest.json')
write(H/'candidate.json',dict(result='SOURCE_SAVED_AND_FRESH_NATIVE_REVIEWED',source=m['source'],source_sha256=m['source_sha256'],source_manifest_sha256=sha(H/'source-manifest.json'),placements=m['placements'],native_review_pid=19276,scope='23 existing mature tree instance scales multiply.55; three worldZ corrections -12.5,-30,-2.5cm. All other625actor world fields and disk production remain exact. No new native mesh/material assets.',production_promoted=False,whole_goal_accepted=False))
raw=[]
for root in (N,R/'gates/mcp'):
 for folder in sorted(root.glob('aaa102-*')):
  if folder.is_dir():
   for p in sorted(folder.rglob('*')):
    if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',dict(files=raw,scope='Includes failed uncorrected footprint and first timing attempt; no failed receipt was erased.'))
note='''**AAA102 — smaller cliffside tree candidate reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: AAA101 delivered scanned beach stones/contact, checkpointdb4cdeec.
H102=artifacts/islands/island_02/composition-review-v001. Fresh whole/inner/beach/ledge views
found oversized mature growth on narrow inner ledges.431 native root-centre traces found
valid upward-facing contacts; this was a scale/composition issue, not proven floating centres.
23 selected trees now have a55percent-scale candidate; the wooded rim and other plants stay
exact. All are noncolliding. Three small downward corrections (-12.5,-30,-2.5cm) keep roots
seated after scaling. SourceCliffsideGrowth01.blend0c5b1b64 saved/reopened via officialBlender.
26687 foundation samples across all4LODs and sampled volume parity pass; native/source
ground points agree within2mm. No runtime wind/stereo acceptance is inferred from this.

Native15232 original/diagnostic review restored and closed. Blender22968 authored/closed.
Fresh native19276 applied the saved fitted recipe; full625actor comparison allows only23
scales and threeZ corrections. Actual close, inner and aerial views reviewed;38motionframes
captured,003/020/036 actually inspected. Candidate is retained for integration, not packaged.
Existing meshes/materials/custom root parameters, accepted cliffs, water/caustics,1855beach
stones,15coastal rocks,18.5m jetty,home and gameplay remain exact. All owners released.

ABAB600frames/phase GPU medians13.57755/13.53715/13.49560/13.59310ms; paired deltas-.04040/+.09750ms.
No consistent median GPU increase. Raw maximum FrameTime900.9442ms/GPU280.5842ms retained.
Each phase reloads the saved map to prevent transform roundtrip drift, then settles4s;
these large tails are not isolated from reload/streaming. This is not performance clearance,
stable90Hz, VR or a played arrival. First timing failed before recording because repeated
matrix decomposition changed values by4.44e-16; corrected by reconstructing each phase from
the original saved map. Exact full-world/settings restoration passed on the successful run.

Production map620699fa/BuiltData148e438f and both new-island-scanned-beach-1 launchers are
unchanged.569pins,31external,19unrelated and priorAAA85..101checkpoint files are preserved.
Next: integrate candidate.json's23 instance changes, explicitly save/reopen production,
freshly review, package and check runtime views/dependencies before switching launchers.
Use source-manifest.json and native-pilot.py SELECT_FITTED as the exact recipe; avoid repeat
source authoring, foliage-density experiments or beach-stone work. Retain rollback/current
playable until its replacement passes. This study helper intentionally has no promotion.

Then improve coherent vegetation grouping and shore transitions; isolated repeated tree
forms and sparse beach grass remain. NI-V56-BED-01 entrance contrast, initial streaming,
played arrival/taxi/escape, stereo performance and final user visual review remain open.
Read H102/AUTHORING.md and docs/audits/new-island/2026-09-22-cliffside-growth/.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8')
(A/'README.md').write_text(note+'\nOnly the13 images listed in visual-review.json were actually inspected.\n',encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA102 cliffside vegetation composition

The compact reference has small pockets of growth on inner ledges and a fuller wooded rim.
Read photo4/photo6 in docs/reference/new-island-compact-arch-2026-09-13. The fresh native survey
found oversized mature tree silhouettes on ledges. Historical AAA43 already thickened beach
tufts and AAA91/92 added420 understorey shrubs; this study does not repeat either treatment.

431 tree root-centre vertical traces were valid.159 near-face root candidates were measured
against terrain6m/12m outward from the basin centre.23 have terrain12m outward more than8m
above the root, distinguishing cliffside pockets from the wooded rim. See ledge-selection.
The selection is deterministic and explicitly listed. The smaller silhouette was reviewed
before source authoring. The source is a105400byte linked placement library, not a duplicate
terrain or crown mesh. It links accepted Continuous69 terrain and7 TwigContinuity prototypes.
Source dependencies and fourLOD export arrays are pinned in source-manifest.json.

source.py runs only through official Blender MCP/source-client.py. It reconstructs native
poses/root deformation and checks foundation vertices plus triangle/3cm-plane intersections
sampled at5cm. Nearest-surface signed distance checks every point;12 samples/LOD use three-ray
volume parity. The original2cm tolerance is unchanged. Native/Blender ground agreement is
under2mm. Scaling alone failed one early footprint check; author_fit retained that failure,
then selected the minimum downward step of2.5cm needed, bounded by50cm. Only three trees need
correction:12.5cm,30cm,2.5cm. All23/fourLODs pass. Saved/reopened source preserves scale and
root modifier; physical wind/stereo/gameplay are not established by static foundation tests.

Fresh Unreal preview applies exactly23 scale changes and three height changes through MCP.
Instance arrays are individually checked within1e-10, then their derived hashes are masked
only for the affected components before comparing the remaining complete625actor world.
Original world is restored by reloading the unchanged production map, verified exactly.
Repeated transform roundtrips caused4.44e-16 differences and hash failures during the first
timing attempt. The successful timing reconstructs each phase from the saved original map;
it never relaxes exact production restoration. Four-second settling does not exclude every
reload/streaming stall: retain the900.9442ms frame maximum and280.5842ms GPU maximum.

Operations: launch-owned.ps1 with a fresh numbered owner, list_toolsets, describe NewIslandTools,
then COMPOSITION_REVIEW1_OPEN, SELECT_FITTED, VIEW_*, optional finite MOTION_START_WALL/TIMING_START,
MOTION_STATUS and CLOSE. All calls serial. No C++/Blueprint changed. No promotion method in
this study. Source is saved; native preview is restored; current playable remainsAAA101.

visual-review.json distinguishes inspected stills from merely captured motion frames.
Candidate improves scale but still has repeated isolated tree forms; it is not fullAAA
acceptance. Integrate the exact source recipe, save/reopen, package and review runtime next.
''',encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA102 LIVE');b=s.index('**AAA101 —',a);s=s[:a]+note+'\n'+s[b:];s=s.replace('**NI-AAA priority: AAA101 beach stones delivered; coherent vegetation/shore composition next.**','**NI-AAA priority: integrate reviewed AAA102 cliffside tree scale/contact candidate.**',1);p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA101 —');p.write_text(s[:a]+note+'\n'+s[a:],encoding='utf-8')
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/composition-review-v001/*.gz','artifacts/islands/island_02/composition-review-v001/*.csv','docs/audits/new-island/2026-09-22-cliffside-growth/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8')
print(json.dumps(dict(reviewed_images=len(reviewed),raw_files=len(raw),candidate_source=m['source_sha256'],production_promoted=False)))
