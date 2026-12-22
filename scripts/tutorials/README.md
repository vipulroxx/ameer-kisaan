# Page video guides

Every farmer screen has a short narrated video in Hindi, English and Bengali:
`public/videos/tutorials/<screen>-<hi|en|bn>.mp4` plus a `.jpg` poster. The app plays it on the first
visit to that screen, where it can be skipped (`src/Components/tutorial/`), and again from the video button in the top bar.

They are recorded from the real app, so **re-make a screen's video when that screen changes**.

1. Edit what is said and pressed in `pages.py`.
2. Start the web app with `.claude/skills/run-ameer-kisaan/start.sh` (that venv also needs `pip install imageio-ffmpeg`),
   then `scripts/tutorials/backend.sh <work>`: a separate empty backend and database for recording.
3. `python scripts/tutorials/voice.py <work> <model folder> [screen ...]`, in a venv with
   `kokoro-onnx soundfile`. The model folder holds `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the
   kokoro-onnx GitHub releases. It runs offline and is free (Kokoro-82M, Apache 2.0).
   Bengali: `python scripts/tutorials/voice_bn.py <work> <model folder> [screen ...]`, in a venv with `piper-tts`. Its lines are
   in `pages_bn.py`; the buttons it presses are found through `translations/bn.csv`.
4. `.claude/skills/run-ameer-kisaan/.venv/bin/python scripts/tutorials/record.py <work> public/videos/tutorials [crops-hi ...]`.
   Add `--dry` to only check that every step still works. Do not edit `src/` while it records.
5. `python scripts/tutorials/timings.py <work> public/videos/tutorials src/Components/tutorial/timings.json` (same venv)
   finds when each sentence starts, so switching language carries on from the same sentence. It needs the voice files of
   all the screens in `<work>`, and stops if a video's sound is broken or a sentence is missing.

What is not live in the videos: the farmer is made up, the weather is one saved forecast, and Kisaan
AI's two replies are written in `record.py` from the crop calendar, because the local app has no AI key.

Photos: `young-wheat.jpg` ("Willshire Ohio City Road young wheat field") and `leaf-rust.jpg` ("Wheat leaf
rust on wheat"), both public domain, from Wikimedia Commons.

Bengali voice: Piper `bn_BD-google-medium` (rhasspy/piper-voices), trained on Google's crowdsourced Bengali speech
(openslr.org/37, CC BY-SA 4.0) and the CMU Indic databases (Carnegie Mellon University).
