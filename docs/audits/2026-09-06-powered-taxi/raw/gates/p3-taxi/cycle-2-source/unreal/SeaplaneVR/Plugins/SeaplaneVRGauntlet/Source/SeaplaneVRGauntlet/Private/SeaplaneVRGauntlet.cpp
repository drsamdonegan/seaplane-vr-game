#include "Modules/ModuleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneVRGauntlet, Log, All);

class FSeaplaneVRGauntletModule final : public IModuleInterface
{
public:
    virtual void StartupModule() override
    {
        UE_LOG(LogSeaplaneVRGauntlet, Log,
            TEXT("Development packaged-test bridge loaded"));
    }
};

IMPLEMENT_MODULE(FSeaplaneVRGauntletModule, SeaplaneVRGauntlet)
