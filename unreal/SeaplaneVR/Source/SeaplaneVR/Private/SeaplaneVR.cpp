#include "SeaplaneVR.h"
#include "Modules/ModuleManager.h"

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

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, SeaplaneVR, "SeaplaneVR");
