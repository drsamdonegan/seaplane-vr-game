from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
metrics=read(R/'gates/journey-package/runtime-lagoon-sunlight-review-1/metrics.json')
timing=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in metrics['views'])
note='''**AAA97 — sheltered lagoon water delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA96 saved/fresh-reviewed sunlight study. The retained
LagoonSunlight01 now shades the lagoon's added volume illumination using actual
cliff-to-sun visibility. Sheltered water is deeper in tone; sunlit turquoise and
existing ripples/reflections remain. Native16384ray128square field and fixed sun
limitations remain in lagoon-sunlight-v001/AUTHORING.md. No new shader changes.

Production mapf123ba8a4c40451de18fc9da16b28889aeb9dd8fd42290ea32b6ad56d31ad839;
BuiltData148e438f exact. Full625actor world differs from AAA95 only at GEN_Sea slot0.
Editor11540 saved/reloaded in place; fresh14796 verified world/assets and actual
shore image. All owners closed. Parent1eb60a6c,instancee6cd8d03,texturefbfd46a1,
graph29987bfe unchanged from AAA96.4252pixel/190vertex instructions,16samplers.
Rebuild sun field if cliffs/sun change; it excludes vegetation/dynamic shadows.

Current package/source/cook/archive, integrated asset dependencies, player/aircraft/
gangway and rival startup verified. Four actual packaged views and moving waterline
samples reviewed. Static views600verified frames each, movement1200verified frames.
GPU medians: '''+timing+'''. Desktop1600x900 D3D11SM5.
Camera movement/timings are diagnostic; no new played route or physical90Hz pass.
The first post-teleport moving image has no visible cliff caustics; middle/final
samples do. Initial streaming/settling is unproven and needs continuous arrival
review. Static shore also includes an isolated283.3424ms frame/272.8653ms GPU
hitch; raw timings retained. These checks do not establish stable90Hz delivery.
Both launchers select new-island-lagoon-sunlight-1/archive/Windows. Prior
reflected-caustics-1 preserved. Map rollback77a4e8cf retained.569pins,31external,
19unrelated and earlier checkpoints preserved; generated build logs restored.
Accepted cliffs,1757plants,15giant rocks,18.5m jetty and moving cliff caustics intact.

**Next substantive art action:** compare the delivered integrated lagoon/beach with
the compact reference6 from beach and water level. Improve remaining shore grading,
material/contact variation and coherent light composition based on those actual
views; retain accepted cliff geometry. NI-V56-BED-01 entrance contrast remains open,
as do larger natural canopy variation, played arrival/taxi/escape and final stereo/
performance/user visual acceptance. Earlier slope/water21/22/23,WET/HALF and
CoherentShallows18 remain rejected; revisit only with new causal evidence.

H97=artifacts/islands/island_02/sunlight-delivery-v001; read AUTHORING.md/RESUME.md and
docs/audits/new-island/2026-09-22-sunlight-delivery/. Do not repeat preparation,
promotion, package or selector mutations whose receipts exist. Fresh native review
uses serial SUNLIGHT_DELIVERY1_OPEN_PRODUCTION/VERIFY_ASSETS/VIEW_*/CLOSE.
The full AAA01..08 goal remains active; this delivery does not complete it.
'''
(H/'final-note.md').write_text(note,encoding='utf-8');print('SUNLIGHT_DELIVERY_NOTE_WRITTEN')
