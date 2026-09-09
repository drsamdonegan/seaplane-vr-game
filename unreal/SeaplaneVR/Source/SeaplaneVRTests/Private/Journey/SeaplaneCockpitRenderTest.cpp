#if WITH_DEV_AUTOMATION_TESTS && WITH_EDITOR
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneCockpitInteractionComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Engine.h"
#include "Engine/Level.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "ImageUtils.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RenderingThread.h"
#include "Serialization/BufferArchive.h"
#include "AssetCompilingManager.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LATENT_AUTOMATION_COMMAND_ONE_PARAMETER(FCockpitCaptureFrames,TFunction<bool()>,Work);
bool FCockpitCaptureFrames::Update(){return Work();}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneCockpitRenderTest,"SeaplaneVR.Render.CockpitControls",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneCockpitRenderTest::RunTest(const FString&)
{
    if(!FApp::CanEverRender()){AddError(TEXT("Requires rendered D3D11; no HMD needed"));return false;}
    // Read the production map without starting or saving it. Reproduce its actual
    // seat, meshes and query collision in a transient world for interaction/render QA.
    auto* Package=LoadPackage(nullptr,TEXT("/Game/SeaplaneVR/Maps/L_IslandJourney_V1"),LOAD_None);
    auto* Saved=Package?UWorld::FindWorldInPackage(Package):nullptr;
    ASeaplaneJourneyAircraft* Source=nullptr;
    if(Saved&&Saved->PersistentLevel)for(const auto& Actor:Saved->PersistentLevel->Actors)
        if(auto* Aircraft=Cast<ASeaplaneJourneyAircraft>(Actor.Get())){Source=Aircraft;break;}
    if(!TestNotNull(TEXT("Production map aircraft"),Source))return false;
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .ShouldSimulatePhysics(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::SM5,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Plane=World->SpawnActor<ASeaplaneJourneyAircraft>();Plane->SetActorTickEnabled(false);
    Plane->PhysicsBody->SetSimulatePhysics(false);Plane->PhysicsBody->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Plane->SeatEyeInPhysics=Source->SeatEyeInPhysics;Plane->SeatBaseInPhysics=Source->SeatBaseInPhysics;
    Plane->ThrottleGripInPhysics=Source->ThrottleGripInPhysics;Plane->StickGripInPhysics=Source->StickGripInPhysics;
    const FTransform SourceBody=Source->PhysicsBody->GetComponentTransform();
    Plane->TraversalCollision->SetStaticMesh(Source->TraversalCollision->GetStaticMesh());
    Plane->TraversalCollision->SetRelativeTransform(Source->TraversalCollision->GetComponentTransform().GetRelativeTransform(SourceBody));
    TestNotNull(TEXT("Actual cockpit query geometry"),Plane->TraversalCollision->GetStaticMesh().Get());
    TInlineComponentArray<UStaticMeshComponent*> SourceParts(Source);int32 Parts=0;
    for(auto* Part:SourceParts)
    {
        if(Part==Source->TraversalCollision||!Part->GetStaticMesh()||!Part->IsVisible()||Part->bHiddenInGame||Part->GetName().Contains(TEXT("PropDisc")))continue;
        auto* Copy=NewObject<UStaticMeshComponent>(Plane);Copy->SetupAttachment(Plane->PhysicsBody);
        Copy->SetStaticMesh(Part->GetStaticMesh());Copy->BodyInstance.bAutoWeld=false;
        Copy->ComponentTags=Part->ComponentTags;
        Copy->SetCollisionEnabled(ECollisionEnabled::NoCollision);Copy->SetCastShadow(false);
        Copy->SetRelativeTransform(Part->GetComponentTransform().GetRelativeTransform(SourceBody));
        for(int32 I=0;I<Part->GetNumMaterials();++I)Copy->SetMaterial(I,Part->GetMaterial(I));
        Copy->RegisterComponent();Plane->AddInstanceComponent(Copy);++Parts;
        if(Part->GetName().Contains(TEXT("Panel"))||Part->GetName().Contains(TEXT("Seat"))||Part->GetName().Contains(TEXT("Throttle"))||Part->GetName().Contains(TEXT("Stick")))
            AddInfo(FString::Printf(TEXT("COCKPIT_PART %s pose=%s bounds=%s"),*Part->GetName(),*Copy->GetRelativeTransform().ToString(),*Part->GetStaticMesh()->GetBoundingBox().ToString()));
    }
    TestTrue(TEXT("Production aircraft visual parts copied"),Parts>5);
    Plane->CockpitControls->Initialize();
    const FVector Eye=Plane->SeatEyeInPhysics.GetLocation();
    AddInfo(FString::Printf(TEXT("COCKPIT_ANCHORS eye=%s throttle=%s stick=%s"),*Eye.ToString(),*Plane->ThrottleGripInPhysics.GetLocation().ToString(),*Plane->StickGripInPhysics.GetLocation().ToString()));
    auto* Viewer=World->SpawnActor<AActor>();auto* Root=NewObject<USceneComponent>(Viewer);Viewer->SetRootComponent(Root);Root->RegisterComponent();
    TInlineComponentArray<UPrimitiveComponent*> Controls(Plane);int32 Selected=0,Triangles=0,Sections=0,BadFaces=0,BadTangents=0;
    for(auto* Control:Controls)if(Control->ComponentHasTag(TEXT("cockpit-hardware")))
    {
        TestTrue(TEXT("Decorative hardware never adds collision or physics"),Control->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&!Control->IsSimulatingPhysics()&&!Control->BodyInstance.bAutoWeld);
        if(auto* Mesh=Cast<UProceduralMeshComponent>(Control))for(int32 I=0;I<Mesh->GetNumSections();++I)
            if(const auto* Section=Mesh->GetProcMeshSection(I);Section&&!Section->ProcIndexBuffer.IsEmpty())
            {
                Triangles+=Section->ProcIndexBuffer.Num()/3;++Sections;
                for(int32 J=0;J<Section->ProcIndexBuffer.Num();J+=3)
                {
                    const auto& A=Section->ProcVertexBuffer[Section->ProcIndexBuffer[J]];
                    const auto& B=Section->ProcVertexBuffer[Section->ProcIndexBuffer[J+1]];
                    const auto& C=Section->ProcVertexBuffer[Section->ProcIndexBuffer[J+2]];
                    BadFaces+=FVector::DotProduct(FVector::CrossProduct(C.Position-A.Position,B.Position-A.Position),A.Normal+B.Normal+C.Normal)<-1.e-6;
                }
                for(const auto& V:Section->ProcVertexBuffer)BadTangents+=FMath::Abs(FVector::DotProduct(V.Normal,V.Tangent.TangentX))>.001;
            }
    }
    TestTrue(TEXT("Detailed hardware stays within 40k triangles"),Triangles>0&&Triangles<=40000);
    TestTrue(TEXT("Fixed fittings are batched; at most 40 material sections"),Sections>0&&Sections<=40);
    TestEqual(TEXT("All visible faces use Unreal winding with outward normals"),BadFaces,0);
    TestEqual(TEXT("Lit hardware has a nondegenerate tangent frame"),BadTangents,0);
    AddInfo(FString::Printf(TEXT("COCKPIT_GEOMETRY triangles=%d material_sections=%d"),Triangles,Sections));
    for(auto* Control:Controls)for(const FName Tag:Control->ComponentTags)
    {
        const FString Text=Tag.ToString();if(!Text.StartsWith(TEXT("cockpit-control:")))continue;
        const FVector Target=Control->GetComponentLocation();
        const FVector Hand=Eye+FVector(4,Target.Y<0?-12:12,-22);
        const FTransform Aim((Target-Hand).Rotation(),Hand);FHitResult Hit;
        const auto Pick=Plane->CockpitControls->Pick(Viewer,Aim,Hand,0,0,Hit);
        TestEqual(*FString::Printf(TEXT("Visible %s is selectable from the seat"),*Text),FString(USeaplaneCockpitInteractionComponent::Name(Pick)),Text.RightChop(16));
        ++Selected;
    }
    TestEqual(TEXT("Seven switches and all three handles have selectable geometry"),Selected,10);
    // Hover must highlight only a grip accent, without moving the mechanism.
    for(auto* Control:Controls)if(Control->ComponentHasTag(TEXT("cockpit-control:ENGINE")))
    {
        auto* Cue=Cast<UMaterialInstanceDynamic>(Control->GetMaterial(6));
        if(TestNotNull(TEXT("Physical selector grip has a highlight material"),Cue))
        {
            const FLinearColor RestColor=Cue->K2_GetVectorParameterValue(TEXT("BaseColor"));
            const FTransform RestPose=Control->GetRelativeTransform();
            Plane->CockpitControls->UpdateVisuals(false,0,0,0,ECockpitControl::Engine,ECockpitControl::None);
            TestFalse(TEXT("Pointing changes the grip accent"),Cue->K2_GetVectorParameterValue(TEXT("BaseColor")).Equals(RestColor));
            TestTrue(TEXT("Pointing does not operate the ignition"),Control->GetRelativeTransform().Equals(RestPose));
            Plane->CockpitControls->UpdateVisuals(true,0,0,0,ECockpitControl::None,ECockpitControl::None);
            TestFalse(TEXT("Engine command rotates the physical selector"),Control->GetRelativeTransform().Equals(RestPose));
            TestTrue(TEXT("Leaving the control restores its subtle accent"),Cue->K2_GetVectorParameterValue(TEXT("BaseColor")).Equals(RestColor));
        }
    }
    Plane->CockpitControls->UpdateVisuals(false,0,0,0,ECockpitControl::None,ECockpitControl::None);
    for(const auto Id:{ECockpitControl::Throttle,ECockpitControl::Stick,ECockpitControl::Rudder})
    {
        const FVector Handle=Plane->CockpitControls->GripInPhysics(Id).GetLocation();
        const FVector Hand=Eye+FVector(4,Handle.Y<0?-12:12,-22);
        const FTransform Aim((Handle-Hand).Rotation(),Hand);FHitResult GripHit;
        TestTrue(*FString::Printf(TEXT("Actual saved %s handle can be pointed at"),USeaplaneCockpitInteractionComponent::Name(Id)),
            Plane->CockpitControls->Pick(Viewer,Aim,Hand,0,0,GripHit,true)==Id);
        TestTrue(*FString::Printf(TEXT("Actual saved %s handle can be reached without entering a wall"),USeaplaneCockpitInteractionComponent::Name(Id)),
            Plane->CockpitControls->Pick(Viewer,FTransform(Handle),Handle,0,0,GripHit,true)==Id);
    }
    for(const auto Id:{ECockpitControl::Throttle,ECockpitControl::Stick})
    {
        const FName Tag(*(FString(TEXT("cockpit-control:"))+USeaplaneCockpitInteractionComponent::Name(Id)));
        for(auto* Control:Controls)if(Control->ComponentHasTag(Tag))
        {
            auto* Parent=Control->GetAttachParent();const FTransform Rest=Parent->GetRelativeTransform();
            const FTransform Local=Control->GetRelativeTransform();
            TestTrue(TEXT("Grip accents are attached to the animated imported handles"),Parent!=Plane->PhysicsBody);
            Parent->AddLocalOffset(FVector(18,0,0));
            Plane->CockpitControls->UpdateVisuals(false,1,0,0,Id,ECockpitControl::None);
            TestTrue(TEXT("Accent follows animated handle without a second transform writer"),Control->GetRelativeTransform().Equals(Local));
            TestTrue(TEXT("Moved grip accent follows the handle"),Control->GetComponentLocation().Equals(Parent->GetComponentTransform().TransformPosition(Local.GetLocation()),.01));
            Parent->SetRelativeTransform(Rest);
        }
    }
    for(float Rudder:{-1.f,1.f})
    {
        Plane->CockpitControls->UpdateVisuals(false,0,Rudder,0,ECockpitControl::None,ECockpitControl::None);
        const FVector Target=Plane->CockpitControls->GripInPhysics(ECockpitControl::Rudder,0,Rudder).GetLocation();
        const FVector Hand=Eye+FVector(4,-12,-22);FHitResult GripHit;
        TestTrue(TEXT("Rudder remains selectable at either end of its travel"),Plane->CockpitControls->Pick(Viewer,FTransform((Target-Hand).Rotation(),Hand),Hand,0,Rudder,GripHit,true)==ECockpitControl::Rudder);
    }
    Plane->CockpitControls->UpdateVisuals(false,0,0,0,ECockpitControl::None,ECockpitControl::None);
    // The actual query shell and unrelated world blockers must still stop rays.
    const FVector Engine(148,-28,57),Hand=Eye+FVector(4,-12,-22);
    const FTransform Aim((Engine-Hand).Rotation(),Hand);FHitResult Hit;
    auto* Block=NewObject<UBoxComponent>(Viewer);Block->SetupAttachment(Root);Block->SetBoxExtent(FVector(8));
    Block->SetWorldLocation((Engine+Hand)*.5);Block->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Block->SetCollisionResponseToAllChannels(ECR_Block);Block->RegisterComponent();
    // Use a separate querying actor: owners are intentionally ignored by Pick.
    auto* Other=World->SpawnActor<AActor>();
    TestTrue(TEXT("Cockpit switches cannot be selected through a world blocker"),
        Plane->CockpitControls->Pick(Other,Aim,Hand,0,0,Hit)==ECockpitControl::None);
    Block->DestroyComponent();Other->Destroy();
    auto* Light=NewObject<UDirectionalLightComponent>(Viewer);Light->SetupAttachment(Root);Light->SetIntensity(3);
    Light->SetWorldRotation(FRotator(-45,15,0));Light->SetCastShadows(false);Light->RegisterComponent();
    auto* Fill=NewObject<UDirectionalLightComponent>(Viewer);Fill->SetupAttachment(Root);Fill->SetIntensity(1.5);
    Fill->SetWorldRotation(FRotator(-35,170,0));Fill->SetCastShadows(false);Fill->RegisterComponent();
    auto* Capture=NewObject<USceneCaptureComponent2D>(Viewer);Capture->SetupAttachment(Root);
    Capture->bCaptureEveryFrame=false;Capture->bCaptureOnMovement=false;Capture->bAlwaysPersistRenderingState=true;
    Capture->CaptureSource=ESceneCaptureSource::SCS_FinalColorLDR;Capture->FOVAngle=100;
    Capture->ShowFlags.SetMotionBlur(false);Capture->ShowFlags.SetTemporalAA(false);
    Capture->PostProcessSettings.bOverride_AutoExposureMethod=true;Capture->PostProcessSettings.AutoExposureMethod=AEM_Manual;
    Capture->PostProcessSettings.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    Capture->PostProcessSettings.AutoExposureApplyPhysicalCameraExposure=false;
    auto* Target=NewObject<UTextureRenderTarget2D>(Capture);Target->ClearColor=FLinearColor(.025f,.035f,.055f);
    Target->InitAutoFormat(1500,1000);Target->UpdateResourceImmediate(true);
    Capture->TextureTarget=Target;Capture->SetWorldLocationAndRotation(Eye,(FVector(130,0,55)-Eye).Rotation());Capture->RegisterComponent();
    FAssetCompilingManager::Get().FinishAllCompilation();World->UpdateWorldComponents(true,false);
    World->SendAllEndOfFrameUpdates();FlushRenderingCommands();World->AddToRoot();
    ADD_LATENT_AUTOMATION_COMMAND(FCockpitCaptureFrames(([this,World,Plane,Viewer,Capture,Target,Eye,Frame=0]() mutable
    {
        World->Tick(LEVELTICK_All,1.f/60);Capture->CaptureScene();FlushRenderingCommands();
        if(++Frame<60)return false;
        if(Frame==60||Frame==90||Frame==120||Frame==150)
        {
            FBufferArchive Png;TestTrue(TEXT("Export actual cockpit view"),FImageUtils::ExportRenderTarget2DAsPNG(Target,Png));
            TestTrue(TEXT("Cockpit render contains detail"),Png.Num()>20000);
            const FString Name=Frame==60?TEXT("PSVR2-physical-cockpit.png"):Frame==90?TEXT("PSVR2-rudder-lever.png"):
                Frame==120?TEXT("PSVR2-cockpit-hardware-detail.png"):TEXT("PSVR2-cockpit-hardware-hover.png");
            TestTrue(TEXT("Save cockpit view"),FFileHelper::SaveArrayToFile(Png,*(FPaths::ProjectLogDir()/Name)));
            if(Frame==60){Capture->SetWorldRotation((FVector(94,-28,53)-Eye).Rotation());return false;}
            if(Frame==90)
            {
                Capture->FOVAngle=75;const FVector DetailEye=Eye+FVector(12,0,-5);
                Capture->SetWorldLocationAndRotation(DetailEye,(FVector(148,0,57)-DetailEye).Rotation());return false;
            }
            if(Frame==120)
            {
                Plane->CockpitControls->UpdateVisuals(true,0,0,0,ECockpitControl::Engine,ECockpitControl::Mooring);return false;
            }
        }
        if(Frame<150)return false;
        Plane->Destroy();Viewer->Destroy();FlushRenderingCommands();GEngine->DestroyWorldContext(World);
        World->DestroyWorld(false);World->ReleasePhysicsScene();World->RemoveFromRoot();return true;
    })));
    return true;
}
#endif
