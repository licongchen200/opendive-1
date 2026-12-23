"""Run from the repo root with .venv/bin/python -m scripts.voice_demo."""
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

import numpy as np
import soundfile as sf

from fastcu.fastpath import app_hit, app_heard
from fastcu.live.voice import EarlybirdRecognizer, Listener, SR, STEP, END
from fastcu.schema import Candidate

CASES = [
    ("open Spotify", "Spotify"),
    ("launch Notes", "Notes"),
    ("open System Settings", "System Settings"),
    ("open Safari", "Safari"),
    ("open Calendar", "Calendar"),
    ("switch to Music", "Music"),
    ("close Safari", None),
    ("open", None),
]
APPS = [Candidate("app:" + name, "app", name, tier="look") for _, name in CASES if name]


def synthesize(text, path):
    subprocess.run(["say", "-v", "Samantha", "-o", str(path), "--file-format=WAVE",
                    f"--data-format=LEI16@{SR}", text], check=True)
    audio, rate = sf.read(path, dtype="float32")
    assert rate == SR and audio.ndim == 1 and audio.size
    return audio


def replay(model, audio):
    listener = Listener(model)
    listener.begin()
    events = []
    for i in range(0, len(audio), STEP):
        events.extend(listener.push(audio[i:i + STEP]))
    events.extend(listener.close())
    words = next((e.info["final"] for e in events if e.kind == END), [])
    hit = app_hit(APPS, words)
    if not hit and (heard := app_heard(APPS, words)):
        hit = heard[0]
    return " ".join(words), hit


def main():
    with tempfile.TemporaryDirectory() as folder:
        clips = [synthesize(text, Path(folder) / f"{i}.wav")
                 for i, (text, _) in enumerate(CASES)]
    start = perf_counter()
    model = EarlybirdRecognizer().load()
    print(f"Model load {perf_counter() - start:.2f}s")
    replay(model, clips[0])
    times = []
    correct = 0
    for run in range(5):
        for (text, expected), audio in zip(CASES, clips):
            start = perf_counter()
            transcript, hit = replay(model, audio)
            times.append(perf_counter() - start)
            ok = bool(transcript) and hit == (f"app:{expected}" if expected else None)
            correct += ok
            if not run or not ok:
                print(f"{text!r} -> {transcript!r} -> {hit or 'no match'} {'OK' if ok else 'MISS'}")
    seconds = sum(map(len, clips)) * 5 / SR
    print(f"{correct}/{len(times)} correct, {seconds:.2f}s audio in {sum(times):.2f}s, "
          f"{seconds / sum(times):.1f}x real time")
    print("Processing p50 %.1f ms, p95 %.1f ms" % tuple(np.percentile(times, [50, 95]) * 1000))


if __name__ == "__main__":
    main()
