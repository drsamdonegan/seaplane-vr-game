using UnrealBuildTool;
using System.Collections.Generic;

public class SeaplaneVRTarget : TargetRules
{
    public SeaplaneVRTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.AddRange(new[] { "SeaplaneVR", "SeaplaneVROpenXRDiagnostics" });

        if (Target.Platform == UnrealTargetPlatform.Win64
            && (Target.Configuration == UnrealTargetConfiguration.Development
                || Target.Configuration == UnrealTargetConfiguration.Test)
            && bBuildDeveloperTools)
        {
            ExtraModuleNames.Add("SeaplaneVRTests");
        }
    }
}
