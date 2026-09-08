# Base cliff structural diagnosis

## Structural source trial 1 — rejected

The first base-wall trial moves 6,465 vertices in 02_A, at most 1.50001 metres, within the 57–84 degree sector from (0,100) and heights 5–34 metres. All 1,162 open-boundary vertices, shoreline and upper-rim vertices remain fixed. Topology is unchanged. This is a distinct base-profile experiment; old material and overlay caps stay closed. Structural cycles are now source 1/3, native 0/3.

The matched neutral render breaks the shelves but exposes pinched slivers and smooth vertical grooves. The diagnostic finds 29 faces rotated more than 90 degrees relative to their original normals. First-hit filtering left a discontinuous vertex mask; simply displacing the exposed vertices is unsuitable. Reject before Unreal import. Next revision must use a contiguous wall region and verify face orientation before visual review. No production mesh, collision, map or bindings changed. The derivative was saved and reopened clean, with the hash recorded in its manifest; the owned Blender helper was then stopped. No AAA or gameplay acceptance.

Blender MCP inspects the accepted LagoonReshape source without saving changes. The source hash remains ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a. Five cliff meshes include submerged, upper and rim surfaces; aggregate face-area bins therefore must not be interpreted as visible-wall statistics. Object scales are all one.

Seven horizontal ray profiles from (0,100) metres measure first intersections every two metres in height. Between z=0 and z=30, visible wall retreat is approximately 5.3–11.3 metres across these directions. These are sparse shape samples, not navigation-clearance or collision acceptance. The 90-degree profile crosses the 02_A/03 mesh division, so its changes cannot be attributed solely to individual shelf shapes.

Neutral material overrides on the previously verified identical five-mesh derivative expose long smooth shelves and shallow slopes. The beach view is useful; the closer view is too tight and low-contrast to grade the overall form. Neither is a game screenshot. No geometry, production bindings or assets changed; the original source was reopened clean after both renders. The owned background Blender process was stopped after that clean reopen.

Next structural feasibility work should isolate a continuous visible section of 02_A away from its joins, quantify the exact boundary vertices and collision/walking envelope, and compare a steeper irregular profile in neutral clay before material detail. Preserve rim and waterline interfaces and verify any changed collision against the actual player route. This changes the base wall shape, unlike previous capped overlay/cladding/scan assemblies. A new geometry trial is not yet prepared or counted. Material study stays parked at source3/native2; all earlier caps remain closed. The AAA environment and complete PSVR2 journey remain unaccepted.

Reproduce measurements by invoking `inspect()` in `scripts/game/inspect_cliff_structure.py` through Blender MCP. Raw JSON and the two diagnostic PNGs accompany this report.
