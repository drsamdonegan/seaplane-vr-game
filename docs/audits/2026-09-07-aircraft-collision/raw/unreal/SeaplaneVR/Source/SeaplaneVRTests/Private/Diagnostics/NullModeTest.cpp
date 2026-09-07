#if WITH_DEV_AUTOMATION_TESTS

#include "Diagnostics/SeaplaneNullModeSubsystem.h"
#include "Misc/AutomationTest.h"

namespace
{
const FString DisabledJson = TEXT(R"JSON({"schema_version":1,"mode":"disabled","expected_map":"/Game/SeaplaneVR/Maps/L_Island","expected_components":0,"expected_instances":0})JSON");
const FString WaterJson = TEXT(R"JSON({"schema_version":1,"mode":"water_hidden","expected_map":"/Game/SeaplaneVR/Maps/L_Island","expected_components":3,"expected_instances":0,"material_paths":["/Game/Water.Surface","/Game/Water.Deep","/Game/Water.Foam"]})JSON");
const FString VegJson = TEXT(R"JSON({"schema_version":1,"mode":"vegetation_hidden","expected_map":"/Game/SeaplaneVR/Maps/L_Island","expected_components":32,"expected_instances":7624,"mesh_paths":["/Game/Foliage/Pine.Pine","/Game/Foliage/Fern.Fern"]})JSON");
const FString PhysicsJson = TEXT(R"JSON({"schema_version":1,"mode":"physics_kinematic","expected_map":"/Game/SeaplaneVR/Maps/L_Island","expected_components":1,"expected_instances":0})JSON");
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneNullConfigTest,
    "SeaplaneVR.Diagnostics.NullModes.ConfigContract",
    EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FSeaplaneNullConfigTest::RunTest(const FString& Parameters)
{
    FSeaplaneNullModeConfig Config;
    TestTrue(TEXT("new config is disabled"), Config.Mode == ESeaplaneNullMode::Disabled);
    TestEqual(TEXT("new config touches no components"), Config.ExpectedComponents, 0);
    FString Error;
    TestTrue(TEXT("explicit disabled control parses"), SeaplaneNullModes::ParseConfigJson(DisabledJson, Config, Error));
    TestTrue(TEXT("disabled matches no material"), !SeaplaneNullModes::MatchesScope(Config, TEXT("/Game/Pine.Pine"), {TEXT("/Game/Water.Surface")}));
    TestTrue(TEXT("exact water config parses"), SeaplaneNullModes::ParseConfigJson(WaterJson, Config, Error));
    TestTrue(TEXT("exact vegetation config parses"), SeaplaneNullModes::ParseConfigJson(VegJson, Config, Error));
    TestTrue(TEXT("non-vacuous physics config parses"), SeaplaneNullModes::ParseConfigJson(PhysicsJson, Config, Error));
    const FString Rock = TEXT(R"JSON({"schema_version":1,"mode":"rock_unlit","expected_map":"/Game/Maps/Island","expected_components":16,"expected_instances":0,"material_paths":["/Game/Rock.Rock"],"replacement_material":"/Game/Diagnostics/RockUnlit.RockUnlit"})JSON");
    TestTrue(TEXT("supplied rock material parses"), SeaplaneNullModes::ParseConfigJson(Rock, Config, Error));
    const FString Flat = TEXT(R"JSON({"schema_version":1,"mode":"flat_water","expected_map":"/Game/Maps/Island","expected_components":1,"expected_instances":0,"material_paths":["/Game/Water.Water"],"replacement_material":"/Game/Diagnostics/Flat.Flat","water_mpc":"/Game/Water/MPC_Water.MPC_Water","sea_level_cm":0})JSON");
    TestTrue(TEXT("supplied flat material and MPC parse"), SeaplaneNullModes::ParseConfigJson(Flat, Config, Error));

    const TArray<FString> Rejected = {
        TEXT("{}"), TEXT("not-json"),
        DisabledJson.Replace(TEXT("\"schema_version\":1"), TEXT("\"schema_version\":2")),
        DisabledJson.Replace(TEXT("\"mode\":\"disabled\""), TEXT("\"mode\":\"unknown\"")),
        DisabledJson.Replace(TEXT("\"mode\":\"disabled\","), TEXT("")),
        DisabledJson.Replace(TEXT("\"expected_components\":0"), TEXT("\"expected_components\":1")),
        WaterJson.Replace(TEXT("\"expected_components\":3"), TEXT("\"expected_components\":0")),
        WaterJson.Replace(TEXT("\"expected_components\":3"), TEXT("\"expected_components\":2.5")),
        WaterJson.Replace(TEXT("\"expected_components\":3"), TEXT("\"expected_components\":-1")),
        WaterJson.Replace(TEXT("\"expected_instances\":0"), TEXT("\"expected_instances\":1")),
        WaterJson.Replace(TEXT("/Game/Water.Surface"), TEXT("/Game/Water")),
        WaterJson.Replace(TEXT("/Game/Water.Deep"), TEXT("/Game/Water.Surface")),
        WaterJson.Replace(TEXT("/Game/SeaplaneVR/Maps/L_Island"), TEXT("/Game/Maps/../L_Island")),
        WaterJson.Replace(TEXT("/Game/Water.Surface"), TEXT("/Game/Water.Surface:Subobject")),
        VegJson.Replace(TEXT("\"expected_instances\":7624"), TEXT("\"expected_instances\":0")),
        VegJson.Replace(TEXT("/Game/Foliage/Pine.Pine"), TEXT("/Game/Foliage/ShoreRock.ShoreRock")),
        VegJson.Replace(TEXT("/Game/Foliage/Pine.Pine"), TEXT("/Game/Foliage/Driftwood.Driftwood")),
        PhysicsJson.Replace(TEXT("\"expected_components\":1"), TEXT("\"expected_components\":0")),
        Rock.Replace(TEXT("/Game/Diagnostics/RockUnlit.RockUnlit"), TEXT("/Game/Rock.Rock")),
        Flat.Replace(TEXT("\"sea_level_cm\":0"), TEXT("\"sea_level_cm\":\"zero\"")),
        Flat.Replace(TEXT("\"sea_level_cm\":0"), TEXT("\"sea_level_cm\":250"))
    };
    for (int32 Index = 0; Index < Rejected.Num(); ++Index)
    {
        TestFalse(FString::Printf(TEXT("invalid config %d rejected"), Index), SeaplaneNullModes::ParseConfigJson(Rejected[Index], Config, Error));
        TestFalse(TEXT("rejection gives a reason"), Error.IsEmpty());
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneNullScopeTest,
    "SeaplaneVR.Diagnostics.NullModes.ScopeContract",
    EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FSeaplaneNullScopeTest::RunTest(const FString& Parameters)
{
    FSeaplaneNullModeConfig Config;
    FString Error;
    TestTrue(TEXT("water fixture parses"), SeaplaneNullModes::ParseConfigJson(WaterJson, Config, Error));
    TestTrue(TEXT("exact material is selected"), SeaplaneNullModes::MatchesScope(Config, TEXT(""), {TEXT("/Game/Water.Surface")}));
    TestFalse(TEXT("material suffix cannot select an unrelated asset"), SeaplaneNullModes::MatchesScope(Config, TEXT(""), {TEXT("/Game/OtherWater.Surface")}));
    TestFalse(TEXT("nested material does not match"), SeaplaneNullModes::MatchesScope(Config, TEXT(""), {TEXT("/Game/Nested/Water.Surface")}));
    TestTrue(TEXT("exact water counts pass"), SeaplaneNullModes::ValidateScopeCounts(Config, 3, 0, Error));
    TestFalse(TEXT("missing water component fails"), SeaplaneNullModes::ValidateScopeCounts(Config, 2, 0, Error));
    TestFalse(TEXT("extra water component fails"), SeaplaneNullModes::ValidateScopeCounts(Config, 4, 0, Error));
    TestTrue(TEXT("vegetation fixture parses"), SeaplaneNullModes::ParseConfigJson(VegJson, Config, Error));
    TestTrue(TEXT("exact plant mesh is selected"), SeaplaneNullModes::MatchesScope(Config, TEXT("/Game/Foliage/Pine.Pine"), {}));
    TestFalse(TEXT("mesh prefix is not a fallback"), SeaplaneNullModes::MatchesScope(Config, TEXT("/Game/Foliage/Old_Pine.Old_Pine"), {}));
    TestFalse(TEXT("rock with leaf material is not vegetation"), SeaplaneNullModes::MatchesScope(Config, TEXT("/Game/Foliage/ShoreRock.ShoreRock"), {TEXT("/Game/Leaves.Leaves")}));
    TestTrue(TEXT("complete plant footprint passes"), SeaplaneNullModes::ValidateScopeCounts(Config, 32, 7624, Error));
    TestFalse(TEXT("incomplete instance footprint fails"), SeaplaneNullModes::ValidateScopeCounts(Config, 32, 7623, Error));
    TestTrue(TEXT("physics fixture parses"), SeaplaneNullModes::ParseConfigJson(PhysicsJson, Config, Error));
    TestFalse(TEXT("zero aircraft cannot prove kinematic mode"), SeaplaneNullModes::ValidateScopeCounts(Config, 0, 0, Error));
    TestTrue(TEXT("one aircraft is required"), SeaplaneNullModes::ValidateScopeCounts(Config, 1, 0, Error));
    TestFalse(TEXT("two aircraft fail the fixed scope"), SeaplaneNullModes::ValidateScopeCounts(Config, 2, 0, Error));
    TestTrue(TEXT("disabled control parses"), SeaplaneNullModes::ParseConfigJson(DisabledJson, Config, Error));
    TestTrue(TEXT("disabled zero scope is valid"), SeaplaneNullModes::ValidateScopeCounts(Config, 0, 0, Error));
    TestFalse(TEXT("disabled does not allow changed components"), SeaplaneNullModes::ValidateScopeCounts(Config, 1, 0, Error));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneNullHashTest,
    "SeaplaneVR.Diagnostics.NullModes.HashContract",
    EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FSeaplaneNullHashTest::RunTest(const FString& Parameters)
{
    const TArray<uint8> Bytes = {'a', 'b', 'c'};
    const FString Known = TEXT("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    FString Actual, Error;
    TestTrue(TEXT("SHA256 abc matches independent known vector"), SeaplaneNullModes::VerifyConfigHash(Bytes, Known, Actual, Error));
    TestEqual(TEXT("reported hash is exact lowercase SHA256"), Actual, Known);
    TestTrue(TEXT("uppercase launcher digest is supported"), SeaplaneNullModes::VerifyConfigHash(Bytes, Known.ToUpper(), Actual, Error));
    TestFalse(TEXT("changed raw bytes fail"), SeaplaneNullModes::VerifyConfigHash({'a', 'b', 'c', '\n'}, Known, Actual, Error));
    TestFalse(TEXT("wrong valid digest fails"), SeaplaneNullModes::VerifyConfigHash(Bytes, FString::ChrN(64, '0'), Actual, Error));
    TestFalse(TEXT("malformed digest fails"), SeaplaneNullModes::VerifyConfigHash(Bytes, FString::ChrN(64, 'x'), Actual, Error));
    TestFalse(TEXT("truncated digest fails"), SeaplaneNullModes::VerifyConfigHash(Bytes, Known.Left(63), Actual, Error));
    TestTrue(TEXT("safe run ID accepted"), SeaplaneNullModes::ValidateRunId(TEXT("null_water-0123_ABC")));
    for (const FString& Id : {FString(), FString(TEXT("../run")), FString(TEXT("run with spaces")), FString(TEXT("run:1")), FString::ChrN(81, 'a')})
    {
        TestFalse(TEXT("unsafe run ID rejected"), SeaplaneNullModes::ValidateRunId(Id));
    }
    return true;
}

#endif
