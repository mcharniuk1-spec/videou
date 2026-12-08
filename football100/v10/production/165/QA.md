# 165 · Ronaldo, Turin and the ovation

**Full 57.33-second neo-synthwave episode, checked locally.** Seventeen windows and 42.46 seconds of Real Madrid’s original match-night interview lead the edit. The kick and the applauding crowd are labelled reconstructions. The genuine film, dated portraits and real-image composite covers account for 89.75% of the duration. [Master](165-turin-ovation.mp4) · [Sources](SOURCES.md)

| Check | Result |
| --- | --- |
| Format | 1,376 frames at 24 fps. H.264 yuv420p 1080 × 1920 and stereo AAC at 44.1 kHz. Full FFmpeg video and audio decode passed. Final mix −14.01 LUFS and −2.09 dBTP. SHA-256 `2c715657588c419ac6eacc7976ecfe1205dc21c376f279231eacc3f71e9be9f9`. [Verification](qa/verification.json) |
| Footage | All 17 intact 16:9 interview panels compared against their intended original. Source picture, producer’s text captions and source attribution retained. Local narration is clearly separate from the interview. [Timeline](165-edl.json) · [Source logic](picture-recipe.json) |
| Hook | Genuine match-night Ronaldo frame above dated real archive photographs of Gianluigi Buffon and Dani Carvajal. Uppercase hook, 64 MIN and 0–3 FT. The first 14 frames preserve the cover. Use 0:00.35 for an in-video cover. [1080 poster](poster.jpg) · [4K poster](poster-4k.jpg) |
| Art and pace | All 141 individual 1080 × 1920 animated frames are distinct. Separate stadium, stands, Ronaldo and ball bitmap assets. Separately authored score, caption and label layers. All 23 encoded cut midpoints inspected. [Picture review](qa/encoded-contact.jpg) |
| Voice | British Kokoro narration. All 44 uppercase SRT cues match the entire authorised script in order and within picture duration. Original 106 BPM synth and edited boot, net, crowd and scoreboard effects. [Captions](165.srt) · [Audio cues](sound-cues.json) |
| Release | Title, source credits, UK English setting, AI disclosure and AboutFootball.uk link mapped to upload. No Studio upload attempted while the daily channel limit is active. [Metadata](metadata.txt) |

Rebuild voice with the installed project Kokoro environment. Run `prepare_timeline.py`, `render.py`, `sound.py` and `verify.py` with the local production dependencies. The release film preserves the sponsor-free interview frame and uses original rather than broadcast match material.

An independent editorial review checked the source chronology, labelled reconstructions and overlap with 138. The final poster now labels 0–3 as full time, separate from the 64-minute goal. The updated master re-passed the complete picture, audio and caption checks.
