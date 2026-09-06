#include "Journey/SeaplaneGangwayMath.h"
#include <limits>

// Independent geometric controls: enumerate every corner and intermediate pose
// against the midpoint box, plus authority/obstruction controls. This proves the
// pure sweep bound only; actual scene collision and focus need ClientGangway.
template<class FCheck> void CheckGangwayMath(FCheck Check)
{
    using namespace SeaplaneGangwayMath;
    const double NaN=std::numeric_limits<double>::quiet_NaN();
    const FBounds Box{{0,-100,-18},{510,100,0}};
    const auto X=Rotate({1,0,0},90),Y=Rotate({0,1,0},90),Z=Rotate({0,0,1},90);
    Check("STOW matrix sends X to +Z",std::abs(X.X)<1e-12&&std::abs(X.Z-1)<1e-12);
    Check("STOW matrix preserves Y",Y.X==0&&Y.Y==1&&Y.Z==0);
    Check("STOW matrix sends Z to -X",std::abs(Z.X+1)<1e-12&&std::abs(Z.Z)<1e-12);
    Check("authored moving solid is on positive hinge side",PreservesHingeHalfSpace(Box));
    auto Bad=Box; Bad.Min.X=-0.003; Check("negative-X protrusion has no joint exemption",!PreservesHingeHalfSpace(Bad));
    Bad=Box; Bad.Max.Z=0.003; Check("above-hinge protrusion has no joint exemption",!PreservesHingeHalfSpace(Bad));
    Bad=Box; Bad.Max.Z=NaN; Check("nonfinite geometry rejected",!PreservesHingeHalfSpace(Bad));
    Check("interval larger than source bound rejected",ArcPadding(520,0.501)<0);
    Check("nonfinite radius rejected",ArcPadding(NaN,0.5)<0);
    Check("nonfinite interval rejected",ArcPadding(520,NaN)<0);
    const double Padding=ArcPadding(RadiusFromHinge(Box),0.5);
    bool AllCovered=true,AllOnHingeSide=true,UninflatedMiss=false;
    for(int I=0;I<180;++I)
        for(int K=0;K<=8;++K)
            for(int Corner=0;Corner<8;++Corner)
            {
                const FPoint P{Corner&1?Box.Max.X:Box.Min.X,Corner&2?Box.Max.Y:Box.Min.Y,Corner&4?Box.Max.Z:Box.Min.Z};
                const auto World=Rotate(P,I*0.5+K*0.0625);
                const auto MidLocal=Rotate(World,-(I*0.5+0.25));
                const double Outside=std::max({Box.Min.X-MidLocal.X,MidLocal.X-Box.Max.X,
                    Box.Min.Y-MidLocal.Y,MidLocal.Y-Box.Max.Y,Box.Min.Z-MidLocal.Z,MidLocal.Z-Box.Max.Z});
                AllCovered=AllCovered&&Outside<=Padding+1e-10;
                AllOnHingeSide=AllOnHingeSide&&World.X>=-1e-10;
                UninflatedMiss=UninflatedMiss||Outside>1;
            }
    Check("12960 corner/angle samples inside conservative midpoint sweep",AllCovered);
    Check("all moving poses preserve shared hinge half-space",AllOnHingeSide);
    Check("unexpanded midpoint negative control misses real arc",UninflatedMiss);
    Check("occupied volume blocks",SphereOverlaps(Box,{250,0,-9},4));
    Check("sphere tangent blocks",SphereOverlaps(Box,{250,104,-9},4));
    Check("sphere beyond clearance does not block",!SphereOverlaps(Box,{250,104.01,-9},4));
    Check("invalid head position blocks",SphereOverlaps(Box,{NaN,0,0},15));
    Check("negative head radius blocks",SphereOverlaps(Box,{0,0,0},-1));
    for(const double Current : {0.0,32.0,89.75,90.0})
        for(const double Target : {0.0,90.0})
        {
            auto S=Advance(Current,Target,0.02,false,true);
            Check("authority loss preserves actual pose",S.bStop&&!S.bMove&&S.Degrees==Current);
            S=Advance(Current,Target,0.02,true,false);
            Check("obstruction preserves actual pose",S.bStop&&!S.bMove&&S.Degrees==Current);
            S=Advance(Current,Target,10,true,true);
            Check("hitch moves at most 1.5 degrees without endpoint overshoot",!S.bStop&&std::abs(S.Degrees-Current)<=1.5
                &&S.Degrees>=std::min(Current,Target)&&S.Degrees<=std::max(Current,Target));
        }
    Check("invalid delta cannot move",Advance(30,90,NaN,true,true).bStop);
    Check("negative delta cannot move",Advance(30,90,-1,true,true).bStop);
    Check("unsupported target cannot move",Advance(30,45,0.02,true,true).bStop);
    Check("normal raise follows bounded rate",std::abs(Advance(30,90,0.02,true,true).Degrees-30.6)<1e-12);
    Check("normal lower follows bounded rate",std::abs(Advance(30,0,0.02,true,true).Degrees-29.4)<1e-12);
}

