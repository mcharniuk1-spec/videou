# Episode 101 archive review

Run 2026120103, 1 December 2026. **Rendered and verified. Public edit awaits licensed exact-event footage.** No upload or outreach took place.

## Deliverables

- [Review MP4](101-archive-proof.mp4), 47.541667 s, 1080 × 1920, H.264 at 24 fps and 48 kHz stereo AAC.
- [Poster](poster.png) at 1080 × 1920 and [4K poster](poster-4k.jpg) at 2160 × 3840. Genuine dated portraits of Lamine Yamal and Raphinha appear over the original illustrated stadium, with tally, finish times, score, site and canonical About Football logo.
- [All-caps captions](101.srt), [upload metadata](metadata.txt), [match and photo sources](SOURCES.md) and [frame-accurate edit](101-proof-edl.json).
- [Original artwork](art/README.md), nine separated character or prop sprites under `art/sprites/` and three complete 1080p PNG sequences under `frames/`. Head 42 frames, right foot 45, left foot 60.
- Original [music and football cue timings](audio/cues.json). The 128 BPM bed is ducked against narration and drops around contact cues. Music, filtered crowd, boot impact, net effects and closing chime were synthesised for this episode.

## Checks

All 1,141 picture frames and the entire audio stream passed a full FFmpeg decode. Integrated loudness was −14.12 LUFS and measured true peak was −1.66 dBTP. Pillow decoded all 147 separately exported animation frames. The 19 edit intervals cover the entire video without gaps. Dated real-photo layouts and poster fill 87.1% of the runtime. Three labelled illustrations take the remaining 12.9%. No exact-event moving match footage is included.

Reviewed a midpoint thumbnail of every edit interval and frames decoded from the finished MP4. The review caught and corrected tight crops that obscured Olmo and Raphinha's faces before mastering. [Contact sheet](qa/final-contact.jpg) · [Header](qa/encoded-header.jpg) · [Right foot](qa/encoded-right.jpg) · [Left foot](qa/encoded-left.jpg)

All 41 captions match the 113 script words in uppercase, with ordered and non-overlapping times. Kokoro generated the British narration. Local Whisper reproduced 84% of exact tokens, with residual differences mainly in names, numbers and word boundaries. No independent listening review was recorded. [FFprobe](qa/ffprobe.json) · [Loudness](qa/loudness.txt) · [Verification summary](qa/verification.json)

The episode duplicates neither the Aston Villa 3–0 UEFA episode 040 nor the Yamal ranking in 067. SC-001 and the 101 planned story share one match-event identity. [Fact and audience record](SOURCES.md)

## Rebuild

From this directory, run `voice.py` and `mix_audio.py` with the established `../../../../video_build/kvenv/bin/python` environment and cached speech models. Run `python3 render.py` and `python3 verify.py` with system Python and Pillow, with `zsh finalize.sh` after rendering and before verification. FFmpeg and ffprobe must be on PATH. The original renders and the six licensed archival sources are bundled in `art/` and `media/`.

For the requested match-footage edition, use the four planned windows around 2′, 50′, 83′ and 90+1′ once permission is established. Recheck the new mix, caption placement, retained sources and picture chronology before any upload.
