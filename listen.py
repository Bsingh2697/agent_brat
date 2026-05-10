import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav
import tempfile
import os

SAMPLE_RATE = 16000
CHANNELS = 1
BLOCK_SIZE = 1024
SILENCE_THRESHOLD = 0.015   # RMS amplitude threshold
SILENCE_DURATION = 0.8      # seconds of silence before stopping
MIN_SPEECH_DURATION = 0.3   # seconds of speech required before silence triggers stop


def record_until_silence() -> str | None:
    print("\n🎙  Listening... (speak now)")

    chunks = []
    silence_chunks = 0
    speech_chunks = 0
    silence_limit = int(SILENCE_DURATION * SAMPLE_RATE / BLOCK_SIZE)
    speech_minimum = int(MIN_SPEECH_DURATION * SAMPLE_RATE / BLOCK_SIZE)
    started = False

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocksize=BLOCK_SIZE,
    ) as stream:
        while True:
            chunk, _ = stream.read(BLOCK_SIZE)
            rms = float(np.sqrt(np.mean(chunk ** 2)))

            if rms > SILENCE_THRESHOLD:
                started = True
                silence_chunks = 0
                speech_chunks += 1
                chunks.append(chunk.copy())
            elif started:
                chunks.append(chunk.copy())
                silence_chunks += 1
                if silence_chunks >= silence_limit and speech_chunks >= speech_minimum:
                    break
            # Before speech detected, do nothing (discard ambient noise chunks)

    if not chunks:
        return None

    audio = np.concatenate(chunks, axis=0).squeeze()
    audio_int16 = (np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16)

    tmp = tempfile.mktemp(suffix=".wav")
    wav.write(tmp, SAMPLE_RATE, audio_int16)
    return tmp
