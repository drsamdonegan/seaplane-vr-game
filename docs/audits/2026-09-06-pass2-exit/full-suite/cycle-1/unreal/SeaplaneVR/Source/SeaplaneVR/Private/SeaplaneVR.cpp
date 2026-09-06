#include "SeaplaneVR.h"
#include "Modules/ModuleManager.h"
#if WITH_EDITOR
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "ShaderCore.h"
#endif

DEFINE_LOG_CATEGORY(LogSeaplaneVR);
DEFINE_LOG_CATEGORY(LogSeaplaneXR);
DEFINE_LOG_CATEGORY(LogSeaplaneInput);
DEFINE_LOG_CATEGORY(LogSeaplanePlayer);
DEFINE_LOG_CATEGORY(LogSeaplaneFlight);
DEFINE_LOG_CATEGORY(LogSeaplaneHydrodynamics);
DEFINE_LOG_CATEGORY(LogSeaplaneWater);
DEFINE_LOG_CATEGORY(LogSeaplaneImport);
DEFINE_LOG_CATEGORY(LogSeaplaneObjectives);
DEFINE_LOG_CATEGORY(LogSeaplaneRecovery);
DEFINE_LOG_CATEGORY(LogSeaplaneTelemetry);
DEFINE_LOG_CATEGORY(LogSeaplanePerformance);

class FSeaplaneVRGameModule final : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
#if WITH_EDITOR
        // Editor/cook source mapping only; packaged games consume cooked shaders.
        const FString VirtualDirectory=TEXT("/SeaplaneVR");
        FString ShaderDirectory=FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectDir(),TEXT("Shaders")));
        FPaths::NormalizeDirectoryName(ShaderDirectory);
        if (const FString* Existing=AllShaderSourceDirectoryMappings().Find(VirtualDirectory))
        {
            FString NormalizedExisting=FPaths::ConvertRelativePathToFull(*Existing);
            FPaths::NormalizeDirectoryName(NormalizedExisting);
            if (NormalizedExisting!=ShaderDirectory)
                UE_LOG(LogSeaplaneWater,Error,TEXT("Shader source mapping /SeaplaneVR already points to another directory; registration refused."));
        }
        else if (IFileManager::Get().DirectoryExists(*ShaderDirectory))
        {
            AddShaderSourceDirectoryMapping(VirtualDirectory,ShaderDirectory);
        }
        else UE_LOG(LogSeaplaneWater,Error,TEXT("Project shader source directory is missing: %s"),*ShaderDirectory);
#endif
    }
};

IMPLEMENT_PRIMARY_GAME_MODULE(FSeaplaneVRGameModule, SeaplaneVR, "SeaplaneVR");
