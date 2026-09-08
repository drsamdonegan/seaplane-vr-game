# PSVR2 controls audit — September 7, 2026

The later [flight-control follow-up](PSVR2_FLIGHT_CONTROLS.md) adds wrist tilt,
reliable throttle alternatives and live engine/power/steering feedback.

This follow-up addresses the player's failed L2 teleport and contradictory ramp
instructions in the isolated `codex/psvr2-performance` checkout. The saved island
checkpoint remains `759d620d` plus its verified dependency snapshot.

## Corrected behavior

- L2 release checks no longer require a still head. A desktop mouse/gamepad key
  cannot prevent the corresponding Sense control from re-arming in VR. Unknown,
  held, and freshly flushed raw input still cannot authorize an accidental action.
  Startup identifies L1/L2/R1/R2 for an initial squeeze and full release. After a
  focus/context reset, a blocked first grip/trigger press names the required
  release before trying again.
- A cyan pointer shows where the left controller aims. Holding the front L2 trigger
  replaces it with the teleport arc. Release over a cyan valid destination to move;
  red means invalid. Focus/tracking loss cancels the arc and pending teleport.
- R2 is point-and-select for both the seaplane and ramp. The cockpit tutorial now
  uses the same instruction: release the grips, engine off, throttle idle, aim at
  the ramp until green, then pull R2. The VR L2 ramp shortcut has been removed.
  The ramp's moving, stopped, and completed messages also use the appropriate
  Sense controls instead of legacy keyboard keys or `Use Left`.
- The game loads the actual Sense controller geometry from the installed Sony
  SteamVR driver at startup. Raise a tracked hand into view to see button names and
  context-sensitive actions. The corresponding game input turns a button green.
  Callouts hide while gripping and when the hand is outside the inspection area.
  No Sony model files are redistributed in this repository or game archive.

## Physical button map

| Sense control | On foot | Cockpit |
| --- | --- | --- |
| L2, left front trigger | Hold arc; release to teleport | No ramp action |
| R2, right front trigger | Aim at plane, click to board | Confirm seating/resume; aim and select ramp |
| L1, left grip | — | Hold near throttle, move hand forward for power |
| R1, right grip | — | Hold near stick; pull back for nose up, sideways to bank |
| Left stick | Walk | Rudder; forward/back is throttle fallback |
| Right stick | Snap turn | Pitch/bank fallback; pull back for nose up |
| Cross (X), right | Jump | Start/stop engine |
| Square, left | — | Release/tie mooring when conditions permit |
| Circle, right | — | Hold nose-up trim; paused recovery uses a 1.5-second hold |
| Triangle, left | — | Hold nose-down trim |
| L3, click left stick | — | Recenter, then confirm seating |
| R3, click right stick | — | Request exit; mooring/ramp/engine conditions apply |

Button identities were checked against Sony's [PSVR2 hardware support](https://www.playstation.com/en-us/support/hardware/psvr2/)
and the installed driver's remapping JSON. SteamVR currently presents the game with
the Oculus Touch interaction profile: trigger → L2/R2, grip → L1/R1,
X/Y → Square/Triangle, A/B → Cross/Circle. The active runtime binding and resolved
chain are recorded under `logs/psvr2-controls-audit/`.

The active binding's left `menu` path does not match Sony's `application_menu`
remapping. Options/Create are therefore not advertised as game actions. The PS
button belongs to SteamVR; opening its dashboard can suspend game input.

## Verification and limits

`Sense.ReleaseWhileLooking` exercises raw L2 held, flushed, released and pressed
states with a moving head and a held desktop mouse key. `Sense.MappedTriggerReplay`
loads the serialized input contexts and dispatches through Enhanced Input into the
native player callbacks. It checks L2 hold/release/cancel, Cross engine edges,
L1/R1 grip/release, Circle/Triangle trim/release, rudder, throttle fallback, and
right-stick bank and pitch sign. It also checks all advertised button bindings.
These tests do not simulate physical hand tracking or establish headset acceptance.

The rendered controller fixture uses installed driver models and actual game
components. It advances real render frames before capture, verifies visible model
pixels and bright text in both outside columns, and exports an image for review.
The standard text renderer was retained after the visual check rejected the
translucent font variants. Each hand loads nine model parts with five gameplay
callouts (45,751 left and 47,686 right vertices). Callouts face the viewer and
remain beside the hand as the wrist turns; the labelled button itself highlights
when raw input is received. Text appearance still depends on scene lighting.

`editor-build-15.log` records a successful UE 5.8.2 editor build. The final
`late-update-tests/index.json` records **17 successes, zero failures, zero test
warnings, zero skipped**. The exported `PSVR2-sense-controls.png` and
`PSVR2-ramp-guide.png` were visually checked: separate readable control columns and
the full R2 ramp instruction fit. These are native offscreen renders, not images
captured from the physical headset.

The first `controls-2` archive built successfully and loaded both models in
OpenXR, but its real headset startup exposed a handled late-update ensure:
absolute child transforms are unsupported under motion controllers. The leader
lines now retain normal attachment while their world transforms are updated.
The render test directly exercises Unreal's `FLateUpdateManager::Setup` on each
model hierarchy, including the same runtime validation that caught this issue.

The earlier user's `controls-1` log confirms actual boarding, seated confirmation
and ramp stowing without the previous swapchain crash during that sequence. It
contains no completed teleport evidence. The new release-guard fixes must still
be checked with the user's physical L2 trigger.

The audio task's quieter waves and occasional soft breeze from main commit
`7ac22894` are included through the verified 11-file handoff. Birds and startup
audio remain unchanged. The integrated audio commit is `60ff09c`; native audio
checks do not establish subjective loudness.

## Playable package

The corrected archive is
`C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/packages/controls-3/Windows`.
`package-2.log` records **BUILD SUCCESSFUL** and native exit 0. The final receipt
verifies all 146 source/config/shader input hashes across packaging, plus the
executable and archive-container hashes. Controls are committed through
`120e4ed3`; the launcher machine config points to this archive.

At 19:43 Sydney time the final package started as renderer PID 44844. Its native
log at `headset-run-2/game.log` confirms both nine-part Sense models, five gameplay
button callouts per hand, the initial L1/L2/R1/R2 release instruction, island audio,
and the 4816 x 2456 OpenXR buffer with the existing 0.70 render profile and 4x MSAA.
The corrected startup has no late-update ensure or swapchain call-order crash.
Cooked files include the standard text font/material and teleport-preview material.

The user has been asked to confirm the physical left pointer, L2 hold/release arc,
and teleport. The game remains open for that check. Automated replay and startup
verification do not establish physical teleport, grip alignment, takeoff, or
whole-route frame-rate acceptance.
