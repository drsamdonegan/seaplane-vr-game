# Continuous arch-foot material blend: retained coarse candidate

JunctionBlend02 removes the conspicuous saw-tooth rock/seabed boundary in the rebuilt
right arch foot. The down view now reads as a rounded rock transition into the
underwater bed; the close waterline view also loses the projecting bright triangles.
Six final native images were opened: unchanged Boundary and Blend01 at inside/down,
then Blend02 at both poses. Keep this as a useful local prototype, **not a production
or whole-island acceptance**. The shallow fade is narrow and needs a moving review
on the full surface before final art acceptance.

## What changed

Serial MCP inspected the current625world, four material parents and resolved material
parameters before authoring. Rock has world-space normals and no vertex-colour
consumer; the seabed has tangent-space normals and uses vertex alpha. Its graph is
world-mapped for this local appearance, so nearest-face semantic material assignment
in the coarse patch is a substantial contributor to the old jagged edge. The prior
candidate still lacks copied vertex colours; full-source integration must preserve
and transfer attributes instead of claiming colour/UV/normal parity from this study.

A copy of the existing rock graph receives175 copied seabed expressions. All copied
input links and resolved source channels were checked. All61 explicit texture fields
and resolved scalar/vector/texture parameters were retained. The final six outputs
(base colour, world-normal blend, roughness, specular, emissive, ambient occlusion)
use one shared spatial sediment weight, with separate original-rock/original-bed
fallback instances. Position, depth and slope drive the local blend rather than
individual face IDs. Original water and caustic animation are unchanged.

The first combined shader exceeded the SM5 sixteen-sampler limit. Inspection showed
standard samples already used shared samplers. Existing custom limestone samples
were changed to the installed engine's shared wrap sampler; the caustic atlas and
clamped water-distance sample remain unchanged. This compiles with zero errors.
Sharing can change filtering/mip behaviour, so neither the copied graph nor the
zero-influence branch proves dry pixel identity. Dry limestone detail remains
recognizable in reviewed views; final integration should confine this extra shader
to the submerged working area and leave the accepted dry material binding intact.

Blend01 reaches full influence at80cm below water; a midpoint check found two partly
covered semantic boundaries. Blend02 initially used50cm, then endpoint inspection
found the shallowest rock/bed vertex at33.4239cm. Before its visual review, the full
influence endpoint was corrected to30cm; dry cutoff remains25cm. The intermediate
50cm graph and three package bytes are retained as rollback evidence. All65 vertices
of66 internal semantic edges now lie in the convex full-influence box, so their
straight segments share the same material weight.59 of those edges are rock/bed;
the other7 already share the seabed instance. This is not an external-seam or
full-resolution topology proof. See mask-analysis02.json and blend-weight02.hlsl.

## Evidence and limits

Three warmups precede each final image. All24 native positions, rotations and90deg
FOVs verified at2038x788. The geometry is exactly the retained coarse Boundary01;
water/caustic phase is not locked. The crop omits distant terrain while reflections
retain the full-world bake; rectangular reflection artifacts are outside this local
comparison's claim. No full-source authoring, UV/colour transfer, dense joins, LOD,
collision, bathymetry or package change happened this turn.

Candidate01 was graph/texture/package-verified in a fresh second editor. Candidate02
was saved and its graph/package signature checked before selection in that same
session; a separate fresh candidate02 reopen remains unrun. Both variants and their
instances are saved UNASSIGNED (six packages); final Blend02 signature e769e472.

Retained failures: original sampler compile error; a setter returned false for an
already-identical scalar, so setters now use actual resolved-value readback rather
than boolean-change assertions; optional get_material_stats is absent in this engine
Python API. No instruction-count or runtime GPU/performance claim was obtained.
Both native sessions restore/reload the complete625world and exit normally. The
client reports session-termination warnings after calls/QUIT; process absence and
clean engine logs verify closure. preservation.json checks H160 map/BuiltData/master,
24productionpackages, prior7study assets, inspected material packages,19unrelated/
31external files,2selectors and all51current archive payload files. No cook or new
playable selection. H160/new-island-water-facet-1 remains production.

## Next action

Construct a versioned full-resolution right-foot derivative through Blender MCP,
using the retained patch only as a shape target. Inspect dense wall/bed boundaries;
do not splice a decimated crop into the master. Preserve dry geometry, whole faces
of the22.6m corridor, outside faces, existing UVs/colours and normals; transfer new
attributes continuously. Keep the extra combined shader on a local submerged region
with a transition collar that reaches its unchanged-material fallbacks. Verify joins,
orientation/intersections and source/native equivalence before assigning a full
terrain candidate. Review down/inside and a short moving arch passage; watch the
25-to30cm shallow band and seams outside the coarse patch. Measure actual native
incremental GPU cost before promotion; the combined graph adds175expressions.
Then regenerate affected bathymetry/LODs/collision and qualify current delivery.
Do not repeat the closed broad fairing/foam/cover-rock studies. Beach-bank work,
user final art approval, played arrival/taxi/berth/escape and stereo remain open.
