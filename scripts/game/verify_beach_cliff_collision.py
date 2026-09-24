"""Host verification of every shared aircraft-volume triangle imported through MCP."""
from pathlib import Path
import json,gzip,hashlib,argparse
import numpy as np
from verify_pier_lightmap_exports import geometry
from verify_pier_lightmap_native import matched
ROOT=Path(__file__).resolve().parents[2]

def main(run,output):
    p=json.loads((ROOT/'scripts/game/continuous_cliff_native.json').read_text())
    source=ROOT/p['aircraft_collision_source'];fbx=source/'COLV_BeachCliff_02.fbx'
    manifest=json.loads((source/'manifest.json').read_text());assert hashlib.sha256(fbx.read_bytes()).hexdigest()==manifest['fbx_sha256']
    folder=ROOT/'gates/mcp'/run;receipt=json.loads((folder/'result.json').read_text());assert receipt['result']=='CONTINUOUS_CLIFF_COLLISION_READ_PASS'
    f,_=geometry(fbx,allow_unmaterialed=True);wanted=f['vertices_cm'][f['faces']]*[1,-1,1];checks={}
    for stage in ['source','render']:
        file=folder/('collision-'+stage+'.json.gz');actual=np.asarray(json.loads(gzip.decompress(file.read_bytes()))['triangles'])
        a,b=matched(wanted,actual);error=float(np.abs(a-b).max());assert error<.02 and len(actual)==manifest['triangles']
        checks[stage]=dict(triangles=len(actual),position_error_cm=error,oriented_topology=True,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    result=dict(result='PASS',fbx_sha256=manifest['fbx_sha256'],checks=checks,source_shape_metrics=manifest['metrics'],scope='Complete shared aircraft-volume source/render transport, plus independently checked source approximation and preserved adjacent coverage. Not a played journey.')
    out=ROOT/output;assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--run',required=True);parser.add_argument('--output',required=True);args=parser.parse_args();main(args.run,args.output)
