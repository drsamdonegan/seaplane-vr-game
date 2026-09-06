#include "Flight/SeaplaneScriptedPilot.h"

#include "Dom/JsonObject.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplanePilot, Log, All);

USeaplaneScriptedPilot::USeaplaneScriptedPilot()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

bool USeaplaneScriptedPilot::LoadFromJsonFile(const FString& Path)
{
    FString Text;
    if (!FFileHelper::LoadFileToString(Text, *Path))
    {
        UE_LOG(LogSeaplanePilot, Error, TEXT("cannot read %s"), *Path);
        return false;
    }
    TSharedPtr<FJsonObject> Root;
    const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
    if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
    {
        UE_LOG(LogSeaplanePilot, Error, TEXT("bad json in %s"), *Path);
        return false;
    }
    Keys.Reset();
    const TArray<TSharedPtr<FJsonValue>>* KeyArray = nullptr;
    if (Root->TryGetArrayField(TEXT("keys"), KeyArray))
    {
        for (const TSharedPtr<FJsonValue>& V : *KeyArray)
        {
            const TSharedPtr<FJsonObject>* O = nullptr;
            if (!V->TryGetObject(O))
            {
                continue;
            }
            const auto Num = [&O](const TCHAR* Field, double Default) -> float {
                return static_cast<float>((*O)->HasField(Field) ? (*O)->GetNumberField(Field) : Default);
            };
            FScriptedPilotKey K;
            K.Time = Num(TEXT("t"), 0.0);
            K.Pitch = Num(TEXT("pitch"), 0.0);
            K.Roll = Num(TEXT("roll"), 0.0);
            K.Yaw = Num(TEXT("yaw"), 0.0);
            K.Throttle = Num(TEXT("throttle"), 0.0);
            K.bEngine = (*O)->HasField(TEXT("engine")) ? (*O)->GetBoolField(TEXT("engine")) : true;
            Keys.Add(K);
        }
    }
    bLoop = Root->HasField(TEXT("loop")) ? Root->GetBoolField(TEXT("loop")) : false;
    Keys.Sort([](const FScriptedPilotKey& A, const FScriptedPilotKey& B) { return A.Time < B.Time; });
    UE_LOG(LogSeaplanePilot, Log, TEXT("loaded %d keys from %s (loop=%d)"), Keys.Num(), *Path, bLoop ? 1 : 0);
    return Keys.Num() > 0;
}

void USeaplaneScriptedPilot::Start()
{
    Elapsed = 0.0f;
    bRunning = Keys.Num() > 0 && Router != nullptr;
}

void USeaplaneScriptedPilot::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!bRunning || Router == nullptr || Keys.Num() == 0)
    {
        return;
    }
    Elapsed += DeltaTime;
    const float Last = Keys.Last().Time;
    if (bLoop && Last > 0.0f && Elapsed > Last)
    {
        Elapsed = FMath::Fmod(Elapsed, Last);
    }
    const FScriptedPilotKey* Active = &Keys[0];
    for (const FScriptedPilotKey& K : Keys)
    {
        if (K.Time <= Elapsed)
        {
            Active = &K;
        }
    }
    Router->SetPitch(Active->Pitch);
    Router->SetRoll(Active->Roll);
    Router->SetYaw(Active->Yaw);
    Router->SetThrottle(Active->Throttle);
    Router->SetEngineRunning(Active->bEngine);
}
