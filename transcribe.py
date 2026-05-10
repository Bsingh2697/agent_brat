import os
import sys
import warnings

os.environ.setdefault("HF_HUB_DISABLE_IMPLICIT_TOKEN", "1")
warnings.filterwarnings("ignore")

from faster_whisper import WhisperModel

_model = None


def _get_model():
    global _model
    if _model is None:
        print("Loading Whisper model (first run only)...")
        _stderr = sys.stderr
        sys.stderr = open(os.devnull, "w")
        _model = WhisperModel("tiny", device="cpu", compute_type="int8")
        sys.stderr.close()
        sys.stderr = _stderr
    return _model


def transcribe(audio_path: str) -> str:
    model = _get_model()
    segments, _ = model.transcribe(
        audio_path,
        language="en",
        condition_on_previous_text=False,
        no_repeat_ngram_size=3,
    )
    return " ".join(segment.text for segment in segments).strip()
