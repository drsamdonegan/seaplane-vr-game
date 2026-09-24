// Diagnostic force sampling of the production kernel, never a replacement solver.
#include "Flight/SeaplaneFlightKernel.h"
#include "reference_inputs.h"
#include <cmath>
namespace K=SeaplaneFlightKernel;
namespace P=SeaplanePowerplant;
K::FVec3 Rotate(K::FQuat Q,K::FVec3 V)
{
 const K::FVec3 T{2*(Q.Y*V.Z-Q.Z*V.Y),2*(Q.Z*V.X-Q.X*V.Z),2*(Q.X*V.Y-Q.Y*V.X)};
 return {V.X+Q.W*T.X+Q.Y*T.Z-Q.Z*T.Y,V.Y+Q.W*T.Y+Q.Z*T.X-Q.X*T.Z,V.Z+Q.W*T.Z+Q.X*T.Y-Q.Y*T.X};
}
extern "C" __declspec(dllexport) int Probe(const double* A,double* R)
{
 static const auto Saved=MeasuredTuning();auto D=Saved;
 if(A[5]>0)
 {
  const double X[]{-2.4,-2.2,-1.55,-.7,-.35,-.34,.6,1.6,2.5,3.05,3.22};
  const double Top[]{-.84,-.67,-.59,-.57,-.57,-.57,-.57,-.59,-.64,-.72,-.81};
  const double Old[]{-.92,-.99,-1.12,-1.26,-1.35,-1.26,-1.33,-1.24,-1.05,-.89,-.83};
  const double New[]{-.92,-.99,-1.09,-1.16,-1.19,-1.35,-1.33,-1.24,-1.05,-.89,-.83};
  for(unsigned I=0;I<D.BuoyancyGeometry.VertexCount;++I){auto& V=D.BuoyancyGeometry.Vertices[I];for(int J=0;J<11;++J)if(std::abs(V.X-X[J])<1e-5 && V.Z<Top[J])V.Z=float(Top[J]+(V.Z-Top[J])*(New[J]-Top[J])/(Old[J]-Top[J]));}
  for(unsigned I=0;I<D.PanelCount;++I){auto& P=D.Panels[I];for(int J=0;J<10;++J)if(std::abs(P.OffsetM.X-(X[J]+X[J+1])/2)<1e-5){const auto H=(Top[J]+Top[J+1]-New[J]-New[J+1])/2;P.VolumeM3*=float(H/P.HeightM);P.HeightM=float(H);P.OffsetM.Z=(New[J]+New[J+1])/2;const double G=(New[J+1]-New[J])/(X[J+1]-X[J]);P.PlaningNormalBody={-G/std::sqrt(1+G*G),0,1/std::sqrt(1+G*G)};}}
  if(!K::PrepareBuoyancyGeometry(D.BuoyancyGeometry))return 6;
 }
 D.AeroMomentReferenceM.X=A[8];D.CL0=static_cast<float>(A[9]);
 K::FRigidState S;S.PositionWorldM={0,0,A[0]};
 const double Half=-A[1]*3.141592653589793/360;S.RotationBodyToWorld={0,std::sin(Half),0,std::cos(Half)};
 S.LinearVelocityWorldMps={A[2],0,0};S.CenterOfMassWorldM=Rotate(S.RotationBodyToWorld,{A[6],0,A[7]});S.CenterOfMassWorldM.Z+=A[0];
 double Axial=0;if(!K::PropellerInflow(S,D,Axial))return 1;
 auto At=[&](double Rpm,P::FOutput& Out){P::FState State;State.Mode=P::EMode::Run;State.ModeSeconds=20;State.OmegaRadps=Rpm*2*3.141592653589793/60;return P::Advance(D.Powerplant,D.AirDensity,Axial,true,A[3],1./180,State,Out);};
 P::FOutput Plant,Low,High;double Lo=50.01,Hi=D.Powerplant.FuelCutRpm;
 if(!At(Lo,Low)||!At(Hi,High)||Low.ShaftAccelerationRadps2<0||High.ShaftAccelerationRadps2>0)return 2;
 for(int I=0;I<50;++I){const double Mid=(Lo+Hi)/2;if(!At(Mid,Plant))return 3;if(Plant.ShaftAccelerationRadps2>0)Lo=Mid;else Hi=Mid;}
 if(!At((Lo+Hi)/2,Plant))return 4;
 K::FCommand Cmd;Cmd.Pitch=static_cast<float>(A[4]);Cmd.Throttle=static_cast<float>(A[3]);Cmd.bEngine=true;
 K::FOutput O;if(!K::Evaluate(S,Cmd,Plant,D,{},0,1./180,O))return 5;
 auto Q=S.RotationBodyToWorld;Q.Y=-Q.Y;const auto T=Rotate(Q,O.TorqueWorldNm),H=Rotate(Q,O.HydroTorqueWorldNm);
 R[0]=O.ForceWorldN.X;R[1]=O.ForceWorldN.Z;R[2]=-T.Y;R[3]=O.BuoyancyN;R[4]=O.PlaningLiftN;R[5]=O.WaterFormAndSkinDragN;R[6]=O.LiftN;R[7]=-H.Y;R[8]=-O.PowerplantTorqueBodyNm.Y;R[9]=Plant.Rpm;R[10]=O.ClampedPanels;
 return 0;
}
