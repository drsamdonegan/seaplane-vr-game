# BedBounce01 — AAA45 retained lagoon progress

Shaded sand beneath the lagoon is modestly easier to see. This localized underwater
ambient fill preserves the direct cliff/canopy shadows and the original dry beach.
It is a retained working improvement, not final AAA quality or user acceptance.

## Diagnosis and exact change

Compact references1/6 and the current AAA44 packaged overhead were actually inspected.
Native GEN_Sea-hidden overhead and oblique controls show broad dark shapes remain on
the lit seabed. They follow direct cliff/canopy shadows; surface reflection alone is
not their main source. Water was restored before material work.

Two copies of the current BeachContactAO ground parents each gain one custom emissive
node. It reuses existing textured base colour and world position; no new texture sample.
The ambient contribution is base colour*0.7, smoothly faded from zero at30cm below sea
level to full at1.8m, localized to the lagoon. Emission is exactly zero at Z>=-30cm.
Original graph nodes/settings/outputs except emission and resolved parameters are exact;
proof in bounce-prepared.json and bed-bounce.py. Both compiled without errors and saved.
No water shader change: ColumnExtinction02, Reflection10, physical level/depth and wave
animation all remain. Cliff material slot0 and ridge slot2 remain exact.

Only three slots1/3/4 on Island02_Continuous69_Diagnostic change material bindings.
Every other observed field across593actors is exact, including Guns.212protected and
31external files match. Current1,162plants/wind,283beach/4,606upper grass,1,855dry/
599submerged stones, approved cliffs AND materials, jetty/home, controls and navigation
remain. No geometry, collision, C++ or Blueprint edits in this stage.

## Source and persistence

Full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA2562669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192, with all18TwigContinuity derivatives retained.
Supplementary grass remains beach-tufts-v002/BeachTufts02.blend,
SHA256747b3c14e1c66e60952df0a6b257a00fed815c744f7697daad784057a6d54bc3. Do not overwrite current derivatives with old trees.
Four new native assets: M_/MI_BedBounce01_0 and M_/MI_BedBounce01_1 in
/Game/SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial. Three bindings only.
Unreal MCP save15660/fresh5752 verified graph/parameters/packages/world and shelf pixels.
Map SHA25629e95a86cb6ca0404e192e08de6ce24ca6b10094850e40c2ed553a21b9245761; BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589 unchanged.
Prior map is JourneyBeforeLagoonVolume.umap.rollback; AAA44 archive remains intact.

## Evidence and limits

Four native original/candidate pairs inspected: overhead, oblique, bowl and shelf.
Improvement is modest, clearest in shadowed shallows. Deep flat regions and the shadow
outline remain. Existing submerged stones are still darker than sand; no obvious
isolated glow in the reviewed shelf image. Animated water differs between captures;
there is no fixed-time or whole-image equality claim.
42native motion frames retained, only003/021/040actually inspected. Sampled lagoon-to-
jetty/beach views have no obvious new abrupt transition. Not a played arrival or VR test.
The capture client reports HTTP202 on session closure after restored successful finish.

ABAB600frames each at the interior oblique camera: GPU13.4845/13.12905/13.07335/
13.03585ms; basepass3.87125/3.8339/3.8749/3.8564ms;743draws each. No measurable
increase and no speedup claim; total drift occurs in baseline and candidate phases.
The first baseline includes a508ms game-thread stall, retained in raw metrics; its
cause is unproven. All preview/settings/camera restored. Desktop mono is not90Hz stereo.

Four1600x900packaged views inspected,600frames each: interior_oblique 11.5466 ms; bowl_waterline 8.8791 ms; shelf_detail 6.8352 ms; home_water 12.715 ms.
The shelf frame-time distribution includes a99.1ms maximum spike; its6.8352ms GPU median does not establish good frame pacing. Raw data retained; cause unproven.
Complete source/cook/archive checks pass. Initial player/independent aircraft/gangway
state and24-part airborne rival initialize correctly. No boarding/flight/firing/VR
claim from this art pass; earlier combat tests belong to the separate combat work.
Both launchers select D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows.
Package receipt SHA2563256e898a56e00991f9ff8526dc11e0b2b9c8e86c71ebf4e7f981e389e182489. Prior44/combat archives preserved.
All owners/listeners released; only generated FileOpenOrder logs restored to their
immediate prebuild bytes. 209raw entries and20actually
viewed images retained in this audit. Source and unrelated work preserved exactly.

An older451.7MB water-optics audit was moved from C: to D: with all6hashes and original paths preserved, leaving478MB free on C:. Prior CSV/Autosaves relocations preserved1384/234files but freed no C: space because Saved was already D redirected. No files were discarded; three storage-relocation receipts document this.

## Next art priority

NI-AAA remains ACTIVE and unfinished. Inspect the broad underwater floor against the
references: it still lacks the irregular limestone/sand structure that makes clear
water interesting. Prefer a source-led seabed variation pass with clustered fragments
and sand channels, confined outside the measured taxi/turning/depth envelope, over
another global brightness adjustment. First inspect actual source geometry/materials
and the current route masks. Preserve all accepted cliffs, current art and navigation.
Review the complete canopy/beach/water composition before more fine grass adjustments.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.
Scoped checkpoint proof: gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-head-verified.json.

![Shaded shallows before](aaa45-original-shelf-1-shelf_detail.png)

![Shaded shallows after](aaa45-bounce-shelf-1-shelf_detail.png)

![Current packaged lagoon](runtime-lagoon-volume-review-1-interior_oblique.png)
