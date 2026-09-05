"""Compare native saved/reloaded lettering evidence without claiming stereo acceptance."""
import hashlib
import json
from pathlib import Path
from verify_evidence import equal,stable

ROOT=Path(__file__).resolve().parents[3]


def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def run(name):return read('gates/mcp/p2-lettering-'+name+'/result.json')


def main():
    authored=read('artifacts/aircraft/instruments-v1/cycle-2/candidate.json')
    assert authored['changed_objects']==['Panel'] and len(authored['preserved_objects'])==84
    assert hashlib.sha256((ROOT/authored['blend']).read_bytes()).hexdigest()==authored['blend_sha256']
    bounds=read('gates/p2-instrument-lettering/font-bounds.json')
    assert len(bounds)==5 and all(not row['box_overlaps'] for row in bounds.values())
    imported=run('import-3');applied=run('apply-1');fresh=run('audit-1')
    assert imported['result']==applied['result']=='SAVED_VERIFIED' and fresh['result']=='VERIFIED'
    assert imported['pid']!=fresh['pid'] and imported['saved_panel_sha256']==fresh['saved_panel_sha256']
    assert applied['map_sha256_after']==fresh['map_sha256_after']
    assert fresh['mesh']['triangles']==21896 and fresh['mesh']['uv_channels']==1
    assert fresh['protected_unchanged'] and applied['protected_unchanged'] and imported['protected_unchanged']
    before=read('gates/mcp/p2-lettering-apply-1/world-before.json')
    after=read('gates/mcp/p2-lettering-apply-1/world-after.json')
    new=read('gates/mcp/p2-lettering-audit-1/world-after.json')
    equal(stable(after),stable(new),'fresh complete scene')
    changed=after['actors'][applied['actor']]['components'][applied['panel']]
    changed['mesh']=before['actors'][applied['actor']]['components'][applied['panel']]['mesh']
    equal(stable(before),stable(after),'everything except Panel mesh')
    for suffix in ('1','2'):
        sample=run('world-'+suffix);view=run('game-view-'+suffix)
        assert sample['ready'] and sample['data_valid'] and not sample['error'] and view['game_view_after']
        assert len(sample['meshes'])==6
        for name,c in sample['meshes'].items():
            assert c['use_attach_parent_bound'] and c['bounds']==c['parent_bounds']
            flag=name.endswith(':DataFlag')
            assert c['visible']!=flag and c['hidden_in_game']==flag
        cvars=json.loads(read('gates/p2-instrument-lettering/occlusion-'+suffix+'.json')['returnValue'])
        assert cvars['r.AllowOcclusionQueries']['value'] is True
    original=read('gates/p2-instrument-render/game-eye-raw.json')['returnValue']
    current=read('gates/p2-instrument-lettering/fresh-eye-raw.json')['returnValue']
    for key in ('cameraLocation','cameraRotation'):
        equal(original[key],current[key],'matched '+key)
    final=read('gates/mcp/p2-lettering-final-editor-2/receipt.json')
    assert final['status']=='PASS' and not final['after']['dirty_packages'] and final['after']['actor_count']==287
    package=read('gates/journey-package/build-p2-lettering-1/package.json')
    assert package['result']=='PASS' and not package['whole_game_acceptance']
    assert any('InstrumentLettering_V1' in f['path'] and f['path'].endswith('Panel.uasset') for f in package['cooked'])
    result={'result':'SCOPED_LETTERING_IMPROVEMENT_PASS','whole_game_acceptance':False,
            'preserved_source_objects':84,'panel_triangles_before':33220,'panel_triangles_after':21896,
            'full_scene_preserved_except_panel_mesh':True,'fresh_asset_hash_verified':fresh['saved_panel_sha256'],
            'map_sha256':fresh['map_sha256_after'],'game_view_and_all_five_needles_verified':True,
            'manual_image_review':'Larger heavier legends/numbers clearly improve matched nominal-eye view; small units and stereo quality remain unaccepted',
            'package':{'id':'p2-lettering-1','build_cook_archive':'PASS','files':len(package['package_files']),
                       'bytes':sum(f['bytes'] for f in package['package_files']),'startup':'NOT_RUN; prior campaign PARKED3/3'},
            'limits':['Panel tangent/bi-normal warnings remain','No moving-range/full journey/device proof',
                      'No C++ changes; native build/tests not repeated for a one-mesh visual derivative',
                      'AAA cockpit/environment and actual PSVR2 stereo readability remain incomplete']}
    (ROOT/'gates/p2-instrument-lettering/evidence-comparison.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
