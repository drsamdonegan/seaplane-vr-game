# P1.C sky geometry recovery

The sky disappeared after world cleanup because `configure_sky_dome` selected the first
actor when neither preferred sky label existed. Its first actor was a hidden legacy arch.
The previous [world checkpoint](../2026-09-05-world-mcp/audit.md) preserves that regression.

Unreal MCP inspected the current actor and material before repair. The sky material is
two-sided/unlit. The builder now selects only the configured Engine sphere, creates it when
absent, and rejects unknown sky-labelled geometry. It restored the exact wrongly adopted
arch's name, rock material, hidden state and NoCollision, preserving the legacy asset.
The real sphere uses the previously proven scale 16000 (8 km radius), from game tunables.
No exposure, sun, sky texture, rock or water parameter changed in this cycle.

The [MCP builder](gates/mcp/p1c-sky-r1/builder.json) passed explicit save/reopen checks for sky
mesh identity, material, scale, location, visibility and collision. Map SHA256 is
`b78932f894d888b6883484d8ecf608081b91447fef2e0abce6700a0e31ff76f8`.
All [three captures](renders/game/_manifest.json) completed and were inspected. The
[cove view](renders/game/ue01-cove-from-water.png) confirms the sky is visible again.
Coarse clouds, repetitive glossy brown cliffs, brown canopy, pale water and the rectangular
seabed edge still fail the requested visual quality. This is a recovered rendering defect,
not G-VISUAL or lighting L1 acceptance.

The [archive manifest](archive-manifest.json) binds eight byte-verified payloads. P1.C bake,
lightmap-density and cascade-cost checks remain unverified while sector LOD/layout work is
parked. Surface and foliage work can proceed independently. The next rock-roughness edit is
outside this captured checkpoint.
