#include "Flight/SeaplaneAircraftBodyComponent.h"

void USeaplaneAircraftBodyComponent::OnDestroyPhysicsState()
{
    check(IsInGameThread());
    BeforePhysicsStateDestroy.Broadcast();
    Super::OnDestroyPhysicsState();
}
