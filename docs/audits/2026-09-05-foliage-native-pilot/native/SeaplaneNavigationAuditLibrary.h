#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "SeaplaneNavigationAuditLibrary.generated.h"

class UStaticMesh;

// Native facts unavailable from Python: imported corner colors and actual render
// buffer colors/UVs. No asset, material, collision, or actor mutation.
UCLASS()
class SEAPLANEVRTESTS_API USeaplaneNavigationAuditLibrary final : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    // Writes one fresh binary record under Saved/NavigationImport/<RunId> and
    // returns JSON facts. Restricted to the separate NavRuntime_V1 destination.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportNavigationMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);

    // Read-only pilot: exactly broadleaf_a_00 original or FoliageRuntime_V1 clone.
    // Adds per-triangle material membership alongside the unchanged corner format.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportFoliagePilotMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);
};
