from pathlib import Path
import numpy as np
H=Path(__file__).absolute().parent;g={'__file__':str(H/'prepare-wall.py')};exec((H/'prepare-wall.py').read_text().split('assert np.all(cos')[0],g)
for i in np.flatnonzero(g['cos']<.1):
 f=g['f'][i];print('face',i,'area',g['area'][i],'cos',g['cos'][i],'a',g['a'][f],'z',g['v'][f,2],'weight',g['weight'][f],'delta',g['delta'][f], 'ids',f)
print('singular',g['d']['singular_vertex'])
