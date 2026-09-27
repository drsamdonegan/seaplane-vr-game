# Engine repair playtest — active priority

25 September 2026 user direction: make a quick rough model and a playable basic
repair first, so the user can judge how taking parts off and reassembling feels.
This supersedes further detailed accessory modelling as the immediate work order.
The long-term red WWII aircraft goal remains; this prototype is not its AAA finish.

## First repair

An oil-fouled spark plug causes a rough idle. The player works on the familiar red
seaplane in a simple dry maintenance bay. The symptom is a deliberately simplified
workshop demonstration, not a new calibrated flight-engine failure model.

1. Press TEST ENGINE to hear the rough idle; stop it before opening the engine.
2. Release two visible cowling latches and lift off the side panel.
3. Pull the ignition lead off the accessible cylinder's plug.
4. Remove the dark, fouled plug and take the clean spare from the tray.
5. Place the new plug into its socket, reconnect the lead, replace the cowling,
   and secure both latches.
6. Run the engine test. A steady idle for three seconds completes the repair.
   Refitting the old plug retains the fault. A reset control repeats the job.

Grip holds a part; release near the matching socket seats it. Small targets have
forgiving acquisition/snap distances. Wrong-order actions explain the obstacle.
Loose pieces return to labelled tray positions, preventing lost-part frustration.
The first test simplifies unscrewing and torque to grab/pull and snap placement;
there is no wrench inventory or simulated thread engagement yet.

## Build sequence and evidence

1. Preserve the reviewed detailed engine and magneto sources. Park unexecuted
   detailed wiring changes; do not spend the playtest window polishing them.
2. Author a lightweight radial engine, removable panel/latches, ignition lead,
   plug and spare through Blender MCP. Keep selectable pieces independent.
3. Implement explicit removal/refit/test rules, two-hand ownership, forgiving
   socket placement, tray recovery, engine feedback and clear next-step guidance.
   Reuse the existing VR rig/input and add desktop interaction for development.
4. Add a separate native workshop map using the existing red aircraft exterior,
   a reachable service platform, tray and labelled controls. Preserve the live
   island map, current flight model, completed engine audio and launch selection.
5. Build the editor target; run focused repair rules and native interaction tests,
   then relevant existing Journey/Audio regressions. Inspect saved/reopened native
   geometry and a complete packaged desktop repair sequence.
6. Deliver a separately launchable VR/desktop prototype and brief controls. State
   what has been tested and what still needs the user's physical headset feedback.

## Acceptance

- A player can see the engine after removing the cowling and hold distinct parts.
- The full remove/replace/reassemble loop works and can be repeated.
- Installed/held/parked states cannot duplicate parts or bypass prerequisites.
- Both hands work; simultaneous grabs cannot claim the same piece; lost tracking
  or pausing returns held parts safely and requires a fresh grip press.
- Running/coasting engine blocks disassembly; incomplete assembly blocks testing.
- The defective plug cannot count as a successful repair.
- The rough and repaired idle are perceptibly distinct in the same test control.
- Source/native/package evidence is current. Physical VR feel/fun requires the
  user's playtest; desktop automation cannot establish that acceptance.

Status: DELIVERED / ready for the user's VR playtest. Rough Blender source has
151 components and eight exports (59,348 triangles); assembled/open renders were
inspected and the source reopened clean. Editor build 04 passed. All 23 focused
Maintenance/Journey/Audio tests passed on that build without warnings. Eight native
meshes and the separate workshop map are saved; the map reopened successfully.
Two native desktop bay-method sequences and the final packaged sequence passed,
each reaching a fully assembled replacement plug and 600 RPM. The packaged run
also checked player spawn clearance; its cowling-off, new-plug and complete images
were inspected. A native presentation pass fixed Unreal Python rotation ordering;
the bench/start clearance and walking-surface profiles were also corrected.
The repair-prototype-2 build/cook/archive integrity receipt passed, and both root
launchers passed their Windows PowerShell dry runs. No physical headset acceptance
is claimed. See docs/ENGINE-REPAIR-PLAYTEST.md for launchers and controls.
Evidence: D:/SeaplaneVR-Assets/aircraft/repair-prototype-v001.
