# Lagoon sunlight and cliff shelter

AAA96 advances AAA04/07 from the delivered AAA95 world. Previous goal turn was
PROGRESS (reflected cliff caustics delivered). This is a saved, freshly reviewed
material revision retained for integration, not a delivered playable revision.

The compact reference6 has dark sheltered water against a bright pale beach.
Inspection found the accepted water's Custom24 adds volume illumination before
the three retained reflection layers without cliff sun visibility. This is a new
causal study, distinct from the rejected substrate absorption and broad tint trials.

Native editor3580 measured16384 complex collision traces against the actual main
terrain actor, from water+2cm toward the authored sun for2km. The128square grid
covers localX[-120,120]m/Y[45,275]m.4050samples see the sun; the grid includes land,
so that fraction is NOT the fraction of lagoon water in sunlight. Raw rows retain
hit actor and distance. The sun-to-light vector is[-.4731467893,.4731467893,.7431448255].
make-field.py encodes this numeric visibility field with one separable[1,2,1]/4
reconstruction filter. This texture is computed data, not an edited/reference image.

LagoonSunlight01 duplicates the accepted LagoonSurface01/MI02 water. One custom node
modulates the Custom24 volume emissive before Custom27's original reflections.
At full cliff occlusion28%remains as ambient illumination. The existing basin/foam
mask and a smooth field-edge fade preserve original behavior outside the basin.
All previous graph nodes are exact except the declared Custom27 E-input link;
all outputs/settings/parameters remain exact. Saved graph29987bfe, material1eb60a6c,
instancee6cd8d03, data texturefbfd46a1. Compile has no errors;4252pixel/190vertex
instructions and16samplers. This reaches the SM5 sampler limit; do not add textures
casually. Static authored sun only; rebuild the field if sun or cliffs change.
Foliage, small props and dynamic shadow casters are not included in this field.

Matched actual native waterline/aerial/shore comparisons show deeper sheltered
water, clearest at the jetty and overhead. Sunlit turquoise and rippling reflections
remain. This does not solve NI-V56-BED-01 or the full environment composition.
Fresh editor11848 verified all saved bytes/graph and reproduced the shore image
after shader completion. The full625actor world was restored after each editor.
Production map77a4e8cf, BuiltData148e438f and both reflected-caustics-1 launchers
remain unchanged. Accepted cliffs,1757plants,15rocks and18.5m jetty remain intact.

ABAB shore comparison600frames each:GPU9.56415/9.59425/9.32915/9.26590ms,
paired+0.03010/-0.06325ms. This narrow comparison shows no consistent increment;
not a headset90Hz pass. Raw frame hitches remain in the CSVs.
First motion path began inside the cliff: actual000/020 images retained and the
camera path rejected. No terrain edit was made to hide it. Corrected motion uses
the prior in-basin path[-16,143,1.4] to[14,193,1.4], aim[0,238,4.5].37frames captured,
actual000/018/036 inspected. No exhaustive temporal or played-route claim.

## Resume integration

Use this folder's launch-owned.ps1 with a unique aaa96-lagoon-sunlight-N owner.
Only serial official Unreal MCP NewIslandTools.operate calls:
ART_ROCK_PATCH_LAGOON_SUNLIGHT1_OPEN -> VERIFY_ASSETS -> SELECT_CANDIDATE -> VIEW_*.
OPEN inspects the exact saved AAA95 world and waits for current water/cliff shaders.
VERIFY_ASSETS explicitly finishes candidate shaders before review.
CLOSE restores the original material, reloads the canonical map, compares the whole
world, restores the camera, and closes the editor. No promotion operation exists yet.
Do not repeat SAMPLE/PREPARE/make-field: their receipts and saved assets exist.

Next add a guarded in-place promotion (never SaveAs), with a rollback of map77a4e8cf,
declaring only GEN_Sea slot0->MI_LagoonSunlight01. Save/reload, serialize the complete
world and fresh-open proof, then deliver a current package through the established
AAA95 helpers adapted into a new delivery folder. Include all three new assets and
the existing cliff-caustic materials/atlas in cooked dependency checks. Review
packaged shore/waterline/aerial/home and moving waterline, verify source/cook/archive,
startup and preservation, then select that archive in both launchers. Keep the
reflected-caustics-1 archive until replacement verification succeeds.

Broader next art work remains the cohesive beach/shallows/light composition,
canopy variation, entrance contrast and final played/stereo/visual acceptance.
Keep the full NI-AAA objective active. No C++/Blueprint changes or fabricated tests.
