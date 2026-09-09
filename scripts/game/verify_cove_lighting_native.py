"""Compare every original native cave/cove triangle with its lighting sections."""
from pathlib import Path
import contextlib,io,json
from verify_cliff01_native import verify
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cove-lighting-v1'


def main():
    proof=json.loads((OUT/'manifest.json').read_text());profile=json.loads((ROOT/'scripts/game/cove_lighting_profile.json').read_text());prefix=profile['native_run_prefix'];offset=0;groups=[]
    for i,g in enumerate(proof['groups']):
        n=len(g['sectors']);folders=[ROOT/f'gates/mcp/{prefix}-read-{j}' for j in range(offset,offset+n)]
        with contextlib.redirect_stdout(io.StringIO()):r=verify(OUT/g['name'],ROOT/f'gates/mcp/{prefix}-read-base-{i}',folders,ROOT/f'gates/mcp/{prefix}-colors-1',g['name'])
        offset+=n;groups.append(dict(name=g['name'],**r));print(g['name'],'native PASS',flush=True)
    assert len(groups)==5 and offset==29
    result=dict(status='PASS',groups=groups,production_bound=False,bake_attempted=False);(OUT/'native-verification.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
