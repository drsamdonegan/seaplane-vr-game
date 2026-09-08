# PSVR2 performance profile

This separate-checkout launcher applies a measured lower-cost rendering profile to an
existing Windows package. It preserves packaged world assets, physics, lighting,
materials and 4x MSAA. The image is rendered at lower resolution, so fine detail may
be softer. This does not certify the current source build or the full flight route.

## Launch

Start SteamVR with the PSVR2 and both Sense controllers connected, then run:

```powershell
& .\tools\psvr2\Launch-PSVR2.ps1 -PackagedBuild '<Windows archive directory>'
```

On this machine `.local/machine.json` supplies the new controls/audio package when
the argument is omitted. The historical measurements below used the earlier September
7 berth archive. Record the chosen archive explicitly when comparing performance.

The launcher refuses to launch while another game instance is open or while
Unreal Editor/Blender/shader compilation is running. It never kills those processes.
`-AllowBusyGpu` permits a functional test with competing workloads; this cannot establish
a clean performance result. `-DryRun` previews the settings without starting a game.

Each launch creates a separate user directory, log and manifest under
`tools/psvr2/.local/`, or at an explicitly supplied new `-RunDirectory`.

Settings:

- `xr.SecondaryScreenPercentage.HMDRenderTarget=70.0`: 70% of each recommended eye
  dimension, approximately 49% of the original pixel count. UE 5.8 no longer registers
  `vr.PixelDensity`; setting it in an ini only creates an inert placeholder.
- `r.MSAACount=4`: retains the original anti-aliasing quality. `-MSAASamples 2` is an
  explicit lower-cost option, not part of the measured default result below.
- 1280x720 windowed desktop mirror.
- `bEnableDefaultMappingContexts=False`: retains the engine raw-XR-key path required
  by this package's raw button-release guard. The experimental Enhanced Input context
  registration left startup black; this raw path produced a user-confirmed island view
  and tracked head movement. It is a compatibility profile, not a repaired Enhanced
  Input release implementation.

After putting on the headset and closing the SteamVR dashboard, squeeze and fully
release R2, hold still briefly, then press R2 again. Removing the headset or opening
the dashboard suspends the game and requires explicit confirmation again.

The launcher now defaults on this machine to the new controls/audio package at
`tools/psvr2/.local/packages/controls-1/Windows`. See
[the hand-interaction playtest record](PSVR2_HAND_INTERACTIONS.md) for L2 arc
teleport, aimed R2 boarding, the flight guide, the instruction-layer crash fix,
and the newer package's separate startup evidence. The measurements below describe
the earlier package and do not establish this new package's performance.

## SteamVR Motion Smoothing

Motion Smoothing was enabled by default and has been disabled through the SteamVR API.
This is a SteamVR-wide setting. It was not sufficient alone to lower the scene's GPU
time. Its previous effective value and whether there was a user override were saved at:

`C:/Users/User/Desktop/seaplane-vr-game/logs/psvr2-playtest-01a079f4/performance/motion-smoothing-before.json`

The helper changes only this setting; restoring an originally absent override removes
that key rather than rewriting the whole settings file. A pinned Python environment
with `openvr==2.12.1401` is installed at:

`C:/Users/User/Desktop/seaplane-vr-game/logs/psvr2-playtest-01a079f4/venv`

```powershell
& '<venv>\Scripts\python.exe' .\tools\psvr2\motion_smoothing.py restore --receipt '<receipt.json>'
```

## Observed performance, September 7

SteamVR compositor timings, RTX3070 8GB, 90Hz. Measurements are short and the HMD
reported Standby; the player was suspended under fade. The world continues rendering,
but this is not an active-headset movement, cockpit or full-route benchmark. Environment
workload changed during the session and the editor was running during the lower-resolution
test; no clean attribution of all improvement to a single change is claimed.

| Sample | Eye buffer, combined | Median app GPU | p95 app GPU | Duration |
|---|---|---:|---:|---:|
| Original, smoothing on | 6864x3504 | 14.66ms | 15.28ms | 10s |
| Original, smoothing off | 6864x3504 | 14.72ms | 15.51ms | 10s |
| Corrected 70% dimensions, smoothing off | 4816x2456 | 8.76ms | 9.67ms | 15s |

The corrected sample recorded 1,354 compositor presents/submits, zero dropped frames,
two reprojected frames, and a maximum app GPU time of 11.35ms. Compositor GPU median was
0.56ms. This provides useful headroom against the 11.11ms display interval, with active
headset/scene changes still to measure. Earlier GPU wait errors were retained in the
SteamVR log; none appeared in the inspected log tail during this short corrected sample.

A later one-second observer validation, also with the headset inactive and editor open,
reported median 9.29ms, p95 11.89ms and maximum 19.37ms. This short sample is not a comparable
benchmark, but confirms occasional slow frames remain. See `observer-validation.json`;
the improved median must not be presented as a sustained 90Hz or comfort pass.

Evidence resides under the original checkout's
`logs/psvr2-playtest-01a079f4/performance/`. The first `density-070` attempt used the
inert old cvar and did not shrink the buffer; it is retained as a failed experiment.
`density-070-fixed` contains the actual applied setting and native buffer readback.

To measure a new 20-second sample without taking over the headset:

```powershell
& '<venv>\Scripts\python.exe' .\tools\psvr2\measure.py --seconds 20 --output '<new result.json>'
```

The tool is a background OpenVR observer of the OpenXR game's compositor. It checks
the scene application/PID, excludes pre-measurement frame history, saves raw timings
and cumulative counters, and records headset activity/dashboard state. It never submits
images or controller inputs. Keep both the raw data and the summary; no result is labeled
whole-route accepted.

Next acceptance: short active-headset look/teleport test while environment work is paused,
followed by boarding, cockpit operation and the departure route. Physical Sense teleport,
boarding and takeoff remain unconfirmed.
