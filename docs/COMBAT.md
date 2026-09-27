# Twin guns and island rival

Requested 20 September 2026. This extends the original journey scope to aerial combat.

Delivered Windows Development build:
`D:/SeaplaneVR-Builds/aerial-combat-1/archive/Windows`.
Both existing PSVR2 launch profiles select this build; the previous archive is retained.

Hold the flight stick with either Sense grip button, then squeeze that hand's front
trigger (normally R1 + R2). Both wing guns fire parallel to the aircraft's forward
axis. Release the trigger or grip to stop. After grabbing the stick with a trigger
already held, release the trigger once before firing. Tracking/focus loss, pausing,
exiting, and recovery clear the fire command. The other hand can still operate the
throttle and cockpit switches. In the explicit desktop `-flat` mode, hold Space
while seated to fire.

The blue rival begins airborne at 240 m and flies an ellipse enclosing the home
island and the second island at (234000, 312000) cm. It sees occupied player aircraft
within 1.5 km and a 150-degree forward field of view, only with unobstructed sight.
Shore exploration, boarding and suspended tracking do not enable attacks.
It leads moving targets, fires short bursts inside 900 m when its nose is aligned,
breaks away before a close pass, and avoids terrain. It searches the last observed
position for ten seconds after losing sight, then returns to its patrol. It does
not know the player's live position through terrain.

Player and rival each have 100 health. Player bullets do 5 damage each; rival
bullets do 2.5. A destroyed rival falls into the sea and remains defeated for the
session. A disabled player aircraft loses engine power and firing; the existing
menu/Reset return-to-shore action repairs it. Restarting the game starts a fresh
rival. Ammunition is unlimited in this first combat implementation.

Runtime ownership:

- `USeaplaneGunsComponent`: bounded swept projectiles, damage, twin gun geometry,
  muzzle flashes, tracers, impacts and gunshot sound; no flight mass or collision changes.
- `ASeaplaneRivalAircraft`: independent autonomous aircraft with banked flight and
  bullet collision. Copies the player's authored aircraft parts with a blue livery.
- `ASeaplaneJourneyGameMode`: spawns one rival in `L_IslandJourney_V1` only when
  `bEnableAerialCombat` is enabled in `DefaultGame.ini`. Other test maps stay isolated.
- `scripts/game/combat_editor.py`: fixed Unreal MCP asset creation and review.
  Assets are explicitly saved under `/Game/SeaplaneVR/Combat`; the map is untouched.
- `scripts/game/make_combat_audio.py`: generates the original deterministic sound.

The editor target builds successfully. All three `SeaplaneVR.Combat` tests and
17 existing `SeaplaneVR.Journey` tests pass. They cover both stick hands, trigger
release and re-grab, swept forward shots, obstruction, damage, the full patrol,
visibility, pursuit, search and returning to patrol. Native PIE confirms exactly
one explorer, one player aircraft and one airborne rival.

Native views: [player guns](../gates/combat/player-guns.png) and
[rival aircraft](../gates/combat/rival-plane.png). The production island map's
SHA256 remains `cf71ff6d4459a3053715541c26547661c98558dc4fc1b4615400c055d12b2980`.
Detailed evidence is under `gates/combat`. Physical Sense/headset handling and
stereo performance still require a headset playtest.

Package/source/cook integrity and both packaged startup checks passed. The runtime
logs confirm one airborne rival with all 24 authored aircraft parts. The normal
offscreen startup capture is covered by the existing suspended-start fade; a
[diagnostic camera capture](../gates/journey-package/aerial-combat-view-1/startup.png)
confirms the packaged scene renders. This capture does not exercise player controls.
The combined receipt is [verification.json](../gates/combat/verification.json).
