// Stationary production-kernel force evaluation, never a substitute motion solver.
#include "Flight/SeaplaneFlightKernel.h"
#include "planing_inputs.h"
#include <cmath>
namespace K=SeaplaneFlightKernel;
namespace P=SeaplanePowerplant;
constexpr double Pi=3.14159265358979323846;
K::FVec3 Rotate(K::FQuat Q,K::FVec3 V)
{
 const K::FVec3 T{2*(Q.Y*V.Z-Q.Z*V.Y),2*(Q.Z*V.X-Q.X*V.Z),2*(Q.X*V.Y-Q.Y*V.X)};
 return {V.X+Q.W*T.X+Q.Y*T.Z-Q.Z*T.Y,V.Y+Q.W*T.Y+Q.Z*T.X-Q.X*T.Z,V.Z+Q.W*T.Z+Q.X*T.Y-Q.Y*T.X};
}
extern "C" __declspec(dllexport) int PlaningProbe(const double* A,double* R)
{
 static const auto Saved=MeasuredTuning(); auto D=Saved;
 // Retain the corrected v4 datum; the null changes only pressure normals back to body-up.
 if(A[8]!=0)for(unsigned I=0;I<D.PanelCount;++I)D.Panels[I].PlaningNormalBody={0,0,1};
 K::FRigidState S;S.PositionWorldM={0,0,A[0]};S.RotationBodyToWorld={A[1],A[2],A[3],A[4]};S.LinearVelocityWorldMps={A[5],0,0};
 S.CenterOfMassWorldM=Rotate(S.RotationBodyToWorld,LiveComBodyM);S.CenterOfMassWorldM.Z+=A[0];
 double Axial=0;if(!K::PropellerInflow(S,D,Axial))return 1;
 auto At=[&](double Rpm,P::FOutput& Out){P::FState State;State.Mode=P::EMode::Run;State.ModeSeconds=20;State.OmegaRadps=Rpm*2*Pi/60;return P::Advance(D.Powerplant,D.AirDensity,Axial,true,A[6],1./180,State,Out);};
 P::FOutput Plant,Low,High;double Lo=50.01,Hi=D.Powerplant.FuelCutRpm;
 if(!At(Lo,Low)||!At(Hi,High)||Low.ShaftAccelerationRadps2<0||High.ShaftAccelerationRadps2>0)return 2;
 for(int I=0;I<50;++I){const double Mid=(Lo+Hi)/2;if(!At(Mid,Plant))return 3;if(Plant.ShaftAccelerationRadps2>0)Lo=Mid;else Hi=Mid;}
 if(!At((Lo+Hi)/2,Plant)||std::abs(Plant.ShaftAccelerationRadps2)>1e-6)return 4;
 K::FCommand Cmd;Cmd.Pitch=static_cast<float>(A[7]);Cmd.Throttle=static_cast<float>(A[6]);Cmd.bEngine=true;
 K::FOutput O;if(!K::Evaluate(S,Cmd,Plant,D,{},0,1./180,O))return 5;
 auto Q=S.RotationBodyToWorld;Q.X=-Q.X;Q.Y=-Q.Y;Q.Z=-Q.Z;
 auto T=Rotate(Q,O.TorqueWorldNm),Hydro=Rotate(Q,O.HydroTorqueWorldNm);
 R[0]=O.ForceWorldN.X;R[1]=O.ForceWorldN.Z;R[2]=-T.Y;R[3]=-T.X;
 R[4]=O.BuoyancyN;R[5]=O.PlaningLiftN;R[6]=O.WaterFormAndSkinDragN;
 R[7]=Plant.AppliedThrustN;R[8]=Plant.Rpm;R[9]=Plant.BrakePowerW;R[10]=O.LiftN;
 R[11]=-Hydro.Y;R[12]=-O.PowerplantTorqueBodyNm.Y;R[13]=O.ClampedPanels;
 R[14]=Plant.bFuelLimited;R[15]=Plant.bOverspeedWarning;R[16]=O.DisplacedVolumeM3;
 return 0;
}
