# Shore rendering cost and camera review — 8 September 2026

**The seam correction has a small measured cost at the two desktop views. Boarding shadows are a larger performance problem. The environment remains below AAA quality.**

Serial Unreal MCP alternated the four corrected substrate bindings with their previous sand material. Each held view has three paired comparisons, with the order reversed between pairs/views. Each stage warms for four seconds and records six seconds of native CSV data. The shader, water, geometry and gameplay remain unchanged.

| Held view | Corrected scene GPU medians | Corrected minus previous, three pairs | Corrected base-pass difference |
|---|---|---|---|
| Pier | 8.698–8.761 ms | +0.077 / +0.030 / +0.016 ms | +0.025–0.053 ms |
| Boarding | 12.921–12.958 ms | +0.019 / −0.026 / +0.031 ms | +0.011 ms in all pairs |

The boarding difference is within the observed run variation. The correction remains saved; these results provide no reason to undo its visible improvement. The whole boarding view is above the 11.11 ms interval of 90 Hz even in this desktop test. Shadow-depth rendering accounts for about 10.3 ms there, versus about 1.7 ms at the pier. This identifies a rendering pass to investigate; it does not identify the responsible actors.

These are **RTX3070, D3D11/SM5 WindowsEditor measurements**, with screen percentage 100, automatic foliage LOD, VSync off and no frame cap. Native viewport captures are 2038×788 at FOV90; CSV system-resolution metadata reports 1920×1080 and is retained separately. These desktop observations do not establish headset render resolution, stereo cost or native 90 Hz. [Performance data](performance.json) retains every CSV's metadata and statistics.

## Camera sequence

The successful sequence records 53 native viewport images and 2,002 camera samples across 2,001 engine frames, moving from the pier view to boarding. The seabed colour remains continuous in the reviewed start, middle and end images. Uniform water ripples, a plain sand edge, repeated cliff bands, pale coastal leaves and a simplified aircraft remain conspicuous.

![Pier view](pier.png)

![Midway toward boarding](shore-mid.png)

![Boarding view](boarding.png)

Image sampling is sparse, around 1.7 frames per second. It cannot prove continuous wave/LOD smoothness, stereo appearance, comfort or route collision. [Motion data](motion.json) records actual camera positions, hashes and sampling rate.

## Restoration and retained failures

All 335 full actor observations and all 1,251 native package bytes are restored after both cost runs and the camera runs. The map remains SHA256 `22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc`. Camera, Game View, throttle and diagnostic CVars are restored; no dirty assets, new native assets or visual cycles. Six unrelated edits are preserved. Owned editor 25404 exits normally at 08:03:04 Sydney.

The initial motion run rejected its first moving frame because the verifier compared an unquantized Python angle with Unreal's constructed float32 Rotator. Restoration passed; all its later screenshots show the restored camera and are excluded. The corrected run compares readback with the constructed native pose using the unchanged 1e-6 tolerance, retaining the requested pose separately. Both cost runs remain valid and were not repeated.

One CSV contains duplicate unreported `FMsgLogf/FMsgLogfCount` columns. Every measured column is unique, and the final header preserves the initial header prefix. The parser now validates uniqueness of the reported columns and records the unrelated duplicate. Raw CSVs and the initial parser are retained. The first exit observer expected a different close-reason string; the actual native log records `UUnrealEdEngine::CloseEditor()` followed by normal shutdown. [Decisions](DECISIONS.md), [preservation](preservation.json) and [archive index](index.json) retain these limits and evidence.

Next inspect the directional-light cascade policy and native shadow-casting groups at boarding, then run a bounded shadow attribution control. Use that evidence when defining the larger cliff/canopy redesign. Preserve the saved shore finish and all parked visual caps. Full AAA quality, current combined packaging, actual PSVR2/Sense journey and headset performance remain open.
