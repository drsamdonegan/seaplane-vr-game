# Tree roots integrated in Unreal

231 plant bases now use the saved smooth source repair. The original 822 plants, tree
positions, shared meshes, leaves/branches and accepted cliff, water and beach work remain.
The revision was saved, reopened and checked. This is a working art checkpoint, not final
AAA approval or a new playable package.

Before: exposed flat base on the cliff.

![Before root repair](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-19-root-native/before-root131.png)

After: lower trunk enters the terrain. Ground transitions still need dressing.

![Saved root repair](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-19-root-native/after-root131.png)

The retained canopy, after resolving an initial WPO-bounds/LOD problem:

![Saved canopy](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-19-root-native/after-canopy.png)

[Actual moving canopy review](saved-motion.webp) contains40 captured frames at their original
intervals, approximately3fps. Frames20/39 were visually inspected. This is a sparse
monoscopic art review, not played flight, smooth video or headset evidence. Final stills
follow the later static-velocity optimization; motion predates that optimization only.

Native readback covers all21 meshes and four LODs. Only six bark materials need deformation;
leaf/branch materials remain original. Position offsets use the source formula and normals
use its inverse-transpose derivative. Actual displacement has a182.234cm conservative norm
bound. Per-material bounds include2cm margin, with HISM LOD-distance compensation. All
plant collision settings remain their existing NoCollision policy.

A short same-camera desktop editor comparison measured13.992ms baseline versus14.107ms
median GPU time after optimization (+0.115ms;678/673 measured frames). An initial1.685ms
penalty was traced mainly to unnecessary motion-vector drawing for static WPO and removed.
Detailed GPU pass counters in the final run were unavailable/zero; global GPU timing and
draw counters were populated. These figures do not establish packaged/stereo/90Hz performance.

Retained map:
`/Game/SeaplaneVR/Islands/Island02/RootContact_V1Trial/L_Island02RootContact01`.
Map SHA `72e292afba681edf77f101a50c04c23635f1f625e4a9008a9da59a1fdd3edf4b`.
Seven new packages. Latest source and reproduction notes: root-native-v001/AUTHORING.md.

Next: natural ground-cover transitions, beach/jetty/camp dressing, integrated art/performance
and a current playable package. Preserve the cliffs accepted in NI-D09. NI-AAA remains active.
