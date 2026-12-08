# 029 delivery check

**Complete local reel.** *PELÉ PLAYED FOOTBALL IN A SUIT AT THE WHITE HOUSE*. 33.208333 seconds, 797 frames, 1080 × 1920, CFR 24 fps and 44.1 kHz stereo AAC. The encoded mix measured −14.6 LUFS integrated and −1.4 dBTP. [Reel](029-pele-white-house.mp4) · [SHA-256](029-pele-white-house.sha256) · [Rendered checks](qa/verification.json)

| Image source | Frames | Portion |
| --- | ---: | ---: |
| Authentic exact-date White House camera visible | 797 | 100% |
| Authentic picture without an original illustrated layer | 772 | 96.86324% |
| Short animated accent below the full authentic native image | 25 | 3.13676% |
| Still-only or fully illustrated | 0 | 0% |

All 797 decoded frames passed comparison with the complete matching source-camera window, preserving the original edge pixels after the recorded uniform grade and resize. Seventeen non-overlapping source intervals cut between Pelé close-ups, adults showing the ball, a real kick, a real throw and the game. The throw is visible around 24.50 seconds. Real play with Pelé in a suit follows at 26.875–31.46 seconds. The source matches the exact event throughout. [EDL](edl.json) · [Contact sheet](qa/contact.jpg) · [Motion accounting](motion-coverage.json)

Pelé's verbatim request begins at master 13.666667 and original 162.800. The decoded waveform had 0.990629 correlation with the original. Forty uppercase UK-English subtitle cues match the script, each at least 200 ms, up to three words. The brief cue `WHITE HOUSE · 1982` identifies the location and time. [Captions](029-en-GB.srt) · [Speech timing](voice-timing.json)

The standalone poster uses the exact-event Pelé and Reagan camera close-up foreground and the White House Photographic Office's exact three-person image of the opening kick below it. The generated garden appears behind both real images. The clean moving-frame thumbnail is **32.666667 seconds**. [1080p cover](poster.jpg) · [4K cover](poster-4k.jpg) · [Embedded still](qa/thumbnail.jpg)

The event/date/person/source check scanned 104 production, 100 legacy, 50 public-snapshot, 10 V10 and 10 V9 publication entries. There were no matches before registration. No channel action was taken for this package. The 1982 picture is standard-definition footage presented in full over a soft matching background. [Rights and sources](SOURCES.md) · [Publish copy](metadata.txt)

## Rebuild

From this package directory, use the project's offline Kokoro and Whisper environment for `voice.py`. Use the host Python with NumPy and Pillow for `render.py` and `verify.py`.
