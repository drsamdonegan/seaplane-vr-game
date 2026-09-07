#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Engine/StaticMesh.h"
#include "PhysicsEngine/BodySetup.h"

bool USeaplaneAircraftBodyComponent::ConfigureCollisionGeometry(UStaticMesh* Mesh,
    const FVector& LegacyHalfExtentCm, FString& Error)
{
    check(IsInGameThread());
    if (BeforePhysicsStateDestroy.IsBound() || BodyInstance.WeldParent
        || !GetComponentScale().Equals(FVector::OneVector,1e-6)
        || LegacyHalfExtentCm.ContainsNaN() || LegacyHalfExtentCm.GetMin()<=0)
    { Error=TEXT("Collision configuration requires a rigid unwelded body before flight binding"); return false; }
    if (Mesh)
    {
        UBodySetup* Setup=Mesh->GetBodySetup();
        if (!Setup || Setup->GetCollisionTraceFlag()!=CTF_UseSimpleAsComplex
            || Setup->AggGeom.ConvexElems.IsEmpty() || Setup->AggGeom.ConvexElems.Num()>48
            || Setup->AggGeom.GetElementCount()!=Setup->AggGeom.ConvexElems.Num())
        { Error=TEXT("Aircraft collision needs 1..48 simple convex solids and SimpleAsComplex queries"); return false; }
        // Loads the asset's existing cooked data. No runtime decomposition/cook or shared edits.
        Setup->CreatePhysicsMeshes();
        for (const FKConvexElem& Elem:Setup->AggGeom.ConvexElems)
        {
            if (!Elem.GetChaosConvexMesh() || Elem.VertexData.Num()<4 || Elem.VertexData.Num()>128
                || !Elem.GetTransform().Equals(FTransform::Identity,1e-6))
            { Error=TEXT("Aircraft collision has missing cooked convex, unsupported vertices or nonidentity transform"); return false; }
            for (const FVector& Vertex:Elem.VertexData)
                if (Vertex.ContainsNaN()) { Error=TEXT("Nonfinite aircraft collision vertex"); return false; }
        }
    }
    if (Mesh!=CollisionMesh)
    {
        // Retire the old body before replacing its setup. Never let UBoxComponent
        // rewrite the shared StaticMesh asset's aggregate geometry.
        const bool bHadPhysics=IsPhysicsStateCreated();
        if (bHadPhysics) DestroyPhysicsState();
        CollisionMesh=Mesh;
        ShapeBodySetup=nullptr;
        bUseArchetypeBodySetup=false;
        InitBoxExtent(LegacyHalfExtentCm);
        UpdateBodySetup();
        UpdateBounds(); MarkRenderStateDirty();
        if (bHadPhysics) CreatePhysicsState();
    }
    else if (!Mesh) SetBoxExtent(LegacyHalfExtentCm,true);
    Error.Reset(); return true;
}

UBodySetup* USeaplaneAircraftBodyComponent::GetBodySetup()
{
    return CollisionMesh ? CollisionMesh->GetBodySetup() : Super::GetBodySetup();
}
void USeaplaneAircraftBodyComponent::UpdateBodySetup()
{
    if (CollisionMesh) ShapeBodySetup=CollisionMesh->GetBodySetup();
    else Super::UpdateBodySetup();
}
FBoxSphereBounds USeaplaneAircraftBodyComponent::CalcBounds(const FTransform& LocalToWorld) const
{
    return CollisionMesh ? CollisionMesh->GetBounds().TransformBy(LocalToWorld) : Super::CalcBounds(LocalToWorld);
}
FPrimitiveSceneProxy* USeaplaneAircraftBodyComponent::CreateSceneProxy()
{
    // This component owns collision only. Suppress the inherited box wireframe
    // for a compound shape; visible aircraft parts and traversal debug are separate.
    return CollisionMesh ? nullptr : Super::CreateSceneProxy();
}
