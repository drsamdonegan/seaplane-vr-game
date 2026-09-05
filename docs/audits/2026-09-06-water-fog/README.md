# Water fog correction — 6 September 2026

**Saved and verified rendering fix; the game and AAA visual target remain unfinished.**
The 20 km translucent water plane computed fog at its distant vertices and interpolated
that fog over the nearby lagoon. Enabling only `M_Water_Island.bComputeFogPerPixel`
restores a much darker blue pool and clearer surface detail. This matches Epic's documented
[fog artifact on sparse water planes](https://dev.epicgames.com/documentation/unreal-engine/volumetric-fog-in-unreal-engine).

The source setting is in `scripts/game/water_fog.json`; the repeatable Unreal MCP command is:

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/scripts/game/repair_water_fog_mcp.ps1' -RunId '<unique-id>'
```

It inspects the material, changes one flag, recompiles with native error checking, saves
explicitly and checks the three fog settings. `-RestoreVertexFog` restores the old flag
through MCP. The original material bytes are retained in the native repair payload.

## Comparison and decision

| Control | Observed consequence | Decision |
|---|---|---|
| Baseline, actual Game View | Pale blue deep water and grey shallows | Comparison baseline |
| 1. Derived instance, WaterSpec 0 | Distant water darkens; shallows remain grey | Restore source slot; unused diagnostic instance retained separately |
| 2. Hide only the sea surface | Dark blue seabed appears under the pale surface | Diagnostic only; visibility restored |
| 3. Per-pixel fog | Darker pool and open ocean, clearer surface normals | Keep the single material flag |

All three control cycles are used. Further water colour, boundary and wave work carries
forward; no fourth tuning cycle was attempted. The earlier OpacityEdge 0.60 experiment
remains rejected. It was not repeated.

In a fixed aerial lagoon region, mean display luma changed from 116.5 to 61.4 (0–255).
That is an observation of this comparison, not a reference similarity score. Normal maps
animate between captures. The seven user images remain style/rough-shape references,
with flexible island scale.

Compare [baseline aerial](comparison/baseline-gameview/aerial.png) with
[fresh aerial](comparison/fresh-gameview/aerial.png). Also inspect the fresh
[pier](comparison/fresh-gameview/pier.png) and [exterior](comparison/fresh-gameview/exterior.png).
All use the same saved poses and native 90-degree FOV.

`CaptureViewport bShowUI=false` does **not** enable Game View. The first inspection in each
editor included editor-only aircraft collision proxies and grid lines. Those diagnostic
captures are retained, but excluded from the clean comparison. Focusing the inspected
viewport and pressing G through Slate MCP produced the clean views.

## Verification and limits

- Native material recompile and explicit save passed in editor PID17252.
- Fresh editor PID10484 reads per-pixel fog true, fog enabled true, cloud fog false.
- Eight exposed observation groups match the original probe: actor/component inventory,
  sea transforms/material slots, consumers, graph fields, material parameters, MPC,
  renderer CVars and active FlatWaterProvider. The graph probe does not observe every
  possible material field; fog flags were inspected separately.
- Production map bytes remain `466e7f6de1dbe01187c04c4d546ed13b16f31c13d4928cc766255ca051d6e2c5`.
  Material bytes change from `f02da046dcee28397f49b201464ad6b9a28ed7e0a4e53430ba2c996409a90b7a`
  to `851d935fd766e8e5f450a6175af0c09bc934d23e9a5f634f5923b7a0a2c26ff7`.
- The first post-edit probe correctly refused the dirty map left by restored diagnostic
  slot/visibility edits. Closing that editor discarded those edits; the fresh probe passed
  with identical map bytes. No map save or geometry change was needed.
- C++ was unchanged. Validation was material compilation, matched pixels, fresh native
  inspection and cooking. This step did not rerun or newly pass runtime journey tests.
- Shallower water is still too beige/grey, the outer boundary is visible, cliffs remain
  repetitive, canopy coverage is sparse, and dock/aircraft detail is below the requested
  standard. Stereo appearance and the extra per-pixel fog GPU cost are unmeasured.

## Windows package

`p2-water-fog-1` build/cook/stage/archive **PASS**, native BuildCookRun 97.26 seconds,
51 files / 1,606,469,850 bytes. The cooked water material is bound in `package/package.json`.

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/scripts/game/launch.ps1' `
  -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-water-fog-1/archive/Windows' -Flat
```

No startup or headset campaign was run for this package. The previous foreground campaign
remains parked at 3/3; the last all-19-check startup pass is still `p2-trim-1` shore2.
Do not claim this build passes the full journey, physical Sense controls, PSVR2 performance
or user visual approval. Both owned water editors and the package build exited.

`manifest.json` binds 90 retained payloads, including every control view, both native probes,
the repair calls, exact source/config bytes and package evidence. The goal remains active;
the next independent Pass2 item is aircraft exterior/live instruments.
