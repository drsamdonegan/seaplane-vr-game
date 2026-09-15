"""Pin completed source and the qualified scene; prepare exact native shading comparison."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
terrain=read(HERE/'manifest.json');canopy=read(HERE.parent/'canopy-v024/manifest.json')
assert sha(Path(terrain['source']))==terrain['source_sha256']=='a180d643a1035dace9a59c24f3e4224af1d3c1e3374432fb9662de99d9fcb2c1'
assert sha(Path(canopy['source']))==canopy['source_sha256']=='dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81'
qualified=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa02-face3-apply-1/world-preview.json.gz')
out=HERE/'integration-pins.json';assert not out.exists()
out.write_text(json.dumps(dict(terrain_source_sha256=terrain['source_sha256'],canopy_source_sha256=canopy['source_sha256'],qualified_world_sha256=sha(qualified),qualified_review_sha256=sha(HERE.parent/'inner-face-v003/visual-review.json')),indent=2)+'\n')
s=(HERE.parent/'massing-v032/verify-qualified-shading.py').read_text().split('\ndef verify(N):')[0]
s=s.replace("('03','04')","('02','03')").replace('/ShoreCap_V2/SM_Island02_ShoreCapV2_','/InnerFace_V3/SM_Island02_InnerFaceV3_').replace('/Massing_V32/','/Massing_V33/')
s+='''
def verify(N):
    observed=inspect(N)
    assert all(not r['differing_channels'] and not r['signed_zero_differences'] for r in observed['sections']),observed
    rows=[]
    for suffix in ('02','03'):
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/InnerFace_V3/SM_Island02_InnerFaceV3_'+suffix)
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V33/SM_Island02_Sector_'+suffix)
        a=fingerprint(N,old);b=fingerprint(N,new);assert a==b
        rows.append(dict(mesh=new.get_path_name(),qualified=old.get_path_name(),bit_exact=True,sections=b))
    return dict(result='QUALIFIED_NATIVE_SHADING_EXACT',meshes=rows,inspection=observed,scope='Both modified sections have bit-exact oriented positions, normals, UV0, tangents and handedness compared with the reviewed V3 meshes. Other16 FBXs are unchanged V32 copies.')
'''
ast.parse(s);(HERE/'verify-qualified-shading.py').write_text(s)
ast.parse((HERE/'native-pilot.py').read_text())
print(json.dumps(dict(result='V33_NATIVE_PINS_READY',terrain=terrain['source_sha256'],canopy=canopy['source_sha256'])))
