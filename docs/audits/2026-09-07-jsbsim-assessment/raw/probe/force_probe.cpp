// Isolated DLL/API assessment. This is not a production flight model or a Chaos adapter.
#include "FGFDMExec.h"
#include "initialization/FGInitialCondition.h"
#include "models/FGAerodynamics.h"
#include "models/FGAuxiliary.h"
#include "models/FGAtmosphere.h"
#include "models/FGFCS.h"
#include "models/FGPropagate.h"
#include <array>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <memory>
#include <stdexcept>

using namespace JSBSim;
constexpr double Dt=1.0/180.0, FtM=0.3048, LbfN=4.4482216152605, LbftNm=1.3558179483314004;

void Check(bool ok, const char* msg) { if (!ok) throw std::runtime_error(msg); }
void Near(double actual, double expected, const char* msg) {
  Check(std::isfinite(actual) && std::abs(actual-expected)<=1e-9*(1+std::abs(expected)), msg);
}

// Only scalar/vector fields: never copy FGPropagate::VehicleState, which contains deques.
struct Frozen {
  FGColumnVector3 location, uvw, pqr;
  FGQuaternion attitude;
  explicit Frozen(const FGPropagate& p) : location(p.GetLocation()), uvw(p.GetUVW()),
    pqr(p.GetPQR()), attitude(p.GetQuaternionECI()) {}
  void AssertSame(const FGPropagate& p) const {
    for(int i=1;i<=3;++i) {
      Check(location(i)==p.GetLocation()(i), "JSBSim location advanced");
      Check(uvw(i)==p.GetUVW()(i), "JSBSim velocity advanced");
      Check(pqr(i)==p.GetPQR()(i), "JSBSim rates advanced");
    }
    for(int i=1;i<=4;++i) Check(attitude(i)==p.GetQuaternionECI()(i), "JSBSim attitude advanced");
  }
};

struct Instance {
  FGFDMExec exec;
  std::shared_ptr<FGAuxiliary> aux;
  std::shared_ptr<FGAerodynamics> aero;
  std::shared_ptr<FGFCS> fcs;
  std::unique_ptr<Frozen> initial;
  explicit Instance(const char* root) {
    exec.SetDebugLevel(0); exec.DisableOutput(); exec.DisableInput(); exec.Setdt(Dt);
    exec.SetRootDir(SGPath(root)); exec.SetAircraftPath(SGPath("aircraft"));
    Check(exec.LoadModel("force_fixture"), "fixture model did not load");
    exec.GetIC()->SetAltitudeASLFtIC(1000.0); exec.GetIC()->SetUBodyFpsIC(0.0);
    Check(exec.RunIC(), "fixture initial condition failed");
    aux=exec.GetAuxiliary(); aero=exec.GetAerodynamics(); fcs=exec.GetFCS();
    initial=std::make_unique<Frozen>(*exec.GetPropagate());
  }
  // Public model API only; never FGFDMExec::Run, FGPropagate::Run, ground, gravity,
  // propulsion or output. The standalone host supplies all changing kinematic values.
  void Step(double speedMps, double beta, double command, double densitySlugFt3) {
    exec.IncrTime();
    auto& a=aux->in;
    a.Density=densitySlugFt3;
    a.vUVW={speedMps/FtM*std::cos(beta), speedMps/FtM*std::sin(beta), 0};
    a.vUVWdot={0,0,0}; a.vPQR={0.1,0.2,0.3}; a.vPQRi=a.vPQR;
    a.vPQRidot={0,0,0}; a.TotalWindNED={0,0,0}; a.TurbPQR={0,0,0};
    a.vVel=a.vUVW; a.vBodyAccel={0,0,0}; a.DistanceAGL=1000;
    Check(!aux->Run(false), "auxiliary model skipped");
    fcs->SetDeCmd(command);
    Check(!fcs->Run(false), "FCS model skipped");
    auto& b=aero->in;
    b.Alpha=aux->Getalpha(); b.Beta=aux->Getbeta(); b.Vt=aux->GetVt(); b.Qbar=aux->Getqbar();
    b.Tw2b=aux->GetTw2b(); b.Tb2w=aux->GetTb2w(); b.RPBody={1,2,3};
    Check(!aero->Run(false), "aerodynamics model skipped");
    initial->AssertSame(*exec.GetPropagate());
  }
  double Lag() { return exec.GetPropertyValue("fcs/probe-lag"); }
};

