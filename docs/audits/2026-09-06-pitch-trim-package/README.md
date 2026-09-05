# Packaged pitch trim — development build

Both trim packages build successfully. `build-p2-trim-1` is the last package with all19
shore-start checks passed. `build-p2-trim-2`, from runtime commit `cc36d5b`, corrects an
informational label, but its startup observer failed foreground readiness. Startup is
parked at3/3 attempts. Neither build has passed the full game journey or visual target.

## Launch the development game

From PowerShell:

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/scripts/game/launch.ps1' -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-trim-1/archive/Windows' -Flat
```

Focus the game, release F and hold the mouse still, then press F to begin. Use WASD to
walk to the aircraft, F to board, then release F and confirm the seated view with a new
press. In the cockpit: W/S pitch, A/D roll, Q/E rudder, Up/Down throttle, PageUp/PageDown
trim, I engine, M mooring, left click gangway and X exit. Follow the runtime's transition
prompts and interlocks. The full island route and gangway campaign remain unverified.

The [runtime trim audit](../2026-09-06-pitch-trim/README.md) records 12 focused native
passes and a rendered mapped boarding/trim/menu/rearm pass. Trim alters the retained
elevator bias, preserves full-stick authority and reports the applied percentage. Its
rate/limits are candidate tuning; physical Sense input and cruise stability remain open.

## Retained package history

- `p2-trim-1`: native build/cook/archive PASS in8m5s, 51 files/1,606,453,466 bytes.
- Shore attempt1 PID36416: FAIL foreground readiness and its dependent physics advance;
  other startup checks passed. No input or UI activation was injected.
- Shore attempt2 PID25680: PASS all19 checks in3.290s, 171 distinct completed observations
  over1.046761 seconds. Actual foreground and viewport focus were true. Computer Use only
  listed windows after this short-lived observer had closed; no activation/input occurred.
- The retained native PNG shows the intended initial full fade and readable desktop
  F prompt, plus34 unbuilt-lighting warnings. It is not an environment-quality image.
- The audit found the observer's static informational label still naming TrimUp/TrimDown
  as unimplemented. Commit `cc36d5b` changes only that label. The editor rebuilt in8.58s
  and six Journey tests passed again, with no errors/warnings. Trim behavior was unchanged.
- `p2-trim-2`: build/cook/archive PASS in1m53s, 51 files/1,606,453,466 bytes. The current source package is retained at
  `gates/journey-package/build-p2-trim-2/archive/Windows`.
- Shore attempt3 PID27932: FAIL at30.001s, 17/19 checks passed. Viewport focus=true,
  foreground=false; dependent physics-advance observation did not start. The diagnostic
  inventory now correctly names only TeleportAim, TeleportCommit and Reset.
- Computer Use found the unique current-package window39257420 and selected it. The
  activation/refresh call returned `foreground window did not report a process id`.
  Activation was not confirmed and no keys/player movement were injected. The observer
  then closed through its normal bounded failure path. No fourth attempt ran.

`payloads` retains all three startup outcomes and both packages' receipts. The manifest
hashes47 retained files; previous outcomes are not replaced. The corrected package is not
promoted over the last startup-passed package until its foreground readiness is resolved.

Full packaged PSVR2 shore-to-flight-and-return, recoveries, physical controls, stereo
comfort, device performance and AAA visual acceptance are still required. Teleport and
reset remain unimplemented. No whole-game, headset or visual acceptance is claimed.
