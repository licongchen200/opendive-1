<h1 align="center">OpenDive</h1>

<p align="center"><b>Talk to your Mac. It acts while you're still talking.</b><br>
Open source, fully local voice control for macOS.</p>

<p align="center"><img src="assets/demo.gif" width="720" alt="Saying 'open spotify and play kind of blue': Spotify opens at the word 'spotify' and Kind of Blue starts playing"></p>

You say what you want and OpenDive does it on your screen. It doesn't wait for you to finish the
sentence: in *"open Spotify and play Kind of Blue"*, Spotify is already opening when you say
"Spotify". Speech and actions run on your Mac, on two small models we trained for this:
**Earlybird** (speech) and **Kinglet** (computer use).

## Things to say

| Say | What happens |
|---|---|
| *open spotify and play kind of blue* | Spotify opens, finds the album and plays it |
| *turn the volume down* · *mute* | done, no window needed |
| *open my browser and go to gmail* | your default browser, straight to Gmail |
| *write a draft to Sam and type running five minutes late* | a Gmail draft to Sam, never sent without you |
| *open notes and type this is a new note* | the text appears as you say it |
| *open the downloads folder and switch to list view* | Finder, in list view |
| *remember that Sam's email is sam@example.com* | saved on your Mac for next time (addresses are easiest typed: ⌃⌥T) |

Anything final, like sending, deleting or running a command in Terminal, asks you first.

## How it works

```
your voice ──► Earlybird ──► Kinglet ──► your Mac
              words as you     what to do,    clicks, keys and app actions
              speak them       and when       through macOS Accessibility
```

- **[Earlybird](https://huggingface.co/sahilmahendrakar/Earlybird-29M)** is a 29M-parameter
  streaming speech recognizer that writes each word as it's being said
  ([paper](https://arxiv.org/abs/2611.14421)).
- **[Kinglet](https://huggingface.co/sahilmahendrakar/Kinglet-2B)** reads the screen and picks the action. It is two post-trained models: a 23M model
  that decides *when* there is enough to act on, and a 2B model that decides *which* action.
  On 356 commands over screens it never trained on, it got 87% right end to end.

Nothing leaves your Mac. For open-ended tasks you can turn on a hand-off to a stronger online
model; it is off by default.

## Get started

**[Download OpenDive](https://github.com/sahilmahendrakar/opendive/releases/latest)** (also at
[tryopendive.com](https://tryopendive.com)). It needs an Apple Silicon Mac with macOS 14 or later;
16 GB of memory is recommended (it uses about 6 GB).

Or run it from source, with Python 3.11 or newer:

```bash
git clone https://github.com/sahilmahendrakar/opendive && cd opendive
uv venv --python 3.12 && uv pip install -r requirements.txt
.venv/bin/python -m opendive
```

To build **OpenDive.app** yourself (its own Python inside, signed and notarized for release),
run `packaging/macos/build.sh`; see [packaging/macos](packaging/macos/README.md).

Earlybird, Kinglet and the base models (about 4 GB) download on first start. macOS will ask for **Microphone**,
**Accessibility** and **Screen Recording** access.

| Key | |
|---|---|
| hold **⌃⌥** | talk while held |
| **⌃⌥ Space** | listen on / off |
| **⌃⌥ T** | type a command instead |
| **Esc Esc** | stop |

## Status

A research preview, tested on an M4 Pro with macOS 26. Works best with Spotify, Finder, Notes,
Calendar, System Settings and the browser. How it was built: [OpenDive](https://sahilmahendrakar.com/writings/opendive).

## License

MIT

## Voice demo and benchmark

After the source install above, run `.venv/bin/python -m scripts.voice_demo` on macOS.
The first run downloads Earlybird. Set `HF_HUB_OFFLINE=1` for subsequent offline runs.
The demo synthesizes eight phrases with Samantha and replays them in 80 ms blocks
without waiting for real time. It prints the final transcript and app match, without
using the microphone or executing any action.

On an Apple M5 Pro with Python 3.12, after one warm-up, five passes over the same
six launch requests and two negative controls gave 40/40 expected routing decisions.
Offline model load took 1.89 s. Processing 45.08 s of audio took 2.78 s (16.2× real time),
with 68.3 ms median and 103.0 ms p95 per clip. Peak process RSS was 754 MiB.
Timing excludes synthesis, loading and audio capture. This small synthetic check
doesn't measure general speech accuracy, Kinglet inference or desktop response time.

Upstream e9e71e0 test run: 671 passed, 15 skipped, 2 failed in test_live_voice.py
(name bias lookup raised KeyError for _su and sample-open-spotify.wav was missing).
