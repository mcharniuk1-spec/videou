# Episode 176 archive review QA · 1 December 2026

| Check | Result |
| --- | --- |
| Event and script | Al Hazem 0–1 Al Nassr, 28 November. Costa 26′, Félix low cross and goalkeeper contact, Ronaldo crossbar, 100 consecutive league games scoring. The previous loss illustrates how the scoring stat works. Source links and qualifications are in [the article](EDITORIAL.md). |
| Source photos | Three dated, verified original Portugal archive photos by Bryan Berlin / WikiPortraits. The file originals remain intact. Caption cards and both posters visibly identify the dates. Each picture is a separate, credited CC BY-SA 4.0 panel. |
| Image generation | Five original built-in ImageGen plates and atlases, with 10 separate alpha cels. All 326 comic frames verified individually, covering six contiguous scene strips. Ball path, goalkeeper contact, goal and metric changes use independently composed layers. [Prompts](art/imagegen-prompts.json) · [Final contact sheets 1](qa/final-contact-1.jpg) and [2](qa/final-contact-2.jpg). |
| Picture and sound | 56.875 s, 1,365 H.264 frames, 1080 × 1920, CFR 24 fps and 48 kHz stereo AAC. Entire file passed FFmpeg decode with `-xerror`. Original 108 BPM instrumental and nine timed impact accents. Integrated −14.0 LUFS, −2.2 dBTP. |
| Captions and covers | 46 uppercase SRT cues with valid ordered times. Word-progress captions burned into the cut. Registered About Football logo, readable factual hook and three separately dated photos on both poster sizes. The 1080 × 1920 and 2160 × 3840 JPEG dimensions passed. |
| Preview | Standalone player, article, caption and 4K links resolve in the workspace. |
| Release condition | Archive review. The episode requires authorised footage of the 28 November match for the requested documentary cut. SPL and Fox highlights are reference sources. No exact-match footage was downloaded for this episode. |

Narration used the cached project Kokoro environment with `render_narration.py`. The episode compositor is `render.py`, with original sound design in `sound.py`. The 22-shot cut and timed Foley are recorded in the accompanying timeline and cue files. Visual review covered both poster sizes by dimensions, all 22 shot midpoints and the original photo/art sheets. The audio check confirms levels and full decode. A complete human listening pass is pending.
