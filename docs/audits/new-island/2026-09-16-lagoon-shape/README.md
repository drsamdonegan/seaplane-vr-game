# Connected lagoon shape and wooded rim

NI-AAA / AAA-02 and AAA-05, 2026-09-16. Canonical starting scene is V33 terrain,
c24 canopy and map `8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8`.
All 822 original bulky plant instances have already been replaced with the approved
models. This study preserves those models and improves their collective massing.

## Change and scope

The preceding relief-only study left a regular bowl with broad pale slopes. This
study changes the connected large forms: a narrower eastern coast, an inward east
headland, a sheltered western beach pocket and a northwest shoulder. The east rim
is lower; 599 small-tree crowns widen 1.28 times and grow 1.12 times in height.
Affected plants move with their support and are re-seated against the actual surface.

Source V2 contains 840 objects, 18 terrain meshes and 822 plants. Fourteen terrain
meshes and 703 plant transforms change; four terrain meshes and 119 plant poses are
exact. All 21 approved plant prototypes and their materials remain exact. The arch
and original vertices in the low central taxi/jetty strip stay exact. Submerged Z
stays exact, but underwater XY changes require new optical depth data.

V2 source SHA256: `971b0f2b849881e7445f0485278fb85164a300ea7d0b2946957dbe460bcdbe7e`.
The complete Blender source was saved, reopened and read back before export.

## Source qualification and preserved failures

- The first displacement field compressed too far in a sampled horizontal Jacobian
  check and stopped before mutation. Revised east displacements give minimum 0.29135
  over 109,461 samples. This is a sampling guard, not a global injectivity proof.
- The first author assumed an unchanged desired root XY meant unchanged support;
  it stopped before mutation. Actual triangulated support is now checked.
- A second proposal could not seat four roots within 2 m. Search reaches 6 m with
  the original height, normal, relief and protected-volume criteria unchanged.
- V1 saved successfully but crossing analysis failed. Five sectors contained cap
  crossings, including some already present in the parent. A sixth contained new
  coarse/fine roof crossings caused by the northern displacement field.
- V2 removes that northern field and retriangulates affected closure caps with
  constrained boundary triangulation. It preserves exterior sharp flags and UVs,
  and separates cap normals from exterior shading.
- All 18 meshes are closed, positive-volume and nondegenerate. All 9,269 shared
  original positions agree. Fourteen changed meshes pass the finite crossing check;
  it excludes shared-vertex neighbors and coplanar containment.
- All 822 roots pass after source reopen. Fourteen FBXs and 378 distributed first-hit
  contact controls were exported. Failed scripts, reports and the V1 blend remain.

## Optical data

Complete inputs for all 18 meshes / 1,981,118 triangles were regenerated with the
existing 1024-square atlas bounds and filtering. New image SHA256:
`86786dc34d18abb57d0562a1c0d13db69dbe620f723263b77e86032316d8a670`.
Arrays SHA256: `4050fa3931d4887446156c70740af2fea17563668b562e42b5c2eca388507d9f`.
The first shape comparison uses baseline water. No matching native depth texture
is bound yet, so it cannot establish final water/shore coherence.

## Native qualification

Blender12612 closed cleanly before Unreal17480 opened. Official MCP discovery and
inspection verified the saved scene and home environment before mutations.
First import stopped after the lagoon floor: the verifier expected four source
material slots, but Unreal correctly removes three empty slots. Read-only recovery
inspection proved old/new native floors both have one seabed slot, 31,488 exact
triangles, identical materials, and the full saved world unchanged. Five new private
packages existed; no prior package changed. Corrected verification compares nonempty
source roles and original native slots. The resumed import reuses only the inspected
floor unchanged and imports the remaining thirteen fresh meshes.

Import and preview pass: 14 exact mesh substitutions and 703 declared plant transforms,
with all other observed world fields unchanged. All 822 native root contacts pass
(maximum error 0.00493722 cm), as do 378 distributed terrain contacts (maximum error
0.00165710 cm), seven route sweeps and sixteen jetty contacts. The 529 home actors and
1,697 home packages remain unchanged. Eighteen private import packages were saved.

## Visual decision

**Qualified composition for matching depth and canonical integration.** Ten actual
Unreal captures were manually reviewed at matching cameras: production aerial,
whole lagoon and flank, plus plain-material aerial and whole lagoon. Plain previews
cover the thirteen changed nonempty rock slots; unchanged sectors retain production
materials, explaining the deliberate colour boundary in those diagnostic images.

The narrower east profile and stronger inward headland make the perimeter less
regular. Fuller small-tree crowns improve the wooded rim, and the closer headland
frames a more sheltered interior. These are worthwhile large-form changes to carry
forward. The main inner wall, pale terrain and beach band still need substantial art
work; this is not final AAA acceptance. The flank also exposes broad smooth faces and
thin sharp fragments that belong in the later geology pass.

| View | Saved baseline | Qualified candidate |
|---|---|---|
| Aerial | [Before](before-aerial.png) | [After](after-aerial.png) |
| Whole lagoon | [Before](before-wide.png) | [After](after-wide.png) |
| Shore flank | [Before](before-flank.png) | [After](after-flank.png) |
| Plain aerial | [Before](before-plain-aerial.png) | [After](after-plain-aerial.png) |
| Plain lagoon | [Before](before-plain-wide.png) | [After](after-plain-wide.png) |

Production materials restore exactly after the candidate plain preview without
reloading the map. Full RESTORE then proves the original V33/c24 world and map exact.
The final baseline plain comparison also restores production materials and reopens
the saved map cleanly. Candidate geometry remains saved as unbound private assets.

Next: use the regenerated full optical atlas with this exact geometry/plant candidate,
verify the shared water chain and home scope, review actual shore views, then integrate
the qualified combined result into new canonical terrain/canopy revisions. Do not
restart the broad shape study solely because deferred geology and ground art remain.

No final AAA, played arrival, current package, motion, performance or headset claim
follows from this still-image comparison. No user visual approval is inferred.

Unreal17480 closed normally. Its native close receipt precedes the expected transport
ReadError as the server exits. Fresh process and listener inventory found no authoring
owners and nothing listening on 8000/9876. Both source and native controllers are
archived with the ten images and exact package/source pins in `manifest.json`/`raw.zip`.
