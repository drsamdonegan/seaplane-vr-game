// Offline planning diagnostic. Production force/powerplant code, independent
// rigid-body integrator; no Chaos contacts, command queue or game acceptance.
#include "inputs.h"
#include <algorithm>
#include <cmath>
namespace K=SeaplaneFlightKernel;
namespace P=SeaplanePowerplant;
using V=K::FVec3; using Q=K::FQuat;
V add(V a,V b){return {a.X+b.X,a.Y+b.Y,a.Z+b.Z};}
V sub(V a,V b){return {a.X-b.X,a.Y-b.Y,a.Z-b.Z};}
V mul(V a,double x){return {a.X*x,a.Y*x,a.Z*x};}
V cross(V a,V b){return {a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X};}
V rot(Q q,V v){auto t=mul(cross({q.X,q.Y,q.Z},v),2);return add(v,add(mul(t,q.W),cross({q.X,q.Y,q.Z},t)));}
Q conj(Q q){return {-q.X,-q.Y,-q.Z,q.W};}
Q product(Q a,Q b){return {a.W*b.X+a.X*b.W+a.Y*b.Z-a.Z*b.Y,a.W*b.Y-a.X*b.Z+a.Y*b.W+a.Z*b.X,a.W*b.Z+a.X*b.Y-a.Y*b.X+a.Z*b.W,a.W*b.W-a.X*b.X-a.Y*b.Y-a.Z*b.Z};}
Q normalize(Q q){double n=std::sqrt(q.X*q.X+q.Y*q.Y+q.Z*q.Z+q.W*q.W);return {q.X/n,q.Y/n,q.Z/n,q.W/n};}
struct Sim {K::FTuningSnapshot d=MeasuredTuning();K::FRigidState s;P::FState plant;double time=0;K::FOutput last;};
extern "C" __declspec(dllexport) void* Create(const double* a){
 try {auto* p=new Sim; p->s.PositionWorldM={a[0],a[1],a[2]};p->s.RotationBodyToWorld=normalize({a[3],a[4],a[5],a[6]});
 p->s.CenterOfMassWorldM=add(p->s.PositionWorldM,rot(p->s.RotationBodyToWorld,Com));
 p->s.LinearVelocityWorldMps={a[7],a[8],a[9]};p->s.AngularVelocityWorldRadps={a[10],a[11],a[12]};
 p->plant.OmegaRadps=a[13]*3.141592653589793/30;p->plant.Mode=static_cast<P::EMode>(static_cast<int>(a[14]));return p;
 }catch(...){return nullptr;}
}
extern "C" __declspec(dllexport) void Destroy(void* raw){delete static_cast<Sim*>(raw);}
extern "C" __declspec(dllexport) int Step(void* raw,double dt,int engine,double yaw,double throttle,double pitch,double roll,double* out){
 auto& p=*static_cast<Sim*>(raw);auto& s=p.s;double axial=0;P::FOutput plant;
 if(!K::PropellerInflow(s,p.d,axial))return 1;
 if(!P::Advance(p.d.Powerplant,p.d.AirDensity,axial,engine!=0,throttle,dt,p.plant,plant))return 2;
 K::FCommand cmd;cmd.Yaw=float(yaw);cmd.Throttle=float(throttle);cmd.bEngine=engine!=0;cmd.Pitch=float(pitch);cmd.Roll=float(roll);
 if(!K::Evaluate(s,cmd,plant,p.d,{},p.time,dt,p.last))return 3;
 auto acceleration=mul(p.last.ForceWorldN,1/p.d.MassKg);acceleration.Z-=9.8;
 s.LinearVelocityWorldMps=add(s.LinearVelocityWorldMps,mul(acceleration,dt));
 auto axes=product(s.RotationBodyToWorld,PrincipalAxes);auto torque=rot(conj(axes),p.last.TorqueWorldNm);
 auto alpha=rot(axes,{torque.X/Inertia.X,torque.Y/Inertia.Y,torque.Z/Inertia.Z});
 // Match documented linear velocity decay; gyroscopic-torque option is off in
 // the current body default. These are model assumptions checked by replay.
 s.AngularVelocityWorldRadps=mul(add(s.AngularVelocityWorldRadps,mul(alpha,dt)),std::max(0.,1-.05*dt));
 s.CenterOfMassWorldM=add(s.CenterOfMassWorldM,mul(s.LinearVelocityWorldMps,dt));
 auto w=s.AngularVelocityWorldRadps;double angle=std::sqrt(w.X*w.X+w.Y*w.Y+w.Z*w.Z)*dt;
 double k=angle>1e-12?std::sin(angle/2)*dt/angle:dt/2;
 s.RotationBodyToWorld=normalize(product({w.X*k,w.Y*k,w.Z*k,std::cos(angle/2)},s.RotationBodyToWorld));
 s.PositionWorldM=sub(s.CenterOfMassWorldM,rot(s.RotationBodyToWorld,Com));p.time+=dt;
 if(!K::ValidateRigidState(s))return 4;
 out[0]=s.PositionWorldM.X;out[1]=s.PositionWorldM.Y;out[2]=s.PositionWorldM.Z;
 out[3]=s.RotationBodyToWorld.X;out[4]=s.RotationBodyToWorld.Y;out[5]=s.RotationBodyToWorld.Z;out[6]=s.RotationBodyToWorld.W;
 out[7]=s.LinearVelocityWorldMps.X;out[8]=s.LinearVelocityWorldMps.Y;out[9]=s.LinearVelocityWorldMps.Z;
 out[10]=w.X;out[11]=w.Y;out[12]=w.Z;out[13]=plant.Rpm;out[14]=int(plant.Mode);out[15]=p.last.WetProbes;
 out[16]=p.last.ThrustN;out[17]=p.last.TorqueWorldNm.Z;out[18]=p.time;
 return 0;
}
