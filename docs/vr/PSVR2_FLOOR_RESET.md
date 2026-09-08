# PSVR2 floor readiness after headset wake-up

The play area was already available. In `logs/psvr2-easy-start/headset-run-20260908-151217/game.log`, floor readiness starts at 1, then changes to 0 at 05:13:10 UTC with headset, focus, controllers and input all ready. No automatic island entry follows.

The reference-space reset handler reconstructed the tracking basis from two head poses. Head pitch/roll between those samples became an apparent floor tilt, which invalidated the floor. Unreal's OpenXR recenter notification does not supply the reference-space transform and may accompany headset wake-up.

Initial startup now accepts the existing Stage/LocalFloor origin and discards the stale off-head sample. Later resets preserve the accepted floor plane with yaw and horizontal translation; physical head tilt and height changes remain head motion. Later recovery still requires R2 confirmation. Measured local-floor fallback retains its existing validation.

The misleading instruction to repeat PSVR2 setup is replaced with a floor-tracking readiness message. No SteamVR play-area settings are changed.

Validation: `logs/psvr2-floor-reset/editor-build-1.log` succeeds; `tests-1/index.json` records 17 passed Journey/prompt checks, zero failed or skipped. Extended startup and seat-transform tests cover the stale tilted head sample, initial automatic entry, a later reset, floor-plane preservation in a banked tracking basis, and physical head-height changes. These automated checks do not constitute a physical headset flight acceptance test.

Package `floor-reset-1` built successfully from `f49d0612`. All 161 source/config/shader/project input hashes were unchanged during packaging; the archived renderer matches the built executable. Fresh launch evidence is in `logs/psvr2-floor-reset/headset-run-1/`. SteamVR reports SeaplaneVR renderer 46372 as its scene application, dashboard closed. The initial live log reports floor=1; the headset is in standby and controllers are not connected in the background device snapshot. Automatic entry after putting on the headset remains a physical acceptance check. The known visibility-mask fallback is still logged.
