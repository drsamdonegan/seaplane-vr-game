using UnrealBuildTool;

public class SeaplaneVRGauntlet : ModuleRules
{
    public SeaplaneVRGauntlet(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrecompileForTargets = PrecompileTargetsType.None;
        PrivateDependencyModuleNames.AddRange(new[] { "Core", "Engine" });
    }
}
