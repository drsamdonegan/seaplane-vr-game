from pathlib import Path
import subprocess,sys
R=Path('C:/Users/User/Desktop/seaplane-vr-game');B=Path('D:/SeaplaneVR-Authoring/new-island/controls');name=sys.argv[1];kind=sys.argv[2];assert name.startswith('aaa34-twig-') and kind in ('source','native')
p=R/'gates/mcp'/name;t=B/name;assert not p.exists() and not t.exists();t.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{p}' -Target '{t}' | Out-Null"],check=True)
old='aaa34-twig-'+kind+'-1';text=(R/f'gates/mcp/{old}/launch.ps1').read_text(encoding='utf-8-sig').replace(old,name);(p/'launch.ps1').write_text(text)
ps='C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe';subprocess.run([ps,'-NoProfile','-File',str(p/'launch.ps1')],check=True,cwd=R)
