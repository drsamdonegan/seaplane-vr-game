from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
s=(H.with_name('coast-shelf-v001')/'source.py').read_text(encoding='utf-8')
s=s.replace('_aaa67_coast','_aaa70_coast').replace('CoastShelf01','CoastShelf02').replace('[-2,-4,-6,-10,-20,-35]','[-1.6,-4,-6,-10,-20,-35]')
s=s.replace('steps=40','steps=64').replace("r['hits'][2]['radius'] if r['hits'][2]", "r['hits'][0]['radius'] if r['hits'][0]")
s=s.replace('start_z=-46+40*strength','start_z=-46+44.4*strength')
s=s.replace('width=35+7*np.sin(a*3+.6)+4*np.sin(a*7-1.1)+2*np.cos(a*13)','width=38+10*np.sin(a*3+.6)+6*np.sin(a*7-1.1)+3*np.cos(a*13)')
start=s.index('            relief=');end=s.index('            points.append',start)
s=s[:start]+'''            # Continuous shallow limestone benches, with uneven fractured ledges.
            # First 30% remains within clear water; steeper outer slope terminates at46m.
            shallow=-1.6-2.8*(u/.30)**1.2
            outer=-4.4-41.6*((max(u-.30,0)/.70)**1.15)
            base=shallow if u<=.30 else outer
            edge=np.clip(u/.06,0,1)*np.clip((1-u)/.06,0,1)
            phase=x*.32+y*.18+.42*np.sin(x*.081-y*.14)
            bedding=.28*np.sin(phase)+.13*np.sin(phase*2.9)
            fracture=.29*np.sin(x*.67-y*.39)*np.cos(y*.41+x*.23)
            relief=(bedding+fracture)*edge*min(u/.12,1)
            z=-46+(base+46+relief)*strength
'''+s[end:]
s=s.replace("points[:,2].max()<=-6", "points[:,2].max()<=-1.5").replace("material=state['object'].data.materials[3]", "material=state['object'].data.materials[0]")
s=s.replace("angles=720,depths=", "materials=[m.name for m in o.data.materials],angles=720,depths=")
(H/'source.py').write_text(s,encoding='utf-8')
G=R/'gates/mcp/aaa70-coast-transition-source-1'
for action in ['inspect','author','close']:
 (G/(action+'-request.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code='import runpy\nresult=runpy.run_path('+repr(str(H/'source.py'))+')['+repr(action)+']()'))),encoding='utf-8')
