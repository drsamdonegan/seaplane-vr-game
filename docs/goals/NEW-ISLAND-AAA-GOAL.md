# Both islands and lagoons — AAA environment goal

Requested 2026-09-13. Stable feature: `island_02`; goal: `NI-AAA`.
This brief owns the new goal. The single NEW-ISLAND block at the top of
[GAME-STATE](GAME-STATE.md) owns progress and the exact next action.

## Latest instruction — NI-D15, 24 September

The user no longer needs flight testing. Focus on beautiful, natural AAA-quality
landscapes and environments on BOTH islands following the references. The larger
island's water, cliffs and plants must reach the smaller island's quality; copy and
adapt suitable components. This supersedes old route/berth/return-flight work orders
and any flight demonstration requirements below. Preserve gameplay by scoping art
changes; do not resume pilot tuning or flight tests. Review actual native scenery,
fix visible art gaps and deliver saved, reproducible improvements. The smaller
island's accepted cliffs and compact lagoon remain the style benchmark.

## Objective

Transform both the original larger island and the compact second island, their lagoons, beaches and jetties
into a cohesive AAA-quality playable Unreal environment that mirrors the seven original
references and six later compact-island/arch references as closely as possible in landform, geological character, vegetation,
water clarity and colour, lighting, atmosphere and close detail. Judge the result from
actual aerial, approach, cockpit, waterline and beach views, including movement.

**The references are not to scale.** Match their visual relationships and sense of place;
choose dimensions that support the existing seaplane, landing lane, navigable entrance,
turning room and close taxi. Preserve the approximately one-minute flight, continuous
world, home gameplay layout, normal aircraft controls and floating jetty behaviour.

**Latest direction, NI-D08 (2026-09-13):** make the new island smaller, with a cosy,
enclosed lagoon and a naturally formed limestone arch as its sea entrance. The
[six new references](../reference/new-island-compact-arch-2026-09-13/README.md) take
precedence for scale/composition, enclosure and entrance topology. Replace the broad
open horseshoe mouth with a real navigable arch and rock roof. Land offshore and taxi
under the arch; preserve aircraft/jetty dimensions and comfortable turning/berth room.
Earlier structural acceptance does not freeze the oversized footprint. Finish this
landform/entrance revision before placing canopy authored for the old size.

Deliver reproducible Blender source, verified Unreal assets, a current playable package
and visual/performance evidence. Iterate on the user's review until this brief is met.
A plan, asset import, shader swap or attractive still alone does not complete the goal.

**Latest user direction, NI-D09 (2026-09-18):** “The cliffs look great, please move onto
making the trees, the beach and the water look beautiful too.” Preserve the accepted
cliffs at LagoonShore01. Prioritize a coherent trees/beach/water art pass, then supporting
jetty/camp and integrated scene work. This is cliff visual acceptance, not acceptance of
the remaining environment or final playable/performance delivery.

**Latest user direction, NI-D10 (2026-09-20):** make the jetty about half as long, with much more haphazard, rickety and broken-looking wooden boards. This supersedes earlier instructions to preserve jetty dimensions. Retain full-size barrels, credible shore attachment, a usable walking path, floating motion and seaplane access.

**Latest user direction, NI-D11 (2026-09-21):** add giant rocks in the water,
scattered around the new island's outside circumference along the cliff faces.
Use varied natural limestone masses, uneven spacing and partial submersion;
preserve the arch entrance, offshore landing/approach and outward escape route.

**Latest user direction, NI-D12 (2026-09-21):** add beautiful moving, flowing water
caustics on the rock cliff faces: sunlight reflected from the lagoon should cast
rippled light above the waterline. Use gentle organic motion, believable scale,
soft height/distance fades and localized receivers. Preserve accepted rock detail,
the home environment and the existing underwater caustics. Review actual moving
Unreal views and the current playable delivery, not only a static shader preview.

## Accepted foundation and scope change

The user states: “I am satisfied the island and jetty are in tact.” The construction phase
is accepted and the new environment-art priority supersedes its previous work order.
Do not require old flight-test repetitions or resume pilot tuning before starting art.
Historical unrun third-flight, return, ten-second berth, package and headset checks remain
unrun; user acceptance does not manufacture technical passes. Use relevant checks when
assessing regressions and final delivery. Structural acceptance is not final AAA approval.

Starting snapshot, superseded by later GAME-STATE entries:

- Map `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`, SHA256
  `692a277c310ba06ed732df2c846cc74e3c15842b694c772402b5abb0b83f7308`.
  Seventeen terrain actors plus one two-component floating jetty actor.
