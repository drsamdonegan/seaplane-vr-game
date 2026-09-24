from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;p=R/'docs/goals/GAME-STATE.md';s=p.read_text();a=s.index('**Current AAA-38');b=s.index('**Previous AAA-37',a)
block='''**Current AAA-38 / foliage pilots, from verified fc35bf35.**
Previous AAA-37 PROGRESS; this pass diagnostic PROGRESS. NI-AAA ACTIVE.
[Pilot comparisons and restoration](../audits/new-island/2026-09-20-foliage-transition/README.md).
**No production art change retained.** Source/scene/package stay at AAA37Sediment03.
Source and native details: foliage-transition-v001/AUTHORING.md. Read before resuming.

One A01 tree-group pilot retains all35,885leaf components and exact wood.20mm source
trial reduced18.4%triangles. First40mm source had1geometry/784UVflips: rejected.
Guarded source02 has122823triangles and0flips; original near/far models exact.
Source03 removes an IDENTICAL duplicate distant level. All three sources saved/reopened
and exported by official Blender MCP; four native unassigned assets retained as evidence.
Five/four-level transition previews add9draws and paired+.046..+.167ms GPU; no demonstrated
visual/cost gain. Direct near-model control saves.198/.252ms but visibly sharpens close
leaf edges: rejected. **Keep current full leaf detail. Do not roll out these assets.**
Four600-frame ABAB runs are mono editor evidence only. RHIprimitive counter stayed constant
even when visible geometry changed; actual foliage logs show intermediate submissions.
Earlier commentary claiming the model was unused is superseded. No headset/played claim.

593actors/1162plants remain exact; only36A01 mesh bindings were previewed and restored.
Fresh editor24756 verifies original world plus all4saved pilots' native render bytes,
materials, bounds, build/collision settings. All owners/listeners closed.
Map b13c0371df625bd852914286cfeab3ef57939c4d1d14781b1e9574cc8dbb1824;
BuiltData148e438f..., WeatheredStones source and18TwigContinuity derivatives exact.
157protectedfiles and7unrelated edits exact. Both launchers still select
D:/SeaplaneVR-Builds/new-island-sediment-mosaic-1/archive/Windows; no new package.
539raw evidence entries and24actually viewed images retained in195,119,344byte archive.
Only3/20/39 of41baseline-motion frames viewed; no whole-motion certification.
Scoped commit verification: gates/mcp/aaa38-foliage-transition-checkpoint/checkpoint-head-verified.json.

**Next:** a bounded destination-tree wind prototype. Inspect current bark/branch/leaf
materials and per-instance root/height data. Test subtle coherent sway on ONE tree group,
anchored at roots; leaves must stay attached to branches. Use copied destination-only
materials, explicit displacement bounds, actual static/moving views and measured GPU cost.
No wind has been authored. Preserve full leaf geometry, current canopy coverage, Sediment03,
WeatheredStones, ShelfFairing, accepted cliffs/jetty, home and original water. Do not repeat
these leaf-collapse/extraLOD controls, bulky-tree replacement, twig pruning or AAA35water
controls. Shore join, arch reflection and integrated user/played review remain open.

'''
s=s[:a]+block+s[b:];p.write_text(s)
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text();a=s.index('Next: diagnose fine foliage');b=s.index('```text',a)
s=s[:a]+'''Latest diagnostic checkpoint: **AAA-38 foliage pilots**. Read
`artifacts/islands/island_02/foliage-transition-v001/AUTHORING.md`.
Four saved meshes remain UNASSIGNED. Extra LODs did not earn their cost; direct leaf
reduction worsened close outlines. Keep the current full-detail trees. Original world,
source, assets and selectors verified in fresh editor24756; all owners closed.

Next: inspect current tree materials and root data for a bounded destination-only,
root-anchored branch-and-leaf wind prototype. No wind has been authored yet. Preserve
current canopy/shore/water/cliffs and measure native motion and cost before rollout.
Do not repeat leaf-collapse/extraLOD tests, bulky-tree replacement, twig pruning, stone
rounding or rejected AAA-35 water controls. Shore join, arch reflection and integrated
review remain open. Goal ACTIVE; exact evidence and queue are in GAME-STATE.

'''+s[b:];p.write_text(s)
