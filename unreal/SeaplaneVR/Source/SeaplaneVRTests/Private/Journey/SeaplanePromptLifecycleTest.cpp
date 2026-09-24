#if WITH_DEV_AUTOMATION_TESTS && WITH_EDITOR
#include "Journey/JourneyPromptPresentation.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "RenderingThread.h"
#include "UObject/UnrealType.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplanePromptLifecycleTest,"SeaplaneVR.Render.PromptLifecycle",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplanePromptLifecycleTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(false)
        .CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::SM5,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Actor=World->SpawnActor<AActor>();
    auto* Layer=NewObject<UJourneyPromptLayer>(Actor);Actor->SetRootComponent(Layer);Actor->AddInstanceComponent(Layer);
    Layer->RegisterComponent();Actor->DispatchBeginPlay();
    const auto* Property=FindFProperty<FObjectProperty>(UJourneyPromptLayer::StaticClass(),TEXT("PromptTexture"));
    TestTrue(TEXT("Disabled panel never allocates a render target"),Property&&Property->GetObjectPropertyValue_InContainer(Layer)==nullptr);
    for(int I=0;I<30;++I)
    {
        Layer->ShowPrompt(I%2?TEXT("Tracking ready"):TEXT("R2 Board / seat confirmation"),I%2==0);
        Layer->ShowTutorial(TEXT("Teleport, flight, engine and controller tips"));
        Layer->SetVisibility(true); // Even a serialized/external visibility change cannot revive it.
        Layer->TickComponent(.016f,LEVELTICK_All,nullptr);
        TestTrue(TEXT("All prompt producers remain permanently hidden"),!Layer->IsPromptVisible()&&!Layer->IsVisible()&&Layer->GetPromptText().IsEmpty());
    }
    Actor->Destroy();FlushRenderingCommands();
    GEngine->DestroyWorldContext(World);World->DestroyWorld(false);
    return !HasAnyErrors();
}
#endif
