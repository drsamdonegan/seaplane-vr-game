# Straight nose correction

The user requested a straight fuselage instead of the raised nose immediately
behind the propeller. The former forebody centre rose from8cm to39cm; the cowling
and propeller were at43cm. The revised forward centre line remains at8cm through
the cowling and propeller. The rounded nose and original baked weathering remain.

Lowering a full-size propeller alone would intersect the water. The unchanged
floats and their fittings therefore move35cm lower in the aircraft frame, with
longer supports meeting the original fuselage attachments. The equilibrium body
height rises by the corresponding amount. The complete rotating propeller sweep
retains17.14cm of static flat-water clearance. This also retains the existing
propeller diameter, powerplant design and aerodynamic/control tuning.

`straighten_reference_nose.py` revises the inspected finished Blender source via
Blender MCP. `before-config.json` records the prior geometry. UVs, topology and
all three texture files remain exact. Eight render parts change vertex data;
eleven retain exact local geometry (the cowling/propeller use new instance
pivots). Render cost remains39,695 triangles and19 parts. Thirty-eight matching
convex contacts are regenerated; the three inner cockpit contact hulls remain
unchanged. Component masses stay1,400kg in total; updated locations produce a
derived mass frame, thrust station and stable hydrostatic balance at all nine
existing roll samples.

The hydrostatic search bracket follows the float datum. An initial solve using
the old absolute bracket hit its upper height bound at20degrees of roll; the
residual/stability thresholds were not changed. Source/export checks pass after
updating the search coordinates.

Unreal MCP imports only affected render meshes and collision, updates the
derived DataAsset, and binds the current map's aircraft. The381-actor island and
1,353 packages include the environment task's latest saved cliff/shore lighting
preparation. All non-aircraft actors and non-aircraft asset packages remain
unchanged. Local cockpit meshes and hand/seat anchors are preserved, and no
tutorials or controller flight mappings are added.

Evidence starts in `gates/reference-straight-nose`, with serial native receipts
in `gates/mcp/straight-nose-*`. The retained `before-side.png` and `after-side.png`
use the same orthographic source camera. Native side and quarter views confirm
the shape in the latest island. Flight, control and final package results are
recorded in the completed validation receipt alongside this document.

The19 focused cockpit/journey/prompt tests pass with rendered offscreen D3D11.
The native Chaos test also passes: target reached43.49s, circuit360.002degrees,
maximum altitude122.29m, maximum speed53.10m/s, engine cut121.44s and stable water
landing162.76s. It uses the saved revised DataAsset, normal production commands
and the full native six-axis rigid body, with no added test forces or relaxed
thresholds. Two rendered test launches stalled waiting for the legacy visual
meshes instantiated by the test actor; neither produced a flight verdict. The
completed physics-only run disables rendering and compiles those meshes
synchronously. This does not establish a new headset or frame-rate result; the
updated island appearance is separately verified by the native rendered views.
