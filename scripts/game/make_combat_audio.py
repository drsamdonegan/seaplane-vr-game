"""Deterministic original gunshot with no external audio dependency."""
from pathlib import Path
import math
import struct
import wave

ROOT = Path(__file__).resolve().parents[2]
RATE = 44100


def main():
    path = ROOT / 'artifacts/combat/S_Gunshot.wav'
    path.parent.mkdir(parents=True, exist_ok=True)
    state = 137
    samples = []
    low = 0.
    for i in range(int(RATE * .18)):
        t = i / RATE
        state = (1664525 * state + 1013904223) & 0xffffffff
        noise = state / 2147483648 - 1
        low = .72 * low + .28 * noise
        crack = noise * math.exp(-t * 170)
        body = (low * .85 + math.sin(2 * math.pi * (115 * t - 90 * t * t)) * .3) * math.exp(-t * 38)
        samples.append(struct.pack('<h', round(math.tanh((crack + body) * 1.8) * .78 * 32767)))
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(b''.join(samples))
    print(path)


if __name__ == '__main__':
    main()
