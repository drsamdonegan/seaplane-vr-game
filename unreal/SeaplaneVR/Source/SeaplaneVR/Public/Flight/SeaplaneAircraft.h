#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "SeaplaneAircraft.generated.h"

class UBoxComponent;
class UCameraComponent;
class UFlightInputRouterComponent;
class UInputAction;
class UInputMappingContext;
class UMotionControllerComponent;
class USceneComponent;
class USeaplaneAircraftDataAsset;
class USeaplaneFlightModelComponent;
class USeaplaneHydrodynamicsComponent;
class USeaplaneScriptedPilot;
class UStaticMeshComponent;
struct FInputActionValue;

// The S.21 as a pawn (D-G10: in Pass 0-1 the player IS the aircraft). The physics body is a box
// sized from the data asset, so the plane flies -- and its tests run -- whether or not the
// scripted mesh has been imported; the visual parts attach as non-colliding children when their
// assets exist, at the pivots build_s21.py reported. The VR camera sits at the seat.
UCLASS()
class SEAPLANEVR_API ASeaplaneAircraft : public APawn
{
    GENERATED_BODY()

public:
    ASeaplaneAircraft();

    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    UFUNCTION(BlueprintCallable, Category = "Flight") void ResetToTransform(const FTransform& Transform);
    UFUNCTION(BlueprintCallable, Category = "Flight") void SetSpawnTransform(const FTransform& Transform) { SpawnTransform = Transform; }

    UFlightInputRouterComponent* GetInputRouter() const { return InputRouter; }
    USeaplaneFlightModelComponent* GetFlightModel() const { return FlightModel; }
    USeaplaneScriptedPilot* GetScriptedPilot() const { return ScriptedPilot; }
    const USeaplaneAircraftDataAsset* GetData() const { return Data; }
    UBoxComponent* GetPhysicsBody() const { return PhysicsBody; }
    USceneComponent* GetSeatTrackingOrigin() const { return SeatTrackingOrigin; }
    UCameraComponent* GetVRCamera() const { return VRCamera; }
    int32 GetResetRequestCount() const { return ResetRequestCount; }
    int32 GetRecenterRequestCount() const { return RecenterRequestCount; }
    bool IsFlatCockpitFallback() const { return bFlatCockpitFallback; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight")
    TObjectPtr<USeaplaneAircraftDataAsset> Data;

protected:
    UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> PhysicsBody;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> SeatTrackingOrigin;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> VRCamera;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UMotionControllerComponent> LeftMotionController;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UMotionControllerComponent> RightMotionController;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LeftHand;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> RightHand;
    UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UStaticMeshComponent>> CockpitProxyParts;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UFlightInputRouterComponent> InputRouter;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USeaplaneFlightModelComponent> FlightModel;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USeaplaneHydrodynamicsComponent> Hydro;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USeaplaneScriptedPilot> ScriptedPilot;
    UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UStaticMeshComponent>> VisualParts;

    // Enhanced Input assets, loaded by path if they exist (make_input.py creates them)
    UPROPERTY() TObjectPtr<UInputMappingContext> GamepadContext;
    UPROPERTY() TObjectPtr<UInputAction> ActionPitch;
    UPROPERTY() TObjectPtr<UInputAction> ActionRoll;
    UPROPERTY() TObjectPtr<UInputAction> ActionYaw;
    UPROPERTY() TObjectPtr<UInputAction> ActionThrottle;
    UPROPERTY() TObjectPtr<UInputAction> ActionReset;
    UPROPERTY() TObjectPtr<UInputAction> ActionEngineToggle;
    UPROPERTY() TObjectPtr<UInputAction> ActionRecenter;

    FTransform SpawnTransform;
    int32 ResetRequestCount = 0;
    int32 RecenterRequestCount = 0;
    bool bFlatCockpitFallback = false;

private:
    void AttachVisualParts();
    bool ConfigureMass();
    void OnPitch(const FInputActionValue& Value);
    void OnRoll(const FInputActionValue& Value);
    void OnYaw(const FInputActionValue& Value);
    void OnThrottle(const FInputActionValue& Value);
    void OnReset(const FInputActionValue& Value);
    void OnEngineToggle(const FInputActionValue& Value);
    void OnRecenter(const FInputActionValue& Value);
    void ConfigureSeatedTracking();
};
