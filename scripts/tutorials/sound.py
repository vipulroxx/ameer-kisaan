"""The sound track of a video: every recorded line placed at its start time in one plain wav file.

(ffmpeg's own "adelay + amix + loudnorm" could write broken timestamps: the voice went silent part-way.)
Repair the sound of a finished video, keeping its picture:  python sound.py <work-dir> <video.mp4> <start> <start> ...
"""
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
RATE = 24000
LOUDNESS = "loudnorm=I=-16:TP=-1.5,aresample=24000,asetpts=N/SR/TB"


def samples(path, rate=RATE):
    r = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True, check=True,
                       stdin=subprocess.DEVNULL)
    if r.stderr:
        raise ValueError(f"{path}: broken sound track: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32)


def write(voice_dir, starts, seconds, target):
    """Mix <voice_dir>/<n>.wav at starts[n] seconds into one wav of the given length."""
    track = np.zeros(int(seconds * RATE), np.float32)
    for n, start in enumerate(starts):
        line, at = samples(Path(voice_dir) / f"{n}.wav"), int(max(start, 0) * RATE)
        if at + len(line) > len(track) + RATE // 10:
            raise ValueError(f"line {n} would be cut off at the end of the video")
        line = line[:len(track) - at]
        track[at:at + len(line)] += line
    with wave.open(str(target), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((np.clip(track, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    work, video, starts = Path(sys.argv[1]), Path(sys.argv[2]), [float(x) for x in sys.argv[3:]]
    reader = imageio_ffmpeg.read_frames(str(video))
    seconds = next(reader)["duration"]
    reader.close()
    wav, fixed = work / f"{video.stem}.sound.wav", work / f"{video.stem}.fixed.mp4"
    write(work / "voice" / video.stem, starts, seconds, wav)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", LOUDNESS,
                    "-c:a", "aac", "-ac", "1", "-b:a", "40k", "-movflags", "+faststart", str(fixed)], check=True, stdin=subprocess.DEVNULL)
    samples(fixed)  # raises if the new track is broken too
    print(fixed)
