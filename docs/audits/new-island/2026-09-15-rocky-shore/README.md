# Dry flank shore study

PROGRESS in NI-AAA. All 822 original bulky plants are already replaced by the approved
natural models. Native inspection verified their 21 groups, transforms, ground support
and saved settings. This study changes no plant, terrain vertex, UV, normal or object pose.

The retained map remains `853fad484281f4d7f5a79906acf42b629b2e8577f369407ee1752748c4e3e4bc`,
with V30 terrain and canopy-v021. The candidate is **not retained**. Its source and
16 imported, unbound native packages are preserved for reproducibility.

Blender measured the 16 shore profiles. Most narrow flank banks rise 2.05 m across
about 0.96 m, roughly 65 degrees, while sectors 06–09 contain the much broader rear
beach. The sixth compact-island reference concentrates sand at the rear and shows
rock at the side waterlines. The candidate reassigns 3,020 dry steep-bank triangles
from the sand role to the existing limestone role in sectors 00–05 and 10–15.
It preserves every submerged face role and all 840 represented object geometries and poses.

The source was saved, reopened and exported as twelve FBXs. Unreal imported and
explicitly saved twelve meshes plus four source materials. Every vertex position,
total triangle count and per-material-section triangle count matches the export.
Component material overrides remain exact, including the retained continuous beach
and seabed shader. No existing asset package was changed by the import.

The temporary preview changed only twelve terrain mesh references. Native checks
confirmed all 822 plants (maximum ground error 0.005566 cm), seven clear route sweeps,
sixteen jetty contacts (maximum error 0.0000805 cm), 529 home actors and 1,697 protected
home packages. No C++ or Blueprint was changed.

Three matched actual Unreal before/after pairs were viewed: the close side bank,
beach looking through the arch, and whole-island aerial. Limestone reduces the tall
sand collar, but the long uniform bank, pale fringe and dark slivers remain prominent.
The wide-view improvement is small. This supports the rock-at-flanks direction, but
does not justify integrating twelve replacement meshes as the standalone solution.
No motion or cost loop was run for this unretained candidate. Existing packaged
delivery, final performance and user AAA review remain open.

The next source work should inspect bank adjacency, closure faces and normals at the
visible dark slivers before authoring a connected low-shore revision. Preserve the
broad rear beach, exact wet substrate, natural plants, arch and taxi clearance. Carry
the limestone/sand relationship forward in that geometry work; do not repeat this
role-only trial, whole-ring smoothing or scan-strip cladding. The already resolved
angular beach/seabed colour boundary is a separate defect and remains fixed.

Operational evidence records two recoveries. The first Blender quit operator was
explicitly rejected by the addon, and its suggested `bpy.app.quit` was unavailable.
The addon's public server-stop API returned normally and let the background CLI exit;
owner absence was verified without a forced kill or sandbox changes. Initial Unreal
discovery reached the newly launched editor before readiness; the same owner became
ready and subsequent LIST/DESCRIBE succeeded. No mutation was issued before inspection.

See `manifest.json`, the actual PNG pairs and `raw.zip` for source/native records,
full-world comparisons and verified restore/owner closure. This does not mark NI-AAA
complete. The public launcher still selects the older `lagoon-ripples1-1` package.
