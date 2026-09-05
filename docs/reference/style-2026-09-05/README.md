# Island and lagoon art direction

The seven JPGs in this folder are unchanged copies of the user's references supplied on
2026-09-05. They describe **style and rough island/lagoon shape, not scale**. They are reference
material, not licensed game textures or distributable aircraft assets.

The requested experience is a high-quality island and lagoon with a red seaplane: put on PSVR2,
move from shore to the aircraft, board, operate believable cockpit controls, and fly out of the
lagoon. Returning, landing, mooring, and exiting remain part of the existing acceptance loop.

| Reference | Main use |
|---|---|
| [Photo 1](photo-1.jpg) | Clear turquoise shallows, deep-blue water, detailed timber, red aircraft |
| [Photo 2](photo-2.jpg) | Player-height approach, aircraft presence, wall detail and lighting |
| [Photo 3](photo-3.jpg) | Beach, jetty, camp, enclosed lagoon composition |
| [Photo 4](photo-4.jpg), [Photo 5](photo-5.jpg) | Broad island silhouette, pale cliffs, varied forest canopy, open sea |
| [Photo 6](photo-6.jpg), [Photo 7](photo-7.jpg) | Lagoon enclosure, crescent beach and broad landform relationships |

## What should carry into the game

- Warm, stratified limestone with irregular blocks, fractures, recesses, and convincing relief.
- Clear aqua/teal shallows over a visible bed, a readable deep-water transition, reflections,
  small waves, shoreline contact and sun sparkle that remain stable in stereo.
- Dense but varied pine/scrub canopy, believable tree proportions and rooted placements.
- Detailed shore, wet/dry sand, rock contact, timber jetty and camp props at player distance.
- A red seaplane with a finished, legible, reachable cockpit; coherent light on the whole scene.
- A sheltered lagoon surrounded by cliffs, a usable beach/pier, and a believable departure route.

## What may change

Island size, exact perimeter, cliff heights, beach proportions, lagoon dimensions, opening,
mooring location, and departure heading may change to improve composition, traversal, flight
clearance, comfort, and measured performance. Do not infer metres or a flight envelope from
these images. The existing S.21 asset decision remains an implementation choice; the pictures
do not impose an exact aircraft type.

Aircraft dimensions, hand reach, seat calibration, collision alignment and Unreal's
100 uu/metre conversion must remain physically consistent. Island-scale flexibility does
not permit aircraft or interaction scale errors. The earlier 100-fold import error has
since been corrected; current runtime reach and comfort still require verification.

## Visual acceptance

The product authority is [GAME-PLAN](../../../../Seaplanes/docs/goals/GAME-PLAN.md).
Review one current build at the beach, pier approach, seated cockpit, taxi waterline,
departure, island exterior and aerial lagoon. Include moving stereo views, not just stills.

Score each row **FAIL / ACCEPTABLE / TARGET** and attach a view and concrete defect notes.
TARGET means the qualitative characteristics above read convincingly at the viewing distance;
it does not mean identical pixels. Final sign-off requires every row at TARGET, no visible
placeholder, floating/intersecting object, obvious repeated pattern, one-eye defect or distracting
pop, and the user's visual approval in the headset. An unobserved row stays UNVERIFIED.

| Review row | Required evidence |
|---|---|
| Landform and composition | Interior/exterior/aerial: enclosed limestone lagoon and usable departure |
| Rock and shore materials | Pier/shore at eye height and near surfaces: relief, texture, contact, no tiling tell |
| Water | Shore/cockpit/moving departure: depth, clarity, reflections, stable detail and shoreline |
| Vegetation | Interior and exterior in motion: rooted plants, varied silhouette, no floating crowns/popping |
| Lighting and atmosphere | One continuous route: readable shade, warm light, coherent sky/horizon, stable exposure |
| Aircraft and cockpit | Boarding and seated views: finished geometry/materials, readable instruments, reachable controls |
| Integration in VR | Head movement and flight: consistent scale, occlusion, stereo, motion and runtime performance |

Existing ideal-frame images and numerical gates remain historical diagnostics. Keep their
raw results; do not lower thresholds to make a report green. Reclassifying a composition
metric requires the recorded 2026-09-05 product decision and a new, explicit review rubric.
An old similarity score cannot grant visual acceptance.
