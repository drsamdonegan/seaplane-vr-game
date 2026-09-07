#if WITH_DEV_AUTOMATION_TESTS && WITH_EDITOR
#include "Journey/JourneyPromptPresentation.h"
#include "Journey/SeaplaneFlightTutorial.h"
#include "Engine/CanvasRenderTarget2D.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "ImageUtils.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RenderingThread.h"
#include "Serialization/BufferArchive.h"
#include "UObject/UnrealType.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplanePromptLifecycleTest,"SeaplaneVR.Render.PromptLifecycle",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplanePromptLifecycleTest::RunTest(const FString&)
{
    if (!FApp::CanEverRender()) { AddError(TEXT("Run this test with D3D11 and -NoHMD, not NullRHI"));return false; }
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::SM5,&Init);
    if (!TestNotNull(TEXT("Rendered prompt world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Actor=World->SpawnActor<AActor>();
    auto* Layer=NewObject<UJourneyPromptLayer>(Actor);Actor->SetRootComponent(Layer);Actor->AddInstanceComponent(Layer);
    Layer->RegisterComponent();Actor->DispatchBeginPlay();FlushRenderingCommands();
    auto* Property=FindFProperty<FObjectProperty>(UJourneyPromptLayer::StaticClass(),TEXT("PromptTexture"));
    auto* Texture=Property?Cast<UCanvasRenderTarget2D>(Property->GetObjectPropertyValue_InContainer(Layer)):nullptr;
    if (TestNotNull(TEXT("Actual prompt render target exists"),Texture))
    {
        const auto* OriginalResource=Texture->GetResource();
        for (int32 I=0;I<30;++I)
        {
            Layer->ShowPrompt(I%2?TEXT("Sit comfortably. Release R2, hold still, then press R2 to confirm."):TEXT("R2 - Board seaplane"),true);
            Layer->ShowTutorial(SeaplaneFlightTutorial::Text(static_cast<SeaplaneFlightTutorial::EStep>(I%6)));
            Layer->TickComponent(.016f,LEVELTICK_All,nullptr);FlushRenderingCommands();
            TestTrue(TEXT("Instruction changes preserve the allocated texture resource"),Texture->GetResource()==OriginalResource);
        }
        Layer->ShowPrompt(TEXT("Engine starting. Wait for RUNNING and rising RPM. Cross again stops it."),true);
        Layer->ShowTutorial(FString(TEXT("Engine RUNNING | RPM 1500 | Power 75% | Speed 28 km/h\nL1 throttle: HELD | R1 stick: reach + hold | Rudder +50%\n"))
            +SeaplaneFlightTutorial::Text(SeaplaneFlightTutorial::EStep::Hands));
        Layer->TickComponent(.016f,LEVELTICK_All,nullptr);FlushRenderingCommands();
        FBufferArchive Png;
        TestTrue(TEXT("Rendered tutorial exports actual pixels"),FImageUtils::ExportRenderTarget2DAsPNG(Texture,Png));
        TestTrue(TEXT("Rendered guide image is nonempty"),Png.Num()>1000);
        TestTrue(TEXT("Save guide preview"),FFileHelper::SaveArrayToFile(Png,*(FPaths::ProjectLogDir()/TEXT("PSVR2-flight-guide.png"))));
        Layer->ShowTutorial(SeaplaneFlightTutorial::Text(SeaplaneFlightTutorial::EStep::Gangway));
        Layer->TickComponent(.016f,LEVELTICK_All,nullptr);FlushRenderingCommands();
        FBufferArchive RampPng;
        TestTrue(TEXT("Export revised R2 ramp guide"),FImageUtils::ExportRenderTarget2DAsPNG(Texture,RampPng));
        TestTrue(TEXT("Save revised R2 ramp guide"),FFileHelper::SaveArrayToFile(RampPng,*(FPaths::ProjectLogDir()/TEXT("PSVR2-ramp-guide.png"))));
    }
    Actor->Destroy();FlushRenderingCommands();
    GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
