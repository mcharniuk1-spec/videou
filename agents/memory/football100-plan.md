---
name: football100-plan
description: "Max's plan and decisions for the 100-football-videos batch (voice split, Ballon d'Or focus, tone, scale) as of 2026-11-20"
metadata:
  node_type: memory
  type: project
  originSessionId: 3ecc6dfa-3604-4227-9ef7-70d80dba7636
  modified: 2026-11-20T15:52:44.429Z
---

**Scope (Max, 2026-11-20):** 100 scripts and 100 video drafts for UK-market football Shorts, mostly 30-40 s (range 30-80 s), built from ~1000 deduplicated news items plus an analysis of ~2000 YouTube videos/Shorts (1000 long clips 60-150 s, 1000 Shorts = 100 creators x 10). Tools: ffmpeg, Node 22, Python, HyperFrames, yt-dlp, uv, Palmier for the edit. Flipbook (Codex) inserts must cover at least 15% of each video; Codex prompts and reference notes are part of the output.

**Voice split:** 67 videos on the old local voice (Kokoro bm_george), 33 videos on ElevenLabs `eleven_flash_v2_5` (cheap model, about 0.5 credit/char, free plan 10,000 credits). The 33 ElevenLabs videos use 3 different voices, 11 videos each (my reading of "по 11 різними голосами"; alternative reading was 11 voices x 3 videos). Keep each ElevenLabs script at or under about 600 characters so 33 videos fit in 10,000 credits; check `estimate_only` and `account_get_usage` before each generation, `generations_count:1`, never retry.

**Stylised comic videos (Max, 2026-11-20):** of the Kokoro videos pick 40 (Max wrote "77" but 100 minus 33 is 67; I read it as the 67 Kokoro videos), and of the 33 ElevenLabs videos pick 9 (3 per voice), 49 in total, and give them a full comic-universe treatment: mostly Simpsons-like, others in other popular comic or series looks (South Park-style cut-out, shonen anime, US comic-book panels, Looney Tunes slapstick, Rick-and-Morty-like, Peanuts-minimal, ligne claire). Comedy, visually provocative, plot-driven characters, jokes and visual play; the Codex flipbook micro-generations must tell a story, not just loop. Use "style-inspired" prompts with generic descriptors and original characters (no named franchise characters, logos or catchphrases) because image tools may refuse them and rights risk; footballers stay caricatures. Pick the 49 by comic potential from the script stage. Flipbook budget: about 3 inserts of 2 s per stylised video (about 17% of a 35 s video); about 120-150 scenes, so batch Codex runs of 6 scenes (about 20+ runs) and reuse character sheets per style.

**Ballon d'Or winners (14 unique, 21st century):** one or more videos each. Focus on what happened to them lately (current club, career, life, last 90 days of news); at most 3 sentences of past context. Tone is both admiring and teasing: roast the past or the present, praise with real numbers. Safe-joke limits stay: no jokes on doping, health, injuries, war, family, legal troubles; every claim must be documented.

**Style rules:** see [[feedback-video-editing-style]] (9 rules incl. progressive 4-word subtitles with word highlight, zoom in/out, smooth interesting transitions). Data lives in [[football100-knowledge-db]]. Related: [[football-shorts-pipeline]].
