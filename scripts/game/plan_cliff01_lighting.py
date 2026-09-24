"""CPU allocation calculation for one source-preserving cliff partition.

This does not author assets or accept a LOD policy. Blender/Unreal verification
and measured native cost must precede any production binding.
"""
from pathlib import Path
import ast, hashlib, json, sys
import numpy as np
import canopy_fbx as F

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_InteriorCliff_01.fbx'
OUT = ROOT/'gates/lightmap-allocation/cliff01-partition-1'


def packer():
    tree = ast.parse((ROOT/'scripts/game/pack_pier_lightmap_charts.py').read_text())
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('charts','pack')]
    scope = {'np': np}
    exec(compile(tree, 'metric_packer', 'exec'), scope)
    return scope['charts'], scope['pack']


def calculate(SOURCE=SOURCE,OUT=OUT,name_prefix='SM_LM_Cliff01',minimum_density=4.1,max_sectors=16,metric_isolated_faces=()):
    assert not OUT.exists(), 'Retain earlier allocation evidence'
    base = F.parse(SOURCE)
    tree, _ = sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(SOURCE))
    geom = next(e for e in F.child(tree,'Objects').elems if e.id == b'Geometry')
    layer = next(e for e in geom.elems if e.id == b'LayerElementUV' and e.props[0] == 1)
    uv = np.asarray(F.child(layer,'UV').props[0]).reshape(-1,2)
    assert F.child(layer,'MappingInformationType').props[0] == b'ByPolygonVertex'
    assert F.child(layer,'ReferenceInformationType').props[0] == b'IndexToDirect'
    uv = uv[np.asarray(F.child(layer,'UVIndex').props[0])].reshape(-1,3,2)
    points = base['vertices_cm'][base['faces']].astype(float)*.01
    # A diagnosed distorted face may receive its own isometric lighting chart.
    # This modifies only the calculated new UV layout; original FBX UV0/UV1 and
    # every source triangle remain the preservation targets during authoring.
    for index in metric_isolated_faces:
        p=points[index];a=p[1]-p[0];b=p[2]-p[0];length=np.linalg.norm(a)
        x=np.dot(b,a)/length;y=np.linalg.norm(np.cross(a,b))/length
        assert length>0 and y>0
        uv[index]=np.array([[0,0],[length,0],[x,y]])+10
    centers = points.mean(1)
    charts, pack = packer()
    rows = []

    def partition(ids, label, depth=0):
        assert depth <= 8 and len(rows) < max_sectors, 'Bounded one-mesh allocation'
        data = dict(vertices=base['vertices_cm']*.01, loops=base['faces'][ids], uv1=uv[ids])
        items = charts(data)
        for c in items:
            p = points[ids[c['faces']]]; q = c['uv']
            a,b = q[:,1]-q[:,0],q[:,2]-q[:,0]
            ua = abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
            wa = np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
            assert np.all(wa>0) and np.all(ua>0), 'Existing valid noncollapsed charts'
            factor = np.sqrt(ua/wa).min()
            c['uv'] /= factor; c['size'] /= factor
        low,high=0.,1024.
        for _ in range(24):
            mid=(low+high)*.5
            if pack(items,1024,mid) is None: high=mid
            else: low=mid
        density=low*.995
        if density < minimum_density:
            assert len(ids)>24, 'No source geometry subdivision'
            axis=int(np.ptp(centers[ids],axis=0).argmax())
            order=np.argsort(centers[ids,axis],kind='stable');mid=len(ids)//2
            partition(ids[order[:mid]],label+'L',depth+1)
            partition(ids[order[mid:]],label+'R',depth+1)
            return
        placements=pack(items,1024,density)
        result=np.empty((len(ids),3,2),np.float32)
        for c in items: result[c['faces']]=(c['uv']*density+placements[c['index']])/1024
        name=name_prefix+'_'+label
        OUT.mkdir(exist_ok=True,parents=True)
        np.savez_compressed(OUT/(name+'.npz'),original_faces=ids,uv2=result.reshape(-1,2))
        area=np.linalg.norm(np.cross(points[ids,1]-points[ids,0],points[ids,2]-points[ids,0]),axis=1).sum()*.5
        rows.append(dict(name=name,triangles=len(ids),area_m2=float(area),charts=len(items),minimum_density_prediction=density,resolution=1024))

    for label,mask in [('Above',centers[:,2]>=0),('Submerged',centers[:,2]<0)]:
        if mask.any():partition(np.flatnonzero(mask),label)
    all_ids=np.concatenate([np.load(OUT/(r['name']+'.npz'))['original_faces'] for r in rows])
    assert np.array_equal(np.sort(all_ids),np.arange(len(points)))
    report=dict(status='ALLOCATION_CALCULATED_NOT_AUTHORED',source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),original_triangles=len(points),sectors=rows,all_original_faces_once=True,metric_isolated_faces=list(metric_isolated_faces),policy='One original surface; partition only on existing triangle boundaries. Native LOD0 retention, draw cost, collision/material preservation, UV overlap/padding and fresh scene review required before acceptance. No unrelated LOD removal.',bake_attempted=False)
    (OUT/'plan.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
    return report


if __name__=='__main__': calculate()
