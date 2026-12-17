"""Render offline dispatches for the receiver aboard the ship."""
import ctypes as ct
from pathlib import Path
import numpy as np
import espeakng_loader as speech

engine = speech.load_library()
sr = engine.espeak_Initialize(2, 40, str(Path(speech.get_data_path()).parent).encode(), 0)
assert sr > 0
samples = []
@ct.CFUNCTYPE(ct.c_int, ct.POINTER(ct.c_short), ct.c_int, ct.c_void_p)
def sink(buffer, n, events):
    if n and buffer:
        samples.append(ct.string_at(buffer, 2*n))
    return 0

engine.espeak_SetSynthCallback(sink)

def speak(text, voice, rate, pitch):
    samples.clear()
    if engine.espeak_SetVoiceByName(voice.encode()):
        raise ValueError(f'No voice {voice}')
    for i, v in [(1, rate), (3, pitch), (4, 40)]:
        if engine.espeak_SetParameter(i, v, 0):
            raise ValueError(i)
    data = text.encode('utf8') + b'\0'
    if engine.espeak_Synth(data, ct.c_size_t(len(data)), 0, 1, 0, 1, None, None):
        raise ValueError(text)
    result = np.frombuffer(b''.join(samples), dtype=np.int16).astype('f') / 32768
    return result
