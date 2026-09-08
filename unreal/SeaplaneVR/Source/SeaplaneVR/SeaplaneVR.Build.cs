using UnrealBuildTool;

public class SeaplaneVR : ModuleRules
{
    public SeaplaneVR(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        CppStandard = CppStandardVersion.Cpp20;
        AddEngineThirdPartyPrivateStaticDependencies(Target, "OpenSSL");

        PublicDependencyModuleNames.AddRange(new[]
        {
            "Core",
            "AudioMixer",
            "CoreUObject",
            "Engine",
            "InputCore",
            "EnhancedInput",
            "HeadMountedDisplay",
            "XRBase"
        });

        PrivateDependencyModuleNames.AddRange(new[]
        {
            "ApplicationCore",
            "Chaos",
            "DeveloperSettings",
            "Json",
            "JsonUtilities",
            "NavigationSystem",
            "PhysicsCore",
            "Projects",
            "ProceduralMeshComponent",
            "RenderCore"
        });
    }
}
