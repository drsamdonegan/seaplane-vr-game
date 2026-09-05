# Instrument lettering improvement — 6 September 2026

The production cockpit now uses larger, heavier legends and numbers that are visibly
clearer at the same nominal seated camera. All five working needles, dial ranges, pivots,
controls and other scene components are preserved. This is a scoped readability improvement;
actual stereo legibility and AAA cockpit/environment quality remain unaccepted.

![Fresh Unreal Game View at the nominal seat eye](raw/gates/p2-instrument-lettering/fresh-eye.png)

## Verified change

Blender MCP author2 creates a separate source, with all84 non-Panel objects retaining their
fingerprints. Arial Bold labels are1.0cm, numbers0.90cm and unit text0.65cm. Shorter unit
labels replace the old tiny strings; the nonessential header/footer and NO SENSOR text are
removed. RPM remains INOP. `FT/M` on the climb dial denotes feet per minute, and its numbers
are thousands. Mesh-based text-bound inspection finds no overlaps among the five dials'
legends, numbers and units. Font binaries are not redistributed.

| Item | Evidence |
|---|---|
| Blender source | `artifacts/aircraft/instruments-v1/cycle-2/S21_Instruments.blend`, SHA c17e305845df8d2b620916c0dd730b38973c5144a234dcad8ecde52b8c9e33e0. Saved/reopened clean. |
| Export3 | One Panel,21896triangles versus33220 before. Same bounds,206 preserved stay polygons, five material roles and one metric UV channel. Manifest76d4ddf6. |
| Unreal preflight/import3/apply1 | PASS in editor37484. One new mesh in `/Game/SeaplaneVR/Aircraft/InstrumentLettering_V1`. Only Panel's mesh reference differs in the full observed world. |
| Saved Panel | SHA e6a42d0cbd1b164ed8a24af7397b291f23762b4e89d23c25d1a70288bf1308e8. Existing needle/DATA/material assets unchanged. |
| Production map | 1124ae75 →494413d310db8fae4264edf704c8a40204eca6889697ee57178d10973e8ac5d3. |
| Fresh editor30672 | Same asset/map hashes and complete world observation. Explicit Game View, valid completed readings and all five needles visible. Global occlusion culling enabled. Final editor clean,287actors. |

The prior nominal-eye capture is retained beside the current images, with camera location
and rotation equality checked. The improvement is a visual inspection result; it is not
OCR, an actual boarded-player view or a headset test. Small unit text and broader cockpit
detail remain unfinished. The import still reports nearly-zero Panel tangents/bi-normals;
neither the heavier font nor this audit claims to fix them. The DATA placard is unchanged.

No C++, Blueprint or input/physics contract changed. Native build/tests were not repeated
for this one-mesh derivative; the existing culling code and completed-data checks were
observed again in actual SIE. `scripts/game/instruments/verify_lettering_evidence.py` checks
the retained source, scene, runtime and package observations.

## Development package and next work

`p2-lettering-1` passed build/cook/archive and host verification in81.83s:51files,
1,606,946,493bytes, including the new Panel. This is the latest development build.
The prior startup campaign remains PARKED3/3; no fourth attempt or full journey claim is
made here. For a manual desktop test:

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/scripts/game/launch.ps1' -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-lettering-1/archive/Windows' -Flat
```

Continue actual mapped boarding/flight and moving-instrument verification on the production
journey. Missing action coverage, controlled takeoff/circuit/landing/return, real RPM,
PSVR2/Sense operation, stereo readability, reference quality and90Hz performance remain
required. Remaining lettering/material issues carry forward with the existing cycle caps;
author2/export3/import3 succeeded, scene apply1 and fresh audit1 passed.

`manifest.json` inventories 97 retained raw/source payloads (94,583,112 bytes), with every
recorded size and SHA-256 verified. Previous
instrument and culling audits preserve their earlier failures and successful repairs.
