#include "SeaplaneOpenXRDiagnostics.h"

#include "HAL/CriticalSection.h"
#include "IOpenXRExtensionPlugin.h"
#include "Misc/ScopeLock.h"
#include "Modules/ModuleManager.h"
#include "OpenXRCore.h"

#include <atomic>

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneOpenXRDiagnostics, Log, All);

namespace
{
class FSeaplaneOpenXRExtension final : public IOpenXRExtensionPlugin
{
public:
    virtual FString GetDisplayName() override
    {
        return TEXT("Seaplane VR OpenXR Diagnostics");
    }

    virtual void PostCreateInstance(XrInstance InInstance) override
    {
        FCallbackGuard Guard(*this);
        XrInstanceProperties Properties{XR_TYPE_INSTANCE_PROPERTIES};
        const XrResult Result = xrGetInstanceProperties(InInstance, &Properties);

        TArray<FString> SupportedExtensions;
        uint32 ExtensionCount = 0;
        if (XR_SUCCEEDED(xrEnumerateInstanceExtensionProperties(
                nullptr, 0, &ExtensionCount, nullptr)))
        {
            TArray<XrExtensionProperties> Extensions;
            Extensions.SetNum(ExtensionCount);
            for (XrExtensionProperties& Extension : Extensions)
            {
                Extension = XrExtensionProperties{XR_TYPE_EXTENSION_PROPERTIES};
            }
            if (XR_SUCCEEDED(xrEnumerateInstanceExtensionProperties(
                    nullptr, ExtensionCount, &ExtensionCount, Extensions.GetData())))
            {
                SupportedExtensions.Reserve(ExtensionCount);
                for (const XrExtensionProperties& Extension : Extensions)
                {
                    SupportedExtensions.Emplace(UTF8_TO_TCHAR(Extension.extensionName));
                }
                SupportedExtensions.Sort();
            }
        }

        FScopeLock Lock(&Mutex);
        State.Instance = InInstance;
        Snapshot.InstanceHandle = static_cast<uint64>(reinterpret_cast<UPTRINT>(InInstance));
        Snapshot.SupportedExtensions = MoveTemp(SupportedExtensions);
        if (XR_SUCCEEDED(Result))
        {
            Snapshot.RuntimeName = UTF8_TO_TCHAR(Properties.runtimeName);
            Snapshot.RuntimeVersion = static_cast<uint64>(Properties.runtimeVersion);
        }
    }

    virtual void PostGetSystem(XrInstance InInstance, XrSystemId InSystem) override
    {
        FCallbackGuard Guard(*this);

        XrSystemProperties SystemProperties{XR_TYPE_SYSTEM_PROPERTIES};
        const XrResult SystemResult = xrGetSystemProperties(
            InInstance, InSystem, &SystemProperties);

        TArray<XrViewConfigurationView> StereoViews;
        uint32 ViewCount = 0;
        if (XR_SUCCEEDED(xrEnumerateViewConfigurationViews(
                InInstance,
                InSystem,
                XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO,
                0,
                &ViewCount,
                nullptr)))
        {
            StereoViews.SetNum(ViewCount);
            for (XrViewConfigurationView& View : StereoViews)
            {
                View = XrViewConfigurationView{XR_TYPE_VIEW_CONFIGURATION_VIEW};
            }
            if (XR_FAILED(xrEnumerateViewConfigurationViews(
                    InInstance,
                    InSystem,
                    XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO,
                    ViewCount,
                    &ViewCount,
                    StereoViews.GetData())))
            {
                StereoViews.Reset();
                ViewCount = 0;
            }
        }

        FScopeLock Lock(&Mutex);
        if (State.Instance == InInstance)
        {
            State.System = InSystem;
            Snapshot.SystemId = static_cast<uint64>(InSystem);
            if (XR_SUCCEEDED(SystemResult))
            {
                Snapshot.SystemName = UTF8_TO_TCHAR(SystemProperties.systemName);
                Snapshot.SystemVendorId = SystemProperties.vendorId;
            }
            Snapshot.StereoViewCount = ViewCount;
            if (StereoViews.Num() > 0)
            {
                CopyRecommendedView(StereoViews[0], true);
            }
            if (StereoViews.Num() > 1)
            {
                CopyRecommendedView(StereoViews[1], false);
            }
        }
    }

    virtual const void* OnCreateSession(
        XrInstance InInstance, XrSystemId InSystem, const void* InNext) override
    {
        FCallbackGuard Guard(*this);
        FResolvedFunctions Resolved;
        ResolveFunction(InInstance, "xrGetCurrentInteractionProfile", Resolved.GetCurrentProfile);
        ResolveFunction(InInstance, "xrStringToPath", Resolved.StringToPath);
        ResolveFunction(InInstance, "xrPathToString", Resolved.PathToString);

        XrPath LeftPath = XR_NULL_PATH;
        XrPath RightPath = XR_NULL_PATH;
        if (Resolved.StringToPath != nullptr)
        {
            Resolved.StringToPath(InInstance, "/user/hand/left", &LeftPath);
            Resolved.StringToPath(InInstance, "/user/hand/right", &RightPath);
        }

        FScopeLock Lock(&Mutex);
        State.Instance = InInstance;
        State.System = InSystem;
        State.Functions = Resolved;
        State.LeftUserPath = LeftPath;
        State.RightUserPath = RightPath;
        State.bSessionCallable = false;
        State.bProfileQueryPending = true;
        Snapshot.SystemId = static_cast<uint64>(InSystem);
        Snapshot.bSessionCallable = false;
        Snapshot.bProfileQueryPending = true;
        return InNext;
    }

