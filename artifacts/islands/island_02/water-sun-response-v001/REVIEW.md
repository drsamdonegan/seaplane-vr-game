# AAA157: missing direct sun response confirmed; first trial rejected

The current playable water and flowing cliff caustics remain unchanged. A native
sun-facing inspection confirms that the local specular mask suppresses the direct
sun highlight as well as the environment reflection. WaterSun01 restores a highlight,
but its smooth white patch does not meet the reference's scattered-glint appearance.
It is rejected, saved unassigned for diagnosis, and must not be promoted.

## Evidence and scope

Native editor24944 inspected the exact current625world and water graph76563a07.
The sun is48degrees above the horizon, toward world135degrees, intensity10,
temperature5800K, specular scale1, translucent lighting enabled. A ray from the
geometric mirror point toward the sun does not hit the main terrain. The ray/atlas
scope excludes foliage and small props; it is not a complete dynamic-shadow proof.

Installed UE5.8 shader source confirms that this forward-translucent path includes
direct specular. Its Schlick Fresnel suppresses the grazing term when F0 is zero.
Custom26/29 set the local specular input to zero, while27/30 add environment
reflection through emissive. The three original native diagnostic views show no
direct glint at the expected reflection point. Read inspection.json and
engine-lighting-path.json for live values and the source evidence.

The one candidate copies the current parent and instance. Only Custom27 gains a
GGX daylight term and one input from the existing sun-visibility texture. It uses
the actual sun direction and engine temperature conversion, existing normals,
roughness and mask; finite source size and pixel-normal variance broaden the lobe.
This is a static authored-daylight approximation, not a general dynamic-light
solution. All other recorded graph fields/settings, instance parameters and all11
explicit texture bindings match. Reflection filtering, depth, opacity, displacement,
home/exterior and cliff materials are unchanged.

Two authoring API errors occurred before saving: CustomInput keyword construction,
then an overbroad texture-node filter including TextureCoordinate. Both failure
records/scripts are retained. The interrupted graph was inspected before resuming.
The final material compiled with zero errors:5145pixel instructions,190vertex,
16samplers (parent5085pixel/190vertex/16samplers). These are compile statistics,
not measured GPU cost. Signature8741becb. Two candidate packages saved explicitly.

Eight original1280x900 images were opened: three production diagnostic views,
four candidate views, and the restored production float view. In both sun-facing
candidate views the lobe is too smooth and saturated. Off-axis and normal float
views retain their broad reflected forms and cliff caustics. Different times mean
wave/light phases differ; no pixel-difference, movement or performance claim.
Because the still fails art review, no motion/cost/fresh/package campaign followed.

## Restore and next action

The canonical625world was reloaded and verified, original camera/game view restored,
and editor24944 quit normally. Map4de01fee/BuiltData148e438f,24production packages,
19unrelated files,31external files,2launchers and all51current archive payload files
remain exact. No gameplay, source geometry, production lighting or launcher changes.
Current playable remains new-island-reflection-filter-1; AAA155/156 delivery and
sampled-motion evidence remain authoritative. Raw evidence is hash-archived.

The next useful step is a bounded read-only inspection of the actual wave-normal
chain, spatial/mip scale and the lobe's filtering. Determine whether smoothness comes
from that signal or the added lobe before proposing another candidate. Do not simply
retune highlight intensity/roughness or broaden this into a palette sweep. Preserve
all existing closed foam/bedrock/fairing/scatter caps. Full NI-AAA remains ACTIVE;
user visual approval, played route/berth/escape and stereo performance remain open.
