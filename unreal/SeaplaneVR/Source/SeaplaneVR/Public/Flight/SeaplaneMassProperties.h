#pragma once

#include "CoreMinimal.h"
#include "SeaplaneMassProperties.generated.h"

// Independent of the collision hull. Body axes are X forward, Y right, Z up;
// PrincipalAxesBody rotates principal-mass coordinates into body coordinates.
USTRUCT(BlueprintType)
struct SEAPLANEVR_API FSeaplaneMassProperties
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bEnabled = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 Version = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double ReferenceMassKg = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector CenterOfMassBodyM = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector PrincipalInertiaKgm2 = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FQuat PrincipalAxesBody = FQuat::Identity;

    bool Validate(double AircraftMassKg, FString& Error) const;
};

USTRUCT(BlueprintType)
struct FSeaplaneNativeMassProperties
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) bool bValid = false;
    UPROPERTY(BlueprintReadOnly) bool bInertiaConditioningEnabled = true;
    UPROPERTY(BlueprintReadOnly) double MassKg = 0;
    // Translation is centimetres; rotation maps principal axes into body axes.
    UPROPERTY(BlueprintReadOnly) FTransform MassFrameLocal;
    UPROPERTY(BlueprintReadOnly) FVector PrincipalInertiaKgm2 = FVector::ZeroVector;
};
