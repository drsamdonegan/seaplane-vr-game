from pathlib import Path
H=Path(__file__).parent;P=H.with_name('volume-delivery-v001');R=H.parents[3]
s=(P/'retain-evidence.py').read_text().replace('aaa173-volume-delivery-native-','aaa176-beach-delivery-native-').replace('aaa173-*','aaa176-*').replace('build-new-island-coherent-volume-1','build-new-island-shallow-blend-1').replace('runtime-coherent-volume-review-1','runtime-shallow-blend-review-1').replace("R/'gates/mcp/aaa173-volume-package-1'", "H/'preserved'").replace("['inside','down','entrance_taxi','home_water']", "['shore_float','bank_left','bank_overhead','home_water']")
(H/'retain-evidence.py').write_text(s)
p=R/'.gitattributes';s=p.read_text();prefix='artifacts/islands/island_02/beach-delivery-v001';assert prefix not in s
s+='\n'+prefix+'/** -text whitespace=cr-at-eol\n'
for ext in ('png','zip','gz','rollback','csv'):s+=prefix+'/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
p.write_bytes(s.replace('\r\n','\n').replace('\n','\r\n').encode())
print('Retention and binary attributes ready')
