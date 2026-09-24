# Fuller canopy and a warmer cove

2026-09-19 · CoveIntegration01 · NI-AAA remains active.

340 additional trees reuse18 approved mature variants, creating a more continuous wooded
rim with varied heights and exposed rock openings. A local warm fill makes the shaded
beach, jetty and turquoise shallows easier to read. The wet-sand blend is subtly softer.
Accepted cliff geometry and materials, the original trees, camp, jetty and gameplay
geometry remain intact. References are appearance targets, not scale measurements.

| View | ArrivalCamp01 before | CoveIntegration01 saved |
|---|---|---|
| Whole island | ![Before canopy](before-whole.png) | ![Saved canopy](saved-whole.png) |
| Arrival | ![Before arrival](before-arrival.png) | ![Saved arrival](saved-arrival.png) |
| Beach to arch | ![Before beach](before-beach.png) | ![Saved beach](saved-beach.png) |

[Moving aerial review](saved-motion.webp):45 actual native frames,2038×788, roughly3fps,
no interpolation. Decoded pixels and captured timings verified. Frames20/40 inspected.
This is a short editor camera arc, not gameplay, flight, stereo or temporal-quality proof.

The stronger lighting trial was rejected because it flattened the cliff shadows. The
retained intensity3/falloff2 fill keeps the difference between sunlit and shaded areas.
Original sun, sky and water formulas remain unchanged. The100m fill cannot reach home.

Both source and native scene were explicitly saved and reopened. The new map contains584
actors and1,162 tree/small-plant instances. All6,108 inherited source objects are exact.
Native original transforms/root settings remain exact; only the new trees, one fill light
and two beach material bindings differ. No C++/Blueprint changes. See the linked source
AUTHORING.md, study-manifest.json, source-manifest.json and raw-evidence.zip for detail.

| Same aerial camera, desktop editor | Parent | Integrated |
|---|---:|---:|
| Measured frames | 1,026 | 831 |
| Median GPU time | 11.2075ms | 13.8322ms |
| GPU p95 | 13.52725ms | 14.5613ms |
| Draw calls | 720 | 724 |

The additional2.6247ms is an unresolved performance cost. These results do not meet the
90Hz budget and do not establish packaged or headset performance. Further optimization
should be judged in the current playable scene, preserving the fuller canopy appearance.

Still open: final playable arrival through the arch, current package/launchers, wider
performance and user review; stylized leaf-card appearance, water shadow/refraction/shore
contact in motion and close barrel facets. This working revision is not final AAA acceptance.

Both authoring owners closed;261 protected files and the seven unrelated edits verified
unchanged. The next queue is current playable delivery and measured optimization, not
another cliff or isolated prop pass.
