# LagoonLight01 — water shadow contrast and beach detail

Retained working improvement under NI-D09. Accepted cliffs and the replacement canopy
are unchanged. The water has less abrupt light/dark contrast; beach gravel no longer
forms visible square patches in the aerial review. NI-AAA remains active.

| Review | Baseline / diagnosis | Retained, saved and reopened |
|---|---|---|
| Water from beach | [Before](before-beach.png) | [Saved](saved-beach.png) |
| Aerial beach and canopy | [Before](before-canopy.png) | [Saved](saved-canopy.png) |
| Close beach detail | [Diagnostic](sandtest-sand.png) | [Saved](saved-sand.png) |
| Arch / overhead | [Arch](after-arch.png) | [Overhead](after-overhead.png) |
| Home water | [Inspected after](after-home.png) | |

The [temporary no-shadow control](no-shadows-beach.png) confirms the water boundary is
direct sunlight shadow. The original light and shadows were restored. Retained water
changes its local diffuse/scattering balance, leaving shadow geometry, specular, refraction,
opacity and physical water/WPO intact. This approximates sky-fed volume illumination;
it is an art treatment, not physically calibrated water transport. The shadow still exists.

The beach grid persisted after disabling broad sand variation in the [isolation view](sandtest-canopy.png).
It was absent in the prior pre-gravel captures. The retained correction restores the broad
variation, replaces the gravel's lattice with a smooth irregular field and matches its
average colour to surrounding sand. [Refined close detail](refined-sand.png) remains subtle.
Three reopened views confirm persistence. No new texture samples or geometry were added.

[Saved camera passage](motion-review.html) contains 43 native frames at their captured
intervals, losslessly exported and verified pixel-for-pixel. Only frames 20 and 40 were
visually inspected. This sparse (~3fps) monoscopic editor review does not establish smooth
motion, flicker, played flight, stereo or performance. Earlier baseline passage is retained
in [LagoonBeauty01](../2026-09-18-lagoon-beauty/final-motion.webp); it is from the prior session.

Five native packages saved: two parent materials, two instances and working map. Both
materials compile with zero errors. Full observed world checks allow only the sea slot
and two sand slots; accepted cliff geometry/material, all 822 plant transforms and jetty are
exact. Separate sunlight/light-function/shadow checks also pass. Save/reopen passed in
PID13064; canonical restored and clean exit/empty owner inventory confirmed. Close RPC
disconnected as the editor exited; the native receipt confirms completion without retry.

Next: repair inherited exposed tree bases against local terrain, preserving the canopy
and accepted cliffs, then ground transitions, beach/jetty/camp and measured playable
delivery. No new package, played arrival, headset or final AAA acceptance is claimed.
