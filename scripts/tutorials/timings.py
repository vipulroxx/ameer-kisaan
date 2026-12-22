"""Step 3: find when each sentence starts in every video, so switching language continues at the same sentence.

  python timings.py <work-dir> <folder with the .mp4 files> <output .json>

It looks for each recorded line of voice inside the finished video's sound, so it measures the real file.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sound import samples

RATE = 4000  # enough to line up speech to a few milliseconds
work, videos, target = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

out, worst = {}, 1.0
for mp4 in sorted(videos.glob("*.mp4")):
    page, lang = mp4.stem.rsplit("-", 1)
    full, at, starts = samples(mp4, RATE), 0, []
    total = np.concatenate([[0], np.cumsum(full.astype(np.float64) ** 2)])
    lines = sorted((work / "voice" / mp4.stem).glob("*.wav"), key=lambda f: int(f.stem))
    for wav in lines:
        line, rest = samples(wav, RATE), full[at:]
        size = len(rest) + len(line)
        match = np.fft.irfft(np.fft.rfft(rest, size) * np.conj(np.fft.rfft(line, size)), size)[:len(rest) - len(line) + 1]
        energy = np.sqrt((total[at + len(line):] - total[at:len(total) - len(line)])[:len(match)] * float((line.astype(np.float64) ** 2).sum()))
        score = match / np.maximum(energy, energy.max() * 0.05)
        best = int(score.argmax())
        worst = min(worst, float(score[best]))
        if score[best] < 0.6:
            sys.exit(f"{mp4.name}: line {wav.stem} not found (match {score[best]:.2f}). Wrong voice files for this video?")
        starts.append(round((at + best) / RATE, 2))
        at += best + len(line)
    out.setdefault(page, {})[lang] = starts
for page, langs in out.items():
    if len({len(x) for x in langs.values()}) != 1:
        sys.exit(f"{page}: the languages have different numbers of lines")
target.write_text(json.dumps(out, separators=(",", ":")) + "\n")
print(len(out), "videos, weakest match", round(worst, 2))
