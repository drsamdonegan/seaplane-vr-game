using UnrealBuildTool;

public class SeaplaneVRTests : ModuleRules
{
    public SeaplaneVRTests(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        CppStandard = CppStandardVersion.Cpp20;
        PrecompileForTargets = PrecompileTargetsType.None;

        PrivateDependencyModuleNames.AddRange(new[]
        {
            "Core",
            "Chaos",
            "CoreUObject",
            "Engine",
            "EnhancedInput",
            "FunctionalTesting",
            "HeadMountedDisplay",
            "InputCore",
            "Json",
            "PhysicsCore",
            "Projects",
            "SeaplaneVR",
            "SeaplaneVROpenXRDiagnostics"
        });
    }
}
