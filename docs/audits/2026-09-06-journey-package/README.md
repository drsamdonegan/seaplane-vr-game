# Current Journey package and shore startup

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
