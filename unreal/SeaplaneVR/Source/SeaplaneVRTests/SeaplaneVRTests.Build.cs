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
            "CoreUObject",
            "Engine",
            "FunctionalTesting",
            "PhysicsCore",
            "Projects",
            "SeaplaneVR",
            "SeaplaneVROpenXRDiagnostics"
        });
    }
}
