# Weathered shoreline stones

AAA-36 working revision under NI-AAA, following d058ca06. The user accepts the cliffs
and asks for beautiful trees, beach and water. This pass softens the conspicuously
faceted submerged stones while preserving the accepted environment and usable route.

![Previous close view](before-stone_close.png)
![Weathered stone close view](after-stone_close.png)

The original stacked bevels and flat sides now read as rounded, irregular limestone.
The improvement is most visible near the large foreground stones. The gravel background
still looks uniform and the stone/sediment contrast needs further integration. This is
progress, not a final AAA claim.

Four copied prototypes retain 572 triangles each. All 599 placements, materials and
NoCollision settings remain exact. Source contact checks cover 172,512 stone vertices;
all7,910 other source objects remain exact. Native source positions/topology match,
with packed-normal error below 0.355 degrees. No terrain, tree, water, light, cliff,
jetty, home-island or control changes. All 593 actors and 1,162 plants are preserved.

Blender 17688 saved/reopened the versioned source; Unreal 412 saved the map and fresh
editor 16276 verified the complete world and four package hashes. Both closed. Map SHA
`13388cacba97b75a54e1e15251e90eec79f0b7633e3c9e9ce13e2db7a06b87ee`;
BuiltData SHA`148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
Prior source, meshes, map rollback and playable archive remain available.

Six matched native stills were viewed, plus frames 3/21/40 of 43 from a moving camera.
Only these samples are visually reviewed; this does not certify the full movement,
played arrival or stereo. Raw captures and exact camera receipts are retained in the
evidence archive, whose manifest distinguishes captured files from viewed images.

Current playable build: `D:/SeaplaneVR-Builds/new-island-weathered-stones-2/archive/Windows`,
selected in both existing launchers after complete source/cook/archive and normal startup
verification. The prior TwigContinuity archive is retained. BuildCookRun 253.97 s, exit 0.
Package SHA`cff2d41f29f9565ee9c3f6b75ac14c24a29d10b643a2cccdd8e4ebc3985d1544`.

All three packaged images were inspected. Each stationary camera has 600 verified native
CSV frames at 1600x900 D3D11/SM5, RTX3070, mono. These are observations, not a controlled
performance comparison or 90 Hz/PSVR2 acceptance.

| View | Median GPU ms | P95 GPU ms |
|---|---:|---:|
| stone_close | 5.2449 | 5.5890 |
| reef_close | 5.6474 | 5.9812 |
| beach_to_water | 10.8759 | 11.6449 |

![Current packaged shore](packaged-stone_close.png)

153 protected file hashes, prior master/tree derivatives and seven unrelated edits match.
No live authoring/game owners or 8000/9876 listeners remain. Evidence manifest binds
185 raw files and 12 actually viewed images. See source AUTHORING.md for reproduction.


Failures are retained: the first package start caught a still-closing editor, and its
retry refused to overwrite the failed run. Build 2 is separate. The motion client emitted
HTTP session-termination 202 after its successful restored receipt; subsequent native
scope/save/fresh-reopen verification succeeded.

Next: improve uniform sediment and gravel transitions around the rounded stones using
the current Pattern03 material branches. Keep the accepted cliffs, tree replacements,
source-authoritative shore profile and physical taxi envelopes. The arch reflection
issue remains open; do not repeat rejected AAA-35 controls unchanged.
