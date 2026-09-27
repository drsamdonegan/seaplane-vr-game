# Red warbird seaplane — model and serviceable assemblies

## User objective (25 September 2026)

Latest direction: **rough playable repair first**. The user now explicitly asks
to model a quick version and implement access, part removal, replacement and
reassembly to test the fun of mechanic gameplay. Follow
[AIRCRAFT-REPAIR-PROTOTYPE.md](AIRCRAFT-REPAIR-PROTOTYPE.md) before further detail work.

Update the seaplane to AAA quality: a WWII-era red seaplane, well worn and used but
well loved. Include realistic engine and interior components even when hidden.
Group components as a mechanic or engineer would: each piece removed during
disassembly is a separate object. The later game will let a VR mechanic take apart,
reassemble and upgrade individual components. Do not stop at a cosmetic reskin.

This goal remains active until the complete model and integration are verified.
The environment goal continues separately. This document owns aircraft scope;
AIRCRAFT-AAA-STATE.md owns the next action, evidence, native ownership and remaining
gaps. Prior aircraft material-only scopes do not limit this newly authorized rebuild.

## Art and engineering direction

An original, plausible late-1930s/1940s single-seat radial-engine twin-float
aircraft, developed from the current red low-wing silhouette. No claim of being an
exact replica of a named historical aircraft. Rich lacquered red with modest fading,
localized chipped edges, polished hand-contact areas, maintained fasteners, repaired
panels and small operating stains. No uniform grunge, pervasive rust or abandoned
wreck appearance. Materials must distinguish painted alloy, bare/machined/cast metal,
heat-aged exhaust, rubber, cloth, varnished wood, leather and optical glass.

Use historical and maintenance references for the construction logic. The engine
layout is a nine-cylinder, single-row, air-cooled radial in the Wasp class. Specific
dimensions remain design estimates unless explicitly source-backed. Existing flight
power is approximately 450 kW, so do not label a 450 hp reference engine an exact
match. Enlarge/redesign the cowling as required to fit believable machinery rather
than shrink internal parts into the old decorative opening.

## Required completion evidence

| Requirement | Evidence needed before completion |
|---|---|
| AAA exterior and period identity | Fresh Blender and Unreal close/medium/wide views; inspect silhouette, smoothness, panel fit, thickness, fasteners, paint/wear logic and reflections at cockpit/hand distance. Actual rendered quality, not polygon counts or a manifest alone. |
| Complete internal engine | Cowling-off and staged teardown views; crankcase, crankshaft, master/articulating rods, pistons/pins/rings, cylinder barrels/heads, valves/springs/rockers/pushrods, cam/tappets, intake/exhaust, ignition, starter/generator, fuel/oil equipment, cooling baffles and mounting hardware. No hollow decorative stand-ins presented as finished internals. |
| Complete aircraft interiors | Fuselage frames/longerons/stringers, bulkheads/firewall, wing spars/ribs and attachment fittings, float structure/compartments, cockpit backs/sides/undersides, floors, seat/harness, instrument bodies/wiring, controls/linkages/cables, tanks/lines/valves and electrical equipment. Review with skins/covers removed. |
| Every removable piece separate | Source object and runtime part inventories with stable IDs, assembly ownership, pivots, connector and fastener associations. Integral castings may be one piece; removable covers, plugs, hoses, fasteners and internal parts may not be permanently fused. |
| Mechanic-ready organization | Named assemblies and service dependencies; exploded and reassembled transforms agree; receiving holes/fittings and removal directions have plausible clearance. No detached lines, impossible routing or parts intersecting through assemblies. |
| Texture/geometry quality | Correct normals, bevels, UV density, seams, detail scale, non-placeholder materials, purposeful wear, no z-fighting or missing backs. Verify parts individually and assembled. |
| Working Unreal aircraft | Native imports/materials compile/save/reopen; source-to-runtime part/pose correspondence; existing controls, instruments, propeller, boarding and aircraft anchors remain usable. Update affected collision/data coherently when new geometry requires it. |
| VR-suitable delivery | Appropriate LODs/material sharing and visibility policy with separate source/service identities retained. Measure runtime cost in the actual scene. Provide a current build and audit of limits; do not equate desktop checks with physical headset acceptance. |
| Durable source and provenance | Original authored Blender source, scripts/configuration, source/reference records, exported parts, assembly manifest, verification and current queue. No dependencies on the unresolved historic intake asset. |

The initial mechanic gameplay is now explicitly requested as a rough prototype. The
model must support it genuinely; a monolithic runtime mesh with decorative cut lines
does not meet this goal. Baking distant representations is allowed only alongside
the complete individually addressable source/service parts and reversible mapping.

## Execution sequence

1. Audit the current source, physical/control datum and runtime bindings; record a
   visual baseline and references. Establish units, naming, assembly and connector
   contracts. This is preparation, not model completion.
2. Build a complete inspectable radial engine and accessory/mount system, with a
   representative cylinder teardown proving the part contract before replication.
3. Rebuild removable cowling, nose, propeller and firewall around that machinery.
4. Rebuild fuselage, wing/tail and float structures, skins, hatches and fittings.
5. Rebuild the cockpit and route fuel/oil/electrical/flight-control systems with
   complete hidden backs, connections and mounting detail.
6. Finish wear/materials/UVs, close-contact details and assembly consistency. Render
   the whole aircraft and open assemblies; correct observed quality gaps.
7. Integrate through serial Unreal MCP, preserve coherent runtime behavior, author
   LOD/visibility policy, review fresh native images and measure performance.
8. Package, inspect the delivered aircraft, verify every requirement above and
   document remaining limitations. Only then consider completing the goal.

Do not repeatedly polish a small completed module while leaving required systems
unbuilt. Do not claim the full aircraft is AAA from a single engine render. Keep
moving through the full requirement matrix, then perform integrated refinement.

## References

- [Smithsonian Wasp R-1340 SC1 collection record](https://airandspace.si.edu/collection-objects/pratt-whitney-wasp-r-1340-sc1-radial-9-engine/nasm_A19761915000): period nine-cylinder radial context; not a manufacturing drawing.
- [FAA Powerplant handbook, chapter 1](https://www.faa.gov/sites/faa.gov/files/03_amtp_ch1.pdf): radial engine construction, master/articulating rods and reciprocating-engine assemblies. Local read-only reference under artifacts/aircraft/warbird-v001/references.
- [1941 Aircraft Year Book](https://www.aia-aerospace.org/wp-content/uploads/the-1941-aircraft-year-book.pdf): period engine specification context; exact relevant pages must be inspected before attributing dimensions.

## Ownership and resumption

Use Blender MCP and Unreal MCP for source/asset work. Never overlap native owners.
Coordinate with the environment thread before launches or modifying package-bound
files. New aircraft source/scripts live under artifacts/aircraft/warbird-v001 and
scripts/aircraft/warbird. The artifacts folder is D-backed. Keep the accepted runtime
aircraft available until each candidate is ready for source/native comparison.

On continuation: read this file and AIRCRAFT-AAA-STATE.md, inspect actual processes
and current artifacts, then execute the next unfinished requirement. Classify the
previous turn by authoritative progress, a verified live wait, or no progress. Do
not restart the audit or rebuild a completed module just because context compacted.
