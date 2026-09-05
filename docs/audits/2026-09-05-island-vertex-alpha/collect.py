"""Read the pinned FBX color layers through Blender's standalone binary parser.

Host Python only; does not import bpy, open a scene, or modify Unreal/Blender assets.
"""
from pathlib import Path
import hashlib
import importlib
import json
import sys
import types
import numpy as np

HERE=Path(__file__).resolve().parent
G=Path('C:/Users/User/Desktop/seaplane-vr-game')
FBX=G/'artifacts/island/island-6a94452fb58f8072/geometry/Island_Sectors.fbx'
EXPECTED='cd20520457352db41f1f3d1f3b01f1d215847510bf40073d1e4dd18395b9837e'
PARSER=Path('C:/Program Files/Blender Foundation/Blender 5.2/5.2/scripts/addons_core/io_scene_fbx')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def child(element,name):return next(e for e in element.elems if e.id==name.encode())
def name(element):return element.props[1].split(b'\0')[0].decode()


assert sha(FBX)==EXPECTED,'Pinned FBX changed'
package=types.ModuleType('_seaplane_alpha_fbx')
package.__path__=[str(PARSER)]
sys.modules[package.__name__]=package
parser=importlib.import_module(package.__name__+'.parse_fbx')
root,version=parser.parse(str(FBX))
rows=[]
for geometry in child(root,'Objects').elems:
    if geometry.id!=b'Geometry':continue
    for layer in geometry.elems:
        if layer.id!=b'LayerElementColor':continue
        values=np.asarray(child(layer,'Colors').props[0]).reshape(-1,4)
        a=values[:,3]
        assert np.isfinite(values).all()
        rows.append({'mesh':name(geometry),'layer':child(layer,'Name').props[0].decode(),
                     'encoded_color_values':len(a),'alpha_min':float(a.min()),'alpha_max':float(a.max()),
                     'alpha_mean':float(a.mean()),'alpha_zero':int((a==0).sum()),
                     'alpha_lt_01':int((a<.1).sum()),'alpha_quantiles_0_25_50_75_90_100':np.quantile(a,[0,.25,.5,.75,.9,1]).tolist()})
sources=['scripts/lib/island_field.py','scripts/03_macro_blockout.py','scripts/10_unreal_export.py',
         'scripts/lib/blender_common.py']
report={'status':'READ_ONLY_SOURCE_AUDIT','acceptance_eligible':False,'fbx_path':str(FBX),
        'fbx_sha256':EXPECTED,'fbx_version':version,'collector_sha256':sha(Path(__file__)),
        'source_sha256':{p:sha(G/p) for p in sources},'layers':rows,
        'interpretation':'MASKS.A is sediment/sand, not cavity openness. CAVITY.R is the separate source AO channel.',
        'statistic_semantics':'Encoded Colors values, not area-weighted pixels or unique control points; ColorIndex indirection is not applied.'}
(HERE/'alpha-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'fbx_sha256':EXPECTED,'layers':len(rows),'output':str(HERE/'alpha-audit.json')}))
