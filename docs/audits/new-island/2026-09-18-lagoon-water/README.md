# LagoonWater01: corrected underwater sunlight

Retained working revision; the AAA goal remains active. The near arch's long bright
vertical streaks came from the old caustic light function projecting straight down.
The cloned function samples at the refracted sun ray's water-entry point around the
new island. Actual entrance captures show broken light patterns instead of long stripes.

| View | Before | Retained | Reopened |
|---|---|---|---|
| Entrance | [Before](before-arch.png) | [After](after-arch.png) | [Saved](saved-arch.png) |
| Jetty | [Before](before-jetty.png) | [After](after-jetty.png) | [Saved](saved-jetty.png) |
| Beach | [Before](before-beach.png) | [After](after-beach.png) | |
| Overhead | [Before](before-overhead.png) | [After](after-overhead.png) | |
| Home shore | [Before](before-home.png) | [After](after-home.png) | |

[Before motion](before-motion.webp) and [after motion](after-motion.webp) preserve all101
native frames per run, their capture intervals and identical decoded pixels. These are
about3 frames/second editor-camera sequences, without interpolation, not played flight
or smooth-video/headset/performance approval. See [player](motion-review.html).
Only the frame indices listed in the review were visually inspected.

Controls: [water hidden](no-water.png), [unlit and water hidden](unlit-no-water.png),
and [caustics disabled](no-caustics.png). All controls restored their settings. The first
unlit attempt used a console command that did not change the viewport; the corrected
native setter was verified. The initial water inspection used a stale recipe binding;
fresh inspection found the actual ShoreFoot_V4 material. No scene changes from that failure.

The source sunlight material is untouched. Only a new light-function binding is saved
in a new map. The sampling formula remains original outside330m from the new island's
lagoon centre. Sun direction, intensity, water, geometry, plants, jetty and collisions
remain unchanged. No added texture reads. The slope uses the present fixed sun direction
and must be synchronized if later lighting work rotates it.

Far submerged sediment still stretches on steep walls. Broad hard shadow bands, the
wet-foot strip, repeated rock motifs,233 inherited exposed roots and unfinished jetty
detail remain. Animation phases differ between stills; the first home capture also had
less settled texture streaming. The comparison shows no obvious home-water regression,
not pixel identity. No full AAA acceptance or new playable package is claimed.

Save/reopen and explicit light binding checks passed in PID5992. Canonical map restored,
editor closed cleanly and no authoring owner/listener remains. The close RPC disconnected
as the editor exited; its native receipt and empty process inventory confirm completion.
