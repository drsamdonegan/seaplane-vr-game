from pathlib import Path
import hashlib,json
H=Path(__file__).parent
source=H.with_name('home-geology-v001')/'measured-relief.npz';target=H/'limestone-relief-source.npz';assert source.read_bytes()==target.read_bytes()
for name in ['author16.py','prepare16.py']:
 p=H/name;s=p.read_text();s=s.replace("H.with_name('home-geology-v001')/'measured-relief.npz'","H/'limestone-relief-source.npz'");p.write_text(s)
(H/'relief-source-pin.json').write_text(json.dumps(dict(source=str(source),copy=str(target),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),byte_exact=True),indent=2))
print('Pinned exact existing limestone relief input.')