- Island [234000,312000,0]cm, yaw -36.86989764584402 degrees; jetty anchor
  [246780,329040,0] cm. Two direct flights measured 59.66764 s and 59.61992 s airborne.
- Sources `artifacts/islands/island_02/v001/DriftwoodCove_Blockout.blend` and
  `artifacts/islands/island_02/jetty-v001/DriftwoodCove_BarrelJetty.blend`.
  Preserve these as rollback; produce versioned art revisions.
- Source/native geometry, jetty movement and static contact checks passed. Crude cliff
  walls, flat terrain, unfinished water, absent canopy and pale regular jetty shading
  remain the art starting point.
- Public launchers still select `D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`.
  A new-island package has not yet been delivered.

## Reference targets

Use the exact seven originals in [the reference archive](../reference/new-island-2026-09-13/README.md).
Preserve their order and hashes. Reinspect relevant originals at the start of each art stage.
They are visual references, not licensed textures to distribute in the game.

| Area | Required appearance | Photos |
|---|---|---|
| Island silhouette | Irregular compact limestone mass, wooded high point, rugged headlands and a deeply recessed lagoon. Replace the smooth uniform ring. | 4,5,7 |
| Inner cliffs | Tall pale limestone with believable horizontal bedding, large fractured masses, secondary joints, weathered ledges, broken tops, crevices and pockets of growth. | 2,3,6 |
| Outer coast | Varied sheer faces, buttresses and wave-worn feet; occasional cave/recess accents if they support the silhouette and fit the budget. | 4,5,7 |
| Compact enclosure and arch | Smaller island, cosy lagoon and a naturally formed rock arch as its usable sea entrance. Required topology, not an optional cave accent. | Later photos 1–6, especially 5 |
| Water | Visible stone and sand through clear turquoise shallows, richer teal then deep blue with depth; calm lagoon ripples, reflections and restrained shore foam. | 1,2,3,6 |
| Wooded rim | Dense varied Mediterranean-like canopy masses, uneven heights/edges, exposed rock openings, shrubs and ledge growth. Read as a wooded island from air and water. | 2,4,5,6,7 |
| Beach | Intimate pale crescent, natural grading, sand/pebbles/talus, wet contact and a believable underwater shelf. No floating rocks or terrain seams. | 1,3,6 |
| Jetty and camp | Irregular weathered planks/slabs, visibly lashed barrels, worn paint/rust, ropes, fenders and credible shore attachment. A small tent and restrained supplies suggest a remote stop. | 1,2,3,6 and written barrel requirement |
| Lighting | Clear daylight, warm pale stone, cool water, rich green foliage, readable rock relief, contact shadows and believable reflected light/distance atmosphere. | All |

AAA quality means coherent large, medium and fine detail at real play distances. Prioritize
close lagoon walls, shoreline, water and jetty; use efficient canopy masses and distant
detail elsewhere. Extensive close forest exploration is outside this goal.
Avoid repeated masonry, equally spaced strata, melted rock, obvious modules, stretched
textures, planting grids, floating roots, chalky opaque water, visible sea-plane edges,
excessive foam, texture swimming, flicker and conspicuous LOD transitions.

## Ordered art progression

| ID | Step | Required stage evidence |
|---|---|---|
| AAA-01 | Establish visual baseline and art direction. Inspect references/source/native state, fix repeatable cameras and rank the largest visible gaps. | Fresh native/reference comparisons, visual brief, protected route envelopes and rollback. |
| AAA-02 | Refine limestone massing: inner bowl, outer silhouette, high point, headlands and beach relationship. | Neutral-material and lit aerial/waterline comparisons show convincing large forms; source/native collision matches; approach/taxi space stays clear. |
| AAA-03 | Develop cliff detail at three scales: geological structure, fractures, weathering, material variation and talus/waterline contact. | Close and distant views show believable relief without repetition, stretched textures, seams or disconnected cladding. |
| AAA-04 | Build lagoon depth, seabed and shoreline appearance: shelves, stones, clear turquoise water, reflections, ripples and restrained foam. | Overhead and moving taxi views agree; visible/physical water and depth remain coherent; home water is preserved. |
| AAA-05 | Establish the wooded rim and transitions with varied canopy, shrubs, ledge growth and exposed rock. | Aerial/water-level silhouettes resemble the references; roots/LODs/motion are sound and measured cost fits the renderer. |
| AAA-06 | Finish beach, floating jetty and small camp at player distance. Refine wood, barrels, ropes, fenders and ground/shore contact. | Actual cockpit/waterline/beach views show believable wear and scale; collision, floating movement and shore link stay synchronized. |
| AAA-07 | Integrate lighting, shadows, colour, atmosphere and restrained ambience. Correct the largest remaining visual differences. | Matched views and moving review show coherent exposure/materials, with major defects resolved rather than hidden by framing. |
| AAA-08 | Optimize, save/reopen, validate affected gameplay, package and present for user review. Iterate agreed refinements. | Source/native manifest, verified current package, played/performance evidence and recorded user visual review. |

