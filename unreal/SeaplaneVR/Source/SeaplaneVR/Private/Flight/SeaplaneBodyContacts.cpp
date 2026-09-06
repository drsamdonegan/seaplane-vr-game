#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Engine/EngineTypes.h"

bool USeaplaneAircraftBodyComponent::BeginContactCapture(int32 Capacity)
{
    check(IsInGameThread());
    if (bCapturingContacts||Capacity<1||Capacity>4096||!IsRegistered()
        ||!IsSimulatingPhysics()||!BodyInstance.IsValidBodyInstance()) return false;
    ContactSamples.Reset();ContactSamples.Reserve(Capacity);ContactCapacity=Capacity;
    bNotifyBeforeCapture=BodyInstance.bNotifyRigidBodyCollision;
    bContactOverflow=false;bCapturingContacts=true;
    OnComponentHit.AddUniqueDynamic(this,&USeaplaneAircraftBodyComponent::RecordContact);
    SetNotifyRigidBodyCollision(true);
    return true;
}

void USeaplaneAircraftBodyComponent::EndContactCapture()
{
    check(IsInGameThread());
    if (!bCapturingContacts) return;
    OnComponentHit.RemoveDynamic(this,&USeaplaneAircraftBodyComponent::RecordContact);
    bCapturingContacts=false;
    SetNotifyRigidBodyCollision(bNotifyBeforeCapture);
}

void USeaplaneAircraftBodyComponent::RecordContact(UPrimitiveComponent* Component,AActor*,
    UPrimitiveComponent* OtherComponent,FVector NormalImpulse,const FHitResult& Hit)
{
    check(IsInGameThread());
    if (!bCapturingContacts||Component!=this) return;
    if (ContactSamples.Num()>=ContactCapacity) {bContactOverflow=true;return;}
    // Storage was reserved before observation. No string creation or body writes
    // occur in this game-thread notification; other actors remain weak references.
    FRawContact& Record=ContactSamples.AddDefaulted_GetRef();
    Record.Frame=GFrameCounter;Record.Point=Hit.ImpactPoint;Record.Normal=Hit.ImpactNormal;
    Record.Impulse=NormalImpulse;Record.Other=OtherComponent;
    Record.OtherId=IsValid(OtherComponent)?OtherComponent->GetUniqueID():0;
}

FSeaplaneContactCapture USeaplaneAircraftBodyComponent::GetContactCapture() const
{
    check(IsInGameThread());
    FSeaplaneContactCapture Result;Result.bActive=bCapturingContacts;Result.bOverflow=bContactOverflow;
    Result.Records.Reserve(ContactSamples.Num());
    for (const FRawContact& Raw:ContactSamples)
    {
        auto& Record=Result.Records.AddDefaulted_GetRef();Record.EngineFrame=Raw.Frame;
        Record.PointCm=Raw.Point;Record.Normal=Raw.Normal;Record.NormalImpulseKgCmS=Raw.Impulse;
        Record.OtherComponentId=Raw.OtherId;
        if (const auto* Other=Raw.Other.Get()) Record.OtherComponentPath=Other->GetPathName();
    }
    return Result;
}
