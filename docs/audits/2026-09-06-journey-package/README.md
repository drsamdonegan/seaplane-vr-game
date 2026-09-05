# Current Journey package and shore startup

**Latest: package and all19 native shore-readiness checks PASS.** Build16/six focused
Journey tests pass. The current package is
`gates/journey-package/build-startup-fix-1/archive/Windows`.
[Package provenance](startup-fix-package1-pass/manifest.json) and
[native boot3 evidence](shore-boot3-pass/manifest.json) are retained. PID5928 observed
correct production startup, supported floor, suspended movement, exact57 mappings,
mooring, neutral advancing physics, focused/foreground1280x720 viewport and one completed
PNG callback. Root can read the initial desktop prompt.34 unbuilt-lighting objects are
visible; this is not boarding, PSVR2, flight, performance or visual-quality acceptance.

Computer Use was initialized for potential window activation, but only discovery reads
were issued: the third run acquired foreground without an automation activation/input
action. Its cause was not established. Both earlier failures remain archived.

To open this development checkpoint manually, from the game repository:

```powershell
pwsh -NoProfile -File scripts/game/launch.ps1 -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-startup-fix-1/archive/Windows' -Flat
```

The public launcher itself and subsequent resume/boarding still need their own review.
The records below describe the implementation sequence and original attempts.


The Development package now has a separate, opt-in native shore observer. It launches
the actual cooked game with its default production map and mode, with no map argument
or input injection. Its scope is startup readiness; boarding, flight, headset controls,
frame budget and visual acceptance still require their own measured runs.

Run serially from the game repository with no active Unreal editor/build/game:

```powershell
pwsh -NoProfile -File scripts/game/build_journey_package.ps1 -RunId shore-3 -EngineRoot 'C:/Program Files/Epic Games/UE_5.8'
pwsh -NoProfile -File scripts/game/run_journey_package_boot.ps1 -RunId shore-3 -PackageReceipt 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-shore-3/package.json'
```

Each run ID must be new. The build freezes current source, configuration, Content,
tools, cooked packages and archive bytes. The consumer requires all nine cooked maps
and the exact 27 Journey input packages. The boot owns the inner runtime process and
verifies nineteen native predicates, including production shore support, actual input
mapping signatures, neutral completed physics progression and a real viewport callback.
The initial full fade and native HUD are intentional; the screenshot is not scenic proof.

The host wrappers have parsed successfully and all 29 focused host controls pass.
Build13 failed on a protected Enhanced Input API. The correction uses the installed
public subsystem API and Build14 passes with unchanged compiled inputs; all six
focused Journey editor tests pass. Raw Build13 failure remains preserved separately.
Current package and native startup results will be added after actual execution.

ClientBoarding and foliage placement remain parked at three attempts for Pass1.
This independent, read-only shore check does not resume either capped campaign.

Package cycle1 failed before cooking: standalone compilation reports C4459 from the
FlightChaosJourney test map constant. The [failed run](package-build1-failure/manifest.json)
retains unchanged complete inputs and native UAT exit6. Gfbdc3b5 renames only that constant;
editor Build15 passes. Package cycle2 follows focused validation.

Package cycle2 completed native BuildCookRun in193 seconds, but host verification failed:
UE5.8 uses Zen cooked storage by default, so virtual response-file package paths have no
loose disk bytes. The native archive is also under `archive/Windows`, unlike the old
manually arranged LocalBuilds. The [unaccepted cycle2 archive manifest](package-build2-host-failure/manifest.json)
retains its complete byte inventory and original host refusal.

For cycle3, only this owned package workflow requests `-LooseCookEvidence`, which passes
`-AdditionalCookerOptions=-SkipZenStore` to BuildCookRun. Installed CookCommandlet.cpp
lines425–427 explicitly makes SkipZenStore authoritative. CookCommand.Automation.cs
lines103–105 forwards AdditionalCookerOptions. Runtime settings and project defaults
are unchanged. Keeping cooked packages on disk allows exact byte verification without
accepting virtual Zen paths as file hashes. The consumer now requires exactly one
Windows archive folder. All32 package host controls and34 runtime-target controls pass.

First packaged shore observation (PID35780) loads the correct Journey map/mode, one
possessed explorer/independent aircraft, supported nonpenetrating floor, exact57 input
mappings, mooring and fault-free neutral completed physics. Readiness fails because native
ACharacter::Restart restores MOVE_Walking after initial Suspend; viewport focus also
fails its composite check. No screenshot was requested. Windows graceful exit returned0
although the explicit native result is FAIL; the receipt remains authoritative. The
[raw boot failure](shore-boot1-failure/manifest.json) preserves all results.

All51 original packaged files and complete sources remained unchanged. The game added
only Engine/Saved/Config/Windows/Manifest.ini; the host now treats that exact generated
cache as runtime output, while other Engine/Saved files remain inventoried. The runtime
correction enforces suspended movement after native Restart, preserves SavedFootState,
clears held controls and requests normal GameOnly input mode. The observer now records
focus, foreground, viewport dimensions and movement ticking separately. Focus/physics
predicates and the30-second deadline are unchanged.37 host controls pass; editor build
and focused tests precede the second native shore run in a refreshed package.

Package creation passed on its third attempt. The refreshed package is a prerequisite
of the independent shore-startup fix (native boot cycle2/3), not a fourth attempt to
repeat the resolved packaging failure. ClientBoarding/foliage remain parked3/3.
