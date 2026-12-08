# Research notes 2026-12-01 (agent output; verify before relying)

## Tools and music
## Tools (checked 2026-12-01)
Licence and last push come from `https://api.github.com/repos/<owner>/<repo>` unless another source is noted. Install weights are my estimates (unverified, nothing was installed).

| # | Tool / repo | Licence | Last push | Use for us | Weight on Apple Silicon |
|---|---|---|---|---|---|
| 1 | Motion Canvas https://github.com/motion-canvas/motion-canvas | MIT | 2026-07-02 | TypeScript vector animation: tactics boards, stat graphics | Medium (Node) |
| 2 | Revideo https://github.com/midrender/revideo (moved from redotvideo) | MIT | 2026-07-15 | Motion Canvas-style scenes with a headless render API for batches | Medium (Node, headless browser, FFmpeg) |
| 3 | Manim CE https://github.com/ManimCommunity/manim | MIT | 2026-11-30 | Animated charts, pitch diagrams | Medium to heavy (Cairo/Pango; LaTeX optional) |
| 4 | editly https://github.com/mifi/editly | MIT | 2025-05-12 (slow) | JSON-declared assembly with GL transitions | Medium; native `gl` module may be hard to build |
| 5 | MoviePy https://github.com/Zulko/moviepy | MIT | 2026-08-26 | Python cuts, overlays, compositing | Light (needs FFmpeg) |
| 6 | gl-transitions https://github.com/gl-transitions/gl-transitions | MIT; README says two transitions are BSD, check each header ([README](https://github.com/gl-transitions/gl-transitions#license)) | 2026-12-01 | Whip, glitch and zoom transitions | Tiny shaders; needs a WebGL host |
| 7 | WhisperX https://github.com/m-bain/whisperX | BSD-2 | 2026-11-21 | Word-level caption timing. On Mac it runs on CPU: `--device cpu --compute_type int8` ([README](https://github.com/m-bain/whisperX)) | Heavy: PyTorch (~139 MB wheel, [PyPI](https://pypi.org/project/torch/)) plus models; Python 3.10–3.13 |
| 8 | whisper.cpp https://github.com/ggml-org/whisper.cpp | MIT | 2026-12-01 | Lighter local ASR alternative; word timing is likely less precise than WhisperX (unverified) | Light build, plus model file |
| 9 | PySceneDetect https://github.com/Breakthrough/PySceneDetect | BSD-3 | 2026-11-30 | Split source footage into shots | Light (OpenCV) |
| 10 | librosa https://github.com/librosa/librosa | ISC | 2026-12-01 | Beat and onset times for cut-on-beat | Light to medium; current release needs Python 3.12+ ([PyPI](https://pypi.org/project/librosa/)) |
| 11 | Depth Anything V2 https://github.com/DepthAnything/Depth-Anything-V2 | Code and Small model Apache-2.0; Base, Large and Giant are CC-BY-NC, so use Small only ([README](https://github.com/DepthAnything/Depth-Anything-V2#license)) | 2026-03-24 | Depth maps for 2.5D parallax from stills | Light with [Core ML Small](https://huggingface.co/apple/coreml-depth-anything-v2-small); heavy with PyTorch (MPS supported) |
| 12 | GSAP (kinetic type, SplitText) https://github.com/greensock/GSAP | Not open source: free "no charge" licence, commercial use allowed, restricts competing visual builders ([licence](https://gsap.com/community/standard-license/)) | 2026-11-04 | Kinetic typography inside HyperFrames | Very light |
| 13 | dotLottie web https://github.com/LottieFiles/dotlottie-web (or https://github.com/airbnb/lottie-web) | MIT (player only; check each animation's licence) | 2026-11-29 (lottie-web 2025-09-01) | Reusable icons, goal bursts, stingers | Very light |
| 14 | rembg https://github.com/danielgatis/rembg | MIT code; model weight licences vary (unverified) | 2026-11-24 | Player cut-outs for parallax layers and text-behind-subject | Medium (ONNX runtime plus models) |

