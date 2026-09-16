# Approved tree replacement — current build, startup focus pending

The new island's original bulky trees have been replaced by the approved canopy:
822 plants across 21 prototypes, saved in c26 and retained unchanged with V35 terrain.
A new review package was successfully built at `D:\SeaplaneVR-Builds\new-island-v35-c26-review-1\archive\Windows`.

![Saved and reopened island with approved vegetation](retained-island.png)

This is the earlier actual V35 save/reopen image, not a new packaged aerial.

## Verified

- Source checkpoint `105a04d101c5e40811fd29904a9a98c017e0875b`; canonical map `cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1`.
- UE5.8.2 Development build/cook/stage/archive: native exit0, 1187.54 seconds.
- Complete source, cooked response and staged/archive correspondence: PASS;
  51 archive files / 2,810,266,792 bytes, 1,703 cooked packages, nine required maps.
- Current IoStore response and cooked inventory include all 18 retained terrain meshes
  and all 21 approved canopy prototypes. Prior native instance evidence totals822.
- All seven unrelated local edits are byte-exact after preserving generated build logs.
- The first packaged process exited normally. Map/mode, aircraft, input configuration,
  support/collision and neutral physics checks passed, but its startup observation FAILED.

## Remaining startup check

The game viewport was1280x720 and had input focus, but it was not the foreground window.
The desktop prompt and sustained physics-observation requirements therefore remained
false, and no startup screenshot was requested. This is not a passing boot or a claim
of a game defect. The native receipt and failure remain in `build-and-first-boot.zip`.

The Windows computer-use helper failed initialization with “failed to write kernel assets:
The system cannot find the path specified. (os error3)”, including after kernel reset.
A user-readiness question is pending for one foreground startup run. No blind repeat,
focus-check bypass, deadline weakening or public selector change was performed.
Both public launchers still select `lagoon-ripples1-1`, whose archive remains intact.

Resume with the same package and a new owned boot ID `new-island-v35-c26-review-2` only
when foreground conditions can be established. Inspect the actual startup image on
PASS, then select the package using the prepared controller script and archive the result.
Keep source/config/content unchanged until this strict package verification completes.

Full NI-AAA stays active. Packaged flight/arch/taxi, headset performance, cliff integration,
lighting, jetty/camp finishing and final visual approval remain open. V10 is a useful
qualified cliff pilot; neither V9 nor V10 is bound in this production build.
