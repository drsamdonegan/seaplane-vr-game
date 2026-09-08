# Seat-position blackout and cockpit tutorial removal

The September 9 headset log `logs/psvr2-engine-feel/headset-run-20260909-002536/game.log` shows the plane stationary with engine off but `moored=0` immediately before the seat-position click. At 14:28:47 UTC the click entered `SeatedCalibrating` and faded the world out. Subsequent R2 presses arrived, but calibration confirmation required `CanTransition`, which rejects an unmoored aircraft. The old code silently returned false and retained the black view.

Both the cockpit switch and the desktop recenter action now use one validation path. Tracking, ownership, docked transition conditions, rigid poses and destination head clearance must pass before changing the seat. A rejection leaves the state, calibration, tracking origin and flight commands unchanged, with a visible explanation. An accepted docked adjustment applies the current seated head pose in the same call, releases old hand grabs and restores the visible view. There is no second confirmation press or dark waiting state. Initial boarding calibration remains separate.

The seated cockpit no longer displays the flight guide or the persistent engine/hand status tutorial panel. Physical labels, pointer selection hints, boarding prompts and diagnostic flight logging remain available.

The expanded `Journey.Sense.HandsDrivePhysics` test checks that a refused transition cannot enter calibration, move the tracking origin, shut down the engine, change throttle or invalidate the control epoch. It also verifies removal of a pre-existing cockpit tutorial. Existing seat-transform and clearance tests continue to cover the transform primitives. Native build/test/package evidence is in `logs/psvr2-seat-recenter/`; physical acceptance remains the next headset test.

Both editor builds pass. `tests-1/index.json` records 18 successful Journey/PromptLifecycle checks, zero failures or skips. The second incremental editor build includes the final successful-adjustment grip-release change.

Package `seat-recenter-1` succeeds from `f95595e3`; all 166 source/config/shader/project input hashes are unchanged during packaging and the archived renderer matches the built executable. Fresh `headset-run-1` launched with bootstrap 35284 and renderer 38796. SteamVR confirms the game as scene owner, audio initialized and floor readiness=1. The headset is initially in standby with controllers disconnected; physical seat-switch acceptance awaits the user. The previous engine drone and progressive controls remain included.
