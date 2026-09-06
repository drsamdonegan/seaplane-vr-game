#pragma once

#include "CoreMinimal.h"

struct SEAPLANEVROPENXRDIAGNOSTICS_API FSeaplaneOpenXRDiagnosticSnapshot
{
    FString RuntimeName;
    FString SystemName;
    TArray<FString> SupportedExtensions;
    FString LeftInteractionProfile;
    FString RightInteractionProfile;
    uint64 RuntimeVersion = 0;
    uint64 InstanceHandle = 0;
    uint64 SystemId = 0;
    uint64 SessionHandle = 0;
    uint64 LeftInteractionProfilePath = 0;
    uint64 RightInteractionProfilePath = 0;
    uint64 ProfileRevision = 0;
    uint32 SystemVendorId = 0;
    uint32 StereoViewCount = 0;
    uint32 LeftRecommendedWidth = 0;
    uint32 LeftRecommendedHeight = 0;
    uint32 LeftRecommendedSampleCount = 0;
    uint32 RightRecommendedWidth = 0;
    uint32 RightRecommendedHeight = 0;
    uint32 RightRecommendedSampleCount = 0;
    bool bSessionCallable = false;
    bool bProfileQueryPending = false;
};

namespace SeaplaneOpenXRDiagnostics
{
    /** Copies owned diagnostic values. No OpenXR function is called here. */
    SEAPLANEVROPENXRDIAGNOSTICS_API bool GetLatestSnapshot(
        FSeaplaneOpenXRDiagnosticSnapshot& OutSnapshot);
}
