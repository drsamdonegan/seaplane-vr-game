#if WITH_DEV_AUTOMATION_TESTS && WITH_EDITOR
#include "Journey/SeaplaneSenseControllerComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/PrimitiveComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/TextRenderComponent.h"
#include "Materials/Material.h"
#include "Engine/Engine.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "ImageUtils.h"
#include "LateUpdateManager.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RenderingThread.h"
#include "Serialization/BufferArchive.h"
#include "AssetCompilingManager.h"

DEFINE_LATENT_AUTOMATION_COMMAND_ONE_PARAMETER(FSenseCaptureFrames,TFunction<bool()>,Work);
bool FSenseCaptureFrames::Update(){return Work();}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneSenseModelRenderTest,"SeaplaneVR.Render.SenseControllers",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneSenseModelRenderTest::RunTest(const FString&)
{
    if(!FApp::CanEverRender()){AddError(TEXT("Requires rendered D3D11; no HMD is needed"));return false;}
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(false)
        .CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::SM5,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Actor=World->SpawnActor<AActor>();auto* Root=NewObject<USceneComponent>(Actor);Actor->SetRootComponent(Root);Root->RegisterComponent();
    auto* Light=NewObject<UDirectionalLightComponent>(Actor);Light->SetupAttachment(Root);Light->SetIntensity(3);Light->SetWorldRotation(FRotator(-45,0,0));Light->SetCastShadows(false);Light->RegisterComponent();
    const FVector Eye(-55,0,48),Look(0,0,0);const FRotator View=(Look-Eye).Rotation();
    for(bool Left:{true,false})
    {
        auto* Hand=NewObject<USeaplaneSenseControllerComponent>(Actor);Actor->AddInstanceComponent(Hand);Hand->SetupAttachment(Root);
        Hand->SetRelativeLocation(FVector(0,Left?-18:18,0));Hand->RegisterComponent();Hand->Initialize(Left);
        TestTrue(Left?TEXT("Actual installed left Sense model loaded"):TEXT("Actual installed right Sense model loaded"),Hand->HasControllerModel());
        TestTrue(TEXT("Actual model contains detailed geometry"),Hand->GetVertexCount()>1000);
        TestEqual(TEXT("Five gameplay button callouts per Sense controller"),Hand->GetButtonCount(),5);
        Hand->Update(Eye,View.Vector(),nullptr,true,true,false);
        // Exercise the same hierarchy collection used by real motion-controller
        // rendering, including its rejection of absolute child transforms.
        FLateUpdateManager LateUpdate;
        LateUpdate.Setup(FTransform::Identity,Hand,false);
        FlushRenderingCommands(); // Setup queues a command referencing this manager.
    }
    auto* Capture=NewObject<USceneCaptureComponent2D>(Actor);Capture->SetupAttachment(Root);Capture->bCaptureEveryFrame=false;Capture->bCaptureOnMovement=false;
    Capture->CaptureSource=ESceneCaptureSource::SCS_FinalColorLDR;Capture->FOVAngle=80;
    Capture->ShowFlags.SetMotionBlur(false);Capture->ShowFlags.SetTemporalAA(false);
    Capture->PostProcessSettings.bOverride_AutoExposureMethod=true;Capture->PostProcessSettings.AutoExposureMethod=AEM_Manual;
    Capture->PostProcessSettings.bOverride_AutoExposureBias=true;Capture->PostProcessSettings.AutoExposureBias=0;
    Capture->PostProcessSettings.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    Capture->PostProcessSettings.AutoExposureApplyPhysicalCameraExposure=false;
    auto* Target=NewObject<UTextureRenderTarget2D>(Capture);Target->ClearColor=FLinearColor(.025f,.035f,.055f);Target->InitAutoFormat(1280,800);Target->UpdateResourceImmediate(true);
    Capture->TextureTarget=Target;Capture->SetWorldLocationAndRotation(Eye,View);Capture->RegisterComponent();
    // SceneCapture2D has no view owner. Relax owner visibility only on these
    // transient test components; runtime components remain owner-only.
    TInlineComponentArray<UPrimitiveComponent*> Primitives(Actor);
    for(auto* Component:Primitives)Component->SetOnlyOwnerSee(false);
    FAssetCompilingManager::Get().FinishAllCompilation();
    Actor->DispatchBeginPlay();World->UpdateWorldComponents(true,false);World->SendAllEndOfFrameUpdates();FlushRenderingCommands();
    World->AddToRoot();Capture->bAlwaysPersistRenderingState=true;
    ADD_LATENT_AUTOMATION_COMMAND(FSenseCaptureFrames(([this,World,Actor,Capture,Target,PrimitiveCount=Primitives.Num(),Frame=0]() mutable
    {
    World->Tick(LEVELTICK_All,1.f/60);
    Capture->CaptureScene();FlushRenderingCommands();
    // Allow real render frames for asynchronous PSO creation and scene setup.
    if(++Frame<60)return false;
    TArray<FColor> Pixels;Target->GameThread_GetRenderTargetResource()->ReadPixels(Pixels);
    int32 LitPixels=0,Peak=0;for(const auto& Pixel:Pixels){Peak=FMath::Max(Peak,int32(FMath::Max3(Pixel.R,Pixel.G,Pixel.B)));if(Pixel.R>40||Pixel.G>40||Pixel.B>40)++LitPixels;}
    AddInfo(FString::Printf(TEXT("SENSE_RENDER peak=%d actor_hidden=%d near=%.2f"),Peak,Actor->IsHidden(),GNearClippingPlane));
    TestTrue(TEXT("Actual model/callout render is not blank"),LitPixels>1000);
    int32 LabelPixels=0;
    for(int32 I=0;I<Pixels.Num();++I)if((I%1280<300||I%1280>980)&&Pixels[I].R>100&&Pixels[I].G>100&&Pixels[I].B>100)++LabelPixels;
    TestTrue(TEXT("Both outside label columns contain bright readable text in daylight"),LabelPixels>500);
    AddInfo(FString::Printf(TEXT("SENSE_RENDER pixels=%d lit=%d primitives=%d capture=%s scene=%d"),Pixels.Num(),LitPixels,PrimitiveCount,*Capture->GetComponentTransform().ToString(),World->Scene!=nullptr));
    FBufferArchive Png;TestTrue(TEXT("Export actual controller/model callout pixels"),FImageUtils::ExportRenderTarget2DAsPNG(Target,Png));
    TestTrue(TEXT("Controller preview contains rendered detail"),Png.Num()>10000);
    TestTrue(TEXT("Save controller guide preview"),FFileHelper::SaveArrayToFile(Png,*(FPaths::ProjectLogDir()/TEXT("PSVR2-sense-controls.png"))));
    Actor->Destroy();FlushRenderingCommands();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();World->RemoveFromRoot();
    return true;
    })));
    return true;
}
#endif
