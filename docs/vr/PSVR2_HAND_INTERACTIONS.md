# PSVR2 hand interactions — September 7, 2026

This changes the native journey player in the separate `codex/psvr2-performance`
checkout. The environment task retains its editor, assets and working directory.
No shared editor or SteamVR process is stopped by these changes.

## Controls

- Hold **L2**, aim the **left controller** at the floor, then release to teleport.
  Cyan marks a valid destination; red cancels when released. Deep water, steep ground,
  narrow ledges and blocked head/body space remain invalid. Tracking/focus loss cancels
  the hold and requires a fresh release before another action.
- Point the **right controller** at the seaplane. A green pointer and **R2 — Board
  seaplane** identify selection; pull R2 to board. Selection is rechecked on the click
  and cannot pass through blocking scenery. The boarding range is now eight metres
  from the dock approach, with an eight-metre pointing ray. Mooring, lowered ramp,
  stable footing and clear seated head space are still required.
- Sit comfortably, release R2, hold still briefly, then press R2 to confirm the seat.
- A short flight guide advances from actual ramp/mooring/engine/hand/flight state:
  Aim at the ramp and pull **R2** to raise it, **Square** releases the mooring, **Cross** starts the engine,
  **R1** grips the flight stick and **L1** grips the throttle. The left stick steers
  the rudder. Physical throttle travel forward adds power. Pulling the flight stick
  back raises the nose. Release L1/R1, leave the engine off and keep throttle at idle
  when operating the ramp. L2 is reserved for teleporting on foot.

The follow-up [controls audit](PSVR2_CONTROLS_AUDIT.md) fixes L2 re-arming while
looking around, adds a cyan left pointer, and displays labelled Sense controllers.
The verification and package section below records the earlier `controls-1` build.

The internal `UseLeft`/`UseRight` action asset names remain compatible with the existing
package bindings. Their player-facing instructions use actual Sense button labels.
The old right-stick teleport binding no longer routes VR teleporting. The separate
desktop test controls retain T/Enter and proximity F boarding.

## Why SteamVR Home appeared

The prior game log records Boarding at 07:00:54.271 UTC and seated calibration at
07:00:54.472, then `xrAcquireSwapchainImage` / `xrWaitSwapchainImage` failures with
`XR_ERROR_CALL_ORDER_INVALID`. The game exits at 07:00:55.693. SteamVR's server log
then explicitly starts Home because the SeaplaneVR process exited. This was a crash,
not an intentional switch to Home or a confirmed hardware disconnection.

The instruction component was a non-live stereo layer whose texture/visibility changed
at boarding. Installed UE 5.8 creates a static OpenXR swapchain for non-live layers,
then marks existing layers for copying when their descriptions change. OpenXR permits
only one acquire/release over a static-image swapchain's lifetime; another acquire
must fail with the observed call-order error. The correction sets the changing panel
to a live layer, retains its texture resource with `FastUpdateResource`, and coalesces
instruction changes into one repaint per frame. This removes a concrete invalid
static-image update path. Hardware boarding/focus-cycle testing is still required to
establish that the reported crash no longer occurs.

Primary API references: [OpenXR image acquisition](https://registry.khronos.org/OpenXR/specs/1.0/man/html/xrAcquireSwapchainImage.html)
and [Epic canvas render target lifecycle](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UCanvasRenderTarget2D).

## Verification

Evidence is stored in `logs/psvr2-controls/` in this checkout.

- Native UE 5.8.2 editor build passed, including the audio integration.
- `combined-tests/index.json`: **14 succeeded, zero failures, zero warnings, zero
  skipped**, with D3D11/SM5 rendering enabled. This includes all Journey checks,
  `Audio.Island`, and `Render.PromptLifecycle`. Earlier Journey-only verification
  also passed all 12 checks.
- The rendered prompt lifecycle check repaints 30 instruction combinations and
  verifies that the underlying texture resource stays the same. Its exported
  `unreal/SeaplaneVR/Saved/Logs/PSVR2-flight-guide.png` was visually reviewed: the
  cockpit grip instructions fit without clipping. This is a rendered canvas check,
  not an image captured from the headset.
- The first standalone package exposed an existing unguarded editor-only
  `FStaticMeshCompilingManager` call in the dock-access test helper. That call and
  its include now use `WITH_EDITOR`; the actual collision checks remain enabled.
  The corrected editor target built successfully and `RecoveryCollision` passed
  again in `package-guard-tests/index.json` (one success, no warnings or failures).
- The initial isolated checkout omitted the tracked `Shaders` directory. The cook
  correctly failed its missing-directory check; the saved shader files were restored
  from the same checkpoint before repeating the cook. No shader behavior was edited.

Automated input/world checks do not constitute physical Sense boarding or flight
acceptance. The previous crash must be retested by boarding, changing tutorial
steps, and opening/closing the SteamVR dashboard in the actual headset. The render
test uses `-NoSound`, so it does not establish subjective audio levels.

## Package inputs

This playtest retains saved environment checkpoint `759d620d`. A verified snapshot
of 242 missing, already-saved dependency assets completes that checkpoint;
`dependency-snapshot.json` records their hashes. Existing checkpoint assets were
not overwritten. The environment task's newer scene work is separate.

The audio task's agreed 11-file handoff was copied with matching SHA256 hashes:
three runtime headers/source files, one test, six SoundWaves, and a config overlay.
The overlay was appended to this checkout's config without replacing unrelated
settings. Its repeated `.ShoreSegments` entries intentionally retain shared
endpoints. Creator/source/license credits are retained in
`artifacts/audio/island-v1/README.md` and `manifest.json`.

## Playable result

`package-3.log` records **BUILD SUCCESSFUL**, native exit 0, and completed staging
and archiving. The package is:

`C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/packages/controls-1/Windows`

`package-receipt.json` records executable/container hashes and verifies that all 139
source/config files remained identical throughout the successful package run.
Controls are committed as `75764665`; the audio handoff is `3fc5ef86`.

The launcher machine config now points to this package. It was opened at 18:01
Sydney time with the 0.70 render profile and 4x MSAA. The native log in
`headset-run-1/game.log` confirms SteamVR/OpenXR startup, a 4816 x 2456 VR buffer,
the new R2 start instruction, and `ISLAND_AUDIO_READY sources=6 shore_segments=78
tree_points=10341`. The game remains running, waiting for the player to confirm.
There was no swapchain call-order error or fatal crash during this startup check.
SteamVR's visibility-mask fallback still appears in the log; rendering continues.

A 15-second compositor check identified the correct new game process at a 90 Hz
runtime refresh rate, with no dashboard visible and motion smoothing disabled.
The HMD was in standby, so the observed 11.85 ms median / 16.76 ms p95 application
GPU times are not an active-headset performance pass or a comparison against the
earlier route. No whole-route acceptance is claimed.

Physical L2 teleport, R2 boarding, the boarding crash regression, cockpit grips,
takeoff, tutorial progression and headset sound levels await the user's playtest.
