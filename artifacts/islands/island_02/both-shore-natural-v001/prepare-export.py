from pathlib import Path
H=Path(__file__).parent
s=(H.with_name('arch-continuity-v001')/'export-functions.py').read_text().split('def close():')[0]
header="""from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];sha=S['sha']
def write(name,row):(H/name).write_text(json.dumps(row,indent=2))
"""
(H/'export01.py').write_text(header+s.replace('SM_Island02_ArchContinuity01','SM_Island02_ShoreNatural01'))
