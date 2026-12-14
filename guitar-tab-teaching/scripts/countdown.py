"""Make a five-second English or Mandarin count-in locally or use a prepared WAV."""
import argparse
from language import language
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import wave

import numpy as np

RATE = 44100

def write_countdown(dest, ffmpeg, voice=None, lang='zh'):
    words = ('five', 'four', 'three', 'two', 'one') if lang == 'en' else '五四三二一'
    voice = voice or ('Samantha' if lang == 'en' else 'Tingting')
    if not shutil.which('say'):
        raise RuntimeError("Install the selected voice on macOS or supply a 5s COUNTDOWN_WAV.")
    audio = np.zeros(5 * RATE)
    with TemporaryDirectory() as folder:
        for i, digit in enumerate(words):
            src = Path(folder) / f'{i}.aiff'
            subprocess.run(['say', '-v', voice, '-r', '150', '-o', str(src), digit], check=True)
            raw = subprocess.check_output([ffmpeg, '-v', 'error', '-i', str(src),
                                           '-ar', str(RATE), '-ac', '1', '-f', 'f32le', '-'])
            x = np.frombuffer(raw, dtype='<f4')
            audible = np.flatnonzero(np.abs(x) > .003)
            if not len(audible):
                raise RuntimeError('Empty speech. Check local speech permissions or set COUNTDOWN_WAV.')
            x = x[max(0, audible[0]-440):audible[-1]+880]
            if len(x) > .88 * RATE:
                raise ValueError('Spoken digit exceeds 880 ms. Choose another voice.')
            rms = np.mean(x**2)**.5
            start = i * RATE + 441
            audio[start:start+len(x)] = x * min(.139 / rms, .72 / np.max(np.abs(x)))
    with wave.open(str(dest), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', ''))
        out.writeframes((audio * 32767).astype('<i2').tobytes())

def resolve_countdown(folder, ffmpeg, lang='zh'):
    path = os.environ.get('COUNTDOWN_WAV')
    if path == 'off':
        return None
    if path:
        result = Path(path)
    else:
        result = Path(folder) / 'spoken-count.wav'
        write_countdown(result, ffmpeg, os.environ.get('COUNTDOWN_VOICE'), lang)
    with wave.open(str(result), 'rb') as w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()) != (1, 2, RATE, 5*RATE):
            raise ValueError('COUNTDOWN_WAV must be 5 seconds of 44100 Hz mono PCM16.')
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--voice', default=os.getenv('COUNTDOWN_VOICE'))
    parser.add_argument('--lang', choices=['en','zh'], default=language())
    args = parser.parse_args()
    write_countdown(args.output, os.environ.get('FFMPEG') or 'ffmpeg', args.voice, args.lang)
