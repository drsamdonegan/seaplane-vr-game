#include "Flight/SeaplaneFlightKernel.h"
#include <algorithm>
#include <array>
#include <cmath>

namespace SeaplaneFlightKernel
{
namespace
{
FVec3 Add(FVec3 A,FVec3 B) { return {A.X+B.X,A.Y+B.Y,A.Z+B.Z}; }
FVec3 Sub(FVec3 A,FVec3 B) { return {A.X-B.X,A.Y-B.Y,A.Z-B.Z}; }
FVec3 Mul(FVec3 A,double K) { return {A.X*K,A.Y*K,A.Z*K}; }
FVec3 Cross(FVec3 A,FVec3 B) { return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X}; }
double Dot(FVec3 A,FVec3 B) { return A.X*B.X+A.Y*B.Y+A.Z*B.Z; }
FVec3 V(FBuoyancyVertex A) { return {A.X,A.Y,A.Z}; }
FVec3 Rotate(FQuat Q,FVec3 P)
{
    const FVec3 Axis{Q.X,Q.Y,Q.Z}, T=Mul(Cross(Axis,P),2);
    return Add(Add(P,Mul(T,Q.W)),Cross(Axis,T));
}
bool Basic(const FBuoyancyGeometry& G)
{
    if (G.Version==0) return G.VertexCount==0 && G.TriangleCount==0 && G.TotalVolumeM3==0;
    if (G.Version!=1 || G.VertexCount<4 || G.VertexCount>MaxBuoyancyVertices
        || G.TriangleCount<4 || G.TriangleCount>MaxBuoyancyTriangles) return false;
    for (std::uint32_t I=0;I<G.VertexCount;++I)
    {
        const auto P=G.Vertices[I];
        if (!std::isfinite(P.X) || !std::isfinite(P.Y) || !std::isfinite(P.Z)) return false;
    }
    for (std::uint32_t I=0;I<G.TriangleCount;++I)
    {
        const auto T=G.Triangles[I];
        if (T.A>=G.VertexCount || T.B>=G.VertexCount || T.C>=G.VertexCount
            || T.A==T.B || T.A==T.C || T.B==T.C) return false;
    }
    return true;
}
void Integrate(FVec3 A,FVec3 B,FVec3 C,double& Volume,FVec3& First)
{
    const double D=Dot(A,Cross(B,C))/6.0;
    Volume+=D; First=Add(First,Mul(Add(Add(A,B),C),D/4.0));
}
}

bool ValidateBuoyancyGeometry(const FBuoyancyGeometry& G) noexcept
{
    return Basic(G) && (G.Version==0 || (std::isfinite(G.TotalVolumeM3) && G.TotalVolumeM3>0));
}

bool PrepareBuoyancyGeometry(FBuoyancyGeometry& G) noexcept
{
    if (!Basic(G)) return false;
    if (G.Version==0) return true;
    std::array<std::uint32_t,MaxBuoyancyTriangles*3> Edges{};
    std::array<std::uint16_t,MaxBuoyancyVertices> Parent{};
    std::array<bool,MaxBuoyancyVertices> Used{};
    for (std::uint32_t I=0;I<G.VertexCount;++I) Parent[I]=static_cast<std::uint16_t>(I);
    const auto Root=[&Parent](std::uint16_t I) { while (Parent[I]!=I) I=Parent[I]; return I; };
    for (std::uint32_t I=0;I<G.TriangleCount;++I)
    {
        const auto T=G.Triangles[I];
        const FVec3 N=Cross(Sub(V(G.Vertices[T.B]),V(G.Vertices[T.A])),Sub(V(G.Vertices[T.C]),V(G.Vertices[T.A])));
        if (!std::isfinite(Dot(N,N)) || Dot(N,N)<=1e-20) return false;
        const std::uint16_t Ids[]{T.A,T.B,T.C};
        for (std::uint32_t J=0;J<3;++J)
        {
            const auto A=Ids[J], B=Ids[(J+1)%3]; Used[A]=true;
            Parent[Root(B)]=Root(A);
            Edges[I*3+J]=(std::uint32_t(std::min(A,B))<<17)|(std::uint32_t(std::max(A,B))<<1)|(A<B?0u:1u);
        }
    }
    const auto Count=G.TriangleCount*3;
    if (Count%2) return false;
    std::sort(Edges.begin(),Edges.begin()+Count);
    for (std::uint32_t I=0;I<Count;I+=2)
        if ((Edges[I]&~1u)!=(Edges[I+1]&~1u) || (Edges[I]^Edges[I+1])!=1u
            || (I+2<Count && (Edges[I]&~1u)==(Edges[I+2]&~1u))) return false;
    std::array<double,MaxBuoyancyVertices> Volumes{};
    for (std::uint32_t I=0;I<G.TriangleCount;++I)
    {
        const auto T=G.Triangles[I];
        Volumes[Root(T.A)]+=Dot(V(G.Vertices[T.A]),Cross(V(G.Vertices[T.B]),V(G.Vertices[T.C])))/6.0;
    }
    double Total=0;
    for (std::uint32_t I=0;I<G.VertexCount;++I)
    {
        if (!Used[I]) return false;
        if (Parent[I]!=I) continue;
        if (!std::isfinite(Volumes[I]) || Volumes[I]<=1e-12) return false;
        Total+=Volumes[I];
    }
    if (!std::isfinite(Total) || Total<=0) return false;
    G.TotalVolumeM3=Total;
    return true;
}