Other notes:
- **Beat detection:** [beat_this](https://github.com/CPJKU/beat_this) (MIT) is an option if librosa misses the beat. Avoid [madmom](https://github.com/CPJKU/madmom/blob/master/LICENSE) for monetised work, because its model files are CC BY-NC-SA.
- **Depth:** [Depth Anything 3](https://github.com/ByteDance-Seed/Depth-Anything-3) has Apache-2.0 Small and Base models; its Large and Giant any-view models are CC BY-NC.

## Music
No source guarantees zero Content ID claims. Keep the licence proof and source URL for every track.

| Source | Terms | Verdict |
|---|---|---|
| [YouTube Audio Library](https://support.google.com/youtube/answer/3376882) | YouTube calls it copyright-safe; monetisable in YPP; CC tracks need credit | First choice. Filter for energetic electronic. Cross-platform use is unverified |
| [Incompetech](https://incompetech.com/music/royalty-free/licenses/) | Free with credit, or paid licence without | Safe terms; phonk/synthwave fit is unverified |
| [NCS](https://ncs.io/usage-policy) | Independent creators may monetise; Shorts need no description credit; brands and businesses need a licence | High energy; check channel status against the formal terms |
| [Pixabay Music](https://pixabay.com/service/license-summary/) | Free, no attribution; no standalone redistribution; third-party rights are your responsibility | Usable; check each track. Content ID risk per track is unverified |
| [Uppbeat free](https://uppbeat.io/help/uppbeat-premium) | Search results indicate non-commercial only, with credit (pricing page returned 429, so unverified) | Do not use free tier on a monetised channel |

**Shorts over 1 minute:** the [Help page](https://support.google.com/youtube/answer/15424877?hl=en) I fetched says an active claim of any type blocks them. A search summary reported a newer rule (from 2026-09-24) that removes automatic blocking; I could not confirm it on a fetched page. Keep Shorts at 60 s or less, or use claim-free audio.

## Recommended minimal stack
- **Render:** keep HyperFrames or Remotion as the only renderer, plus FFmpeg. Add GSAP for kinetic type in HyperFrames.
- **Captions:** WhisperX (CPU).
- **Cutting:** PySceneDetect for shots, librosa for beats.
- **Stills:** Depth Anything V2 Small (Core ML), with rembg only when a cut-out is needed.
- **Transitions:** a few gl-transitions shaders.
- **Music:** YouTube Audio Library first.
- **Skip for now:** Motion Canvas, Revideo and editly duplicate the renderer. Add Manim only if data diagrams become a recurring format.

Licences above cover the tools only, not match footage, player photos, club crests or broadcast audio.

No files were created or changed in the project.

## YouTube rules
YouTube rules for a Shorts football news channel, checked 2026-12-01 against official pages. Read-only; no files changed. Pages were read through a summarising fetch tool, so re-check exact wording before quoting it. "Inference" marks my interpretation.

**1. Shorts thumbnails**
- Desktop Studio: custom image upload via the Short's Thumbnail > Upload file. Recommended 9:16, 2160x3840, minimum height 640 px, up to 50 MB, JPG/PNG. https://support.google.com/youtube/answer/72431?hl=en&co=GENIE.Platform%3DDesktop
- Studio mobile app: the current Android and iOS help pages give Content > Short > Edit > Edit thumbnail > Upload, after upload. https://support.google.com/youtube/answer/72431?hl=en&co=GENIE.Platform%3DAndroid and https://support.google.com/youtube/answer/72431?hl=en&co=GENIE.Platform%3DiOS
- Chosen frame: in the YouTube app, both during upload and afterwards. The page says that edit is not available from Studio. https://support.google.com/youtube/answer/10343433?hl=en&co=GENIE.Platform%3DAndroid
- A 2026-07-24 blog says custom Shorts thumbnails launched first for YouTube Partner Program (YPP) creators, with wider access later. It also says desktop offers three suggested frames. https://blog.youtube/news-and-events/youtube-studio-custom-thumbnail-updates/
- Custom thumbnails need a verified account (phone verification, intermediate features). There is an unpublished daily thumbnail limit. https://support.google.com/youtube/answer/9890437
- Unverified: whether non-YPP channels have the Shorts custom upload today. The help pages state no YPP condition. Check in the channel's own Studio.
- Unverified: custom image upload during the initial Shorts upload flow.

**2. Altered or synthetic content disclosure**
- Required for realistic content that makes a real person appear to say or do something they did not, alters real events or places, or generates a realistic scene that did not happen. Examples include a fake match between real athletes, a fake arrest, and invented advice. https://support.google.com/youtube/answer/14328491?hl=en&co=GENIE.Platform%3DDesktop
- Not required for clearly unrealistic content, minor aesthetic edits, or production assistance (script, thumbnail, title, infographic). Same URL.
- Inference: photoreal AI images of real footballers or managers inside a Short that depict moments that did not happen should be disclosed. Obvious cartoons need not be. A misleading AI thumbnail is still covered by item 7.
- Disclosure alone does not limit audience or monetisation. Repeated non-disclosure can bring forced labels, removal or YPP suspension. Same URL.
- Doctored or misattributed content with serious risk of egregious harm can be removed even if disclosed. https://support.google.com/youtube/answer/10834785

**3. Monetisation: inauthentic and reused content**
- Inauthentic (renamed from "repetitious" on 2025-07-15) covers mass-produced or templated content, including AI content from generic templates. A shared intro and outro is fine if the bulk differs. https://support.google.com/youtube/answer/1311392?hl=en
- Reused content covers repurposed material without meaningful added value. Commentary and critical review can qualify. This is separate from copyright, so permission alone does not satisfy it. Same URL.
- Shorts views are ineligible for unedited film or TV clips, re-uploads, and compilations with nothing original added. https://support.google.com/youtube/answer/12504220?hl=en
- Inference: this is a material risk for an automated batch of similar templated TTS news Shorts. Vary structure and add original analysis.

**4. Copyright**
- Strikes come from valid legal removal requests. Completing Copyright School lets a strike expire after 90 days. Three strikes put the account and associated channels at risk of termination. A scheduled removal request gives 7 days to delete and avoid the strike. https://support.google.com/youtube/answer/2814000?hl=en
- Content ID claims are automated and can block, monetise or track. They usually do not affect channel standing and are not strikes.
- Shorts between 1 and 3 minutes with an active claim are blocked. https://support.google.com/youtube/answer/6013276?hl=en

**5. Daily upload limits**
- There is a 24-hour limit across desktop, mobile and API. It varies by region and channel history, and no number is published. Strikes can affect it. https://support.google.com/youtube/answer/10383400?hl=en (seen via search summary)
- Advanced access (ID or video verification, or channel history) usually gives higher limits. No specific number is guaranteed. https://support.google.com/youtube/answer/9890437

**6. Data API v3 (changed recently)**
- `videos.insert`: 1 unit in its own Video Uploads bucket, default 100 calls per day.
- `search.list`: 1 unit in its own Search Queries bucket, default 100 calls per day.
- Other methods share 10,000 units per day. https://developers.google.com/youtube/v3/determine_quota_cost and https://developers.google.com/youtube/v3/docs/search/list
- The old figures of about 1600 units per upload are obsolete (cut to about 100 on 2025-12-04; separate buckets from 2026-06-01).
- Private-only restriction for unverified projects: lifted on 2026-11-02. https://developers.google.com/youtube/v3/revision_history and https://developers.google.com/youtube/v3/docs/videos/insert
- Conflict: a help page still says uploads via unverified API services can be locked private with no appeal. https://support.google.com/youtube/answer/7300965?hl=en . Test one upload and read back its status.
- The channel's own upload limit still applies on top of API quota. Extra quota requires an audit.

**7. Misleading titles, thumbnails and metadata**
- Titles, thumbnails or imagery that promise what the video does not deliver are prohibited clickbait. Outcomes include removal, a warning or strike, suspended monetisation or termination. https://support.google.com/youtube/answer/2801973?hl=en
- Thumbnails must also meet the Community Guidelines. Violations can bring a strike or loss of thumbnail privileges for 30 days. https://support.google.com/youtube/answer/72431?hl=en&co=GENIE.Platform%3DDesktop
- Unrelated or misleading tags can get a video locked private. https://support.google.com/youtube/answer/7300965?hl=en

**8. Gambling and betting odds**
- Prohibited: directing viewers to uncertified gambling or sportsbook sites, and promising guaranteed returns (even for certified sites).
- Age-restricted: content that facilitates access to, promotes or depicts online gambling.
- Exceptions may apply to sports betting content from Google-certified providers. https://support.google.com/youtube/answer/9229611?hl=en
- The March 2025 update extended "directing" to links, logos and verbal mentions. This is from a search summary only. https://support.google.com/youtube/thread/328728041
- A further enforcement tightening dated 2025-11-17 was announced. Its details are unverified. https://support.google.com/youtube/thread/383711785
- No rule found that addresses merely mentioning odds (unverified either way). Inference: neutral odds mentions with no sportsbook name, logo, link or tips are lower risk. "Sure bet" wording is prohibited territory.


## Skeptic corrections
Checked 2026-12-01, read-only. Only problems are listed. Claims not listed were either confirmed or not fully re-checked (see the end).

1. **Shorts of 1–3 min with a Content ID claim (YouTube item 4; also the Music section note): stated as settled, but official pages conflict.**
   - The en-GB iOS Shorts page says such Shorts "will no longer be automatically blocked and may remain playable on YouTube". I confirmed this in the raw page text. https://support.google.com/youtube/answer/10343433?hl=en-GB&co=GENIE.Platform%3DiOS
   - The en iOS and Android versions, and help pages 15424877 and 6013276 (en and en-GB), still say they are blocked. https://support.google.com/youtube/answer/10343433?hl=en&co=GENIE.Platform%3DiOS , https://support.google.com/youtube/answer/15424877?hl=en , https://support.google.com/youtube/answer/6013276?hl=en
   - A search summary dates the new rule to new Shorts from 2026-09-24. I did not see that date in any fetched page text (unverified).
   - Correct statement: "Official pages conflict on whether claimed 1–3 min Shorts are still auto-blocked. Check the upload's status in Studio, and treat claim-free audio or 60 s or less as the safe choice."
   - The Tools section's "I could not confirm it on a fetched page" is now outdated.

2. **Thumbnails and API (items 1 and 6): material omission.**
   - Since 2026-11-03, the Data API `thumbnails.set` supports custom thumbnails for Shorts, after the video finishes processing. https://developers.google.com/youtube/v3/revision_history
   - The maximum is 50 MB and a call costs about 50 units. https://developers.google.com/youtube/v3/docs/thumbnails/set
   - These units come from the shared pool, not the upload bucket. https://developers.google.com/youtube/v3/determine_quota_cost
   - Whether this works on a non-YPP channel is unverified.

3. **Tools table, WhisperX weight ("PyTorch ~139 MB wheel"): wrong version.**
   - 139 MB is the macOS arm64 wheel of the latest torch, 2.15.0. https://pypi.org/pypi/torch/json
   - WhisperX pins `torch~=2.8.0`. https://raw.githubusercontent.com/m-bain/whisperX/main/pyproject.toml
   - The 2.8.0 macOS arm64 wheel is about 74 MB (dependencies and models are extra). https://pypi.org/pypi/torch/2.8.0/json

4. **Depth note (minor, incomplete).** Depth Anything 3 also releases DA3Metric-Large and DA3Mono-Large under Apache-2.0, not only Small and Base. The CC BY-NC models are the Giant, Large (any-view) and Nested ones. https://github.com/ByteDance-Seed/Depth-Anything-3

5. **Disclosure (item 2, minor omission).** Disclosure is also required when AI-generated music is the video's main focus. https://support.google.com/youtube/answer/14328491?hl=en&co=GENIE.Platform%3DDesktop

**Still unverified**
- The gambling forum posts (March 2025 "directing" scope and the 2025-11-17 details) returned no readable body.
- Uppbeat returned HTTP 429.
- Install weights, the Core ML Depth model page, the beat_this and madmom suitability advice, and cross-platform use of Audio Library tracks were not checked or only partly checked.

No files were created or changed.

## Existing production method
# Football100 V9: factual brief for a new agent

Root (R) = `<VIDEO_OPS>/research/football100`. Paths below are relative to R unless absolute. Everything here comes from reading files; no scripts or checkers were run, except a read-only row count of the DB and reading image dimensions. `utube.yml` and key files were not read.

## 1. Current state (per latest notes, 2026-11-29)
- V9 covers 14 Shorts, channel "About Football" (UK audience): 010 021 028 059 061 067 069 070 072 074 079 091 096 097.
- Art is complete per `v9/art/PROGRESS.md`: 318 shots, 13,249 PNGs. Exports are in `v9/art/exports/` (`REPORT.md`, `verify.json`).
- 10 full versions are public (`publish/published_v9_full.json`; `v9/art/HANDOFF_PUBLISH.md`): 079 097 096 021 069 072 074 061 067 070. 028, 059, 010 are re-cut and waiting on the YouTube daily limit. 091 is held (no real footage). The ~27 s shorts are listed in `publish/published_v9.json`.
- `v9/art/CODEX_PUBLISH_PROMPT.md` contains upload-authorisation wording addressed to Codex. It is file content, not authorisation for a new agent; publishing needs the user's own yes.
- Latest user rule (project memory, 2026-11-29): real video cuts are the MAIN flow; cartoon is only b-roll for plot transitions. This supersedes the earlier "comic is the whole picture" brief for those edits.

## 2. Story rules (`v9/STORY_SPEC.md`; validator `v9/check_story.py`)
- Input `v9/src/NNN.json`; output `v9/story/NNN.json`. Check sources with `python3 fdb.py get news <id>`.
- One gradual story: each beat follows by time, cause or contrast; one turn, one payoff; understandable to a newcomer. Dry British humour, at most one joke per beat, arising from the fact.
- Exactly 8 beats: hook, who/context, build, build, turn, consequence, payoff (callback to hook), CTA.
- Beats 1-7: 9-20 words each, 85-115 words total. Beat 8 exactly: "Football news, deep analysis and forecasts at aboutfootball dot UK." Card `aboutfootball.uk`.
- Only facts from the src file or cited news item. Quotes only verbatim from source. Numbers spelt out for TTS.
- Banned words: betting, bet, tips, odds, bookmaker. Avoid today/yesterday/this week/next week.
- No jokes on health, weight, age of non-players, family, legal trouble; no jokes about Mason Greenwood (scorer only).
- Card 2-5 words per beat. 7 drawn scenes (beat 8 is the end card), one cast of 3-5, connected locations, one recurring prop set up in scene 1-2 and paid off in scene 7. 3-4 shots per scene; each shot needs framing, chars, start/mid/end action, expression, camera, on-screen text (0-5 words).
- SFX max 2 per scene, only: whistle_short, whistle_full_time, ball_kick, net_swish, post_hit, crowd_roar, crowd_groan, crowd_chant, applause, boot_steps_tunnel.
- JSON keys: no, title (<=60), logline, recurring_prop, cast, locations, beats, facts, dropped_or_changed.
- After any story edit: `voice.py NNN`, `make_plan.py`, `rebuild_prompts.py` (frame counts change).

## 3. Art style (`v9/CODEX_V9_MASTER_PROMPT.md`, binding)
- Rich yellow-skinned TV-sitcom comic: large round eyes with small pupils, overbite/expressive mouth, four fingers, even ink outline, saturated flat colour with 1-2 shadow tones and rim light; real anatomy and weight; cinematic framing with fore/mid/background. Original characters only; never copy an existing show.
- Real people: respectful recognisable caricatures, name label at first appearance. No crests, sponsors, logos or replica kits.
- Quality reference: `anim3/012/s05/`, `anim3/015/s01/`, `anim3/016/s06/`, `anim3/019/s03/`, `anim3/020/s08/`, `anim/003/s05/`, `poster3/011.png`.
- Banned anti-reference (flat code-drawn dolls): `anim3/022/s54/`, `anim3/024/s55/`, `anim3/029/s01/`, `anim/001/s01/`, `poster3/012.png`, `anim3/011/_sheet.png`.
- Never draw: injuries, blood, illness, drugs, alcohol drinking, crime, family of real people, children, politics, religion, war, violence, sexual content, gambling. One exception: 028's adult mother character Dona Marlene.
- Layout (1080x1920): no text/faces/key action at y<230 or y>1450; key text x 60-900; for shots under the hook/question cards (first 5.4 s, last 3.5 s) keep faces and text below y=620. Medium-shot hero >=45% of height. Text: heavy condensed, cap height >=72 px, dark outline, up by frame 4, readable >=20 frames. No logo, subtitles or end card in the art.
- Transitions are drawn inside shot frame counts (last 6 + first 6 frames), scenes 1>7 in order: ball wipe, whip right, prop wipe, punch-in, whip left, match cut. Hard cuts inside a scene. Final 6 frames clean.

## 4. Image-generation workflow
- Briefs: `v9/codex/NNN.md` (generated by `v9/make_plan.py`). `v9/plan.json` frame counts are binding. `v9/CODEX_V9_FULL_PROMPT.md` (254 KB) = master prompt plus all 14 briefs as appendix (only its headings and matches were inspected). Kickoff text: `v9/CODEX_START.md`. Resume prompt: `v9/art/CONTINUOUS_PRODUCTION_PROMPT.md`.
- Per video: brief > `_sheet.png` (cast front/3-quarter/profile, 5 expressions, hands, prop, locations; shorter side >=1000) > `storyboard.md` > `cover.png` (1080x1920, safe y 300-1400, 2-5 word headline) > shots in order > `python3 v9/check_art.py NNN --fix` > midpoint contact sheet vs references > append to `v9/art/PROGRESS.md`.
- Per shot: >=3 key drawings (5-8 for fast action) using the sheet as image reference; separate background plate, character and prop alpha layers, foreground, effects; extra mouths/blinks/hands; code composites every 24 fps frame. No pan/zoom-only shots, no cross-dissolves, no identical frames, >=~2% of frame moving independently. Land accents on the brief's beat frames with 2-3 frames anticipation.
- Naming: `v9/art/NNN/{_sheet.png, storyboard.md, cover.png, sXkY/f0001.png...fNNNN.png}`, opaque RGB 1080x1920. Sources and scripts: `v9/art/_src/NNN/sXkY/`.
- Observed generated assets: sheets 1536x1024; plates `plate.png` 941x1672; pose strips `poses.png` 2172x724 RGBA (several cels side by side). Example compositor `v9/art/_src/079/s2k1/render.py` slices the strip, thresholds alpha (comment: ImageGen leaves a low-opacity matte), resizes the plate with `ImageOps.fit`, renders to `review-frames/`. Other forms: `v9/art/_src/097/render.py`, `v9/art/_src/091/scene_*.py`, `v9/art/_src/010/{opening.py,full.py,common/}`.
- Frame totals per video (REPORT.md): 079 875, 097 888, 091 986, 096 889, 010 973, 021 926, 028 1025, 059 975, 061 964, 067 968, 069 948, 070 953, 072 946, 074 933.
- Production used parallel lanes, one video per worker.
- **Previous Codex chat/thread name: not stated** in the .md/.py/.txt files searched under R. ("Thread: B" in `anim/*/storyboard.md` is a story thread.) `~/.codex` was not inspected. The only stated detail is that generation used "ImageGen"; no model or settings recorded.

## 5. Brand assets and fonts
- `v8/brand/`: `outro_v8.png` (official end card), `outro.html` (source; contains the SVG mark), `Inter.woff2`, `Barlow.woff2`, `DESIGN.md`.
- Tokens: navy `#0d1b32`, navy-2 `#14284a`, amber `#ffc247`. Wordmark "about" white, "football" amber, ".uk" white; Inter 800/700; Barlow Condensed 900. Tagline NEWS · ANALYSIS · FORECASTS; button MORE AT ABOUTFOOTBALL.UK. No betting wording.
- `brand/mark-body.svg`, `brand/mark-lines.svg` (official mark); `brand/portrait/` (`aboutfootball_lockup_stacked.png` 1000x720, `aboutfootball_corner_badge.png` 560x150, README).
- `v9/brand.py`: `layers(n, out)` renders frame+logo chip, hook, post-hook, question PNGs via Google Chrome headless; text from `v9/publish/NNN.json`.
- Captions: `v2/tools/captions.py` (PIL, Impact, <=5 words, <=2 lines, amber word highlight, y=1475). Its docstring says this ffmpeg build lacks libass/drawtext.

## 6. Voice and audio
- `v9/voice.py`, run with `../video_build/kvenv/bin/python v9/voice.py NNN`. Kokoro `lang_code="b"`, voice `bm_george`, speed 1.12; "dot UK" sent as "dot U K"; chain: silence trim both ends (-45 dB), `atempo=1.08`, `acompressor=threshold=-18dB:ratio=3`, `loudnorm=I=-14:TP=-1.5:LRA=7`, 44.1 kHz; 0.4 s between beats; faster-whisper `small` int8 CPU for word timings.
- Outputs `v9/voice/NNN.wav` and `NNN.json` (dur, line_starts, line_ends, words, asr_exact_match). **V9 narration lives here, not in `scripts/NNN.json`.**
- Music `v8/music/*.mp3` (Mixkit free licence per `v8/README.md`); beats `v9/beats.py` > `v9/beats.json`; SFX `v9/sfx/` (+`LICENSE.md`). Mix: music loudnorm -17.5 in `v9/assemble.py`, ducked under voice; final -14.5 LUFS.
- Reels re-edit `v9/art/_src/reels.py`: narration slowed F=1.18, CC0 phonk `../video_build/music/phonk_song.mp3`, synthesized whooshes/impacts.

## 7. Assembly, data tools, QA
Assembly:
- `v9/assemble.py NNN [--draft]` (30 fps; do not edit or use for delivery).
- `v9/art/_src/assemble24.py` (24 fps masters/shorts; exports = 3 cover frames + animation + end card).
- `v9/art/_src/{realcut.py, reels.py, build_inserts.py, build_inserts_final.py}`. Do not run `build_inserts.py` over 028/059/010; do not rebuild their reels files with `realcut.py`.
- Montage rules: `v9/art/CLAUDE_V9_MONTAGE.md` (24 fps integer timeline; H.264 1080x1920 SAR 1:1 yuv420p, AAC 44.1k stereo, faststart; short 240-720 frames; no speed-up; EDLs; no publishing). Ranges in `v9/art/MONTAGE_TIMELINE.csv`.

Data:
- `fdb.py` > `db/f100.sqlite` (zstd blobs, FTS5). Commands: `init`, `ingest-news [files]`, `ingest-bo`, `ingest-corpus`, `ingest-old`, `q "<terms>" [--t news|vids|scripts] [-n 8]`, `get news|bo|vid|script <key>`, `put-script <no> <json>`, `stats`, `pack`.
- Current rows: news 800, bo 15, frames 220, **vids 0, tr 0, scripts 0** (so `--t vids|scripts` returns nothing).
- `corpus_harvest.py discover|pick|enrich|captions|stats|longchan|picklong`: yt-dlp (`~/.agent-reach-venv/bin/yt-dlp`), no media download. Collects YouTube search results, channel pools, top Shorts per channel (target 100 creators x 10), long videos 60-150 s (target 1000, <=10 per creator), per-video metadata and English auto-captions. Output in `corpus/` (`*_meta.jsonl`, `*_pick*`, `corpus_all.json`, `subs/`).
- News lanes: `news/lane_01..40.json`, `news_dedup.json`, `dedupe.py`.
- `report/`: `build_features.py`, `export_report.py`, `reconcile.py`, `taxonomy.py`, `features.json`, `final_all.json`, `report_rows.json`; `annot/` (A_, B_, ADJ_ files), `final/` (NN.json, `CORRECTIONS.json`, `QA_notes.md`), `ctx/`, `thumbs/`. Workbook: `FINAL_100/football100_report.xlsx` (per project memory).
- READMEs: `v9/README.md`, `v8/README.md`, `v7/README.md`, `codex/README.md`, `FINAL_100_v3/README.md`, `brand/portrait/README.md`.

QA:
- `v9/check_story.py NNN` (must print OK).
- `v9/check_art.py [NNN] [--fix]`: missing/extra frames, size/mode, identical neighbours, push/pan-only, flat art, cover and sheet. Done = "all good".
- `v9/art/_src/audit_delivery.py [NNN] [--json f]`: exact file set, PNG format, SHA-256 uniqueness within shot.
- `v9/art/_src/verify24.py [NNN]`: stream fields, frame count, A/V, frames vs source PNGs, loudness, captions; writes `exports/verify.json` and contact sheets.
- `v9/publish/check_pub.py` (rules `v9/publish/SPEC.md`: title <=70, hook/posthook/question limits, 4-5 hashtags starting #Shorts, 10-14 tags <=450 chars, footer, "Cartoon re-enactment.", no betting words, keep "reportedly"). `make_sheet.py` > `PUBLISH_SHEET.md`.
- Visual notes: `v9/art/_src/NNN/QA.md` (not every ID has one), `097/visual-review.md`, `v9/art/inserts/REVIEW_v7.md`.

## 8. Lessons and failures recorded
- Code-drawn dolls and the first flipbook (tiny figures, flat, label over prop) were rejected.
- Passing `check_art.py` did not mean good art: headless/duplicated characters, clipped or broken lettering, paste outlines, stray lettering. Fixes are in `v9/art/_src/patch/`; originals kept unchanged. Review every shot visually.
- Remaining art caveats: stiff pose swaps, limited joint articulation, floating props, flat bust cuts, seams; some match cuts weak (079, 010).
- No listening test and no real-time playback review was done; likeness of real people not verified.
- Facts go stale: re-verify before publishing (072 and 074 needed story/voice changes; 074 wrongly said Kilman "headed" it; recheck 010 Benzema ambassador deal, 061 Brighton position, 021, 067).
- Real footage: excerpts in `footage/NNN/c*.mp4` are third-party with no licence held and URLs not logged (copyright claim/strike risk). `v9/art/inserts/REVIEW_v7.md` lists rejected clips (betting boards, creator watermarks, family tribute). Wikimedia returned HTTP 429.
- YouTube: "Daily upload limit reached" (about 10/day); stop, never click Verify; check Shorts tab and drafts for duplicates.
- Older end card had a wrongly traced ball; use `v8/brand/outro_v8.png`. Old covers/CTAs said betting tips.
- Scheduled upload task was refused by the permission check. One agent used the user's own browser tab during publishing; each should use only its own.
- Earlier user edit rules (`~/.claude/projects/-Volumes-MAXITO-Video-Operations/memory/feedback-video-editing-style.md`): fact on screen when spoken and held >=2 s, smoother transitions, varied backgrounds, inserts >=2.5 s, cuts on beat, progressive max ~4-word subtitles, British funny voice, no jokes on doping/health/war/family.
