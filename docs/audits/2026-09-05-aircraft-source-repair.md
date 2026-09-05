# Aircraft source repair audit — 2026-09-05

Status: **source verification PASS — 29/29 checks**. The exported FBX now carries centimetre geometry, preserved pivots, red Hull shading and face-smoothing metadata. Unreal and product acceptance remain unverified.

Prepared in `C:/Users/User/Desktop/seaplane-vr-assets-mcp`, an isolated worktree based on
game commit `059d7ff`. The main Unreal checkout's aircraft builder and content are unchanged.
Integration must preserve the live engine owner, use Unreal MCP, and run the existing strict
import/reload gate before promoting the fix into runtime evidence.

This audit independently reads persisted FBX binaries with Blender 5.2's installed parser under standalone Python. No engine or MCP invocation ran during verification. Root generated and saved the assets through Blender MCP. The unit-only and red-assignment snapshots remain in `exports/aircraft/unit-cycle/` and `red-cycle/`.

| Property | Result | Measured evidence |
|---|---|---|
| Unit metadata | PASS | UnitScaleFactor = 0.9999999776482582; within 1e-6 of one centimetre |
| Hull local bounds | PASS | X ±410, Y ±60, Z ±70 cm |
| Wing local bounds | PASS | X ±85, Y ±525, Z ±8 cm; span 1050 cm |
| UCX source collision | PASS | Hull, Wing, FloatL, FloatR and Nacelle match their render bounds |
| Control hinges | PASS | Four pivots retain authored positions and local X maximum zero |
| Nested propeller | PASS | PropDisc remains under PropHub; local offset −10 cm; combined origin approximately (−105, 0, 210) cm |
| Metre sidecar | PASS | Byte-identical to original and both prior cycles; span 10.5 m, assembled length 8.25 m |
| Material assignment | PASS | Hull connects to M_S21_Paint; exactly four materials; other assignments unchanged |
| Smoothing metadata | PASS | All 33 geometries contain ByPolygon/Direct LayerElementSmoothing with one value per face |
| Paint FBX colour / opacity | PASS | [0.7200000286102295, 0.05000000074505806, 0.029999999329447746] / 1 |
| Metal FBX colour / opacity | PASS | [0.3499999940395355, 0.36000001430511475, 0.3799999952316284] / 1 |
| Wood FBX colour / opacity | PASS | [0.41999998688697815, 0.27000001072883606, 0.12999999523162842] / 1 |
| Glass FBX colour / opacity | PASS | [0.699999988079071, 0.8500000238418579, 0.949999988079071] / 0.30000001192092896 |

The builder serializes centimetre mesh vertices and object-local translations after writing the unchanged metre sidecar. Unreal's unbaked mesh import can therefore preserve authored hinges without discarding the unit conversion. Later source cycles changed Hull from Wood to Paint and FBX smoothing export from OFF to FACE. The geometry and topology remain identical to the verified unit cycle.

Independent FBX inspection then found a separate shading defect: correct viewport RGBA and material assignment still exported grey (approximately 0.8, 0.8, 0.8). Installed `export_fbx_bin.py` reads `PrincipledBSDFWrapper.base_color`. Root synchronized the existing authored RGBA into Principled Base Color and Alpha, then exported through Blender MCP again. Persisted FBX readback now matches all four authored materials within 1e-5. [The pre-shader diagnostic](2026-09-05-aircraft-source/pre-shader-fix-diagnostic.json) binds the grey result to the preserved red-cycle source.

**UNVERIFIED:** UE import/reload and warning-free gate; actual Unreal material appearance and shader compilation; in-game assembly and collision; L1 aircraft/cockpit geometry; PSVR2 gameplay. Smoothing metadata does not prove warning-free import. These source repairs do not promote G-AIRCRAFT, any visual gate, or a product milestone. The aircraft remains a primitive blockout.

Full numeric checks and SHA-256 provenance: [final-verification.json](2026-09-05-aircraft-source/final-verification.json). All recorded file bindings were rechecked before finalization.

- Final FBX SHA-256: `9442750fffdfd1cd98f1bf2afb04ae28fda7d4f117ed9bce18797438c93afc7c`.
- Current builder SHA-256: `a792a86bacf87e6bba43841241237969e3cdc284943d1de89e8b71ac3658b9c0`.
- Unchanged sidecar SHA-256: `d06e012c78dd5092eb1b3a132a6c0c9d7e5a607e6ab05acf355f9dbcc34faa25`.