bool SubmergedBuoyancyVolume(const FRigidState& S,const FBuoyancyGeometry& G,
    double WaterHeightM,FBuoyancyVolume& Out) noexcept
{
    Out={};
    if (!ValidateRigidState(S) || !ValidateBuoyancyGeometry(G) || G.Version!=1 || !std::isfinite(WaterHeightM)) return false;
    // Local XY removes large-world cancellation. The cut plane passes through the
    // tetrahedral integration origin, so its closing cap contributes zero moment.
    const double Height=S.PositionWorldM.Z-WaterHeightM;
    if (!std::isfinite(Height)) return false;
    std::array<FVec3,MaxBuoyancyVertices> Points{};
    double MinZ=1e300,MaxZ=-1e300;
    for (std::uint32_t I=0;I<G.VertexCount;++I)
    {
        Points[I]=Rotate(S.RotationBodyToWorld,V(G.Vertices[I]));
        MinZ=std::min(MinZ,Points[I].Z); MaxZ=std::max(MaxZ,Points[I].Z);
    }
    if (MinZ+Height>=0) return true;
    const bool Full=MaxZ+Height<=0;
    if (!Full) for (std::uint32_t I=0;I<G.VertexCount;++I) Points[I].Z+=Height;
    double Volume=0; FVec3 First{};
    for (std::uint32_t I=0;I<G.TriangleCount;++I)
    {
        const auto T=G.Triangles[I];
        const FVec3 Input[]{Points[T.A],Points[T.B],Points[T.C]};
        if (Full) { Integrate(Input[0],Input[1],Input[2],Volume,First); continue; }
        FVec3 Clipped[4]{}; std::uint32_t Count=0;
        for (std::uint32_t J=0;J<3;++J)
        {
            const auto A=Input[J], B=Input[(J+1)%3];
            const bool InA=A.Z<=0, InB=B.Z<=0;
            if (InA) Clipped[Count++]=A;
            if (InA!=InB)
            {
                auto Cut=Add(A,Mul(Sub(B,A),-A.Z/(B.Z-A.Z))); Cut.Z=0;
                Clipped[Count++]=Cut;
            }
        }
        for (std::uint32_t J=1;J+1<Count;++J) Integrate(Clipped[0],Clipped[J],Clipped[J+1],Volume,First);
    }
    const double Tolerance=1e-9*std::max(1.0,G.TotalVolumeM3);
    if (!std::isfinite(Volume) || Volume < -Tolerance || Volume>G.TotalVolumeM3+Tolerance) return false;
    if (Volume<=1e-12) return true;
    const FVec3 Center=Sub(Mul(First,1.0/Volume),{0,0,Full?0:Height});
    if (!std::isfinite(Center.X) || !std::isfinite(Center.Y) || !std::isfinite(Center.Z)) return false;
    Out.VolumeM3=std::clamp(Volume,0.0,G.TotalVolumeM3); Out.CenterRelativeWorldM=Center;
    return true;
}
}
