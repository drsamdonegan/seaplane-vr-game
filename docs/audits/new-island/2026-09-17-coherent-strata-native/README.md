# Coherent limestone strata —42 diagnosis and43 native review

**Tree replacement is complete:589 bulky originals replaced,233 improved trees retained,
822 plants total. Source43 is a technically validated working basis; the limestone art
remains unfinished and is not promoted into the production map.**

Source42 introduced coherent layering across the two cliff sections using deterministic
shared-edge refinement. An earlier BMesh attempt produced43 edges with four incident
faces and was rejected. The conforming replacement preserves every old vertex and
interpolates reference attributes and UVs. Two interior-cap diagonal flips fix narrow
ears without moving boundary positions. All source normal tolerances remain unchanged;
recorded cyclic corner/UV rotations resolve floating-point basis errors.

Saved42 passed topology but failed five tree-root support checks and1448 finite
intersection pairs. Most crossings were within the wall's lower/side transition regions;
four involved the internal cap. It was never imported. A read-only diagnosis found that
narrowing the field to upperY209m and Z9–34m, with cap collar Z5–35m, removed those
screened failures. Saved43 implements this correction; all822 plants and roots pass.

Source43 contains278616/206437vertices and219714/405106triangles. Only109859/202555
vertices are used by faces; the remainder are preserved historical bookkeeping.
Both closed sections have matching6333-face caps and a605-edge common boundary.
UV provenance, exterior preservation, saved geometric normals and centimetre precision
pass. The intersection test checks finite nonadjacent crossings after exclusions; zero
tested pairs in43 is not a comprehensive global nonintersection proof.

Serial Unreal MCP imported both meshes and verified triangle correspondence. The399921
explicit flat faces have1199763matching native corners; maximum normal difference is
0.381968degrees under the1degree guard. All207 first-hit contact probes pass, maximum
error0.001700cm. Seven route sweeps are clear and16static jetty contacts pass. The home
island's529actors/1697packages and improved822plant scene remain intact. This editor
check does not establish dynamic water/jetty movement, played arrival, VR or performance.

## Visual decision

Seventeen actual images were viewed: three42clay, three43clay, one matching38source
comparison and ten matched Unreal before/after views. Original reference2 and compact
reference6 were reopened. The new centre layering reduces the incompatible cliff
treatments, but its serrated edges, flat triangle pattern and dark continuous grooves
are obvious up close. The narrower safe support leaves a rectangular treated patch
visible from the lagoon. Neither the material nor imported-normal fidelity hides this.

Retain43 as a source for further refinement; restore the accepted production scene and
archive/remove the six unbound trial packages. The manifest and raw receipts record the
completed restoration, exact package hashes and final engine ownership. No startup retry,
launcher switch, played flight, motion/performance or fullAAA approval is implied.

Before, actual Unreal context:

![Before context](before-context-native.png)

Trial43, same view:

![After context](after-context-native.png)

Trial43 close detail, showing the unresolved facets and serrated grooves:

![Close detail](after-focus-native.png)

## Next action

Begin with43 and these actual views. First distinguish shading facets from actual
silhouette defects with a controlled split-normal comparison, retaining intentional
bedding/fracture creases and explicit source/native normal checks. Repair serrated
geometry with controlled local topology or a proved valid surface parameterization.
Do not reuse41's folded projections or42's failing support. Soften and break continuous
slots and integrate an organic transition inside the validated43domain. Recheck changed
geometry/roots and matched real-material views before propagation. Water/shore, beach/
jetty detail, integrated light, motion/performance and verified playable delivery remain.

Source SHA25643: `b62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812`.
Rejected42: `fa7f06228d6cfda0e04f959e32af12e98f575049fb323b555e1a18fd6913548c`.
`manifest.json` lists source/image hashes, protected files and native evidence.
`raw.zip` preserves the original MCP requests/results, diagnostics and review tooling.