Resolve dependencies sensibly: prototypes may help judge massing, but do not polish small
colour details while the landform is visibly wrong. Use controlled revisions and preserve
the best result. Diagnose failed comparisons instead of repeating an unchanged method.

## Acceptance and delivery

Review at least eight repeatable views: whole-island aerial; close overhead lagoon; offshore
approach; cockpit landing final; entrance taxi; inner wall at water level; float-height jetty;
beach looking back to water. Also inspect moving approach/taxi and an aerial orbit. Match
camera, exposure and render settings for before/after comparisons. Real Unreal captures
are acceptance evidence; source renders and generated images are supporting work only.

Complete only when:

1. All main reference traits read together across relevant views and in motion. No major
   blockout surfaces, repeated cliff modules, unfinished shore joins or rendering artifacts
   remain in normal play views. Record defects by stable ID and fix the largest first.
2. Home island and controls remain intact. Both islands share continuous playable sea;
   spacing, external landing, entrance, taxi depth, close-jetty space and outward escape
   remain usable. Inspect affected geometry and collision when art changes them. Per NI-D15,
   do not run further flight tests or resume the former pilot/construction loop.
3. Geometry/collision agree, jetty/shore-link motion stays coherent, and water appearance
   agrees with physical height and does not hide unsafe shallow obstacles.
   The full aircraft envelope fits along the complete arch passage with adequate depth
   and clearance. Retain the established passage and turning space through scoped art changes. A wide
   unroofed gap or decorative cave that is not the entrance does not satisfy NI-D08.
4. Measure CPU/GPU/frame pacing, memory and streaming on the project renderer/settings,
   including simultaneous island visibility, cliff approach, vegetation, water and jetty.
   Preserve the master native 90 Hz target and applicable memory budgets. Use suitable LODs,
   instancing and assets based on evidence; desktop timings are not headset timings.
5. Explicitly save source/assets, compile changed Blueprints, build and test changed C++,
   reopen and verify persistence, then cook/package/launch the current scene. Preserve the
   prior working package until its replacement is verified.
6. Present fresh comparisons and moving evidence to the user, record their visual review
   and resolve agreed refinements. Do not confuse their structural acceptance with final
   approval of this goal's environment quality.

Existing physical PSVR2 testing is user-reported complete. Do not repeatedly request old
checks or make device access an independent-art blocker. Record specific final device
evidence gaps honestly and continue useful work. Never invent visual approval or measurements.

## Persistence contract

- On every resume read `CLAUDE.md`, this goal, the single NEW-ISLAND block in GAME-STATE and
  applicable `AGENTS.md`. The former construction plan/runbook provide technical context;
  this art progression and the live queue now determine what to do next.
- Use Blender MCP for source and serial Unreal MCP for native authoring, with `scripts/game`
  as the reproducible pipeline. Inspect before changes and keep one GPU owner. Never use
  retired Unity builders. Preserve unrelated dirty work and the home gameplay layout; apply the latest NI-D14
  home-environment refresh direction.
- Keep source/config/assets in versioned `island_02` scope; reuse suitable existing assets
  through destination-specific instances. Record licenses/provenance of new external assets.
- References are not to scale. Dimensions may change to improve their visual relationships
  while retaining measured gameplay envelopes. Do not freeze crude blockout geometry or
  copy photo dimensions blindly. Shared renderer/water changes need home regression evidence.
- Update GAME-STATE in place after every meaningful stage and before compaction: AAA stage,
  exact next action, owner/PID/editor state, source/config/map/package revisions and hashes,
  evidence paths, visual defects, attempts and user decisions. Keep detailed receipts in
  linked audits and commit scoped work.
- Resume the saved next action. Do not restart construction, forget user acceptance, reset
  failure history or declare success because a context/time boundary was reached.

Resume command: **Continue the new island AAA goal from GAME-STATE.**

## 24 September user feedback and expanded environment scope

NI-D13: Keep the moving water-reflected cliff light, but reduce local intensity and
make its distribution more widespread and even rather than patchy.
NI-D14: The user loves the second island cliffs, water and environment and asks for
a substantial original/home-island refresh using the same visual language. The old
home appearance freeze is superseded. Preserve its usable layout, normal controls,
boarding, flight route and navigation while improving limestone, water, beach and
vegetation. Compare actual native views and motion before delivery.
