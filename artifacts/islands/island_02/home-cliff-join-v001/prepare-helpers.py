from pathlib import Path
H=Path(__file__).absolute().parent;B=H.with_name('home-coast-buttresses-v001');R=H.parents[3]
assert not (H/'source.py').exists()
s=(B/'connected-source.py').read_text().replace("P=H.with_name('home-wooded-relief-v001');SOURCE=P/'HomeWoodedRelief03.blend';OUT=H/'HomeCoastConnected03.blend'","P=H.with_name('home-cliff-structure-v001');SOURCE=P/'HomeCliffStructure02.blend';OUT=H/'HomeCliffJoin01.blend'").replace("NAMES={'coast':('HomeRimJoin_Coast_02','SM_HomeCoastConnected03'),'upper':('SM_HomeWoodedRelief02','SM_HomeUpperConnected03')}","NAMES={'coast':('HomeRimJoin_Coast_02','SM_HomeCoastJoin01'),'upper':('SM_HomeCliffStructure02','SM_HomeUpperJoin01')}")
s=s.replace('connected-','join-').replace('H228_connected_scope','H230_join_scope').replace('H227','H229').replace('CONNECTED','JOINED')
(H/'source.py').write_text(s);(H/'join-bindings.json').write_bytes((H/'bindings.json').read_bytes())
s=(B/'connected-native.py').read_text().replace('_aaa228_connected_cliff','_aaa230_cliff_join').replace('/HomeCoastConnected_V1','/HomeCliffJoin_V1').replace('connected-','join-').replace('H227','H229').replace('CONNECTED','JOINED');(H/'native-pilot.py').write_text(s)
s=(B/'verify-connected.py').read_text().replace('connected-','join-').replace('CONNECTED','JOINED');(H/'verify-native.py').write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();assert 'CLIFF_JOIN1_' not in s;s=s.replace("    sub='rock-patch-v007'","    sub='rock-patch-v007'\n    if mode.startswith('CLIFF_JOIN1_'):\n        sub='home-cliff-join-v001';mode=mode.removeprefix('CLIFF_JOIN1_')",1);p.write_text(s)
print('Serial source/native helpers prepared; CLIFF_JOIN1 dispatcher installed.')
