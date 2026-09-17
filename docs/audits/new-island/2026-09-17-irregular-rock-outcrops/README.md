# Irregular rock outcrops — source-only study40

**Rejected at clay review. No source40 `.blend`, FBX or native asset exists.**
The saved local art base remains38. The tree replacement stays complete:589 original
bulky trees replaced,233 improved retained,822 improved plants in the canonical source.

Five broad convex outcrops, four finite oblique cuts and eight short tapered ledges were
temporarily applied to04/05 from38. Three actual clay images were reviewed against compact
reference6. Oversized smooth polygon faces and inherited thin slots remain conspicuous;
the transition to the etched05 wall is incoherent. This does not match the reference
weathered limestone, and is rejected before native qualification.

The original triangulation produced stepped diagonal fracture edges. A read-only04
retopology experiment aligned triangles with128 additional fracture constraints. The
first proposal had24 zero-area failures and was rejected. The second consolidated
collinear segments and allowed only interior input merges within a20micrometre CDT
tolerance; protected boundary inputs cannot merge. It replaces10,913 faces with14,151,
adds6,493 vertices, preserves1,167 boundary vertices/edges, all218,166 existing vertices,
and95,151 outside faces. It has no open/nonmanifold or wrong-winding edges; minimum areas
are1.180500299e-9m2 and1.153946539e-5cm2 after native-coordinate float32 conversion.
The aligned clay removes visible stepping. This verifies the undeformed backing proposal
only; it does not qualify the deformed clay, shared caps, exported normals or gameplay.

`surface-field.py`, `study.py` and `retopology.py` are the executed experiment.
`retopology-cache.npz` contains the undeformed backing, provenance and smoothing flags.
`retopology-report.json` hashes its script, field, config and cache. `study-*.json` records
restoration of unchanged38 after each temporary render. Inherited39 author/build/review
files are unused scaffolds; `author.run` and `ridge-build.build` are explicitly disabled
because they do not integrate the40 retopology cache. Do not treat them as a40 workflow.

No Unreal session, package write, startup retry or launcher switch occurred. All840 parent
objects were re-inspected exact, then Blender8204 reopened clean canonical26 and closed.
Final engine owners and MCP listeners are empty. The broader NI-AAA goal remains active.

Next: stop layering additional polygons over38's long slots. Develop a coherent coupled
geological surface across04/05 that replaces those inherited local beds: variable-thickness
strata, nonparallel joint clusters, recessed interbeds and eroded shoulders with limited
undercuts. Include the shared transition and both detail/lagoon-wide clay views before
authoring a saved candidate. Reuse fracture-aligned topology only when needed by accepted
forms;39's actual-perimeter cap reconstruction remains a technical option. Keep822 plants,
arch, shore, aircraft and jetty clearances, and the home island exact. Qualify and compare
native views only after the source forms pass visual review; no automatic promotion.


## Viewed studies

![Primary outcrops](study-outcrops.png)
![Outcrops with fractures and ledges](study-fractured.png)
![Fracture-aligned triangulation](study-aligned.png)

The images are temporary Blender clay studies, not current Unreal gameplay.
`manifest.json` records file hashes, preservation and ownership; `raw.zip` retains
MCP inputs/results, both retopology attempts and review/closure evidence.
