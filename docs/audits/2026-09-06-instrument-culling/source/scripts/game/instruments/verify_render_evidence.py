"""Verify retained native observations for the instrument culling correction."""
import hashlib
import json
from pathlib import Path
from verify_evidence import equal, stable

ROOT=Path(__file__).resolve().parents[3]


def read(path): return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def run(name): return read('gates/mcp/p2-instrument-render-'+name+'/result.json')


def main():
    original=read('gates/mcp/p2-instruments-scene-apply-1/world-after.json')
    fresh=read('gates/mcp/p2-instrument-render-scene-fresh-3/world-before.json')
    equal(stable(original),stable(fresh),'fresh saved world')
    scene=run('scene-fresh-3')
    assert scene['result']=='VERIFIED' and scene['protected_unchanged']
    content=ROOT/'unreal/SeaplaneVR/Content'
    hashes=run('hide-panel')['saved_hashes']
    for path,digest in hashes.items():
        assert hashlib.sha256((content/path).read_bytes()).hexdigest()==digest,path
    controls=('hide-panel','restore-panel','isolate','restore-aircraft','hide-well','restore-well',
              'occlusion-off','occlusion-restored')
    for name in controls:
        row=run(name)
        assert row['saved_unchanged'] and row['after']['presenter_ready'] and row['after']['presenter_valid']
        assert not row['after']['error'] and row['before']['panel']==row['after']['panel']
    assert run('isolate')['other_hidden_before']==run('restore-aircraft')['other_hidden_after']
    assert run('occlusion-off')['occlusion_queries']=={'before':True,'after':False}
    assert run('occlusion-restored')['occlusion_queries']=={'before':False,'after':True}
    for name in ('fresh-occlusion','final-occlusion','game-occlusion-4'):
        cvars=json.loads(read('gates/p2-instrument-render/'+name+'.json')['returnValue'])
        assert cvars['r.AllowOcclusionQueries']['value'] is True
    fixed=run('fixed-world-3')
    assert fixed['ready'] and fixed['data_valid'] and not fixed['error']
    assert fixed['pid']!=run('isolate')['pid']
    assert len(fixed['meshes'])==6
    for name,c in fixed['meshes'].items():
        assert c['use_attach_parent_bound'] and c['bounds']==c['parent_bounds'],name
        invalid_flag=name.endswith(':DataFlag')
        assert c['visible']!=invalid_flag and c['hidden_in_game']==invalid_flag,name
    tests=read('gates/p2-instrument-render/tests-1/index.json')
    assert tests['succeeded']==6 and tests['succeededWithWarnings']==tests['failed']==tests['notRun']==tests['inProcess']==0
    receipt=read('gates/mcp/p2-instrument-render-final-editor-3/receipt.json')
    assert receipt['status']=='PASS' and not receipt['after']['dirty_packages'] and receipt['after']['actor_count']==287
    game_view=run('game-view-4')
    game_world=run('game-world-4')
    assert game_view['game_view_after'] and game_view['saved_unchanged']
    assert game_world['ready'] and game_world['data_valid'] and not game_world['error']
    for c in game_world['meshes'].values():
        assert c['use_attach_parent_bound'] and c['bounds']==c['parent_bounds']
    final=read('gates/mcp/p2-instrument-render-final-editor-4/receipt.json')
    assert final['status']=='PASS' and not final['after']['dirty_packages'] and final['after']['actor_count']==287
    package=read('gates/journey-package/build-p2-instruments-1/package.json')
    assert package['result']=='PASS' and not package['whole_game_acceptance']
    cooked={Path(v['path']).stem for v in package['cooked'] if 'Instruments_V1' in v['path']}
    assert {'Panel','InstrumentDataFlag','Needle_Airspeed','Needle_Altitude','Needle_VerticalSpeed','Needle_Heading','Needle_Sideslip'}<=cooked
    result={'result':'SCOPED_OCCLUSION_FIX_EVIDENCE_PASS','whole_game_acceptance':False,
            'saved_world_unchanged':True,'saved_asset_hashes_unchanged':len(hashes),
            'runtime_bound_sharing_verified':len(fixed['meshes']),
            'global_occlusion_queries':True,'native_journey_tests_passed':6,
            'manual_pixel_review':{'baseline.png':'FAIL lower three needles absent',
                'hidden-panel.png':'FAIL lower three absent; presenter remains valid',
                'isolated.png':'All five present', 'hidden-well.png':'Only sideslip recovered among lower three',
                'occlusion-off.png':'All five present with aircraft intact',
                'restored.png':'FAIL lower three absent again',
                'fixed-close.png':'All five present, default culling enabled',
                'fixed-eye.png':'All five present; lettering still too small/broken for acceptance',
                'fixed-side.png':'All five present; no actual stereo test',
                'game-eye.png':'All five present in explicit Game View; lettering/environment quality still fails',
                'game-close.png':'All five present in explicit Game View'},
            'package':{'run_id':'p2-instruments-1','build_cook_archive':'PASS',
                       'files':len(package['package_files']),'bytes':sum(v['bytes'] for v in package['package_files']),
                       'all_seven_instrument_meshes_cooked':True,'startup':'NOT_RUN; existing campaign PARKED3/3'},
            'limits':['Native SIE diagnostic camera, not boarded-player or HMD capture',
                      'No in-flight range/lagoon journey acceptance',
                      'Cockpit lettering/material quality and Panel/placard tangent warnings remain open',
                      'Native exact mesh/tangent readback not collected; optional libraries unavailable']}
    (ROOT/'gates/p2-instrument-render/evidence-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
