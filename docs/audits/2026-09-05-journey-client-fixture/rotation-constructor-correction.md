# Python rotation constructor correction

Source-only correction; no editor or runtime acceptance is asserted here.

The installed UE 5.8.2 bindings construct `unreal.Rotator` through the native
make function. `CoreUObject/Public/UObject/NoExportTypes.h:831` names
`KismetMathLibrary.MakeRotator`; `Engine/Classes/Kismet/KismetMathLibrary.h:2253`
declares that function's arguments as **Roll, Pitch, Yaw**. The dispatch is in
`PythonScriptPlugin/Private/PyWrapperStruct.cpp:360`. Our profile arrays are
**pitch, yaw, roll**. Positional construction therefore authored `[0,90,0]` as
pitch 90, yaw 0, roll 0. Root's native fixture and production PlayerStart
readbacks independently demonstrated this defect.

Authoring now names all three arguments. Verification derives the quaternion
from the installed `FRotator::Quaternion` formula in `UnrealMath.cpp`, and reads
the actual native quaternion and transformed X/Y/Z basis vectors. It never
reuses the authoring constructor to calculate its expected result. A preflight
checks each cardinal rotation and one mixed rotation before mutation. Eight
host controls include the observed yaw-to-pitch error and independent bad-axis
and nonunit/nonfinite cases.

Prior fixture pose PASS claims that reused the positional constructor are
invalid for the aircraft and PlayerStart world orientations. Local all-zero
anchors/supports and independently established asset geometry, named collision
profiles and saved-package hashes are not automatically invalidated. Prior
capsule-clearance calculations assumed a level aircraft and require new native
queries after correction. No earlier receipt is rewritten or promoted.

The retained fixture and the diagnostic saved production candidate require
an exact-byte, in-place migration: recognize the archived bad maps; verify the
complete existing scene with only the independently proved wrong world
rotations admitted as explicit preconditions; change the two existing actors'
rotations only; run strict semantic/basis checks and the full scene checks;
save/reload and repeat from a fresh process. Do not regenerate either map or
change geometry, input, data defaults or light state. The subsequently measured
fixture-only spawn margin is the explicit placement exception described below.
The existing fixture light used a nonzero positional constructor too; its
observed state is preserved by that migration. Future creation uses explicit
light angles. Physical spawn/contact and ClientBoarding remain separate tests.

Subsequent native probe2 measured the fixture capsule at Z208 touching the deck
with initial penetration, and Z210 producing a downward support hit after
1.999992cm with normal `(0,0,1)` and no blocking object overlap. Its exact receipt
is bound by `journey_spawn_clearance.py`. Root authorized that additional2cm
fixture-only runtime margin. The frozen Blender near-approach point remains208;
the derived profile records the source location plus the runtime offset.
This advances the stable authored identity to v2. It does not prove client spawn
or permit changing the production beach height without its own query.

New evidence must include the independent rotation contract and actual basis
readbacks; the old shared-constructor PASS cannot substitute.
