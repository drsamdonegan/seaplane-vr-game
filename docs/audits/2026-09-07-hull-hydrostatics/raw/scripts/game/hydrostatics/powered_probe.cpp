// Stationary force evaluations from the production kernel; no substitute motion integrator.
#include "Flight/SeaplaneFlightKernel.h"
#include "balance_inputs.h"
#include <cmath>
namespace K=SeaplaneFlightKernel;
namespace P=SeaplanePowerplant;
constexpr double Pi=3.14159265358979323846;
K::FVec3 Rotate(K::FQuat Q,K::FVec3 V)
{
 const K::FVec3 T{2*(Q.Y*V.Z-Q.Z*V.Y),2*(Q.Z*V.X-Q.X*V.Z),2*(Q.X*V.Y-Q.Y*V.X)};
 return {V.X+Q.W*T.X+Q.Y*T.Z-Q.Z*T.Y,V.Y+Q.W*T.Y+Q.Z*T.X-Q.X*T.Z,V.Z+Q.W*T.Z+Q.X*T.Y-Q.Y*T.X};
}
extern "C" __declspec(dllexport) int PoweredProbe(const double* A,double* R)
{
 const auto D=MeasuredTuning();
 K::FRigidState S;S.PositionWorldM={0,0,A[0]};S.RotationBodyToWorld={A[1],A[2],A[3],A[4]};S.LinearVelocityWorldMps={A[5],0,0};
 S.CenterOfMassWorldM=Rotate(S.RotationBodyToWorld,LiveComBodyM);S.CenterOfMassWorldM.Z+=A[0];
 double Axial=0;if(!K::PropellerInflow(S,D,Axial))return 1;
 auto At=[&](double Rpm,P::FOutput& Out){P::FState State;State.Mode=P::EMode::Run;State.ModeSeconds=20;State.OmegaRadps=Rpm*2*Pi/60;return P::Advance(D.Powerplant,D.AirDensity,Axial,true,A[6],1./180,State,Out);};
 P::FOutput Plant,Low,High;
 double Lo=50.01,Hi=D.Powerplant.FuelCutRpm;
 if(!At(Lo,Low)||!At(Hi,High)||Low.ShaftAccelerationRadps2<0||High.ShaftAccelerationRadps2>0)return 2;
 for(int I=0;I<50;++I){const double Mid=(Lo+Hi)/2;if(!At(Mid,Plant))return 3;if(Plant.ShaftAccelerationRadps2>0)Lo=Mid;else Hi=Mid;}
 if(!At((Lo+Hi)/2,Plant)||std::abs(Plant.ShaftAccelerationRadps2)>1e-6)return 4;
 K::FCommand Cmd;Cmd.Pitch=static_cast<float>(A[7]);Cmd.Throttle=static_cast<float>(A[6]);Cmd.bEngine=true;
 K::FOutput O;if(!K::Evaluate(S,Cmd,Plant,D,{},0,1./180,O))return 5;
 auto Q=S.RotationBodyToWorld;Q.X=-Q.X;Q.Y=-Q.Y;Q.Z=-Q.Z;
 auto T=Rotate(Q,O.TorqueWorldNm),Hydro=Rotate(Q,O.HydroTorqueWorldNm);
 K::FVec3 BT{};
 for(unsigned I=0;I<O.PanelCount;++I){const auto& F=O.Panels[I];BT.X+=F.ArmWorldM.Y*F.BuoyancyN;BT.Y-=F.ArmWorldM.X*F.BuoyancyN;}
 BT=Rotate(Q,BT);
 R[0]=O.ForceWorldN.X;R[1]=O.ForceWorldN.Z;R[2]=-T.Y;R[3]=-T.X;
 R[4]=O.BuoyancyN;R[5]=-BT.Y;R[6]=-BT.X;R[7]=O.PlaningLiftN;R[8]=O.WaterFormAndSkinDragN;
 R[9]=Plant.AppliedThrustN;R[10]=Plant.Rpm;R[11]=Plant.BrakePowerW;R[12]=O.LiftN;
 R[13]=-Hydro.Y;R[14]=-O.PowerplantTorqueBodyNm.Y;R[15]=O.ClampedPanels;
 R[16]=Plant.bFuelLimited;R[17]=Plant.bOverspeedWarning;R[18]=O.DisplacedVolumeM3;
 return 0;
}
