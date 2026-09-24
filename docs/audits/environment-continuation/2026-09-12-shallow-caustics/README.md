# Shallow caustic light, 12 September 2026

The saved lagoon has a restrained moving light pattern on its submerged sand, rocks and plants. A sunlight function modulates existing direct light, fades to neutral above water and in deeper/distant water, and preserves the clear-to-teal colour transition. Sun intensity and direction, water material, geometry, collision, all 199 marine instances, aircraft and controls are unchanged. Only the Sun function binding and its neutral disabled brightness changed in the map.

The original numeric source simulates periodic refracted ray density from sheltered ripples. It is an approximation, not coupled water physics. The first regular net pattern was rejected. A second source warps the wave phases; reducing strength from 0.65 to 0.38 keeps the seabed readable. The 64-frame atlas interpolates adjacent frames over ten seconds and has an exactly matching quantized loop endpoint. World tile size is 240 cm. Pixel-footprint filtering fades the pattern before it becomes fine at distance. No reference photograph is an asset input.

Native source2 atlas SHA256: fec166693d13ad57438980b8117a7aa1f7d8827ce698bc03db99754560440a80. Both source versions and the rejected source1 profile are preserved. Native compilation returned no errors; the initial material statistics reported 408 pixel instructions and six samplers, including engine overhead. The function attenuates sunlight and never exceeds its original intensity; this is not a claim of physically conserved rendered irradiance.

Three of eight source1 views, all three intermediate source2 views, all eight refined views and all eight fresh views were inspected. Four of 56 sparse mono approach frames were inspected: 000, 015, 030 and 055. This is not continuous video or stereo acceptance. The original candidate beach cost included a +4.385 ms outlier; a single repeat included a -14.543 ms difference from a slow baseline. All samples remain. The other beach pairs range +0.006 to +0.134 ms; close pairs were +0.328, +0.324 and -1.543 ms. Measurements are noisy mono editor evidence, not a speedup or headset budget claim.

Fresh editor 12456 verified 528 actors, 1624 content packages, clean saved content and zero unbuilt light/primitive interactions. Map SHA256: e88fe62bbaab377c019c21e21dc37bb5d7e5755cc33f02b5d65fb390dc5db7dc. Native receipts verify the complete observed world and the separately recorded sunlight-function properties. The first fresh-launch attempt correctly refused to overlap the preceding editor while it shut down; the later launch succeeded after that process exited.

The full environment remains unfinished. Broad cliff terraces and material repetition, dark waterline shadow patches, coarse shoreline foam, sparse plant composition and the overall pier/vegetation finish still need work. Physical PSVR2 testing remains user-reported complete. This checkpoint does not invent new headset measurements or complete the AAA goal.

## Playable integration

Source 4877db39 built successfully in 158.85 seconds, native exit 0, at `D:/SeaplaneVR-Builds/shallow-caustics-1/archive/Windows`. Strict post-startup source/cook/stage/archive verification passes: 51 files, 2,425,077,800 bytes and 1,587 cooked package headers. Package receipt SHA256: 86623f45966b840657039156af25b8cb69369ad6b2fc667e917cbe72d9926e06.

Diagnostic startup 18536 exited 0 and its actual viewport was inspected. The current cockpit initialized seven switches and three handles. Runtime executable SHA256 remains 0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a, identical to the reviewed controls baseline. Diagnostic-camera text is specific to this inspection. No new played journey, continuous motion or stereo acceptance is claimed.

Both main and playtest launchers select this verified package. Both DryRun checks pass at pixel density 0.7 and MSAA 4 with no busy processes. Previous packages remain available. The verified art evidence ZIP has 242 records, 151,417,851 bytes, SHA256 7557b8ed5dcea1f12a3eb82dc3bde1c8750d2f99747ae347fc854bb2f653452e. The package evidence ZIP has 1,346,520 bytes, SHA256 f1aa056c8a295910eb03978591cbf095f04722ea7567fc8ad486cae0c85b0fbb. All authoring, game and build processes are closed at this checkpoint.

![Saved shoreline](after-shore.png)

![Saved submerged detail](after-close.png)
