# AAA64 canopy fill trial

Current source: **DriftwoodCove_CanopyFill03.blend**, SHA256
780ee20a27f733a51e39fe620b9f62bdbf21ebade6d2209a9ce3525d7dbfb7ea.
Current native trial: **CanopyFill_V1Trial/L_CanopyFill02**, SHA256
7cdece494a4350ef83d8141f838ab4e92959fbc5a4c4e437ecd415aca8801087.
These are a linked placement source and a separate saved map, not a new full terrain
import. Production and both playable launchers remain AAA63. NI-AAA remains active.

The compact-arch photo4 and actual packaged aerial show a continuous wooded rim.
Added175 mature trees to six existing HISM groups using the accepted TwigContinuity
A03/A05/B02/B04/R01/R04 meshes and existing breeze/root materials. All1162 prior plants
and594 actor records remain exact except appended instances. No mesh/material changes.
Do not reimport the historical full shoreline master: its canopy is obsolete.

`config.json` controls deterministic upper-slope candidates, spacing, height, slope
and root sampling. Rotated/scaled tree bounds avoid the protected flight/taxi/turn/jetty
prisms. Raw176 centre traces matched actual complex terrain within .002082cm. This is
not an aircraft swept-volume or played-route proof. The raw trunk-distance coverage
proxy improves542 to68 uncovered samples out of2885; it is not crown-area coverage
and predates omission of one candidate.

Raw01 exposed flat root plates. `root-fit.py` reuses the established root contact
method: narrow/sink the lower root and smoothly return to identity by localZ .65m.
Candidate171 failed all36 fit choices and was omitted. Of175 retained trees,144 need
root custom data;31 retain identity.104137 footprint samples,85822 changed samples
checked by three-direction volume parity, no failures. Preserve the rejected proposal.
Source02 retains the pre-clamp version. Source03 lowers only new tree116 by31cm and
reduces its root displacement accordingly, preserving its root footprint while
respecting the existing native material WPO clamp. `root-displacement-final.json`
checks every affected vertex of all four LODs against actual130/116cm material limits,
including conservative10cm breeze; maximum129.000005cm. Shared materials unchanged.

Blender source save/reopen and five evaluated modifier checks passed. Native source
offset/normal code matches existing materials. Source meshes remain library linked;
root modifiers are viewport-off/render-on to avoid duplicating large shared meshes.
Linked dependencies are pinned in the manifests. `prepare-root-helper.py` is historical
one-time generation evidence, NOT a replay command: native-rooted.py is authoritative
and includes the actual all-LOD clamp proof replacing its obsolete600cm assumption.

Official serial MCP only, one owner. `native-pilot.py` routes ROOTED_ modes to
`native-rooted.py`. Prefix ART_ROCK_PATCH_CANOPY_FILL1_ROOTED_, toolset NewIslandTools
operate. Start INSPECT on exact production; APPLY unsaved or LOAD_TRIAL saved; then
VIEW_BACK/SHOULDER/AERIAL/ROOT2, PERF_ABAB or MOTION_ORBIT as needed; RESTORE then CLOSE.
MOTION/PERF_STATUS only while a callback runs; never overlap MCP calls. Motion capture
client `capture-root-motion.py` uses native CaptureViewport serially. Check receipts
and actual pixels, not just successful tool return. Use new run IDs; no silent retries.

Native24700 saved/reopened rooted trial. Warmed root2 close-up removes the exposed
plates; first capture had unsettled bark textures and is superseded by warm repeat.
Broader canopy reads more continuous with irregular steep rock openings. Dotted ledge
foliage and angular seabed shelf remain visible; no final AAA acceptance is claimed.
Fresh9320 verified the exact saved world,175 poses/custom-data additions and map hash,
then restored production and closed. Fresh root image confirms placement but has
unsettled bark textures; use24700's warmed close-up for surface appearance. Both native
owners are released. In each63-frame orbit, only010/032/052 were visually inspected.
Rooted frame052 still has conspicuous dotted/dithered ledge foliage; retain as an open
defect, investigate before promotion. Both motion clients completed/restored with exit0,
then logged an HTTP202 session-cleanup warning. It did not invalidate capture/restoration.

Raw176 ABAB GPU medians13.7902/14.66215/13.8066/14.70515ms,844 median draws.
Baseline44.4785ms and candidate146.7085ms maxima retained. Rooted175 results are in
root-performance-summary.json.600 frames per phase, mono D3D11 SM5 editor aerial;
neither this nor moving diagnostic cameras establish packaged/stereo/90Hz performance.
Rooted ABAB GPU medians13.6842/14.53055/13.66885/14.5786ms, roughly+.9ms.
Raw and rooted native trials remain separate; raw01 is rollback evidence, not promotable.

Next: investigate visible dotted foliage edges in rooted motion frame052; then evaluate scoped playable delivery with
current-package comparisons/performance and relevant route checks. Preserve AAA63
rollback, accepted cliffs, short18.5m rickety jetty and entrance water. Continue dotted
foliage edges and connected seabed structure. Final played arrival/turning/escape,
broader performance and user visual review remain open. See GAME-STATE for live status.
