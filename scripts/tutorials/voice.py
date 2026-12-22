"""Step 1: speak every line with Kokoro-82M (open model, Apache 2.0), offline.

  python voice.py <work-dir> <folder with kokoro-v1.0.onnx and voices-v1.0.bin> [page ...]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from pages import PAGES

VOICE = {"hi": ("hf_alpha", "hi", 1.0), "en": ("bf_emma", "en-gb", 0.95)}
# Words the voice would misread. The caption keeps the normal spelling.
SAY = {"hi": [("AI", "ए आई"), ("pH", "पी एच")], "en": [("Kisaan", "Kissaan"), ("Kisan", "Kissaan"), ("AI", "A.I."), ("pH", "P.H.")]}

work, model = Path(sys.argv[1]), Path(sys.argv[2])
k = Kokoro(str(model / "kokoro-v1.0.onnx"), str(model / "voices-v1.0.bin"))
for page in sys.argv[3:] or PAGES:
    for i, lang in enumerate(("hi", "en")):
        voice, code, speed = VOICE[lang]
        out = work / "voice" / f"{page}-{lang}"
        out.mkdir(parents=True, exist_ok=True)
        lengths = []
        for n, line in enumerate(PAGES[page]):
            text = line[i]
            for a, b in SAY[lang]:
                text = re.sub(rf"\b{a}\b", b, text)
            audio, rate = k.create(text, voice=voice, speed=speed, lang=code)
            sf.write(out / f"{n}.wav", np.clip(audio, -1, 1), rate)
            lengths.append(len(audio) / rate)
        (out / "lengths.json").write_text(json.dumps(lengths))
        print(page, lang, f"{sum(lengths):.0f}s", flush=True)
