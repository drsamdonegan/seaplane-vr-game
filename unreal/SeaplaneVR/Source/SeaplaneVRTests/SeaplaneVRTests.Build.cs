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
            "ProceduralMeshComponent",
            "SeaplaneVR",
            "SlateCore",
            "SeaplaneVROpenXRDiagnostics"
        });
        // Navigation import readback is an editor-only native bridge; no runtime
        // game module, solver or material implementation depends on these modules.
        if (Target.bBuildEditor)
            PrivateDependencyModuleNames.AddRange(new[] { "Json", "MeshDescription", "StaticMeshDescription", "RenderCore" });
    }
}
