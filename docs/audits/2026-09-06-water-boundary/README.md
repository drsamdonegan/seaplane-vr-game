# Water boundary diagnosis — 6 September 2026

The prominent square colour break in the island views follows the **2.4 km rendered seabed
patch**, not the far edge of the 20 km sea plane. One native visibility control removes and
restores the square. The grey/beige water at the pier remains when that seabed is hidden.
These are separate rendering defects; no permanent water change has been made yet.

| Native evidence | Observation |
|---|---|
| Fresh Unreal MCP probe, editor 19184 | Clean production map `91038c1c…`, 288 editable actors, all exposed probe fields collected without errors; water material/parameters and FlatWaterProvider at 0 cm unchanged. |
| Fog property readback | `bComputeFogPerPixel=true`, fog enabled, cloud fog disabled. The earlier translucent water fog fix remains intact. |
| Surface graph | Constant `WaterColor`; opacity blends 0.44 to 0.94 by Fresnel. No depth-dependent absorption branch. Three animated normal samples and the neutral MPC displacement branch remain present. |
| Geometry | Sea and backing are 20 km squares at 0 / -45 m. The rendered native seabed is the imported `SM_NAV_DeepSeabed`, using `MI_Sand_Island`; source bounds span 2.4 km, with Unreal XY bounds (-120000,-123200) to (120000,116800) cm. |
| Native screen projection | From the retained exterior pose, the seabed's far corner projects to (0.41217,0.27777), matching the visible corner. The sea's far corner projects to (0.35240,0.11384), near the horizon. |
| Diagnostic 1/3 | Set only the observed seabed render component's `bVisible` false, capture matched pier/exterior/aerial, restore true. The square disappears, revealing the jagged edge of the remaining near-island substrate; the pier shallows stay grey. A restored exterior capture reproduces the square. |

The controlled object was
`PersistentLevel.StaticMeshActor_219.StaticMeshComponent0`, observed as
`NavRuntime_SM_NAV_DeepSeabed`, on the production map. Native readback verifies restoration
of visibility, hidden-in-game, mesh and material references. Camera was restored. The only
dirty package after the restored property edit was the production map; the owned editor was
closed without saving and confirmed absent at `2026-09-06T03:36:10.2576072Z`.
All 1,055 saved Content packages remain byte-identical to the dock checkpoint.

These seven captures are **editor diagnostics**, with Game View unverified and visible
editor decorations. All were opened and inspected. They establish this rendering control's
consequence, not reference-quality, packaged runtime, stereo, physics or performance acceptance.
No image was composited or edited. The clean saved wood views remain in the
[dock audit](../2026-09-06-dock-wood/README.md).

Compare the native [baseline exterior](raw/gates/p3-water-diagnosis/exterior.png),
[seabed hidden](raw/gates/p3-water-diagnosis/bed-hidden/exterior.png), and
[restored exterior](raw/gates/p3-water-diagnosis/exterior-restored.png).
The control script and native calls are retained in [manifest.json](manifest.json).

The next control should distinguish the backing material from sparse opaque vertex fog.
The installed UE5.8 `BasePassRendering.cpp:127` defines `r.VertexFoggingForOpaque` with
default 1 and read-only flags; `ShaderCompiler.cpp:3999` selects the forward base-pass shader
define, including platform overrides. Its actual process value was not read in this probe,
so vertex fog on the four-vertex backing remains a hypothesis. Read the native CVar first;
compare the backing using the already-observed seabed material, then restore it. Do not
enlarge the water plane or alter global fog/physics based solely on the apparent square.

This is the first new Pass3 water control, following the recorded Pass2 boundary. No old
capped experiment is rerun. Earlier native test/package evidence remains historical after
the wood edit; this diagnostic made no additional persistent Content or runtime change.
