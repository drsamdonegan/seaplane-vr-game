#include "Water/WaveEval.generated.h"
#include "Water/WaveRenderSnapshot.h"
#include "WaveEval.float.generated.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace W=SeaplaneWaterWaves;
namespace F=SeaplaneWaterWavesFloat;
#include "wave_fields.generated.h"
static int Checks=0;
static void Require(bool V) { ++Checks; if (!V) throw std::runtime_error("wave host control failed at "+std::to_string(Checks)); }
static bool Near(double A,double B,double E=1e-10) { return std::abs(A-B)<=E; }
static void Match(const W::FWaterWaveSample& A,const W::FWaterWaveSample& B,double E=1e-10)
{
    Require(Near(A.HeightM,B.HeightM,E) && Near(A.NormalX,B.NormalX,E) && Near(A.NormalY,B.NormalY,E)
        && Near(A.VelocityX,B.VelocityX,E) && Near(A.VelocityY,B.VelocityY,E) && Near(A.VelocityZ,B.VelocityZ,E));
}
int main()
{
    try
    {
        auto S=W::SeaplaneWaveDefaults(); W::FWaterWaveSample O,A,B; Require(W::SeaplaneWaveValidate(S));
        auto Zero=S; for (W::WUInt I=0; I<Zero.WaveCount; ++I) Zero.Waves[I].AmplitudeM=0;
        for (double X : {-200.,0.,32.,90.,1000.})
        {
            Require(Zero.Evaluate(X,35,2,O));
            Require(O.HeightM==Zero.SeaLevelM && O.NormalX==0 && O.NormalY==0 && O.NormalZ==1
                && O.VelocityX==0 && O.VelocityY==0 && O.VelocityZ==0);
        }
        auto Single=S;Single.WaveCount=1;Single.Waves[0].CalmResponse=Single.Waves[0].ChannelResponse=Single.Waves[0].OpenResponse=1;
        const auto& Wave=Single.Waves[0];const double Period=W::SeaplaneWaveTwoPi/Wave.AngularFrequencyRadps;
        const double Length=W::SeaplaneWaveTwoPi/Wave.WaveNumberPerM;
        Require(Single.Evaluate(19,45,3,A) && Single.Evaluate(19,45,3+Period,B));Match(A,B);
        Require(Single.Evaluate(19+Length*Wave.DirectionX,45+Length*Wave.DirectionY,3,B));Match(A,B);
        auto Bad=S;Bad.WaveCount=9;Require(!Bad.Evaluate(0,0,0,O));
        Bad=S;Bad.WaveCount=0;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.Waves[0].Steepness=.1;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.Waves[0].DirectionX=2;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.SchemaDigest[0]^=1;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.LagoonOuterRadiusM=Bad.LagoonInnerRadiusM;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.ChannelOuterHalfWidthM=Bad.ChannelInnerHalfWidthM;Require(!W::SeaplaneWaveValidate(Bad));
        Bad=S;Bad.Waves[0].AmplitudeM=std::numeric_limits<double>::quiet_NaN();Require(!W::SeaplaneWaveValidate(Bad));
        Require(!S.Evaluate(std::numeric_limits<double>::infinity(),0,0,O));
        Require(!S.Evaluate(0,0,std::numeric_limits<double>::quiet_NaN(),O));
        Require(O.HeightM==0 && O.NormalZ==1 && O.VelocityZ==0);
        Require(!S.Evaluate(1e300,1e300,1e300,O));
        Require(O.HeightM==0 && O.NormalZ==1 && O.VelocityZ==0);
        double RebaseError=0,FloatError=0,DerivativeError=0,ContinuityError=0;
        const double Times[]={0,.25,1,2,7,11,17,31};
        const double Points[][2]={{0,0},{32,0},{110,0},{0,25},{0,95},{12,65},{24,65},{-12,65},{-24,65},{30,50},{75,0}};
        for (const auto& P:Points) for (double T:Times)
        {
            Require(S.Evaluate(P[0],P[1],T,O));
            const double E=1e-4;
            Require(S.Evaluate(P[0]+E,P[1],T,A) && S.Evaluate(P[0]-E,P[1],T,B));
            DerivativeError=std::max(DerivativeError,std::abs((A.HeightM-B.HeightM)/(2*E)-O.HeightDx));
            ContinuityError=std::max(ContinuityError,std::abs(A.NormalX-B.NormalX));
            Require(S.Evaluate(P[0],P[1]+E,T,A) && S.Evaluate(P[0],P[1]-E,T,B));
            DerivativeError=std::max(DerivativeError,std::abs((A.HeightM-B.HeightM)/(2*E)-O.HeightDy));
            ContinuityError=std::max(ContinuityError,std::abs(A.VelocityZ-B.VelocityZ));
            Require(S.Evaluate(P[0],P[1],T+E,A) && S.Evaluate(P[0],P[1],T-E,B));
            DerivativeError=std::max(DerivativeError,std::abs((A.HeightM-B.HeightM)/(2*E)-O.HeightDt));
            Require(Near(O.VelocityZ,O.HeightDt+O.VelocityX*O.HeightDx+O.VelocityY*O.HeightDy));
            Require(Near(O.NormalX*O.NormalX+O.NormalY*O.NormalY+O.NormalZ*O.NormalZ,1));
            Require(O.Exposure>=-1e-12 && O.Exposure<=1+1e-12);
        }
        Require(DerivativeError<1e-7 && ContinuityError<.001);
        for (double Anchor : {0.,1000.,1e6,1e9}) for (double T:Times)
        {
            W::FWaveRenderSnapshot Render;
            Require(W::BuildRenderSnapshot(S,Anchor,-Anchor,T+1e6,Render));
            auto Floats=ToFloat(Render.LocalCoefficients);
            Require(F::SeaplaneWaveValidate(Floats));
            for (double D : {-32.,0.,17.,250.})
            {
                Require(S.Evaluate(Anchor+D,-Anchor+D,T+1e6+.125,A));
                Require(Render.LocalCoefficients.Evaluate(D,D,.125,B));
                RebaseError=std::max(RebaseError,std::abs(A.HeightM-B.HeightM));
                F::FWaterWaveSample FO;
                Require(Floats.Evaluate(static_cast<float>(D),static_cast<float>(D),.125f,FO));
                FloatError=std::max(FloatError,std::abs(FO.HeightM-A.HeightM));
            }
        }
        Require(RebaseError<1e-6 && FloatError<.0001);
        // Coordinate-basis shift must retain phase and shelter at the same physical point.
        auto Shifted=S;const double Shift=1e9;
        Shifted.PhaseOriginX+=Shift; Shifted.PhaseOriginY-=Shift;
        Shifted.LagoonCenterX+=Shift; Shifted.LagoonCenterY-=Shift;
        Shifted.ChannelStartX+=Shift; Shifted.ChannelStartY-=Shift;
        for (const auto& P:Points)
        {
            W::FWaveRenderSnapshot ShiftRender;
            Require(S.Evaluate(P[0],P[1],17,A));
            Require(Shifted.Evaluate(P[0]+Shift,P[1]-Shift,17,B));Match(A,B,1e-7);
            Require(W::BuildRenderSnapshot(Shifted,Shift,-Shift,17,ShiftRender));
            auto Floats=ToFloat(ShiftRender.LocalCoefficients); F::FWaterWaveSample FO;
            Require(Floats.Evaluate(static_cast<float>(P[0]),static_cast<float>(P[1]),0,FO));
            Require(Near(A.HeightM,FO.HeightM,.0001) && Near(A.NormalX,FO.NormalX,.0001) && Near(A.VelocityZ,FO.VelocityZ,.0001));
        }
        W::FWaveRenderSnapshot Render{};Render.AnchorWorldXM=42;
        Require(!W::BuildRenderSnapshot(Bad,0,0,0,Render) && Render.AnchorWorldXM==42);
        const auto Start=std::chrono::steady_clock::now();double Sink=0;
        for (int I=0;I<100000;++I) { Require(S.Evaluate(I%16,I%31,I*.001,O)); Sink+=O.HeightM; }
        const double Elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-Start).count();
        Require(std::isfinite(Sink));
        std::cout << std::setprecision(17) << "controls " << Checks << ' ' << DerivativeError << ' ' << ContinuityError
            << ' ' << RebaseError << ' ' << FloatError << ' ' << Elapsed << '\n';
        double X,Y,T;
        while (std::cin >> X >> Y >> T)
        {
            Require(S.Evaluate(X,Y,T,O));WriteSample(O);std::cout << '\n';
        }
        return 0;
    }
    catch (const std::exception& E) { std::cerr << E.what() << '\n'; return 1; }
}
