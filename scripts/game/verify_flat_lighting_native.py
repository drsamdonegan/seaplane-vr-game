"""Verify every native flat-surface LOD without treating low density as accepted."""
from pathlib import Path
import contextlib,io,json
from verify_cliff01_native import verify
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/flat-lighting-v1'


def main():
    profile=json.loads((ROOT/'scripts/game/flat_lighting_profile.json').read_text());prefix=profile['prefix'];results=[];index=0;group_index=0
    for batch in ['nav','plateau']:
        rows=json.loads((SOURCE/batch/'manifest.json').read_text())['rows']
        for original_name in dict.fromkeys(r['original_name'] for r in rows):
            group=[r for r in rows if r['original_name']==original_name]
            for row in group:
                folder=ROOT/f'gates/mcp/{prefix}-pair-{index}'
                receipt=json.loads((folder/'result.json').read_text());assert receipt['result']=='FLAT_PAIR_'+str(index)+'_PASS'
                with contextlib.redirect_stdout(io.StringIO()):
                    proof=verify(SOURCE/batch/row['name'],folder/'base',[folder/'candidate'],folder,row['object_name'],resolution=row['resolution'],minimum_density=None)
                results.append(dict(name=row['name'],lod=row['lod'],**proof));index+=1
            print(original_name,'all native LODs PASS',flush=True);group_index+=1
    assert index==36 and group_index==15
    proof=dict(status='PASS',lods=results,allocation_accepted=False,production_bound=False,bake_attempted=False,scope='Geometry, winding, full render basis, original material UVs, colours and new lighting UV/padding. Large flat-surface densities explicitly recorded; allocation and baked visual quality still require review.')
    (SOURCE/'native-verification.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':main()
