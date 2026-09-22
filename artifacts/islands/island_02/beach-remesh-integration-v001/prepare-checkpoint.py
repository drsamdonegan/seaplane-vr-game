from pathlib import Path
import subprocess
H=Path(__file__).parent;R=H.parents[3];G=R/'gates/mcp/aaa129-beach-remesh-checkpoint';back=Path('D:/SeaplaneVR-Authoring/new-island/gates/aaa129-beach-remesh-checkpoint')
assert not G.exists() and not back.exists();back.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{G}' -Target '{back}' | Out-Null"],check=True)
s=(R/'gates/mcp/aaa128-beach-remesh-checkpoint/record.py').read_text(encoding='utf-8').replace('aaa128-beach-remesh-checkpoint','aaa129-beach-remesh-checkpoint').replace('island_02/beach-remesh-v001','island_02/beach-remesh-integration-v001').replace('aaa128-git','aaa129-git').replace('Author conforming beach mesh with constrained smooth sediment grade','Deliver refined beach with matching water and preserved flowing cliff light')
s=s.replace("paths+=sorted(p for p in H.iterdir() if p.is_file())", "paths+=[R/'scripts/game/new_island_rock_patch_native.py',R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']\npaths+=[R/p for p in json.loads((H/'production-manifest.json').read_text(encoding='utf-8'))['packages']]\npaths+=sorted(p for p in H.iterdir() if p.is_file())")
(G/'record.py').write_text(s,encoding='utf-8')
print(G/'record.py')
