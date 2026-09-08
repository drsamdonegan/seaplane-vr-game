# Lighting allocation audit checkpoint

Native read `lightmap-budget-6` passed with 368 actors, 1,310 unchanged package hashes and no dirty packages. The attached receipt records the live editor settings; this is not a bake or packaged PSVR2 performance pass.

Lightmaps are compressed, virtual-textured lightmaps are disabled, the streaming pool is 1,000 MB, and the configured light/shadow atlas size is 1,024. Windows and WindowsEditor lightmap groups permit a maximum dimension of 16,384. Volumetric lightmap brick memory is configured at 30 MB. No LightmassImportanceVolume or VolumetricLightmapDensityVolume actors were observed.

The four-LOD 8,192-base cliff pilot remains unbound and provisional. Aggregate allocation, atlas packing, streaming residency, importance-volume coverage and the runtime contract's recorded exception requirement above 1,024 still need review before production adoption. No bake attempt or parked art cycle was consumed. Beach and cliffs remain the visual priority.

The host RTX 3070 has 8 GiB VRAM. The approximately 4.5 GiB observation after closing the completed SteamVR Home session was system-wide GPU usage, not Unreal process usage or game acceptance. Actual current-build headset memory and frame-time validation remain open.

Attempts 1–5 encountered Python reflection API errors before scene mutation. Attempt 6 uses UObject base methods and supported struct text serialization and completed successfully. The shared plan's allocation-review queue remains current; its existing full-history bundle and readable snapshots remain unchanged.