    virtual void PostCreateSession(XrSession InSession) override
    {
        FCallbackGuard Guard(*this);
        FScopeLock Lock(&Mutex);
        State.Session = InSession;
        State.bSessionCallable = InSession != XR_NULL_HANDLE;
        Snapshot.SessionHandle = static_cast<uint64>(reinterpret_cast<UPTRINT>(InSession));
        Snapshot.bSessionCallable = State.bSessionCallable;
    }

    virtual void OnEvent(
        XrSession InSession, const XrEventDataBaseHeader* InHeader) override
    {
        FCallbackGuard Guard(*this);
        if (InHeader == nullptr
            || InHeader->type != XR_TYPE_EVENT_DATA_INTERACTION_PROFILE_CHANGED)
        {
            return;
        }

        FScopeLock Lock(&Mutex);
        if (State.bSessionCallable && State.Session == InSession)
        {
            State.bProfileQueryPending = true;
            Snapshot.bProfileQueryPending = true;
        }
    }

    virtual void PostSyncActions(XrSession InSession) override
    {
        check(IsInGameThread());
        FCallbackGuard Guard(*this);

        FResolvedFunctions Functions;
        XrInstance Instance = XR_NULL_HANDLE;
        XrPath LeftUserPath = XR_NULL_PATH;
        XrPath RightUserPath = XR_NULL_PATH;
        {
            FScopeLock Lock(&Mutex);
            if (!State.bSessionCallable || State.Session != InSession
                || !State.bProfileQueryPending
                || State.Functions.GetCurrentProfile == nullptr)
            {
                return;
            }
            Functions = State.Functions;
            Instance = State.Instance;
            LeftUserPath = State.LeftUserPath;
            RightUserPath = State.RightUserPath;
        }

        XrInteractionProfileState Left{XR_TYPE_INTERACTION_PROFILE_STATE};
        XrInteractionProfileState Right{XR_TYPE_INTERACTION_PROFILE_STATE};
        const XrResult LeftResult = Functions.GetCurrentProfile(
            InSession, LeftUserPath, &Left);
        const XrResult RightResult = Functions.GetCurrentProfile(
            InSession, RightUserPath, &Right);

        FScopeLock Lock(&Mutex);
        if (!State.bSessionCallable || State.Session != InSession)
        {
            return;
        }
        if (XR_SUCCEEDED(LeftResult))
        {
            Snapshot.LeftInteractionProfilePath = static_cast<uint64>(
                Left.interactionProfile);
            Snapshot.LeftInteractionProfile = PathToString(
                Functions.PathToString, Instance, Left.interactionProfile);
        }
        if (XR_SUCCEEDED(RightResult))
        {
            Snapshot.RightInteractionProfilePath = static_cast<uint64>(
                Right.interactionProfile);
            Snapshot.RightInteractionProfile = PathToString(
                Functions.PathToString, Instance, Right.interactionProfile);
        }
        State.bProfileQueryPending = false;
        Snapshot.bProfileQueryPending = false;
        ++Snapshot.ProfileRevision;
    }

    virtual void OnDestroySession(XrSession InSession) override
    {
        FCallbackGuard Guard(*this);
        FScopeLock Lock(&Mutex);
        if (State.Session == InSession)
        {
            InvalidateSessionLocked();
        }
    }

    void InvalidateAll()
    {
        FScopeLock Lock(&Mutex);
        InvalidateSessionLocked();
        State.Instance = XR_NULL_HANDLE;
        State.System = XR_NULL_SYSTEM_ID;
        Snapshot.InstanceHandle = 0;
        Snapshot.SystemId = 0;
    }

    bool CopySnapshot(FSeaplaneOpenXRDiagnosticSnapshot& OutSnapshot) const
    {
        FScopeLock Lock(&Mutex);
        OutSnapshot = Snapshot;
        return Snapshot.InstanceHandle != 0;
    }

    int32 GetInFlightCallbackCount() const
    {
        return InFlightCallbacks.load(std::memory_order_acquire);
    }

private:
    struct FResolvedFunctions
    {
        PFN_xrGetCurrentInteractionProfile GetCurrentProfile = nullptr;
        PFN_xrStringToPath StringToPath = nullptr;
        PFN_xrPathToString PathToString = nullptr;
    };

    struct FState
    {
        XrInstance Instance = XR_NULL_HANDLE;
        XrSystemId System = XR_NULL_SYSTEM_ID;
        XrSession Session = XR_NULL_HANDLE;
        XrPath LeftUserPath = XR_NULL_PATH;
        XrPath RightUserPath = XR_NULL_PATH;
        FResolvedFunctions Functions;
        bool bSessionCallable = false;
        bool bProfileQueryPending = false;
    };

