# Joined cliff surface review

V11 joins the two improved cliff sections without an obvious open crack in the inspected native views. The unchanged internal strip is substantially removed, but the rock still has broad smooth faces and rows of dark narrow pockets. Preserve the joined topology method; do not treat this surface as finished reference-quality limestone.

| Canonical V35 | Joined V11 candidate |
|---|---|
| ![Before detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/before-detail.png) | ![V11 detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/after-detail.png) |
| ![Before flank](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/before-flank.png) | ![V11 flank](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/after-flank.png) |
| ![Before wide](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/before-wide.png) | ![V11 wide](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/after-wide.png) |
| ![Before join](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/before-join.png) | ![V11 join](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-joined-cliff-review/after-join.png) |

## Findings

- Four fresh baseline and four candidate views were inspected: detail, shore flank, whole lagoon and a close camera aimed at the shared boundary. The source and material bindings differ only as declared for the two mesh references.
- Relative to canonical V35, the revised sections lose most of their triangular teeth and appear more connected. At the shared join, the middle-height relief continues across the prior unchanged strip without an obvious open separation in these images.
- The old geometry remains visible at the external pilot ends and low/top fades. Those are deliberately preserved in this test and are still unfinished art, not accepted final transitions.
- The V10/V11 field still produces soft broad faces and many dark horizontal slits. At lagoon distance the slits read as repeated rows. The reference instead has angular fractured masses and irregular layered ledges with visible face depth and changing exposure.
- The added close join view does not establish perfect generated-normal continuity over every point or camera angle. Motion and saved native geometry checks are separate evidence.
- The approved trees, jetty, water and home island retain their prior scene state. This review does not establish their final AAA acceptance.

54 sparse captures along the 26m native camera path; frames000/027/053 inspected. No obvious opening appears in the viewed wall region, but smooth faces, narrow dark pockets and old low-band fragments remain. This is not continuous-video, stereo or gameplay evidence.

## Evidence and limits

The temporary native review used a new V11 folder. Its six saved packages were checked,
archived under the source's native-packages directory, verified as having no external
package references, and removed through Unreal MCP after exact world restoration.
All 2,778 prior packages are byte-exact. The existing playable build can therefore remain
current while its separate foreground startup check awaits user readiness.

V11 contains 228,458 triangles across two closed solids. Source boundary/cap identity,
save/reopen, roots and UV refinement checks are recorded beside the source. Native checks
pass 48 terrain contacts, seven route sweeps, all 822 approved plants, static jetty contacts,
529 home actors and 1,697 protected packages. No new gameplay traversal is claimed.

Paired candidate-minus-baseline GPU medians are -0.0545/+0.0454/+0.05885ms at the shore
flank and +0.11115/+0.16795/+0.2129ms at the wide view. Both mesh sets remain loaded;
zero/small memory counter differences do not measure the candidate's added resident
memory. These are mono D3D11 SM5 editor measurements, not stereo or native90 acceptance.

## Next action

Keep V11's matched boundary/cap and refinement method. Change the exposed-face model before full-wall propagation: shared angular fracture planes and correlated bedding should define larger stone faces, with weathering subordinate to those forms. Avoid another independent short-front/noise adjustment or reverting to outlined rectangular cells. Judge the changed model in the same native cameras and preserve the current playable package through scoped trial archival/restoration.

The full NI-AAA goal remains active.
