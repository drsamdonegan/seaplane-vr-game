# Shallow caustic light, 12 September 2026

The saved lagoon has a restrained moving light pattern on its submerged sand, rocks and plants. A sunlight function modulates existing direct light, fades to neutral above water and in deeper/distant water, and preserves the clear-to-teal colour transition. Sun intensity and direction, water material, geometry, collision, all 199 marine instances, aircraft and controls are unchanged. Only the Sun function binding and its neutral disabled brightness changed in the map.

The original numeric source simulates periodic refracted ray density from sheltered ripples. It is an approximation, not coupled water physics. The first regular net pattern was rejected. A second source warps the wave phases; reducing strength from 0.65 to 0.38 keeps the seabed readable. The 64-frame atlas interpolates adjacent frames over ten seconds and has an exactly matching quantized loop endpoint. World tile size is 240 cm. Pixel-footprint filtering fades the pattern before it becomes fine at distance. No reference photograph is an asset input.

Native source2 atlas SHA256: fec166693d13ad57438980b8117a7aa1f7d8827ce698bc03db99754560440a80. Both source versions and the rejected source1 profile are preserved. Native compilation returned no errors; the initial material statistics reported 408 pixel instructions and six samplers, including engine overhead. The function attenuates sunlight and never exceeds its original intensity; this is not a claim of physically conserved rendered irradiance.

Three of eight source1 views, all three intermediate source2 views, all eight refined views and all eight fresh views were inspected. Four of 56 sparse mono approach frames were inspected: 000, 015, 030 and 055. This is not continuous video or stereo acceptance. The original candidate beach cost included a +4.385 ms outlier; a single repeat included a -14.543 ms difference from a slow baseline. All samples remain. The other beach pairs range +0.006 to +0.134 ms; close pairs were +0.328, +0.324 and -1.543 ms. Measurements are noisy mono editor evidence, not a speedup or headset budget claim.

Fresh editor 12456 verified 528 actors, 1624 content packages, clean saved content and zero unbuilt light/primitive interactions. Map SHA256: e88fe62bbaab377c019c21e21dc37bb5d7e5755cc33f02b5d65fb390dc5db7dc. Native receipts verify the complete observed world and the separately recorded sunlight-function properties. The first fresh-launch attempt correctly refused to overlap the preceding editor while it shut down; the later launch succeeded after that process exited.

The full environment remains unfinished. Broad cliff terraces and material repetition, dark waterline shadow patches, coarse shoreline foam, sparse plant composition and the overall pier/vegetation finish still need work. Physical PSVR2 testing remains user-reported complete. This checkpoint does not invent new headset measurements or complete the AAA goal.

![Saved shoreline](after-shore.png)

![Saved submerged detail](after-close.png)
