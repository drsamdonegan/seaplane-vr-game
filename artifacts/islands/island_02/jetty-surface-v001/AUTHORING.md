# AAA53 jetty surface — work in progress

Parent2839e4de; prior AAA52 turn PROGRESS. NI-AAA ACTIVE.
254protected/31external files pinned and verified; owner21768, serial MCP8000.
D-backed source and JettySurface_V1Trial namespaces. Source0/native2 trials.
Saved production/map/package stillAAA52; current native preview uses Surface02 barrels
and Surface01 wood. Five material bindings across deck, shore link and camp crate.
All other593actor fields verified exact; geometry and motion unchanged.

Fresh native jetty/deck/camp/barrel views inspected; rust originally flat color patches,
wood has scanned grain with constant roughness. Camp cloth remains lumpy/unfinished.
Rusty Metal02 by Rob Tuytel, PolyHaven CC0, raw 4K source3maps with 2K native cap.
Source01 overly rusty yellow-orange coverage rejected. Surface02 keeps original dominant
blue/pale palette and uses scanned corrosion to break up chipped paint, plus subtle normal
and roughness. Surface01 wood reuses existing ARM sample for grain roughness.

Inspection1 failed on direct Texture.asset_import_data access; changed to get_editor_property,
reinspected exact world. Selection1 scope failed because crate has inherited wood and its
new explicit slot changes override array length; independently declared that slot and
full world match passed. Restoring Original clears inherited overrides exactly. Both
failures retained in native evidence. No shader compile failures.

Next: judge Surface02 matched close/deck/camp and moving views, measure actual cost,
verify current physical contracts and whole scope, retain only if useful. Then explicit
save, fresh reopen and package. Camp cloth and integrated final review remain open.

## Native selection and save
Surface02 moving control exposed a horizontal shading band from the normal basis.
Surface03 builds the normal basis from UV derivatives and geometric normal, retaining
photographed pitting. Three inspected motion samples no longer show the band; 45frames.
Original control44frames, Surface02control44frames. Samples3/22/41viewed ineach.
600frame ABAB Surface03 GPU6.9929/7.0011/7.04915/7.12475ms;411draws each.
Basepass .9482/.9574/.94105/.95745ms. Added .0092/.0164ms basepass; no90Hzclaim.
Full593actor scope and16physicalcontact probes verified. Three materials/fivebindings;
10newpackages include4rejected unassigned barrel variants plus3textures.
Saved map54019d6e686649ee21dcc9de39212116f2405d20b8ca3049289f04e0d4440a4c.
Native21768closed; freshreopen/package next. Currentlauncher remainsAAA52.

Motionattempt1 failed JSON parse before callback; config corrected and subsequent
motion2 completed. Successful motion clients print202teardown warning after restoration.
Cdrive fellto5MB; existing wood source moved byte-exact toD and original path junctioned;
wood-source-offload.json pins allsixfiles; no source/native bytes changed (~210MB freed).

## Superseding AAA54 / NI-D10
Fresh11912 verified saved Surface03 and barrel view, then closed. The user requested half-length broken decking before packaging; AAA54/jetty-shape-v002 retains these materials and delivers the combined change. AAA53 has no separate playable package. Read the AAA54 AUTHORING and current GAME-STATE.
