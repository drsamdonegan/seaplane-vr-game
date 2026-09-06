// Read-only static force probe. Calls the actual production SI kernel; never integrates a game body.
#include "Flight/SeaplaneFlightKernel.h"
#include "balance_inputs.h"
#include <cmath>
namespace K=SeaplaneFlightKernel;
K::FVec3 Rotate(K::FQuat Q,K::FVec3 V)
{
 const K::FVec3 T{2*(Q.Y*V.Z-Q.Z*V.Y),2*(Q.Z*V.X-Q.X*V.Z),2*(Q.X*V.Y-Q.Y*V.X)};
 return {V.X+Q.W*T.X+Q.Y*T.Z-Q.Z*T.Y,V.Y+Q.W*T.Y+Q.Z*T.X-Q.X*T.Z,V.Z+Q.W*T.Z+Q.X*T.Y-Q.Y*T.X};
}
extern "C" __declspec(dllexport) int Probe(const double* A,double* Result)
{
 auto D=MeasuredTuning();
 // Explicit diagnostic nulls: COM=0 and doubled measured float volume. No production asset edits.
 D.Panels[8].VolumeM3*=static_cast<float>(A[6]);D.Panels[9].VolumeM3*=static_cast<float>(A[6]);
 K::FRigidState S;S.PositionWorldM={0,0,A[0]};S.RotationBodyToWorld={A[1],A[2],A[3],A[4]};
 S.CenterOfMassWorldM=Rotate(S.RotationBodyToWorld,{LiveComBodyM.X,LiveComBodyM.Y,LiveComBodyM.Z*A[5]});
 S.CenterOfMassWorldM.Z+=A[0];
 K::FOutput Out;
 if(!K::Evaluate(S,{},SeaplanePowerplant::FOutput{},D,K::FWaterSnapshot{},0,1./180,Out))return int(Out.Status)+1;
 auto Q=S.RotationBodyToWorld;Q.X=-Q.X;Q.Y=-Q.Y;Q.Z=-Q.Z;
 auto T=Rotate(Q,Out.HydroTorqueWorldNm);
 Result[0]=Out.HydroForceWorldN.Z;Result[1]=-T.Y;Result[2]=-T.X;Result[3]=Out.DisplacedVolumeM3;
 Result[4]=Out.Panels[8].BuoyancyN;Result[5]=Out.Panels[9].BuoyancyN;Result[6]=Out.ClampedPanels;
 return 0;
}
