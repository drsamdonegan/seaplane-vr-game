#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

// Small, deterministic presentation meshes. Fixed hardware is batched by finish;
// only handles that actually move get a separate component. No collision cooking.
namespace SeaplaneCockpitHardware
{
enum EFinish : uint8 { Paint, Metal, Rubber, Ivory, Red, Brass, Cue, FinishCount };
struct FSection
{
    TArray<FVector> Vertices, Normals;
    TArray<int32> Indices;
    TArray<FProcMeshTangent> Tangents;
};
struct FMesh
{
    FSection Sections[FinishCount];
    FTransform Frame=FTransform::Identity;

    void Triangle(EFinish Finish, FVector A, FVector B, FVector C, FVector NA, FVector NB, FVector NC)
    {
        // Unreal's visible winding is clockwise (the same convention used by
        // KismetProceduralMeshLibrary), opposite the outward vertex normals.
        if(FVector::DotProduct(FVector::CrossProduct(B-A,C-A),NA+NB+NC)>0){Swap(B,C);Swap(NB,NC);}
        auto& S=Sections[Finish];const int32 I=S.Vertices.Num();
        for(const FVector V:{A,B,C})S.Vertices.Add(Frame.TransformPosition(V));
        for(const FVector N:{NA,NB,NC})
        {
            const FVector Normal=Frame.TransformVectorNoScale(N).GetSafeNormal();S.Normals.Add(Normal);
            FVector U,V;Normal.FindBestAxisVectors(U,V);S.Tangents.Add(FProcMeshTangent(U,false));
        }
        S.Indices.Append({I,I+1,I+2});
    }
    void Quad(EFinish Finish,FVector A,FVector B,FVector C,FVector D,FVector N)
    { Triangle(Finish,A,B,C,N,N,N);Triangle(Finish,A,C,D,N,N,N); }

    // Bevelled housing, X depth / Y width / Z height, with eight clipped corners.
    void Plate(EFinish Finish,FVector P,FVector Half,double Bevel=.18)
    {
        const double B=FMath::Min3(Bevel,Half.Y*.3,Half.Z*.3);
        const FVector2D Outline[]={{-Half.Y+B,-Half.Z},{Half.Y-B,-Half.Z},{Half.Y,-Half.Z+B},
            {Half.Y,Half.Z-B},{Half.Y-B,Half.Z},{-Half.Y+B,Half.Z},{-Half.Y,Half.Z-B},{-Half.Y,-Half.Z+B}};
        for(int32 I=0;I<8;++I)
        {
            const auto U=Outline[I],V=Outline[(I+1)%8];
            const FVector A=P+FVector(-Half.X,U.X,U.Y),B0=P+FVector(-Half.X,V.X,V.Y);
            const FVector C=P+FVector(Half.X,V.X,V.Y),D=P+FVector(Half.X,U.X,U.Y);
            Quad(Finish,A,B0,C,D,FVector(0,V.Y-U.Y,U.X-V.X).GetSafeNormal());
            Triangle(Finish,P-FVector(Half.X,0,0),B0,A,-FVector::XAxisVector,-FVector::XAxisVector,-FVector::XAxisVector);
            Triangle(Finish,P+FVector(Half.X,0,0),D,C,FVector::XAxisVector,FVector::XAxisVector,FVector::XAxisVector);
        }
    }

    // Turned metal, nuts, rubber boots and contoured grips share a lathe profile.
    void Lathe(EFinish Finish,FVector P,FVector Axis,const TArray<FVector2D>& Profile,int32 Sides=24)
    {
        Axis.Normalize();FVector U,V;Axis.FindBestAxisVectors(U,V);
        for(int32 J=0;J+1<Profile.Num();++J)
        {
            const FVector2D A=Profile[J],B=Profile[J+1];
            for(int32 I=0;I<Sides;++I)
            {
                const double T0=2*PI*I/Sides,T1=2*PI*(I+1)/Sides;
                const FVector R0=U*FMath::Cos(T0)+V*FMath::Sin(T0),R1=U*FMath::Cos(T1)+V*FMath::Sin(T1);
                const FVector N0=(R0*(B.X-A.X)-Axis*(B.Y-A.Y)).GetSafeNormal();
                const FVector N1=(R1*(B.X-A.X)-Axis*(B.Y-A.Y)).GetSafeNormal();
                const FVector A0=P+Axis*A.X+R0*A.Y,A1=P+Axis*A.X+R1*A.Y;
                const FVector B0=P+Axis*B.X+R0*B.Y,B1=P+Axis*B.X+R1*B.Y;
                Triangle(Finish,A0,B0,B1,N0,N0,N1);Triangle(Finish,A0,B1,A1,N0,N1,N1);
            }
        }
    }
    void Rod(EFinish Finish,FVector A,FVector B,double Radius,int32 Sides=12)
    {
        Lathe(Finish,A,(B-A).GetSafeNormal(),{{0,0},{0,Radius},{(B-A).Size(),Radius},{(B-A).Size(),0}},Sides);
    }
    void Ring(EFinish Finish,FVector P,FVector Axis,double Radius,double Tube,int32 Segments=32,double Start=0,double Sweep=2*PI)
    {
        Axis.Normalize();FVector U,V;Axis.FindBestAxisVectors(U,V);constexpr int32 CrossSections=8;
        for(int32 I=0;I<Segments;++I)for(int32 J=0;J<CrossSections;++J)
        {
            FVector Points[4],Normals[4];
            const int32 Di[]{0,1,1,0},Dj[]{0,0,1,1};
            for(int32 K=0;K<4;++K)
            {
                const double T=Start+Sweep*(I+Di[K])/Segments,S=2*PI*(J+Dj[K])/CrossSections;
                const FVector R=U*FMath::Cos(T)+V*FMath::Sin(T);
                Normals[K]=R*FMath::Cos(S)+Axis*FMath::Sin(S);
                Points[K]=P+R*Radius+Normals[K]*Tube;
            }
            Triangle(Finish,Points[0],Points[1],Points[2],Normals[0],Normals[1],Normals[2]);
            Triangle(Finish,Points[0],Points[2],Points[3],Normals[0],Normals[2],Normals[3]);
        }
    }
    void Screw(FVector P)
    {
        Lathe(Metal,P,-FVector::XAxisVector,{{0,0},{0,.34},{.12,.34},{.18,.24},{.18,0}},12);
        Plate(Rubber,P-FVector(.19,0,0),FVector(.015,.20,.045),.025);
    }
    int32 Apply(UProceduralMeshComponent* Component,const TArray<UMaterialInterface*>& Materials) const
    {
        int32 Triangles=0;
        for(int32 I=0;I<FinishCount;++I)
        {
            const auto& S=Sections[I];if(S.Indices.IsEmpty())continue;
            Component->CreateMeshSection(I,S.Vertices,S.Indices,S.Normals,{}, {}, S.Tangents,false);
            Component->SetMaterial(I,Materials[I]);Triangles+=S.Indices.Num()/3;
        }
        return Triangles;
    }
};
}
