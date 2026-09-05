"""Host correspondence for the three MCP-imported clearance meshes."""
import hashlib
import json
from pathlib import Path
import numpy as np
from verify_navigation_import import read_binary, compare

ROOT=Path(__file__).resolve().parents[2]
BUNDLE=ROOT/'artifacts/navigation/gangway-clearance-v1/cycle-2'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    receipt=ROOT/'gates/mcp/p2-clearance-import-2/result.json'
    imported=json.loads(receipt.read_text(encoding='utf-8'))
    manifest=json.loads((BUNDLE/'exports-3.json').read_text(encoding='utf-8'))
    assert imported['result']=='NATIVE_READBACK_PENDING_HOST_COMPARISON'
    result={'result':'FAIL','import_sha256':sha(receipt),'manifest_sha256':sha(BUNDLE/'exports-3.json'),'assets':{}}
    for name,row in manifest['assets'].items():
        native=imported['assets'][name]['readbacks'][0]
        assert sha(native['file'])==native['sha256']
        data=np.load(BUNDLE/(name+'.npz'),allow_pickle=False)
        normals=np.load(BUNDLE/(name+'-normals.npy'),allow_pickle=False)
        comparisons={stage:compare(data,actual,channels,stage,row['uv_channels'],normals)
                     for stage,(actual,channels) in zip(('source','render'),read_binary(native['file']))}
        result['assets'][name]=comparisons
    result['result']='PASS'
    output=ROOT/'gates/p2-gangway-clearance/corner-comparison.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))
if __name__=='__main__': main()
