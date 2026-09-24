"""Prepare bounded review tools; no scene mutations run from this script."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('shoreline-cove-v001')
def write(p,text):
    assert not p.exists(),p
    ast.parse(text);p.write_text(text,encoding='utf-8')
def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
s=(OLD/'shore-material-v2.py').read_text()
s=replace(s,"H=Path(__file__).parent;STATE=", "H=Path(__file__).parent.with_name('shoreline-cove-v001');STATE=")
s=replace(s,"assert mode in ('INSPECT','PREPARE','APPLY','CHECK','HIDE','SHOW','RESTORE')", "assert mode in ('INSPECT','APPLY','CHECK','RESTORE')")
s=replace(s,"assert len(rows)==52 and not U.EditorAssetLibrary.list_assets(DEST,True,False)","assert len(rows)==52\n            retained=json.loads((H/'material-prepared-v2.json').read_text())\n            prior=json.loads((H/'material-inspection-v2.json').read_text())\n            equal(rows,prior['rows'],'Reuse exact previously qualified slots')\n            equal(facts,prior['facts'],'Source graph and parameters unchanged')\n            for path,digest in retained['packages'].items():assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/path)==digest\n            for kind in facts:assert proof(kind)[0]['new_graph']==retained['proofs'][kind]['new_graph']")
s=replace(s,"rows=rows,facts=facts);setattr(U,STATE,s)","rows=rows,facts=facts,proofs=retained['proofs']);setattr(U,STATE,s)")
s=replace(s,"N.write(H/'material-inspection-v2.json',dict(facts=facts,rows=rows,old_field=OLD,new_field=NEW))","N.write(out/'reused-materials.json',dict(facts=facts,rows=rows,old_field=OLD,new_field=NEW,proofs=retained['proofs']))")
write(H/'material-reuse.py',s)
s=(ROOT/'scripts/game/shore_cost_motion.py').read_text()
s=replace(s,"ROOT = Path(__file__).resolve().parents[2]", "ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')")
s=replace(s,"materials = {name: U.load_asset(p[name+'_material']) for name in ['corrected', 'previous']}\n    S.require(all(materials.values()), 'Existing material assets required')", "materials = {path: U.load_asset(path) for row in p['bindings'] for path in (row['old'],row['new'])}\n    S.require(all(materials.values()), 'All existing material assets required')\n    original_dirty = O.dirty_package_names(U)\n    S.require(set(original_dirty) <= {S.MAP}, 'Only owned map preview may be dirty')")
s=replace(s,"""        for c in components:
            slot=p.get('material_slots',{}).get(c.get_path_name(),0)
            c.set_material(slot, materials[name])
            S.require(c.get_material(slot).get_path_name() == p[name+'_material'], 'Material assignment readback')""", """        for row in p['bindings']:
            c=U.load_object(None,row['component']);path=row['old' if name=='corrected' else 'new']
            c.set_material(row['slot'],materials[path])
            S.require(c.get_material(row['slot']).get_path_name()==path,'Exact per-slot material readback')""")
s=replace(s,"S.require(not r['dirty_after'] and A.packages() == packages, 'Preserve all native package bytes and clean state')", "N.C.equal(r['dirty_after'],original_dirty,'Exact owned preview dirty state restored')\n            S.require(A.packages() == packages, 'Preserve every saved native package byte')")
write(H/'cost-motion-runner.py',s)
pins={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in (OLD/'manifest.json',OLD/'visual-review.json',OLD/'export-manifest.json',OLD/'material-prepared-v2.json',OLD/'prepared.json',ROOT/'scripts/game/shore_cost_motion.py')}
(H/'inputs.json').write_text(json.dumps(pins,indent=2)+'\n')
print('REUSE_AND_MULTI_SLOT_RUNNER_PREPARED')
