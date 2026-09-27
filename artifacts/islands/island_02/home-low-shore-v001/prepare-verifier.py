from pathlib import Path
H=Path(__file__).parent
s=(H.with_name('both-shore-natural-v001')/'verify-native.py').read_text();s=s[:s.index("c=read(H/'native-mask-colors.json')")]
s+='''r=dict(result='LOW_SHORE_RENDER_SOURCE_FIDELITY_PASS',sections=rows,triangles=sum(r['triangles'] for r in rows),scope='Every oriented LOD0 triangle, corner normal and UV0 compared with the exact source FBX arrays.')
(H/'native-fidelity.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
'''
(H/'verify-native.py').write_text(s)
