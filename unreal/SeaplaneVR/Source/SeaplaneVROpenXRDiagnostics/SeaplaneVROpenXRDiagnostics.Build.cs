using UnrealBuildTool;

public class SeaplaneVROpenXRDiagnostics : ModuleRules
{
    public SeaplaneVROpenXRDiagnostics(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        CppStandard = CppStandardVersion.Cpp20;

        PublicDependencyModuleNames.AddRange(new[] { "Core" });
        PrivateDependencyModuleNames.AddRange(new[]
        {
            "CoreUObject",
            "Engine",
            "HeadMountedDisplay",
            "OpenXRHMD",
            "Projects"
        });

        PublicDefinitions.Add(Target.Configuration == UnrealTargetConfiguration.Shipping
            ? "SEAPLANE_XR_VERBOSE_DIAGNOSTICS=0"
            : "SEAPLANE_XR_VERBOSE_DIAGNOSTICS=1");
    }
}