#if defined(SEAPLANE_GANGWAY_HOST_CHECK)
#include <cstdio>
int main()
{
    int Total=0,Failed=0;
    CheckGangwayMath([&](const char* Name,bool Passed){++Total;if(!Passed){++Failed;std::printf("FAIL %s\n",Name);}});
    std::printf("GANGWAY_MATH checks=%d failed=%d\n",Total,Failed);
    return Failed?1:0;
}
#elif WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Journey/SeaplaneGangwayPose.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneGangwayMathTest,"SeaplaneVR.Journey.GangwayMath",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneGangwayMathTest::RunTest(const FString&)
{
    CheckGangwayMath([&](const char* Name,bool Passed){TestTrue(UTF8_TO_TCHAR(Name),Passed);});
    using SeaplaneGangwayPose::SamePose;
    // Exact retained scene/native pair from ClientGangway Pass2 cycle3.
    const FQuat Scene(0, -0.004152755085257739, 0, 0.9999913772754253);
    const FQuat Native(0, -0.004152755253016949, 0, 0.9999913573265076);
    const FVector Position(8065.000152587891, -15219.999694824219, 120.00000476837158);
    const FTransform Expected(Scene, Position), Actual(Native, Position);
    TestTrue(TEXT("retained float-precision pair reproduces the raw angular false failure"), Scene.AngularDistance(Native) > 1e-4);
    TestTrue(TEXT("same retained rigid pose survives float-to-double conversion"), SamePose(Expected, Actual));
    TestTrue(TEXT("pose comparison is symmetric"), SamePose(Actual, Expected));
    TestTrue(TEXT("opposite quaternion sign denotes the same rotation"), SamePose(Expected, FTransform(Native * -1.0, Position)));
    bool bFloatPathMatches = true;
    for (int32 Degree = 0; Degree <= 90; ++Degree)
    {
        const FQuat Rotation(FVector::RightVector, -FMath::DegreesToRadians(static_cast<double>(Degree)));
        const FQuat Widened{FQuat4f(Rotation)};
        bFloatPathMatches &= SamePose(FTransform(Rotation, Position), FTransform(Widened, Position));
    }
    TestTrue(TEXT("actual float conversion preserves all 91 gangway orientations"), bFloatPathMatches);
    TestTrue(TEXT("real rotation below the existing tolerance is accepted"), SamePose(Expected, FTransform(FQuat(FVector::RightVector, 0.00009) * Scene, Position)));
    TestFalse(TEXT("real rotation above the existing tolerance is rejected"), SamePose(Expected, FTransform(FQuat(FVector::RightVector, 0.00011) * Scene, Position)));
    TestTrue(TEXT("position below the existing 0.02cm tolerance is accepted"), SamePose(Expected, FTransform(Scene, Position + FVector(.019,0,0))));
    TestFalse(TEXT("position above the existing 0.02cm tolerance is rejected"), SamePose(Expected, FTransform(Scene, Position + FVector(.021,0,0))));
    TestFalse(TEXT("nonunit corrupt rotation is rejected before normalization"), SamePose(Expected, FTransform(Scene * .9, Position)));
    TestFalse(TEXT("scaled transform remains invalid"), SamePose(Expected, FTransform(Scene, Position, FVector(1,1,2))));
    // Exercise the installed SceneComponent move path, including its Euler cache.
    // Integer angles miss the narrow 89.919..90 singularity interval entirely.
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(false).ShouldSimulatePhysics(false).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::EditorPreview,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!TestNotNull(TEXT("Transient actual hinge component world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::EditorPreview).SetCurrentWorld(World);
    auto* Owner=World->SpawnActor<AActor>();
    if (!TestNotNull(TEXT("Transient hinge owner"),Owner))
    { GEngine->DestroyWorldContext(World); World->DestroyWorld(false); return false; }
    auto MakeComponent=[&](const TCHAR* Name,USceneComponent* Parent)
    {
        auto* C=NewObject<USceneComponent>(Owner,FName(Name));
        C->SetMobility(EComponentMobility::Movable);
        if (Parent) C->SetupAttachment(Parent); else Owner->SetRootComponent(C);
        Owner->AddInstanceComponent(C); C->RegisterComponent(); return C;
    };
    auto* Hinge=MakeComponent(TEXT("Hinge"),nullptr); Hinge->SetWorldLocation(Position);
    auto* Moving=MakeComponent(TEXT("Moving"),Hinge);
    auto* Child=MakeComponent(TEXT("Child"),Moving);
    const FQuat NearPole=FRotator(89.95,0,0).Quaternion();
    Moving->SetRelativeRotation(NearPole,false,nullptr,ETeleportType::TeleportPhysics);
    TestFalse(TEXT("native ordinary quaternion move reproduces near-pole pose failure"),SamePose(Moving->GetRelativeTransform(),FTransform(NearPole)));
    bool bActualHierarchyMatches=true;
    for (int32 I=0;I<=2000;++I)
    {
        const double Degrees=I<=1000?89.0+I*.001:90.0-(I-1000)*.001;
        SeaplaneGangwayPose::SetHingeRotation(*Moving,Degrees);
        const FQuat Independent(FVector::RightVector,-FMath::DegreesToRadians(Degrees));
        bActualHierarchyMatches &= SamePose(Moving->GetRelativeTransform(),FTransform(Independent))
            &&SamePose(Child->GetComponentTransform(),FTransform(Independent,Position));
    }
    TestTrue(TEXT("2001 actual hierarchy moves cross near-pole region both ways without snapping"),bActualHierarchyMatches);
    GEngine->DestroyWorldContext(World); World->DestroyWorld(false);
    return true;
}
#endif
