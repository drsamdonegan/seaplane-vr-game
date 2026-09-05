# Current Development package — 6 September 2026

**Build and native shore startup PASS.** The current package includes the saved
21-group/18,367-tree canopy and the boarding tick-order correction. It is a
development prototype; the full island flight journey, PSVR2 controls, visual target
and device performance remain unaccepted.

BuildCookRun completed successfully in6m11s (native exit0). The verified Windows
archive contains51 package files,1,606,364,266 bytes:

`C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-boarding-canopy-1/archive/Windows`

Native shore attempt1 loaded the right world/rig/controls but timed out because the
game window was not foreground. Attempt2 PID25696 passed all19 unchanged predicates
in3.243s, including184 distinct completed physics observations spanning1.053s.
Computer Use app/window discovery performed no activation or input during either
attempt; attempt2's foreground state was observed naturally, not synthesized.

The native1280x720 screenshot shows the full startup fade and readable F prompt,
with34 unbuilt-lighting objects still reported. This is startup evidence, not an
environment beauty shot or proof of movement, boarding or flight in this package.

The public `launch.ps1 -Flat` path also launched successfully and logged the actual
production shore/rig and initial suspended prompt. Windows Computer Use capture
failed twice with `SetIsBorderRequired failed: No such interface supported
(0x80004002)`; no input or resume was attempted. The uniquely owned renderer30272
was stopped after this scoped launch check.

From the game repository, launch the desktop prototype with:

```powershell
pwsh -NoProfile -File scripts/game/launch.ps1 -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-boarding-canopy-1/archive/Windows' -Flat
```

Focus the game, release F, hold the mouse still, then press F to begin. WASD moves
on foot. A separate F press boards when in reach; release F and press it again to
confirm the seated view. The rendered boarding fixture verifies that sequence,
seated pitch and neutral release. The full island route remains to be tested.

For the intended headset path, omit `-Flat` only after the physical PSVR2/SteamVR
setup is ready; no current headset journey has passed. Teleport, trim and reset
remain unimplemented. The cockpit prompt lists the other mapped development
controls, whose full lagoon consequences remain unverified.

`manifest.json` retains19 raw build/boot/public-launch payloads. The actual large
Windows archive stays at the local path above; its exact file inventory and hashes
are retained in `payloads/build/package.json`.
