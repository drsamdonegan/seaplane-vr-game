#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "UObject/UnrealType.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneMooringBindingTest,"SeaplaneVR.Journey.MooringBinding",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSeaplaneMooringBindingTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(false).ShouldSimulatePhysics(false).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::EditorPreview,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!TestNotNull(TEXT("Transient binding world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::EditorPreview).SetCurrentWorld(World);
    auto* Aircraft=World->SpawnActor<ASeaplaneJourneyAircraft>();
    if (!TestNotNull(TEXT("Aircraft"),Aircraft))
    { GEngine->DestroyWorldContext(World); World->DestroyWorld(false); return false; }
    auto MakePart=[&](const TCHAR* Name,bool bTagged)
    {
        auto* C=NewObject<UStaticMeshComponent>(Aircraft,FName(Name));
        C->SetMobility(EComponentMobility::Movable);
        C->SetupAttachment(Aircraft->PhysicsBody); C->BodyInstance.bAutoWeld=false;
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        if (bTagged) C->ComponentTags.Add(FName(TEXT("seaplane-part:Hull")));
        Aircraft->AddInstanceComponent(C); C->RegisterComponent();
        return C;
    };
    TestNull(TEXT("No implicit root or arbitrary component fallback"),Aircraft->ResolveMooringSocketSource());
    auto* Hull=MakePart(TEXT("Hull"),false);
    TestNull(TEXT("Matching name without canonical tag refused"),Aircraft->ResolveMooringSocketSource());
    Hull->ComponentTags.Add(FName(TEXT("seaplane-part:Hull")));
    TestTrue(TEXT("Current owned named tagged Hull resolves"),Aircraft->ResolveMooringSocketSource()==Hull);
    auto* Duplicate=MakePart(TEXT("OtherHull"),true);
    TestNull(TEXT("Duplicate canonical tag refused"),Aircraft->ResolveMooringSocketSource());
    Duplicate->DestroyComponent();
    Hull->UnregisterComponent();
    TestNull(TEXT("Unregistered component refused"),Aircraft->ResolveMooringSocketSource());
    Hull->RegisterComponent();
    Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    TestNull(TEXT("Physical/query Hull cannot supply visual binding"),Aircraft->ResolveMooringSocketSource());
    Hull->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Hull->BodyInstance.bAutoWeld=true;
    TestNull(TEXT("Auto-welded source refused"),Aircraft->ResolveMooringSocketSource());
    Hull->BodyInstance.bAutoWeld=false;
    Hull->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
    TestNull(TEXT("Wrong physics parent refused"),Aircraft->ResolveMooringSocketSource());
    Hull->AttachToComponent(Aircraft->PhysicsBody,FAttachmentTransformRules::KeepRelativeTransform);
    Aircraft->MooringSocketSource=Hull; // Simulate the obsolete serialized pointer.
    Hull->Rename(TEXT("OldHull"),Aircraft,REN_DontCreateRedirectors | REN_NonTransactional);
    TestNull(TEXT("Tag cannot replace required canonical component name"),Aircraft->ResolveMooringSocketSource());
    Hull->DestroyComponent();
    auto* Replacement=MakePart(TEXT("Hull"),true);
    TestTrue(TEXT("Reconstructed Hull resolves without rewriting old pointer"),
        Aircraft->ResolveMooringSocketSource()==Replacement && Aircraft->MooringSocketSource!=Replacement);
    const auto* Legacy=FindFProperty<FObjectPropertyBase>(ASeaplaneJourneyAircraft::StaticClass(),TEXT("MooringSocketSource"));
    TestTrue(TEXT("Legacy instance pointer cannot be serialized again"),Legacy && Legacy->HasAnyPropertyFlags(CPF_Transient));
    Aircraft->Destroy();
    GEngine->DestroyWorldContext(World); World->DestroyWorld(false);
    return !HasAnyErrors();
}
#endif
