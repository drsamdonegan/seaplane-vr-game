#include "Flight/SeaplaneFlightKernel.h"
namespace K=SeaplaneFlightKernel;
namespace { K::FBuoyancyGeometry Geometry; }
extern "C" __declspec(dllexport) int SetGeometry(const float* V,int NV,const unsigned short* T,int NT)
{
    if (NV<0 || NV>int(K::MaxBuoyancyVertices) || NT<0 || NT>int(K::MaxBuoyancyTriangles)) return 1;
    Geometry={}; Geometry.Version=1; Geometry.VertexCount=NV; Geometry.TriangleCount=NT;
    for (int I=0;I<NV;++I) Geometry.Vertices[I]={V[I*3],V[I*3+1],V[I*3+2]};
    for (int I=0;I<NT;++I) Geometry.Triangles[I]={T[I*3],T[I*3+1],T[I*3+2]};
    return K::PrepareBuoyancyGeometry(Geometry)?0:2;
}
extern "C" __declspec(dllexport) int GeometryProbe(const double* A,double* R)
{
    K::FRigidState S; S.PositionWorldM={1e9,-1e9,A[0]}; S.RotationBodyToWorld={A[1],A[2],A[3],A[4]};
    K::FBuoyancyVolume V;
    if (!K::SubmergedBuoyancyVolume(S,Geometry,A[5],V)) return 1;
    R[0]=V.VolumeM3; R[1]=V.CenterRelativeWorldM.X; R[2]=V.CenterRelativeWorldM.Y; R[3]=V.CenterRelativeWorldM.Z;
    return 0;
}
