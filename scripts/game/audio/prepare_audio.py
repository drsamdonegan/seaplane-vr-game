"""Download pinned CC0 public previews and produce reproducible 48 kHz PCM assets.

HQ previews are used for this first pass; the license/source/bytes are retained.
No Freesound account, API credential, purchase or original-download bypass is used.
"""
from pathlib import Path
import hashlib, html, json, math, re, sys, urllib.request
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'gates/island-audio/python'))
import soundfile as sf

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    config = json.loads(Path(__file__).with_name('sources.json').read_text())
    dest = ROOT / 'artifacts/audio/island-v1'
    raw = dest / 'source'; raw.mkdir(parents=True, exist_ok=True)
    rows = []
    for row in config['sources']:
        url = f"https://freesound.org/people/{row['author']}/sounds/{row['id']}/"
        page = raw / f"{row['id']}.html"
        if not page.exists(): page.write_bytes(urllib.request.urlopen(url, timeout=40).read())
        markup = html.unescape(page.read_text(encoding='utf-8'))
        assert 'creativecommons.org/publicdomain/zero/1.0' in markup, f'CC0 not present: {url}'
        preview = re.search(r'https://cdn\.freesound\.org/previews/\d+/\d+_\d+-hq\.mp3', markup).group()
        mp3 = raw / f"{row['id']}-hq.mp3"
        if not mp3.exists(): mp3.write_bytes(urllib.request.urlopen(preview, timeout=60).read())
        samples, sr = sf.read(mp3, always_2d=True)
        samples = samples.mean(axis=1)
        a = int(sr * row['start']); b = min(len(samples), a + int(sr * row['seconds']))
        samples = samples[a:b]
        if sr != config['sample_rate']:
            g = math.gcd(sr, config['sample_rate'])
            samples = resample_poly(samples, config['sample_rate']//g, sr//g)
        sr = config['sample_rate']
        samples = sosfiltfilt(butter(2, 70, btype='highpass', fs=sr, output='sos'), samples)
        if row['loop']:
            n = int(row['crossfade'] * sr)
            t = np.linspace(0, 1, n, endpoint=False)
            # Join tail into head, then play the untouched middle; boundary is continuous.
            samples = np.concatenate((samples[-n:] * (1-t) + samples[:n] * t, samples[n:-n]))
        else:
            n = min(int(.035 * sr), len(samples)//4)
            samples[:n] *= np.linspace(0, 1, n)
            samples[-n:] *= np.linspace(1, 0, n)
        rms = np.sqrt(np.mean(samples*samples))
        gain = min(10**(row['rms_db']/20)/max(rms,1e-9), .79/max(np.max(np.abs(samples)),1e-9))
        samples *= gain
        wav = dest / (row['output'] + '.wav'); sf.write(wav, samples, sr, subtype='PCM_16')
        rows.append(dict(row, url=url, preview_url=preview, source_sha256=sha(mp3), wav_sha256=sha(wav),
                         duration=len(samples)/sr, peak_db=float(20*np.log10(np.max(np.abs(samples)))),
                         rms_db_actual=float(20*np.log10(np.sqrt(np.mean(samples*samples)))), sample_rate=sr, channels=1))
        print(row['output'], rows[-1]['duration'], flush=True)
    # The stable last portion of the propeller recording supplies the running bed.
    source = dest/'SW_EngineStart.wav'; x,sr=sf.read(source)
    x=x[int(6.5*sr):int(10.5*sr)]; n=int(.35*sr); t=np.linspace(0,1,n,endpoint=False)
    x=np.concatenate((x[-n:]*(1-t)+x[:n]*t,x[n:-n]))
    sf.write(dest/'SW_EngineRun.wav', x, sr, subtype='PCM_16')
    rows.append(dict(key='engine_run',output='SW_EngineRun',loop=True,derived_from='SW_EngineStart',
                     duration=len(x)/sr,wav_sha256=sha(dest/'SW_EngineRun.wav'),sample_rate=sr,channels=1))
    (dest/'manifest.json').write_text(json.dumps({'license':config['license'],'assets':rows},indent=2)+'\n')
    print('Prepared', len(rows), 'assets')

if __name__ == '__main__': main()
