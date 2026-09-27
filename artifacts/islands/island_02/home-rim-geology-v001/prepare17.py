from pathlib import Path
H=Path(__file__).parent
s=(H/'clean12.py').read_text().replace('Limestone11','Limestone16').replace('Limestone12','Limestone17').replace('geometry11','geometry16').replace('geometry12','geometry17').replace("key+'12'","key+'17'").replace('source12.json','source17.json');(H/'clean17.py').write_text(s)
s=(H/'inspect-root-support12.py').read_text().replace('geometry12','geometry17').replace('root-support12','root-support17');(H/'inspect-root-support17.py').write_text(s)
print('Prepared shape-preserving cleanup and fresh tree-support analysis.')
