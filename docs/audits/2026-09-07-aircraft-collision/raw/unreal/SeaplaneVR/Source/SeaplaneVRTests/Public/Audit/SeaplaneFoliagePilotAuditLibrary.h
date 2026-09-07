#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "SeaplaneFoliagePilotAuditLibrary.generated.h"

class UStaticMesh;
class UHierarchicalInstancedStaticMeshComponent;

// Dedicated read-only collector; existing107 navigation import proof is unchanged.
UCLASS()
class SEAPLANEVRTESTS_API USeaplaneFoliagePilotAuditLibrary final : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    // Exactly21 frozen originals LOD0 or FoliageRuntime_V1/CanopyNormals_V1 derivatives LOD0..3.
    // Writes fresh corner and per-triangle material evidence below Saved/FoliagePilot.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportFoliagePilotMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);
    // Read-only completed-tree facts for the 21 exact production foliage actors.
    // Does not force a tree build, change instances, register components or save.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString InspectFoliageHism(UHierarchicalInstancedStaticMeshComponent* Component);
};
