#pragma once

#include "CoreMinimal.h"
#include "Flight/SeaplaneFlightKernel.h"

class USeaplaneAircraftDataAsset;

// GT-only immutable value copy. Nothing is truncated or published on failure.
namespace SeaplaneFlightSnapshots
{
SEAPLANEVR_API bool CopyTuningOnGameThread(const USeaplaneAircraftDataAsset& Data,
    SeaplaneFlightKernel::FTuningSnapshot& Out, FString& Error);
}
