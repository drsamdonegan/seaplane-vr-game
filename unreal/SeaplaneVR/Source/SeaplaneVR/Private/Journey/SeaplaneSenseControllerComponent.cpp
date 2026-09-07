#include "Journey/SeaplaneSenseControllerComponent.h"
#include "Components/TextRenderComponent.h"
#include "Dom/JsonObject.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/FileManager.h"
#include "KeyState.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogSenseControls,Log,All);
namespace
{
TSharedPtr<FJsonObject> ReadJson(const FString& Path)
{
    FString Text;TSharedPtr<FJsonObject> Result;
    if (FFileHelper::LoadFileToString(Text,*Path)) FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Result);
    return Result;
}
FVector Vector(const TSharedPtr<FJsonObject>& Object,const TCHAR* Field)
{
    const TArray<TSharedPtr<FJsonValue>>* A=nullptr;
    if (!Object||!Object->TryGetArrayField(Field,A)||A->Num()!=3) return FVector::ZeroVector;
    return FVector((*A)[0]->AsNumber(),(*A)[1]->AsNumber(),(*A)[2]->AsNumber());
}
FString ModelDirectory(bool Left)
{
    const FString Local=FPlatformMisc::GetEnvironmentVariable(TEXT("LOCALAPPDATA"));
    const auto Paths=ReadJson(Local/TEXT("openvr/openvrpaths.vrpath"));
    const TArray<TSharedPtr<FJsonValue>>* Drivers=nullptr;
    if (Paths&&Paths->TryGetArrayField(TEXT("external_drivers"),Drivers))
        for (const auto& Driver:*Drivers)
        {
            const FString Root=Driver->AsString()/TEXT("resources/rendermodels")/(Left?TEXT("playstation_vr2_sense_left"):TEXT("playstation_vr2_sense_right"));
            if (IFileManager::Get().DirectoryExists(*Root)) return Root;
        }
    return FString();
}
FVector ToUnreal(const FVector& V) { return FVector(-V.Z,V.X,V.Y); }
// Driver OBJ vertices are metres in its model frame; the tracked component is the
// OpenXR grip frame. Convert the published grip transform and handedness explicitly.
bool LoadPart(const FString& Path,const FTransform& Grip,TArray<FVector>& V,TArray<int32>& T,TArray<FVector>& N)
{
    if (IFileManager::Get().FileSize(*Path)>8*1024*1024) return false;
    FString Data;if(!FFileHelper::LoadFileToString(Data,*Path))return false;
    TArray<FString> Lines;Data.ParseIntoArrayLines(Lines);
    TArray<FVector> Positions,Normals;
    for(const FString& Line:Lines)
    {
        TArray<FString> P;Line.ParseIntoArrayWS(P);
        if(P.Num()==4&&(P[0]==TEXT("v")||P[0]==TEXT("vn")))
        {
            const FVector Raw(FCString::Atod(*P[1]),FCString::Atod(*P[2]),FCString::Atod(*P[3]));
            if(Raw.ContainsNaN())return false;
            if(P[0]==TEXT("v")){Positions.Add(ToUnreal(Grip.InverseTransformPosition(Raw))*100);N.Add(FVector::ZeroVector);}
            else Normals.Add(ToUnreal(Grip.InverseTransformVectorNoScale(Raw)).GetSafeNormal());
        }
        else if(P.Num()>=4&&P[0]==TEXT("f"))
        {
            TArray<int32,TInlineAllocator<8>> Face;
            for(int32 I=1;I<P.Num();++I)
            {
                TArray<FString> Indices;P[I].ParseIntoArray(Indices,TEXT("/"),false);
                if(Indices.Num()<1)return false;
                int32 Index=FCString::Atoi(*Indices[0]);Index=Index>0?Index-1:Positions.Num()+Index;
                if(!Positions.IsValidIndex(Index))return false;
                Face.Add(Index);
                int32 Normal=Indices.Num()>2?FCString::Atoi(*Indices[2])-1:INDEX_NONE;
                N[Index]+=Normals.IsValidIndex(Normal)?Normals[Normal]:FVector::UpVector;
            }
            for(int32 I=1;I<Face.Num()-1;++I){T.Add(Face[0]);T.Add(Face[I+1]);T.Add(Face[I]);}
        }
        if(T.Num()>360000||Positions.Num()>60000)return false;
    }
    V=MoveTemp(Positions);for(FVector& Normal:N)Normal.Normalize();
    return V.Num()>0&&T.Num()>0;
}
}
USeaplaneSenseControllerComponent::USeaplaneSenseControllerComponent()
{
    PrimaryComponentTick.bCanEverTick=false;
}
void USeaplaneSenseControllerComponent::Initialize(bool bLeftHand)
{
    if(!ModelParts.IsEmpty()||!GetOwner())return;
    bLeft=bLeftHand;
    const FString Directory=ModelDirectory(bLeft);
    const FString Prefix=bLeft?TEXT("playstation_vr2_sense_left"):TEXT("playstation_vr2_sense_right");
    const auto Root=ReadJson(Directory/(Prefix+TEXT(".json")));
    const TSharedPtr<FJsonObject>* Components=nullptr;
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Locomotion/M_TeleportPreview.M_TeleportPreview"));
    if(!Root||!Root->TryGetObjectField(TEXT("components"),Components)||!Parent)
    {
        UE_LOG(LogSenseControls,Warning,TEXT("SENSE_MODEL_UNAVAILABLE hand=%s"),bLeft?TEXT("left"):TEXT("right"));return;
    }
    const auto GripJson=(*Components)->GetObjectField(TEXT("openxr_grip"))->GetObjectField(TEXT("component_local"));
    const FVector Rotation=Vector(GripJson,TEXT("rotate_xyz"));
    const FQuat Q=FQuat(FVector::UpVector,FMath::DegreesToRadians(Rotation.Z))*FQuat(FVector::YAxisVector,FMath::DegreesToRadians(Rotation.Y))*FQuat(FVector::XAxisVector,FMath::DegreesToRadians(Rotation.X));
    const FTransform Grip(Q,Vector(GripJson,TEXT("origin")));
    const TCHAR* PartNames[]={TEXT("body_inner"),TEXT("body_outer"),TEXT("trigger"),TEXT("button_grip"),TEXT("thumbstick"),TEXT("button_a"),TEXT("button_b"),TEXT("button_enter"),TEXT("button_option")};
    for(const TCHAR* Name:PartNames)
    {
        const TSharedPtr<FJsonObject>* Part=nullptr;
        if(!(*Components)->TryGetObjectField(Name,Part))continue;
        FString Filename;if(!(*Part)->TryGetStringField(TEXT("filename"),Filename)||FPaths::GetCleanFilename(Filename)!=Filename)continue;
        TArray<FVector> Vertices,Normals;TArray<int32> Indices;
        if(!LoadPart(Directory/Filename,Grip,Vertices,Indices,Normals))continue;
        auto* Mesh=NewObject<UProceduralMeshComponent>(GetOwner());GetOwner()->AddInstanceComponent(Mesh);Mesh->SetupAttachment(this);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);Mesh->SetCastShadow(false);Mesh->SetOnlyOwnerSee(true);Mesh->SetCanEverAffectNavigation(false);
        Mesh->CreateMeshSection(0,Vertices,Indices,Normals,TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>(),false);
        const FLinearColor Color=FCString::Strcmp(Name,TEXT("body_outer"))==0?FLinearColor(.7f,.75f,.8f):
            (FCString::Strcmp(Name,TEXT("body_inner"))==0?FLinearColor(.12f,.14f,.17f):FLinearColor(.24f,.27f,.31f));
        auto* Material=UMaterialInstanceDynamic::Create(Parent,this);Material->SetVectorParameterValue(TEXT("Color"),Color);Mesh->SetMaterial(0,Material);Mesh->RegisterComponent();
        const int32 PartIndex=ModelParts.Add(Mesh);Materials.Add(Material);RestColors.Add(Color);VertexCount+=Vertices.Num();
        FString Key,Label,Foot,Seat;
        const FString Side=bLeft?TEXT("OculusTouch_Left_"):TEXT("OculusTouch_Right_");
        if(FCString::Strcmp(Name,TEXT("trigger"))==0){Key=Side+TEXT("Trigger_Axis");Label=bLeft?TEXT("L2"):TEXT("R2");Foot=bLeft?TEXT("Hold: teleport"):TEXT("Point + select");Seat=bLeft?TEXT("Teleport on shore"):TEXT("Point + select ramp");}
        if(FCString::Strcmp(Name,TEXT("button_grip"))==0){Key=Side+TEXT("Grip_Axis");Label=bLeft?TEXT("L1"):TEXT("R1");Foot=TEXT("Grip button");Seat=bLeft?TEXT("Hold: throttle"):TEXT("Hold: flight stick");}
        if(FCString::Strcmp(Name,TEXT("thumbstick"))==0){Key=Side+TEXT("Thumbstick_Click");Label=bLeft?TEXT("L stick / L3"):TEXT("R stick / R3");Foot=bLeft?TEXT("Walk"):TEXT("Snap turn");Seat=bLeft?TEXT("Steer / power; L3: recenter"):TEXT("Pitch/bank; R3: exit");}
        if(FCString::Strcmp(Name,TEXT("button_a"))==0){Key=Side+(bLeft?TEXT("X_Click"):TEXT("A_Click"));Label=bLeft?TEXT("SQUARE"):TEXT("CROSS (X)");Foot=bLeft?TEXT("Mooring in cockpit"):TEXT("Jump");Seat=bLeft?TEXT("Release / tie mooring"):TEXT("Start / stop engine");}
        if(FCString::Strcmp(Name,TEXT("button_b"))==0){Key=Side+(bLeft?TEXT("Y_Click"):TEXT("B_Click"));Label=bLeft?TEXT("TRIANGLE"):TEXT("CIRCLE");Foot=TEXT("Trim in cockpit");Seat=bLeft?TEXT("Trim nose down"):TEXT("Trim nose up");}
        if(Key.IsEmpty())continue;
        const auto Local=(*Part)->GetObjectField(TEXT("component_local"));
        FButton Button;Button.Key=FKey(*Key);Button.Name=Label;Button.FootAction=Foot;Button.SeatAction=Seat;
        Button.Anchor=ToUnreal(Grip.InverseTransformPosition(Vector(Local,TEXT("origin"))))*100;Button.Part=PartIndex;Buttons.Add(Button);
        auto* Text=NewObject<UTextRenderComponent>(GetOwner());GetOwner()->AddInstanceComponent(Text);Text->SetupAttachment(this);
        Text->SetWorldSize(1.25f);Text->SetHorizontalAlignment(EHTA_Center);Text->SetVerticalAlignment(EVRTA_TextCenter);Text->SetTextRenderColor(FColor(220,240,255));
        Text->SetCollisionEnabled(ECollisionEnabled::NoCollision);Text->SetCastShadow(false);Text->SetOnlyOwnerSee(true);Text->RegisterComponent();Labels.Add(Text);
        const TArray<FVector> LineVertices={FVector(-.5,-.5,-.5),FVector(-.5,.5,-.5),FVector(-.5,.5,.5),FVector(-.5,-.5,.5),FVector(.5,-.5,-.5),FVector(.5,.5,-.5),FVector(.5,.5,.5),FVector(.5,-.5,.5)};
        const TArray<int32> LineIndices={0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7};
        auto* Leader=NewObject<UProceduralMeshComponent>(GetOwner());GetOwner()->AddInstanceComponent(Leader);Leader->SetupAttachment(this);
        Leader->SetAbsolute(true,true,true);
        Leader->SetCollisionEnabled(ECollisionEnabled::NoCollision);Leader->SetCastShadow(false);Leader->SetOnlyOwnerSee(true);Leader->SetCanEverAffectNavigation(false);
        Leader->CreateMeshSection(0,LineVertices,LineIndices,TArray<FVector>(),TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>(),false);
        auto* LineMaterial=UMaterialInstanceDynamic::Create(Parent,this);LineMaterial->SetVectorParameterValue(TEXT("Color"),FLinearColor(.2f,.5f,.7f));Leader->SetMaterial(0,LineMaterial);Leader->RegisterComponent();Leaders.Add(Leader);
    }
    UE_LOG(LogSenseControls,Display,TEXT("SENSE_MODEL_READY hand=%s parts=%d vertices=%d labelled_buttons=%d"),bLeft?TEXT("left"):TEXT("right"),ModelParts.Num(),VertexCount,Buttons.Num());
}
void USeaplaneSenseControllerComponent::Update(const FVector& Eye,const FVector& ViewForward,const UPlayerInput* Input,bool bTracked,bool bSeated,bool bGrabbing)
{
    if(IsVisible()!=bTracked)SetVisibility(bTracked,true);
    const FVector ToHand=GetComponentLocation()-Eye;
    const bool Inspect=bTracked&&!bGrabbing&&ToHand.Size()<90&&FVector::DotProduct(ToHand.GetSafeNormal(),ViewForward)>.65;
    const FQuat ViewRotation=ViewForward.Rotation().Quaternion();
    const FVector Side=ViewRotation.GetRightVector()*(bLeft?-1:1),Up=ViewRotation.GetUpVector();
    for(int32 I=0;I<Buttons.Num();++I)
    {
        auto& B=Buttons[I];const FKeyState* Key=Input?Input->GetKeyState(B.Key):nullptr;
        const bool Known=Key&&!Key->bWasJustFlushed;const bool Down=Known&&(Key->RawValue.Size()>.25||(!B.Key.IsAnalog()&&Key->bDown));
        if(Known!=B.bKnown||Down!=B.bDown)
        {
            UE_LOG(LogSenseControls,Log,TEXT("SENSE_RAW hand=%s button=%s known=%d down=%d value=%.3f"),bLeft?TEXT("left"):TEXT("right"),*B.Name,Known,Down,Key?Key->RawValue.Size():-1);
            Materials[B.Part]->SetVectorParameterValue(TEXT("Color"),Down?FLinearColor(.02f,.85f,.3f):RestColors[B.Part]);B.bKnown=Known;B.bDown=Down;
        }
        auto* Label=Labels[I].Get();Label->SetVisibility(Inspect);Leaders[I]->SetVisibility(Inspect);
        if(!Inspect)continue;
        const FString Caption=B.Name+TEXT("\n")+(bSeated?B.SeatAction:B.FootAction);
        if(Label->Text.ToString()!=Caption)Label->SetText(FText::FromString(Caption));
        Label->SetTextRenderColor(Down?FColor(80,255,150):FColor(220,240,255));
        // One camera-facing column per hand stays clear of the shell as the wrist turns.
        const FVector World=GetComponentLocation()+Side*18+Up*(14-I*6)-ViewForward*8;
        Label->SetWorldLocation(World);Label->SetWorldRotation((-ViewForward).Rotation());
        const FVector Start=GetComponentTransform().TransformPosition(B.Anchor),End=World-Side*7;
        const FVector Delta=End-Start;
        Leaders[I]->SetWorldTransform(FTransform(FQuat::FindBetweenNormals(FVector::ForwardVector,Delta.GetSafeNormal()),
            (Start+End)*.5,FVector(Delta.Size(),.08,.08)));
    }
}
