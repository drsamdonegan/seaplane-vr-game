"""Locate the native rock/sand boundary exposed by the water-hidden comparison."""
from pathlib import Path
import collections,hashlib,json,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=ROOT/'artifacts/islands/island_02/shore-depth-v001'
NATIVE=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa04-depth-substrate-1')

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    payload=NATIVE/'low-substrate-triangles.json';meshes=json.loads(payload.read_text());results=[]
    assert json.loads((NATIVE/'result.json').read_text())['result']=='SHORE_DEPTH_SUBSTRATE_INSPECTED'
    for mesh in meshes:
        edges=collections.defaultdict(set)
        for section in mesh['sections']:
            for row in section['triangles']:
                t=[tuple(v) for v in row['vertices_cm']]
                for a,b in zip(t,t[1:]+t[:1]):
                    if max(math.hypot(v[0],v[1]-16116) for v in (a,b))<8000 and min(a[2],b[2])>-400 and max(a[2],b[2])<0:
                        edges[tuple(sorted((a,b)))].add(section['section'])
        boundary=[edge for edge,roles in edges.items() if roles=={0,1}]
        flat=[edge for edge in boundary if all(v[2]==-165 for v in edge)]
        results.append(dict(name=mesh['name'],rock_slot=0,sand_slot=1,submerged_rock_sand_edges=len(boundary),exact_flat_edges_at_minus165cm=len(flat),flat_length_m=sum(math.dist(*edge) for edge in flat)/100,edges_local_cm=boundary))
    materials=json.loads((NATIVE/'materials.json').read_text())
    rock=next(v for k,v in materials.items() if 'Limestone' in k)
    sand=next(v for k,v in materials.items() if 'ShoreSand' in k)
    graph=json.loads((NATIVE/'MI_Island02_Limestone-graph.json').read_text())
    wet=next(n['properties']['code'] for n in graph['nodes'] if n['properties'].get('description')=='Submerged limestone irradiance')
    result=dict(result='NATIVE_SUBMERGED_MATERIAL_BOUNDARY_LOCATED',source_triangles_sha256=sha(payload),native_run=str(NATIVE),records=results,rock=rock,sand=sand,existing_rock_underwater_code=wet,observation='The pale strip persists in the actual water-hidden flank image. This native query locates the long flat rock/sand interface at -1.65m and different submerged colour responses. These are actionable substrate/shape evidence, not proof of one exclusive shading cause.',next='Keep matching depth atlas for the lowered shore. Compare a coherent rock-to-sediment transition and underwater response locally; preserve dry cliff detail. Do not repeat water-depth/refraction tuning as the strip remedy.')
    (HERE/'substrate-analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(result=result['result'],records=[{k:v for k,v in r.items() if k!='edges_local_cm'} for r in results])))

if __name__=='__main__':main()
