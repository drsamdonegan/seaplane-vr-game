"""Prepare isolated authoring helpers; does not mutate Blender or Unreal."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];B=H.with_name('coast-seam-v001');G=R/'gates/mcp/aaa113-arch-relief-source-1'
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert not (H/'source.py').exists()
for name in ('source.py','export.py','verify-topology.py'):
 s=(B/name).read_text(encoding='utf-8').replace('PassageSlope01','ArchRelief01').replace('PASSAGE_SLOPE','ARCH_RELIEF').replace('passage slope','arch relief').replace('Versioned shallow-corner derivative','Versioned underwater limestone relief derivative')
 (H/name).write_text(s,encoding='utf-8')
write(H/'profile-config.json',dict(target_blend='DriftwoodCove_ArchRelief01.blend',target_mesh='SM_Island02_ArchRelief01'))
write(H/'relief-config.json',dict(amplitude_m=.85,region_y_m=[66,113],along_fade_m=[8,9],dry_z_m=-.8,upper_depth_fade_m=1.0,deep_start_m=8,deep_fade_m=4,central_half_width_m=11,inner_x_fade_m=3,outer_x_start_m=30,outer_x_fade_m=18,refine_edge_m=.7,planes_m=[-.8,-1.8,-3.5,-6,-8,-12],max_refinement_passes=7,noise_scales=[[4.8,1.35,.55],[2.3,.82,.3],[1.17,.48,.15]],noise_salt=37))
for operation in ('inspect','author','close','export'):
 script='export.py' if operation=='export' else 'source.py'
 write(G/(operation+'-request.json'),dict(tool='execute_blender_code',arguments=dict(code="import runpy\nresult=runpy.run_path('D:/SeaplaneVR-Authoring/new-island/sources/arch-relief-v001/"+script+"')['"+operation+"']()")))
baseline=json.loads((H.with_name('arch-talus-v001')/'baseline.json').read_text());baseline.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA112 rejected detached rock cover and matched native submerged support to long source faces. Source refinement is now the targeted next action.');write(H/'baseline.json',baseline)
print('Isolated source helpers and official MCP requests prepared.')
