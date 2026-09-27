# Both islands environment art — 24 September

NI-D15 explicitly stops further flight testing and prioritizes beautiful natural
landscapes on both islands. This stage follows that direction. Earlier route pilots
and berth/departure models are deferred; no new flight tests were run.

The native baseline showed a flatter, milkier home lagoon and an empty beach edge.
The smaller island remains the reference for water, limestone, foliage and detail.

## Saved changes

- Home water uses the smaller lagoon's filtered, locally projected reflection method,
  with a new 1024 HDR cube of the actual home scenery. The water and aircraft are
  excluded from the bake. A 64x64 native ray field supplies daylight occlusion.
  Diffuse/volume balance and ray absorption now give richer teal water and clearer
  differentiation between reflective water and the visible shallow bed. The accepted
  smaller lagoon's reflection data remains tied to its own location.
- 1,313 individually grounded pebbles, grass tufts and small plants soften the home
  beach in twelve instanced groups. Existing small-island assets are reused. Placement
  uses uneven analytic deposits, native surface normals and beach height limits;
  the main eastern boarding area remains outside this scatter.
- Fifteen older coastal tree render meshes are replaced with three detailed foliage
  variants from the smaller island at the original roots, yaw and approximate heights.
  The original trunk collision is retained on hidden original render components.
- Four small plants occupy actual supporting home cliff ledges. Twelve varied large
  limestone boulders are seated into the seabed around the outer cliff feet; the
  northern lagoon entrance is omitted from their placement arc.
- Both islands retain broad, flowing reflected cliff light at strength 0.24, reduced
  from 0.38. Existing soft height, distance and orientation fades remain.

The production map was saved and reopened with 655 actors. The full scene comparison
allows only one water binding, the declared light material slots, fifteen old tree
render flags and thirty new scenery actors. Existing gameplay transforms, controls,
aircraft, jetty and terrain geometry remain unchanged. New coastal rocks have collision;
small decorative planting and stones do not. No runtime C++ or Blueprint code changed.

## Verification and recovery

Sources, native root queries, shader plans, graph and asset hashes are beside this file.
The original map is retained locally as `JourneyBeforeArt.umap.rollback`.
Material compilation first caught an unconnected new cubemap input after a copied
input array was reassigned. Reconnecting both new inputs fixed it; final compilation
was clean. The initial reopen comparison found regenerated editor Billboard component
suffixes; these editor-only identities are normalized, while render/collision data
remains compared exactly. Save/reopen then passed.

Native before/after views cover home water, beach, aerial, coast and coastal trees,
plus the smaller lagoon, arch and beach. The first package wrapper attempt used old
Windows PowerShell and failed before launching UAT. The replacement uses PowerShell7.
The replacement build `both-islands-beauty-2` completed with native exit 0 and full
source/cook/staged/archive checks passing. All 593 directly referenced art assets
were present in the cook. Both launchers now select
`D:/SeaplaneVR-Builds/both-islands-beauty-2/archive/Windows`.

The first packaged capture attempt had an unparenthesized PowerShell concatenation
that split the EXEC filename. It produced no requested views; its owned offscreen
process was stopped and the exit -1 retained. The corrected second run completed
normally with exit 0, eight scenery views and sixty consecutive motion frames.
All eight delivered views and motion samples 0, 30 and 59 were visually inspected.
`visual-review.json` records the observations and limitations; the two-second MP4
retains the complete sample. This was scenery review, not flight or performance testing.

The home water shows stronger teal depth, local cliff reflections and visible shallow
stones. Beach detail breaks up bare sand in uneven patches. The replacement coastal
trees have articulated trunks and more detailed foliage. The smaller island retains
its layered cliffs, enclosed beach and arch; the lower cliff caustic band is quieter.
The broad outer home cliffs and canopy still need the work described below.

The saved map SHA256 is
`4ebe0151dc58c49c77856a372aed51c31e520326af7403697beb574ce5134dc1`;
the verified package receipt SHA256 is
`c4c58ce3cfb6c5443d1c93d1044d3eaaf53080cd906072141e3b4d5bc6d1aee1`.
The eight new asset hashes are in `saved-manifest.json`. All nineteen unrelated
dirty files retain their original hashes, including restored generated build logs.
The temporary Unreal dispatcher is restored and no native process remains active.

## Remaining visual work

This is a substantial home refresh, not final user acceptance of AAA quality. The
larger island's broad rounded outer cliffs still need more convincing fracture scale
and silhouette variety; its canopy can read as an even carpet from high aerial views.
The home reflection is an authored static-scene approximation and should be rebaked
after future scenery changes. Root traces locate support but do not replace visual
checks for all tiny plant/rock intersections. Continue with native visual comparisons
and these art gaps, not flight testing or the deferred route-model queue.
