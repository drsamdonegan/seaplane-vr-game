#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "InputActionValue.h"
#include "JourneyInputConfig.generated.h"

class UInputAction;
class UInputMappingContext;
class UPlayerInput;

UENUM(BlueprintType)
enum class EJourneyAction : uint8
{
    Move, Turn, TeleportAim, TeleportCommit, Jump, GrabLeft, GrabRight, UseLeft, UseRight,
    Menu, Recenter, FlightPitchRoll, FlightYaw, Throttle, TrimUp, TrimDown, QuickStart,
    MoorToggle, ExitVehicle, Reset, Count UMETA(Hidden)
};

UENUM(BlueprintType)
enum class EJourneyContext : uint8
{
    VRGlobal, VROnFoot, VRCockpit, DesktopFlight, UI, Debug, Count UMETA(Hidden)
};

// A source contract, not generated/validated device mappings. The editor owner must author
// these 20 action assets and six contexts through Unreal MCP and probe the Sense profile.
// One character owns context transitions; no aircraft component adds a context.
UCLASS(BlueprintType)
class SEAPLANEVR_API UJourneyInputConfig : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, Category="Input") TMap<EJourneyAction, TObjectPtr<UInputAction>> Actions;
    UPROPERTY(EditAnywhere, Category="Input") TMap<EJourneyContext, TObjectPtr<UInputMappingContext>> Contexts;
    bool Validate(FString& Reason) const;
    UInputAction* Action(EJourneyAction Id) const;
    UInputMappingContext* Context(EJourneyContext Id) const;
    bool AreBoundKeysReleased(const UPlayerInput* PlayerInput, EJourneyAction Id, float Threshold, bool bXROnly = false) const;
    static const TCHAR* ActionName(EJourneyAction Id);
    static EInputActionValueType ActionType(EJourneyAction Id);
    static const TCHAR* ContextName(EJourneyContext Id);
};
