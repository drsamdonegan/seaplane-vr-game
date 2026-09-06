# Teleport locomotion — 6 September 2026

The persistent explorer now supports bounded on-foot teleport locomotion on the
production island. This is a development slice. The full shore-to-flight-and-return
journey, PSVR2/Sense controls, stereo comfort, 90Hz performance and AAA visuals remain open.

## Runtime and saved assets

`USeaplaneTeleportComponent` uses a ballistic sweep against actual Pawn blockers,
then accepts only approved `IslandTraversalQuery` surfaces. It rejects unwalkable
slopes, deep water, unreachable heights, unsupported ledges, body/head obstruction
and unstable moving surfaces. A gangway must be at its verified BOARD pose.
Confirm revalidates under fade, moves the existing capsule, preserves the tracked
head pose and floor basis, then fades in. Actual control release is required before
another transfer. Menu/focus/tracking interruption cancels aim and held controls.

Unreal MCP PREFLIGHT1/APPLY1 PID27264 saved exactly six appended on-foot mappings
and one opaque unlit preview material. Fresh AUDIT1 PID18900, AUDIT2 PID22408 and AUDIT3 PID17040
verified the complete unchanged production scene and both saved asset hashes.
No map, aircraft, collision asset or Blueprint changed. Blender asset authoring
was unnecessary for this feature; the preview uses existing engine primitives.

| Artifact | SHA-256 |
|---|---|
| Production map, unchanged | e7d4d95b76165ecdd3613b0e44a16b6892e68dd5b22bd0a1902df345f89ea259 |
| `IMC_VR_OnFoot` | 869e793d949304d7c593926bf32c51ce4e989eec3b342fdbc1d9bf7b8ede1482 |
| `M_TeleportPreview` | 6ed1b4eb929acf51d43c97d410aaff41d676b418c4e819d9dce0dc7871fd2da5 |

Twenty canonical actions and six contexts remain. OnFoot grows from11 to17 mappings;
total mappings grow57 to63. Desktop: hold T, press Enter, release T to cancel.
Gamepad: left shoulder aim/right shoulder confirm. Existing Touch emulation candidate:
right stick forward/click. These candidates do not establish actual Sense support.

## Verification and retained failures

- Initial runtime build1 compiled but test DLL linking failed because the settings
  struct lacked its module export. Build2 passed after the export fix and all eight
  Journey editor tests passed. New client-test build3 failed on TObjectPtr auto-pointer
  deduction; build4 passed after `.Get()`. Both failure inputs and source are retained.
- `TeleportTracking` covers nonzero physical offsets, yaw basis, floor offset, crouch
  and bounded/nonfinite settings. `TeleportCollision` uses a native collision world
  for approved floor, steep slope, deep water, narrow ledge, head/body obstruction,
  removal and distance rejection. Six earlier Journey tests remain included.
- Client1 PID31056 FAIL14.901440s/native255. It performs a4.23m mapped transfer,
  obstruction refusal/removal, fade/native floor/tracking checks and held-input/menu
  barriers. Actual minimization exposes the old desktop focus guard, which only
  checked local possession and application lifecycle. All bound inputs stayed unchanged.
- Screenshot1 exposes a large near-eye cyan arc cap. The next change skips only visual
  segments inside head clearance; collision queries still begin at the real Aim pose.
- Client2 PID26268 PASS11.311593s/native0 after real viewport focus polling and the
  visual clip correction. Actual minimization suspends the player, removes the preview,
  stops the capsule and reaches full fade. Screenshot2 still shows the existing lower
  desktop prompt covering the landing marker; the final change moves this prompt above
  the aim view, retaining its wrapping/legibility bounds.
- Client3 PID22788 PASS11.279676s/native0, zero warnings, all inputs unchanged.
  Screenshot3 shows both the teal arc and landing disc. The test again verifies
  obstruction/refusal/removal,4.23m transfer, fade, native floor, unchanged tracking,
  release/menu barriers and real focus suspension under full fade.
- Final editor build7 PASS14.06s; all eight Journey tests PASS, zero warnings.
  Build provenance `6d6aa001a3783bae395da2f7a30d140e0bfb5152a77b7418e989a9a7c8684811`.
  Campaign `journey-teleport-p2-20260906` is scoped PASS3/3; do not run a fourth attempt.

Host checks:45 evidence controls,8 native I/O controls,23 coverage controls,
7 current-campaign inventory controls and38 package controls pass. Required inventories
now explicitly include26 editor/common tests,3 legacy clients and4 distinct current
client campaigns. Aggregate current-campaign integration remains unverified; historical
or narrower evidence cannot silently turn it green. Package startup's exact native
mapping catalogue is updated to63 and remains strict. Cooking must include the preview
material and both engine primitive meshes, in addition to nine maps and27 input packages.

Package1 completed BuildCookRun in417.12s/native0, but its host acceptance correctly
failed: `M_TeleportPreview` was absent from the cook. Both engine meshes were included.
The material is loaded by name at runtime, so `DefaultGame.ini` now explicitly includes
`/Game/SeaplaneVR/Locomotion` in `DirectoriesToAlwaysCook`. The checker also requires
this declaration. Package2 uses a fresh archive; package1 remains a retained failure.
The sole post-client config change is this packaging directory. The tested runtime,
input assets, material and map bytes are unchanged. No fourth client/startup attempt.

Package2 **PASS**: BuildCookRun83.09s/native0; strict host validation passes all1264
cooked packages, including nine maps,27 input packages and all three preview dependencies.
The archive has51 files,1,607,413,261bytes. All owned engine/build/client processes exited.
This replaces `p2-lettering-1` as the latest development package, while retaining that
earlier package and the separately recorded last startup-passed build. The new package
has not had a fresh startup or physical PSVR2 acceptance run.

Development archive:
`C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-teleport-2/archive/Windows`

Desktop launch (production default shore map, no diagnostic map override):

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-teleport-2/archive/Windows/SeaplaneVR.exe' -flat -nohmd -d3d11 -sm5 -windowed -ResX=1280 -ResY=720
```

Release F, hold the mouse still, then press F to begin. Walk with WASD, or hold T and
press Enter to teleport. Release T to cancel/rearm. This command is a desktop development
path; PSVR2/Sense setup and the complete flight loop still require their separate gates.

## Visual and product limits

The native screenshots are actual desktop gameplay. They show coarse repetitive cliffs,
a sparse canopy edge, flat beach/water transitions, block-like pier geometry and a simple
aircraft. The scene fails the requested AAA visual target. A visible preview and desktop
software-input campaign do not prove the full route, physical input, stereo or comfort.

The gangway and prior packaged-startup campaigns remain PARKED3/3. A later legitimate
work pass must repair the retained native quaternion comparison defect without changing
its tolerances. Reset recovery, full departure/return/exit and the visual work remain open.
Fixed historical mutation and campaign IDs must never be rerun. `manifest.json` inventories
the archived raw logs, screenshots, MCP observations, snapshots and source by exact hash.
