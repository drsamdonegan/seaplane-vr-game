#include "Modules/ModuleManager.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "HAL/IConsoleManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/PackageName.h"
#include "Interfaces/IPluginManager.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneModuleLoadSmoke,
    "SeaplaneVR.Smoke.ModuleLoad",
    EAutomationTestFlags_ApplicationContextMask
        | EAutomationTestFlags::SmokeFilter)

bool FSeaplaneModuleLoadSmoke::RunTest(const FString& Parameters)
{
    TestTrue(TEXT("SeaplaneVR runtime module is loaded"),
        FModuleManager::Get().IsModuleLoaded(TEXT("SeaplaneVR")));
    TestTrue(TEXT("Early OpenXR diagnostics module is loaded"),
        FModuleManager::Get().IsModuleLoaded(TEXT("SeaplaneVROpenXRDiagnostics")));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneXRPluginPolicyTest,
    "SeaplaneVR.Smoke.XRPluginPolicy",
    EAutomationTestFlags_ApplicationContextMask
        | EAutomationTestFlags::ProductFilter)

bool FSeaplaneXRPluginPolicyTest::RunTest(const FString& Parameters)
{
    const TSharedPtr<IPlugin> OpenXR = IPluginManager::Get().FindPlugin(TEXT("OpenXR"));
    TestTrue(TEXT("OpenXR plugin exists"), OpenXR.IsValid());
    if (OpenXR.IsValid())
    {
        TestTrue(TEXT("OpenXR plugin is enabled"), OpenXR->IsEnabled());
    }

    for (const TCHAR* Forbidden : {
        TEXT("SteamVR"), TEXT("OculusVR"), TEXT("WindowsMixedReality"),
        TEXT("OpenXREyeTracker"), TEXT("OpenXRHandTracking")})
    {
        const TSharedPtr<IPlugin> Plugin = IPluginManager::Get().FindPlugin(Forbidden);
        if (Plugin.IsValid())
        {
            TestFalse(FString::Printf(TEXT("%s must be disabled"), Forbidden),
                Plugin->IsEnabled());
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneRendererBaselineTest,
    "SeaplaneVR.Smoke.RendererBaseline",
    EAutomationTestFlags_ApplicationContextMask
        | EAutomationTestFlags::ProductFilter)

bool FSeaplaneRendererBaselineTest::RunTest(const FString& Parameters)
{
    const auto TestCVarEquals = [this](const TCHAR* Name, int32 Expected)
    {
        const IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(Name);
        TestNotNull(FString::Printf(TEXT("CVar %s exists"), Name), Variable);
        if (Variable != nullptr)
        {
            TestEqual(FString::Printf(TEXT("CVar %s"), Name),
                Variable->GetInt(), Expected);
        }
    };
    TestCVarEquals(TEXT("vr.InstancedStereo"), 1);
    TestCVarEquals(TEXT("r.MSAACount"), 4);
    TestCVarEquals(TEXT("r.MotionBlurQuality"), 0);
    TestCVarEquals(TEXT("r.DepthOfFieldQuality"), 0);
    TestCVarEquals(TEXT("r.RayTracing"), 0);
    TestCVarEquals(TEXT("r.Shadow.Virtual.Enable"), 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneRequiredMapTest,
    "SeaplaneVR.Content.RequiredMaps",
    EAutomationTestFlags::EditorContext
        | EAutomationTestFlags::ProductFilter)

bool FSeaplaneRequiredMapTest::RunTest(const FString& Parameters)
{
    static const TCHAR* RequiredMaps[] = {
        TEXT("/Game/SeaplaneVR/Maps/L_Boot"),
        TEXT("/Game/SeaplaneVR/Maps/L_VRTemplateBaseline"),
        TEXT("/Game/SeaplaneVR/Maps/L_VRDiagnostics"),
        TEXT("/Game/SeaplaneVR/Maps/L_IslandTraversal"),
        TEXT("/Game/SeaplaneVR/Maps/L_FlightTest"),
        TEXT("/Game/SeaplaneVR/Maps/L_WaterTest"),
        TEXT("/Game/SeaplaneVR/Maps/L_IntegratedTest"),
        TEXT("/Game/SeaplaneVR/Maps/L_Island")
    };
    for (const TCHAR* Map : RequiredMaps)
    {
        TestTrue(FString::Printf(TEXT("Required map exists: %s"), Map),
            FPackageName::DoesPackageExist(Map));

        UPackage* Package = LoadPackage(nullptr, Map, LOAD_None);
        TestNotNull(FString::Printf(TEXT("Required map loads: %s"), Map), Package);
        if (Package == nullptr)
        {
            continue;
        }

        const FString WorldObjectName = FPackageName::GetLongPackageAssetName(Map);
        const UWorld* World = FindObject<UWorld>(Package, *WorldObjectName);
        TestNotNull(FString::Printf(TEXT("Required map has a world: %s"), Map), World);
        if (World != nullptr)
        {
            const AWorldSettings* Settings = World->GetWorldSettings();
            TestNotNull(
                FString::Printf(TEXT("Required map has world settings: %s"), Map),
                Settings);
            if (Settings != nullptr)
            {
                TestEqual(
                    FString::Printf(TEXT("WorldToMeters is 100: %s"), Map),
                    Settings->WorldToMeters,
                    100.0f);
            }
        }
    }
    return true;
}
#endif

class FSeaplaneVRTestsModule final : public IModuleInterface
{
};

IMPLEMENT_MODULE(FSeaplaneVRTestsModule, SeaplaneVRTests)
