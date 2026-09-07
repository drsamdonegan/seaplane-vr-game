#include "Audit/SeaplaneAuditLibrary.h"

#include "Components/MaterialBillboardComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "Journey/RecoveryWorldSubsystem.h"
#include "Journey/SeaplaneGangway.h"
#include "GameFramework/Character.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#endif

TArray<UMaterialInterface*> USeaplaneAuditLibrary::GetPrimitiveUsedMaterials(
    const UPrimitiveComponent* Component)
{
    TArray<UMaterialInterface*> Materials;
    if (Component != nullptr)
    {
        Component->GetUsedMaterials(Materials, false);
        Materials.RemoveAll([](const UMaterialInterface* Material)
        {
            return Material == nullptr;
        });
    }
    return Materials;
}

TArray<FString> USeaplaneAuditLibrary::GetMountedContentRoots()
{
    TArray<FString> Roots;
    FPackageName::QueryRootContentPaths(
        Roots,
        true,
        false,
        true);
    return Roots;
}

FSeaplaneDockLandingAudit USeaplaneAuditLibrary::ResolveDockLanding(const ACharacter* Character,
    const ASeaplaneGangway* Gangway,bool bRight,const FTransform& HeadInTracking,
    const FQuat& FootBasis,double TrackingFloorZ)
{
    FSeaplaneDockLandingAudit Result;
    if(!IsValid(Character)||!IsValid(Gangway)||Character->GetWorld()!=Gangway->GetWorld())
    { Result.Reason=TEXT("Character and gangway must share the live world");return Result; }
    const FSeaplaneDockAccess Access=Gangway->GetDockAccess();
    if(!Access.bValid){Result.Reason=Access.Reason;return Result;}
    Result.FloorWorld=bRight?Access.ExitRightFloorWorld:Access.ExitLeftFloorWorld;
    Result.Support=Access.Support;
    Result.bValid=URecoveryWorldSubsystem::ResolveDock(Character,Access.Support,Result.FloorWorld,
        HeadInTracking,FootBasis,TrackingFloorZ,Result.CapsuleWorld,Result.OriginRelative,Result.Reason);
    return Result;
}

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneAuditUsedMaterialsBridgeTest,
    "SeaplaneVR.Audit.UsedMaterialsBridge",
    EAutomationTestFlags_ApplicationContextMask
        | EAutomationTestFlags::ProductFilter)

bool FSeaplaneAuditUsedMaterialsBridgeTest::RunTest(const FString& Parameters)
{
    UMaterialBillboardComponent* Billboard = NewObject<UMaterialBillboardComponent>();
    UMaterialInterface* Surface = UMaterial::GetDefaultMaterial(MD_Surface);
    TestNotNull(TEXT("default surface material exists"), Surface);
    Billboard->AddElement(Surface, nullptr, false, 32.0f, 32.0f, nullptr);

    TestEqual(TEXT("billboard exposes no indexed material slots"), Billboard->GetNumMaterials(), 0);
    const TArray<UMaterialInterface*> Used =
        USeaplaneAuditLibrary::GetPrimitiveUsedMaterials(Billboard);
    TestEqual(TEXT("native bridge finds the billboard material"), Used.Num(), 1);
    if (Used.Num() == 1)
    {
        TestEqual(TEXT("native bridge preserves the material identity"), Used[0], Surface);
    }
    TestTrue(TEXT("null component yields an empty list"),
        USeaplaneAuditLibrary::GetPrimitiveUsedMaterials(nullptr).IsEmpty());
    TestTrue(TEXT("mounted roots include /Game"),
        USeaplaneAuditLibrary::GetMountedContentRoots().Contains(TEXT("/Game")));
    return true;
}
#endif
