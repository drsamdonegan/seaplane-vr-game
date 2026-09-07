#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"

#include "SeaplaneAuditLibrary.generated.h"

class UMaterialInterface;
class UPrimitiveComponent;
class ACharacter;
class ASeaplaneGangway;

USTRUCT(BlueprintType)
struct FSeaplaneDockLandingAudit
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly,Category="Audit") bool bValid=false;
    UPROPERTY(BlueprintReadOnly,Category="Audit") FString Reason;
    UPROPERTY(BlueprintReadOnly,Category="Audit") FTransform FloorWorld;
    UPROPERTY(BlueprintReadOnly,Category="Audit") FTransform CapsuleWorld;
    UPROPERTY(BlueprintReadOnly,Category="Audit") FTransform OriginRelative;
    UPROPERTY(BlueprintReadOnly,Category="Audit") TObjectPtr<UPrimitiveComponent> Support;
};

/** Editor/test bridge for native renderer facts that Unreal Python does not expose. */
UCLASS()
class SEAPLANEVRTESTS_API USeaplaneAuditLibrary final : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    /** Mirrors UPrimitiveComponent::GetUsedMaterials without debug-only materials or nulls. */
    UFUNCTION(BlueprintPure, Category = "SeaplaneVR|Audit")
    static TArray<UMaterialInterface*> GetPrimitiveUsedMaterials(
        const UPrimitiveComponent* Component);

    /** Returns the virtual roots currently mounted by FPackageName, without trailing slashes. */
    UFUNCTION(BlueprintPure, Category = "SeaplaneVR|Audit")
    static TArray<FString> GetMountedContentRoots();

    /** Read-only live-world bridge to the exact runtime dock floor/body/head queries. */
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FSeaplaneDockLandingAudit ResolveDockLanding(const ACharacter* Character,
        const ASeaplaneGangway* Gangway,bool bRight,const FTransform& HeadInTracking,
        const FQuat& FootBasis,double TrackingFloorZ);
};
