# Initial unpossessed movement snapshot

The native Explorer now calls `SetDefaultMovementMode` once in BeginPlay, before its
initial `Suspend`, only when it has no controller and MovementMode is `MOVE_None`.
Ordinary spawn into a begun world invokes BeginPlay before possession/Character
Restart; previously `SaveFootState` could record that uninitialized None and later
restore it after the player successfully confirmed resume.

This uses the same installed UE5.8 method as `ACharacter::Restart`
(`Character.cpp:1375–1388`). `CharacterMovementComponent.cpp:1319–1337` performs the
native default mode/floor/base initialization, including Falling when a walking base
is unavailable. It does not force supported Walking. The initial fade, suspension,
released-input/stability confirmation and native grounded boarding guard remain.

`SaveFootState`, `RestoreFootMovement`, later focus loss, seated transitions, movement
ticks and all input/ownership guards are unchanged. Already initialized movement and
possessed characters bypass this one-time initialization. No controller-free movement
physics flag is enabled. The log reports the actual chosen initial mode.

The source change follows R diagnosis `d56c8d56`; the failed cycle3 did not separately
measure the ground/context predicates, so it is not retroactively labeled a measured
None-mode failure. R's retained test instrumentation will report those predicates in
a later pass. Build/client execution remains pending, and the current 3/3 campaign
stays parked. No fourth client run or gate promotion is part of this change.
