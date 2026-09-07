# Shore material continuity — 8 September 2026

**The angular colour patches around the aircraft are corrected and the saved result passes a fresh Unreal reopen. The environment remains below AAA quality.**

The apparent water artifact came from the boundary between two different seabed finishes. Hiding the water through Unreal MCP exposed the same jagged material edge. Four adjoining substrate components now reuse the existing beach sand material, giving the surface a continuous world-space finish. The water shader, geometry and gameplay are unchanged.

Before:

![Mismatched seabed finishes](before-aircraft-three-quarter.png)

Saved and reopened:

![Continuous seabed finish](aircraft-three-quarter.png)

The close boundary is gone while blue-green depth variation remains. Six matched close/wide views retain the island and ocean coverage. The outer shelf still has a scalloped silhouette, and water ripples, cliffs, forest and aircraft presentation need more work.

## Evidence and limits

- Native inspection records the current water/substrate graphs and exposed properties without observation errors. No visible depth-only collision meshes were found. [The water-hidden control](diagnostic-no-water.png) reveals the substrate border directly.
- Native geometry samples every 25 cm in an 80×80 m area find 179 shared submerged edge samples at matching heights. This is sampled evidence, not continuous intersection proof. The successful material-only comparison establishes the displayed seam's cause.
- Only four material assignments change: DeepSeabed, EntranceSeabed, LagoonFloor and OuterShelf. All 335 complete actor observations otherwise match the inspected baseline, including water, collision, cockpit, boarding and controls.
- Fresh editor 9996 reproduces the saved scene with zero dirty packages. All 1,250 non-map packages are byte-identical; total remains 1,251. No new assets, C++ or Blueprints. Six unrelated edits are preserved. Map SHA256: `22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc`.
- One of three binding-correction visual cycles is used. EF1 depth absorption remains closed at three of three; no water parameter was retuned. See [decisions](DECISIONS.md).
- The reused shader's native statistics are 1,398 pixel instructions, 357 vertex instructions and 11 samplers. Incremental GPU cost, moving stereo and native 90 Hz remain unverified. No unchanged runtime suite was repeated for these material assignments.

The archive retains three water-hidden views, six matched before/after views, three fresh views, public mesh arrays, graph observations, process exits and executed helpers. Camera, water visibility and Game View are restored; both owned editors exit normally. [Preservation](preservation.json) and [archive index](index.json) provide the saved evidence.

Next measure the four corrected substrate bindings' incremental GPU cost at held pier/boarding views and review the shore in motion. Restore every transient setting and binding after controls. Refresh water diagnostic scope before broader native null-mode acceptance. Do not repeat the successful seam/import/persistence checks. Full AAA quality, current combined packaging, PSVR2/Sense journey and headset performance remain open.
