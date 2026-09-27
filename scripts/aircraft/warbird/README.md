# Warbird source work

Original WWII-era serviceable red seaplane rebuild. This directory is active source
work, not a completed replacement for the runtime aircraft. Full acceptance scope
and resume queue are in docs/goals/AIRCRAFT-AAA-GOAL.md and AIRCRAFT-AAA-STATE.md.

Author only through the official Blender MCP. After native ownership release,
start scripts/mcp/Start-BlenderMcp.ps1, discover tools, inspect the current saved
state, then execute reviewed Python using execute_blender_code. Modules import
from scripts/aircraft as `warbird`. Do not run a second Blender alongside the MCP
owner. All outputs belong in the D-backed artifacts/aircraft/warbird-v001 folder.

```python
import sys
sys.path.insert(0, 'C:/Users/User/Desktop/seaplane-vr-game/scripts/aircraft')
from warbird import author, review
result = author.build('D:/SeaplaneVR-Assets/aircraft/warbird-v001/cylinder-review-NN',
                      mode='cylinder')
```

The build resets the dedicated asset scene and explicitly saves its source. Do
not invoke it on an uninspected session with unsaved user work. Use a fresh review
directory per meaningful revision. Keep failed evidence for diagnosis.

Separate serial calls run `review.audit(path)` and `author.render(output, view)`.
Views: cylinder_assembled, cylinder_internals, cylinder_exploded, engine_assembled,
engine_front, engine_rotating, engine_timing, engine_timing_rear. The render helper
temporarily hides/moves parts and restores their transforms in a finally block;
run the audit again after review and reopen the saved source to verify persistence.

The source hierarchy records stable service IDs, parent assemblies, material and
process roles, assembled matrices, removal vectors and dependencies. Integral
castings are single solids. Separate hardware, covers, springs, valves, piston,
pin and rings are separate meshes. Metadata and positive mesh volume are only
structural checks, not proof of mechanical clearance or visual quality.

`mode='engine'` builds the nine-cylinder assembly, split crankcase, master and
articulated rod train, crankshaft/counterweights, compound timing reduction,
four-lobe double-track cam, roller tappets and their service hardware. Identical
manufactured cylinder pieces share mesh data but retain separate object identities,
service relations and assembled poses. The piston groups follow their solved joints.
`build-progress.json` records stages of the live serial MCP operation.

`review.engine_layout` checks named flange/stud and gear pitch contracts.
`review.mechanism_placement` checks actual pin/bushing centres and instance identity.
`review.mechanism_surface_clearance` checks selected evaluated surface pairs at the
saved pose. These deliberately do not claim complete collision or motion validation.
Accessories, plumbing, ignition, mounts and full aircraft systems remain required. Original
dimensions are design estimates informed by the documented FAA construction
reference; this is not an exact named engine or manufacturing model.

Native Unreal integration, UV/texture finish and VR LODs are still pending. The
approximately213k triangles in one cylinder are source-detail geometry and are
not an accepted in-game draw budget. Do not export this construction scene over
the playable aircraft or mark the full goal complete from these renders.

`author.build_magneto(output)` authors a separate accessory candidate with the same
part contract. `magneto.py`/`magneto.json` and `review.magneto_clearance(path)` are
prepared but not yet natively reviewed. Use `magneto_assembled` and
`magneto_internals` views after its structural audit. The draft's remaining scope
and reference record are in docs/reference/aircraft-warbird/MAGNETO-CONSTRUCTION.md.
It is not yet part of engine03 or the playable aircraft.