int main(int argc,char** argv) {
  try {
    Check(argc==2, "usage force_probe FIXTURE_ROOT");
    Instance driven(argv[1]), neutral(argv[1]);
    constexpr double density=0.002376892406675;
    double maxError=0;
    const auto start=std::chrono::steady_clock::now();
    std::cout<<std::setprecision(17)<<"frame,time,speed_mps,beta,lag,fx_lbf,fy_lbf,fz_lbf,mx_cg_lbft,my_cg_lbft,mz_cg_lbft\n";
    for(int frame=0;frame<10800;++frame) {
      const double speed=20.0+(frame%101)*0.3, beta=(frame%2 ? .1 : -.1);
      driven.Step(speed,beta,1.0,density);
      neutral.Step(speed,-beta,0.0,density);
      const double lag=driven.Lag();
      Near(neutral.Lag(),0,"FCS state crossed instances");
      const FGColumnVector3 f(1+density*(speed/FtM)*(speed/FtM),2+beta,3+lag);
      // Deliberately independent explicit cross product of r=(1,2,3) feet with F.
      const FGColumnVector3 m(4.1+2*f(3)-3*f(2),5.2+3*f(1)-f(3),6.3+f(2)-2*f(1));
      const auto& actualF=driven.aero->GetForces();
      const auto& actualM=driven.aero->GetMoments();
      for(int i=1;i<=3;++i) {
        Near(actualF(i),f(i),"same-step force dependency mismatch");
        Near(actualM(i),m(i),"CG moment mismatch");
        maxError=std::max(maxError,std::abs(actualF(i)-f(i)));
      }
      // Reflection from JSBSim forward/right/down to Unreal forward/right/up.
      // Forces are polar vectors; moments/rates are axial vectors.
      const FGColumnVector3 ueF(actualF(1)*LbfN,actualF(2)*LbfN,-actualF(3)*LbfN);
      const FGColumnVector3 ueM(-actualM(1)*LbftNm,-actualM(2)*LbftNm,actualM(3)*LbftNm);
      const FGColumnVector3 ueR(FtM,2*FtM,-3*FtM);
      const FGColumnVector3 ueMrc(-4.1*LbftNm,-5.2*LbftNm,6.3*LbftNm);
      const auto crossCheck=ueMrc+ueR*ueF;
      for(int i=1;i<=3;++i) Near(ueM(i),crossCheck(i),"axial reflection or unit conversion mismatch");
      if(frame==0||frame==1||frame==179||frame==359||frame==10799)
        std::cout<<frame<<','<<driven.exec.GetSimTime()<<','<<speed<<','<<beta<<','<<lag<<','
          <<actualF(1)<<','<<actualF(2)<<','<<actualF(3)<<','<<actualM(1)<<','<<actualM(2)<<','<<actualM(3)<<'\n';
      if(frame==0) Check(lag>0 && lag<.02,"first control sample was frozen or snapped");
      if(frame==179) Check(lag>.85 && lag<.88,"fixed-dt lag response out of expected band");
    }
    Near(driven.exec.GetSimTime(),60,"positive substep time did not advance");
    const double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    std::cout<<"RESULT PASS steps_per_instance=10800 instances=2 duration_s="<<seconds
      <<" max_force_error_lbf="<<maxError<<" pose_integrations=0 allocation_instrumentation=false\n";
    // A separate compatibility diagnostic prompted by FGFCSComponent's cached dt.
    // Changing executive dt does not update a constant-coefficient filter's dt.
    Instance halfStep(argv[1]);
    halfStep.exec.Setdt(Dt/2.0);
    for(int i=0;i<180;++i) halfStep.Step(20,0,1,density);
    const double ideal=1.0-std::exp(-2.0*halfStep.exec.GetSimTime());
    Near(halfStep.exec.GetSimTime(),0.5,"half-step executive clock");
    Check(std::abs(halfStep.Lag()-ideal)>0.2,"expected cached-filter-timestep mismatch absent");
    std::cout<<"TIMESTEP_INCOMPATIBILITY_DEMONSTRATED sim_time="<<halfStep.exec.GetSimTime()
      <<" lag="<<halfStep.Lag()<<" expected_continuous_lag="<<ideal
      <<" absolute_error="<<std::abs(halfStep.Lag()-ideal)<<'\n';
    return 0;
  } catch(const std::exception& e) { std::cerr<<"RESULT FAIL "<<e.what()<<'\n'; return 1; }
}
