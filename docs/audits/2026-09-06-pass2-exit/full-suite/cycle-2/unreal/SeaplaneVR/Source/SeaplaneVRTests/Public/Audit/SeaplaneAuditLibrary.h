#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"

#include "SeaplaneAuditLibrary.generated.h"

class UMaterialInterface;
class UPrimitiveComponent;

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
};