    class FCallbackGuard
    {
    public:
        explicit FCallbackGuard(FSeaplaneOpenXRExtension& InOwner) : Owner(InOwner)
        {
            Owner.InFlightCallbacks.fetch_add(1, std::memory_order_acq_rel);
        }
        ~FCallbackGuard()
        {
            Owner.InFlightCallbacks.fetch_sub(1, std::memory_order_acq_rel);
        }
    private:
        FSeaplaneOpenXRExtension& Owner;
    };

    template <typename TFunction>
    static void ResolveFunction(
        XrInstance Instance, const ANSICHAR* Name, TFunction& OutFunction)
    {
        PFN_xrVoidFunction Function = nullptr;
        if (XR_SUCCEEDED(xrGetInstanceProcAddr(Instance, Name, &Function)))
        {
#if PLATFORM_WINDOWS
            // OpenXR intentionally returns an untyped function pointer. MSVC's
            // C4191 warns for the API-mandated conversion even though OpenXR
            // guarantees the requested function's signature.
#pragma warning(suppress : 4191)
#endif
            OutFunction = reinterpret_cast<TFunction>(Function);
        }
    }

    static FString PathToString(
        PFN_xrPathToString Function, XrInstance Instance, XrPath Path)
    {
        if (Function == nullptr || Instance == XR_NULL_HANDLE || Path == XR_NULL_PATH)
        {
            return {};
        }

        uint32 CharacterCount = 0;
        if (XR_FAILED(Function(Instance, Path, 0, &CharacterCount, nullptr))
            || CharacterCount == 0)
        {
            return {};
        }

        TArray<ANSICHAR> Buffer;
        Buffer.SetNumUninitialized(CharacterCount);
        if (XR_FAILED(Function(
                Instance, Path, CharacterCount, &CharacterCount, Buffer.GetData())))
        {
            return {};
        }
        return UTF8_TO_TCHAR(Buffer.GetData());
    }

    void CopyRecommendedView(const XrViewConfigurationView& View, bool bLeft)
    {
        if (bLeft)
        {
            Snapshot.LeftRecommendedWidth = View.recommendedImageRectWidth;
            Snapshot.LeftRecommendedHeight = View.recommendedImageRectHeight;
            Snapshot.LeftRecommendedSampleCount = View.recommendedSwapchainSampleCount;
        }
        else
        {
            Snapshot.RightRecommendedWidth = View.recommendedImageRectWidth;
            Snapshot.RightRecommendedHeight = View.recommendedImageRectHeight;
            Snapshot.RightRecommendedSampleCount = View.recommendedSwapchainSampleCount;
        }
    }

    void InvalidateSessionLocked()
    {
        State.Session = XR_NULL_HANDLE;
        State.Functions = {};
        State.LeftUserPath = XR_NULL_PATH;
        State.RightUserPath = XR_NULL_PATH;
        State.bSessionCallable = false;
        State.bProfileQueryPending = false;
        Snapshot.SessionHandle = 0;
        Snapshot.LeftInteractionProfilePath = 0;
        Snapshot.RightInteractionProfilePath = 0;
        Snapshot.LeftInteractionProfile.Reset();
        Snapshot.RightInteractionProfile.Reset();
        Snapshot.bSessionCallable = false;
        Snapshot.bProfileQueryPending = false;
    }

    mutable FCriticalSection Mutex;
    std::atomic<int32> InFlightCallbacks{0};
    FState State;
    FSeaplaneOpenXRDiagnosticSnapshot Snapshot;
};

TUniquePtr<FSeaplaneOpenXRExtension> GExtension;
}

namespace SeaplaneOpenXRDiagnostics
{
bool GetLatestSnapshot(FSeaplaneOpenXRDiagnosticSnapshot& OutSnapshot)
{
    return GExtension.IsValid() && GExtension->CopySnapshot(OutSnapshot);
}
}

class FSeaplaneVROpenXRDiagnosticsModule final : public IModuleInterface
{
public:
    virtual void StartupModule() override
    {
        check(!GExtension.IsValid());
        GExtension = MakeUnique<FSeaplaneOpenXRExtension>();
        GExtension->RegisterOpenXRExtensionModularFeature();
        UE_LOG(LogSeaplaneOpenXRDiagnostics, Log,
            TEXT("Registered early OpenXR diagnostics extension"));
    }

    virtual void ShutdownModule() override
    {
        if (!GExtension.IsValid())
        {
            return;
        }
        GExtension->InvalidateAll();
        GExtension->UnregisterOpenXRExtensionModularFeature();
        ensureMsgf(GExtension->GetInFlightCallbackCount() == 0,
            TEXT("OpenXR diagnostics callback still in flight during shutdown"));
        GExtension.Reset();
    }
};

IMPLEMENT_MODULE(
    FSeaplaneVROpenXRDiagnosticsModule, SeaplaneVROpenXRDiagnostics)
