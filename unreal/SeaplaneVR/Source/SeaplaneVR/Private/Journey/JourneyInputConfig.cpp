#include "Journey/JourneyInputConfig.h"

#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputTriggers.h"
#include "GameFramework/PlayerInput.h"
#include "KeyState.h"

namespace
{
constexpr const TCHAR* Names[] = {
    TEXT("IA_Move"), TEXT("IA_Turn"), TEXT("IA_TeleportAim"), TEXT("IA_TeleportCommit"),
    TEXT("IA_Jump"), TEXT("IA_GrabLeft"), TEXT("IA_GrabRight"), TEXT("IA_UseLeft"), TEXT("IA_UseRight"),
    TEXT("IA_Menu"), TEXT("IA_Recenter"), TEXT("IA_FlightPitchRoll"), TEXT("IA_FlightYaw"),
    TEXT("IA_Throttle"), TEXT("IA_TrimUp"), TEXT("IA_TrimDown"), TEXT("IA_QuickStart"),
    TEXT("IA_MoorToggle"), TEXT("IA_ExitVehicle"), TEXT("IA_Reset")};
constexpr const TCHAR* ContextNames[] = {TEXT("IMC_VR_Global"), TEXT("IMC_VR_OnFoot"),
    TEXT("IMC_VR_Cockpit"), TEXT("IMC_DesktopFlight"), TEXT("IMC_UI"), TEXT("IMC_Debug")};
static_assert(UE_ARRAY_COUNT(Names) == static_cast<int32>(EJourneyAction::Count));
static_assert(UE_ARRAY_COUNT(ContextNames) == static_cast<int32>(EJourneyContext::Count));
}

const TCHAR* UJourneyInputConfig::ActionName(EJourneyAction Id) { return Names[static_cast<uint8>(Id)]; }
const TCHAR* UJourneyInputConfig::ContextName(EJourneyContext Id) { return ContextNames[static_cast<uint8>(Id)]; }
EInputActionValueType UJourneyInputConfig::ActionType(EJourneyAction Id)
{
    switch (Id)
    {
    case EJourneyAction::Move: case EJourneyAction::Turn: case EJourneyAction::TeleportAim:
    case EJourneyAction::FlightPitchRoll: return EInputActionValueType::Axis2D;
    case EJourneyAction::GrabLeft: case EJourneyAction::GrabRight: case EJourneyAction::UseLeft:
    case EJourneyAction::UseRight: case EJourneyAction::FlightYaw: case EJourneyAction::Throttle:
        return EInputActionValueType::Axis1D;
    default: return EInputActionValueType::Boolean;
    }
}
UInputAction* UJourneyInputConfig::Action(EJourneyAction Id) const
{
    const auto* Item = Actions.Find(Id); return Item ? Item->Get() : nullptr;
}
UInputMappingContext* UJourneyInputConfig::Context(EJourneyContext Id) const
{
    const auto* Item = Contexts.Find(Id); return Item ? Item->Get() : nullptr;
}
bool UJourneyInputConfig::AreBoundKeysReleased(const UPlayerInput* PlayerInput, EJourneyAction Id, float Threshold, bool bXROnly) const
{
    // Enhanced Input's bIgnoreAllPressedKeysUntilRelease explicitly covers Boolean actions
    // only. A canceled/consumed Axis1D action can report zero while its physical key is held.
    // Inspect known raw mapped key states after a later input frame instead. Unknown keys
    // and freshly flushed zeros cannot, on their own, prove a release.
    const UInputAction* Target = Action(Id);
    if (!PlayerInput || !Target) return false;
    bool bKnownSource = false;
    for (const auto& Entry : Contexts)
    {
        if (!Entry.Value) continue;
        for (const FEnhancedActionKeyMapping& Mapping : Entry.Value->GetMappings())
        {
            if (Mapping.Action != Target || !Mapping.Key.IsValid()) continue;
            // Mouse capture or a desktop fallback key must not lock a Sense trigger.
            if (bXROnly && !Mapping.Key.GetFName().ToString().StartsWith(TEXT("OculusTouch_"))) continue;
            const FKeyState* Key = PlayerInput->GetKeyState(Mapping.Key);
            if (!Key) continue;
            if (Key->bWasJustFlushed || Key->RawValue.ContainsNaN()
                || Key->RawValue.Size() > Threshold || (!Mapping.Key.IsAnalog() && Key->bDown)) return false;
            bKnownSource = true;
        }
    }
    return bKnownSource;
}
bool UJourneyInputConfig::Validate(FString& Reason) const
{
    if (Actions.Num() != 20 || Contexts.Num() != 6)
    { Reason = TEXT("Requires exactly 20 semantic actions and six contexts"); return false; }
    for (uint8 I = 0; I < static_cast<uint8>(EJourneyAction::Count); ++I)
    {
        const auto Id = static_cast<EJourneyAction>(I);
        const UInputAction* Asset = Action(Id);
        if (!Asset || Asset->GetFName() != FName(ActionName(Id)) || Asset->ValueType != ActionType(Id))
        { Reason = FString::Printf(TEXT("Missing/wrong name or value type: %s"), ActionName(Id)); return false; }
    }
    for (uint8 I = 0; I < static_cast<uint8>(EJourneyContext::Count); ++I)
    {
        const auto Id = static_cast<EJourneyContext>(I);
        const UInputMappingContext* Asset = Context(Id);
        if (!Asset || Asset->GetFName() != FName(ContextName(Id)))
        { Reason = FString::Printf(TEXT("Missing/wrong context: %s"), ContextName(Id)); return false; }
    }
    bool bHold = false;
    for (const UInputTrigger* Trigger : Action(EJourneyAction::Reset)->Triggers)
    { bHold |= Trigger && Trigger->IsA<UInputTriggerHold>(); }
    if (!bHold) { Reason = TEXT("IA_Reset requires an authored Hold trigger"); return false; }
    Reason.Reset(); return true;
}
