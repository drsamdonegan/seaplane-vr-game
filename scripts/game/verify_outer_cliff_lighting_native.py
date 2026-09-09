"""Compare all original native outer-cliff surfaces with the lighting sections."""
from pathlib import Path
import argparse,contextlib,io,json
from verify_cliff01_native import verify
ROOT=Path(__file__).resolve().parents[2]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('group',choices=['nav','rear_l']);args=parser.parse_args()
    source=ROOT/'artifacts/environment/outer-cliff-lighting-v1'/args.group
    profile=json.loads((ROOT/'scripts/game'/('outer_cliff_lighting_'+args.group+'_profile.json')).read_text());prefix=profile['native_run_prefix']
    proof=json.loads((source/'manifest.json').read_text());groups=[];offset=0
    for i,g in enumerate(proof['groups']):
        n=len(g['sectors']);folders=[ROOT/f'gates/mcp/{prefix}-read-{j}' for j in range(offset,offset+n)]
        with contextlib.redirect_stdout(io.StringIO()):r=verify(source/g['name'],ROOT/f'gates/mcp/{prefix}-read-base-{i}',folders,ROOT/f'gates/mcp/{prefix}-colors-1',g['name'])
        offset+=n;groups.append(dict(name=g['name'],**r));print(g['name'],'native PASS',flush=True)
    assert (len(groups),offset)==((1,20) if args.group=='rear_l' else (6,71))
    (source/'native-verification.json').write_text(json.dumps(dict(status='PASS',groups=groups,production_bound=False,bake_attempted=False),indent=2)+'\n')


if __name__=='__main__':main()
