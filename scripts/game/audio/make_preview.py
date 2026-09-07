"""Offline sound-selection preview, not a recording of in-game behaviour."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'gates/island-audio/python'))
import soundfile as sf
def main():
    folder=ROOT/'artifacts/audio/island-v1';sr=48000;n=sr*42;t=np.arange(n)/sr
    mix=np.zeros(n)
    def clip(name,start,gain,length=None):
        x,rate=sf.read(folder/(name+'.wav'));assert rate==sr
        if length:
            size=int(length*sr);x=np.tile(x,1+size//len(x))[:size]
        at=int(start*sr);x=x[:n-at].copy();fade=min(int(.4*sr),len(x)//2)
        x[:fade]*=np.linspace(0,1,fade);x[-fade:]*=np.linspace(1,0,fade)
        mix[at:at+len(x)]+=x*gain
    clip('SW_GentleBreeze',0,.30,42)
    clip('SW_ShallowWaves',0,.60,18)
    clip('SW_Leaves',12,.45,16)
    clip('SW_BirdChirp',17,.45)
    clip('SW_EngineStart',28,.65)
    clip('SW_EngineRun',36,.45,6)
    sf.write(folder/'Island_sound_selection_preview.wav',mix,sr,subtype='PCM_16')
    print('42-second source preview: shore, trees/bird, then engine. Peak:',round(float(np.max(np.abs(mix))),3))
if __name__=='__main__':main()
