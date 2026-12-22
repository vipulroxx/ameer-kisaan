"""Step 1 for Bengali: speak every line with Piper's bn_BD-google-medium voice, offline (pip install piper-tts).

  python voice_bn.py <work-dir> <folder with bn_BD-google-medium.onnx and .onnx.json> [page ...]

The voice comes from huggingface.co/rhasspy/piper-voices (bn/bn_BD/google/medium). It was trained on Google's Bengali
recordings (openslr.org/37, CC BY-SA 4.0) and CMU Indic; the credit is in README.md.
"""
import json
import re
import sys
import wave
from pathlib import Path

from piper import PiperVoice, SynthesisConfig

import say
from pages import PAGES

SPEAKER = 1  # an Indian Bengali speaker
SAY = [("AI", "এ আই"), ("pH", "পি এইচ")]  # the caption keeps the normal spelling

work, model = Path(sys.argv[1]), Path(sys.argv[2])
voice = PiperVoice.load(str(model / "bn_BD-google-medium.onnx"))
for page in sys.argv[3:] or PAGES:
    out = work / "voice" / f"{page}-bn"
    out.mkdir(parents=True, exist_ok=True)
    lengths = []
    for n in range(len(PAGES[page])):
        text = say.line(page, n, "bn")
        for a, b in SAY:
            text = re.sub(rf"\b{a}(?![a-zA-Z])", b, text)
        with wave.open(str(out / f"{n}.wav"), "wb") as w:
            voice.synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=SPEAKER, length_scale=1.08))
        with wave.open(str(out / f"{n}.wav")) as w:
            lengths.append(w.getnframes() / w.getframerate())
    (out / "lengths.json").write_text(json.dumps(lengths))
    print(page, "bn", f"{sum(lengths):.0f}s", flush=True)
