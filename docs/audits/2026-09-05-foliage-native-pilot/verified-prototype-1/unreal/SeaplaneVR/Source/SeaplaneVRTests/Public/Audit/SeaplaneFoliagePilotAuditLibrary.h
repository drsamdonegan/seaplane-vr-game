#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "SeaplaneFoliagePilotAuditLibrary.generated.h"

class UStaticMesh;

// Dedicated read-only collector; existing107 navigation import proof is unchanged.
UCLASS()
class SEAPLANEVRTESTS_API USeaplaneFoliagePilotAuditLibrary final : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    // Exactly broadleaf_a_00 original LOD0 or FoliageRuntime_V1 clone LOD0..3.
    // Writes fresh corner and per-triangle material evidence below Saved/FoliagePilot.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportFoliagePilotMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);
};
