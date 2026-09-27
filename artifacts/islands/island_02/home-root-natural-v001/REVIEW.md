# H213 — naturally seated home tree bases

The larger island's scanned trees had pale angular soil platforms around their
feet. They were part of the bark meshes, which made the woodland look planted on
separate pedestals. This pass fits those low root regions into the actual terrain.

Fresh native inspection exported 21 tree groups, 3,785 instance poses and nine
supporting terrain meshes. Blender evaluated each scanned-soil footprint against
that terrain, using the existing smooth root width/depth controls. 3,611 trees
fit within the existing displacement bounds; 174 difficult supports remain at
their original zero settings. The final proposal includes 122 narrower fits.

HomeRootContacts01.blend was saved and reopened. Seven evaluated source checks
agree with the native shader formula to 0.000000060 m in position and 0.000000304
in normal-vector components. Geometry at and above local 65 cm remains exact.
Source fitting samples vertices, triangle centres and edge midpoints in the two
scanned-soil UV charts; it is not a continuous-surface proof of every footprint.

Unreal applies those saved parameters to the existing tree instances. Only custom
root data changes across the full 677-actor scene. All tree transforms, crown
geometry, materials, distant levels, collision and other scenery remain exact.
The map was explicitly saved/reopened; original mesh/material packages retain
their hashes. No new runtime material or mesh asset is introduced.

Twelve current native images were inspected, including close roots, beach trees,
the wider glade, lagoon and both island aerials. The reviewed foreground platforms
are gone. Pale bases remain deeper in the woods among the unresolved instances.
The initial beach image caught incomplete rock texture streaming; the persisted
view shows the full rock texture again. This is a bounded visual improvement,
not whole-environment AAA approval.

Six actual packaged scenery images have now been inspected. The root improvements
are visible in the built game. Both island aerials and the compact beach retain
their established appearance. Delivery.json records the selected build.

No flight tests or aircraft inputs. The current direction remains environment
quality on both islands. NEXT-ART.md carries the remaining priority.
