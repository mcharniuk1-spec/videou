export const meta = {
  name: 'v13-infra-research-footage',
  description: 'Build v13 tooling (tracking/blur, Remotion HUD, music, Palmier recipe, assembler) in parallel with news research and exact-moment footage hunting for 12 candidate stories',
  phases: [
    { title: 'Tooling', detail: 'tracker, gfx, music, palmier, assembler lanes' },
    { title: 'Research', detail: 'two researchers, 6 candidate stories each' },
    { title: 'Footage', detail: 'one hunter per candidate story' },
  ],
}

const ROOT = '<VIDEO_OPS>/research/football100'
const COMMON = `FIRST read ${ROOT}/v13/BRIEF.md completely and obey it. Project root ROOT=${ROOT}. Today is 2026-12-05. Reply in English in your final structured output. Do not publish, do not touch YouTube Studio, do not message anyone, do not read secret/key files. Write only inside your own lane's files/folders. When you finish, make sure everything you claim works was actually run and (for visuals) actually looked at with the Read tool on PNG/JPG frames.`

const LANE_SCHEMA = { type: 'object', properties: { ok: { type: 'boolean' }, summary: { type: 'string' }, key_files: { type: 'array', items: { type: 'string' } }, caveats: { type: 'array', items: { type: 'string' } } }, required: ['ok', 'summary', 'key_files', 'caveats'] }

const GFX_JSON = `gfx.json top-level contract (shared by the gfx lane and the assembler lane): {"fps":30,"duration":<seconds>,"captions":[{"t0":s,"t1":s,"text":"ALL CAPS TEXT","hi":[indices of words to colour pale-yellow, optional]}],"items":[{"type":"scorebug|goal_banner|player_tag|stat_row|prob_bars|rumour_card|transfer_card|rating_badge|lower_third|hook_title|source_card|end_card","t":start_s,"len":seconds,"props":{...type specific...}}],"subject_tracks":[{"id":"<name>","t0":s,"t1":s,"track":[{"t":s,"cx":0-1,"cy":0-1,"w":0-1,"h":0-1}]}]} (times in seconds on the final video timeline; player_tag props may reference a subject track by id).`

const lanes = [
  {
    key: 'tracker', label: 'lane:tracker',
    prompt: `${COMMON}

LANE = TRACKER (own folder: ${ROOT}/v13/tools/ — files prep_clip.py, peek.py, swift helper sources/binary, TRACKER.md; test outputs in ${ROOT}/v13/work/_tracker_test/).
Build the footage-prep tool that turns a raw broadcast moment into a premium 9:16 clip with subject tracking, background blur and punch-in zoom.

Deliver:
1) peek.py: "python3 v13/tools/peek.py --src FILE --t SECONDS [--out PNG]" -> exports that frame with a 0-1 coordinate grid AND numbered boxes of people detected by Apple Vision (VNDetectHumanRectanglesRequest or better; also try VNDetectHumanBodyPoseRequest if useful) so an agent can LOOK at the PNG and choose the player by id/bbox. Also prints the boxes as JSON.
2) prep_clip.py CLI (python3, calls a compiled Swift helper via subprocess for Vision work; compile with swiftc, cache the binary in v13/tools/bin/): arguments: --src, --in, --out (source seconds), --subject-t T0 and --subject-box x,y,w,h (normalized in the SOURCE frame at T0, chosen by the caller after peek.py) , --event-t (source seconds of the strike/goal/key action, optional), --zoom-base (e.g. 1.0 = full 9:16 height crop), --zoom-punch (e.g. 1.35 punch-in ramp towards the event), --slowmo "t_a:t_b:rate" (source seconds range and rate e.g. 0.5; use real source frames when fps>=50, otherwise ffmpeg minterpolate or frame blending – pick whichever looks cleanest after testing), --blur strength (0 disables), --grade subtle|none, --out-file clip.mp4, --json sidecar path. Pipeline: decode source at full resolution; Vision VNTrackObjectRequest tracking forward AND backward from T0 (re-seed with a re-detection when confidence drops; keep a lost-track fallback that holds/eases); smooth the crop path (One-Euro or critically-damped spring, no jitter, no sudden zoom steps); crop a 9:16 window centred on the subject with headroom, scale to 1080x1920 with Lanczos (never upscale twice; if the source crop is smaller than 1080 wide, still output 1080x1920 but report the upscale factor); background blur: when the subject is large enough use VNGeneratePersonInstanceMaskRequest (pick the instance with best IoU with the tracked box) to keep the subject sharp and blur everything else with a smooth lens-like blur (not a hard cut-out edge; feather the matte, temporal-smooth the matte), otherwise use a soft elliptical/feathered region around the tracked box with a milder blur; optional soft vignette + subtle grade; write the sidecar JSON exactly per the "Prepped clip" contract in BRIEF.md (subject_track normalized to the OUTPUT frame, speed_map, events) ; encode with ffmpeg x264 CRF 12-14 yuv420p 30 fps. Run heavy work through v13/tools/slot.sh heavy 3 -- .
3) TRACKER.md: usage, examples, speed (seconds of processing per output second), known limits (tiny players in wide shots, motion blur, occlusion) and recommended settings per shot type (close-up reaction, medium tracking shot, wide goal).
4) Testing: use real football footage already on disk (e.g. ${ROOT}/footage/*/c*.mp4 (low-res legacy), ${ROOT}/v10/production/*/*/media/*.mp4, ${ROOT}/v12/... ) — find the best-resolution clips with ffprobe; if none is good enough, download one short ≥1080p official highlight window with yt-dlp (~/.agent-reach-venv/bin/yt-dlp --download-sections) into v13/work/_tracker_test/. Produce at least 3 different test clips (close-up, medium tracking, wide with slow-mo + punch-in), extract contact sheets (frames every 0.5 s) and LOOK at them. Iterate until the blur edges, tracking stability and zoom smoothness are genuinely good; state honestly what is still weak.
Return key_files and caveats.`,
  },
  {
    key: 'gfx', label: 'lane:gfx',
    prompt: `${COMMON}

LANE = GFX (own folder: ${ROOT}/v13/gfx/ ; test renders in ${ROOT}/v13/work/_gfx_test/).
Build the Remotion (React/TypeScript) graphics system that renders the luxurious HUD ("табло") elements AND the plain Impact subtitles as ONE transparent overlay video.
${GFX_JSON}

Deliver:
1) A real Remotion checkout in v13/gfx (package.json + lockfile; install remotion, @remotion/cli, @remotion/renderer, react; pin versions that agree with each other; ensure Remotion's browser downloads and a render works; Remotion Studio need not run). Node 22 is available. Fonts: Impact is a macOS system font (use font-family Impact; verify it really renders – if Chromium falls back, load it via @font-face from /System/Library/Fonts/Supplemental/Impact.ttf copied into v13/gfx/fonts/ for local use only); download Anton or Bebas Neue (SIL OFL) + Inter/Barlow Condensed into v13/gfx/fonts/ for the HUD.
2) Components (all deterministic, eased, no neon/glow; follow the "broadcast luxury" design language in BRIEF.md): Subtitles (Impact, white, black stroke ~7px + soft shadow, ALL CAPS, from captions[]; subtle pop-in scale 1.06->1 in 3 frames, NO colour cycling; optional pale-yellow words by index); scorebug (club colour tabs, short names, score, match clock or status e.g. FT / 67' with numbers count-up, slides in from the left top area); goal_banner (scorer name, minute, assist, score; wipes in with a hairline); player_tag (nameplate that FOLLOWS a subject track: small line + dark capsule with name, number/position, optional sourced rating badge; smooth follow, stays inside safe zone); stat_row (2-4 big numerals with labels, count-up); prob_bars (odds/probability bars with source + date snapshot line; supports % and decimal/fractional odds text); rumour_card / transfer_card (from-club -> to-club, status pill CONFIRMED/OFFICIAL/REPORTED/RUMOUR/MARKET with the correct colour, fee line, source line); rating_badge; lower_third (name + role line); hook_title (first ~1.3 s: big Impact headline of 2 lines max sitting on the footage, elegant gold hairline, not neon); source_card (quote/tweet style card, generic, no real logos); end_card (last ~1.6 s: "ABOUTFOOTBALL.UK" in Impact + subtle "More football stories" line, dark vignette panel with alpha so the footage shows through); a tiny constant watermark "ABOUT FOOTBALL" top-left, 40% opacity. Keep the right edge (x>960, y>1000) free. Everything inside the safe zone from BRIEF.md.
3) A single composition "Overlay" whose props are exactly the gfx.json contract above (read the JSON via --props file), duration from props.duration, 1080x1920 @30fps; transparent background.
4) Render script v13/gfx/render.sh: "v13/gfx/render.sh <id>" reads v13/work/<id>/gfx.json and writes v13/work/<id>/gfx.mov as ProRes 4444 with alpha (verify alpha really survives: composite over a test clip with ffmpeg overlay and LOOK at frames); run via "v13/tools/slot.sh heavy 3 --" and use Remotion concurrency <=4. Report render speed (seconds per output second).
5) PROPS.md: exact props for every item type with a copy-paste example JSON, plus a complete example gfx.json (a 12 s demo containing hook_title, scorebug, goal_banner, player_tag with a fake track, stat_row, prob_bars, rumour_card, end_card, 6-8 caption cards). Render that example to v13/work/_gfx_test/demo.mov, overlay it on a real footage clip, extract a contact sheet every 0.4 s and LOOK at it; fix anything ugly (alignment, clipping, kerning, jitter, off-safe-zone, hairline pixel snapping). Subtitles and cards must look expensive and calm, not gamer-neon.
Return key_files and caveats.`,
  },
  {
    key: 'music', label: 'lane:music',
    prompt: `${COMMON}

LANE = MUSIC + SFX (own folder: ${ROOT}/v13/music/).
Find, download, license-check and analyse open-library music for the intense style the owner wants, plus a tiny set of real SFX.
Music wanted: 10-14 candidate tracks, then keep the best 8-10 (distinct vibes): (a) dark cinematic trap / hip-hop with heavy 808s and strings (GTA-6-trailer-like mission energy, without being the real GTA tracks); (b) orchestral epic tension with pulsing bass; (c) synthwave / Vice-City night-drive; (d) Latin-pop / reggaeton stadium energy (Shakira "Waka Waka"-like – but NOT her recordings); (e) drill/phonk-lite for hot-take videos. Allowed sources: Mixkit (https://mixkit.co/free-stock-music/ — free licence, no attribution), Pixabay Music (Pixabay Content License), Free Music Archive (CC0 / CC-BY only), Incompetech/Kevin MacLeod (CC-BY, attribution text must be recorded), Uppbeat free tier only if licence permits YouTube without account, others only if clearly free for commercial YouTube use. Use curl/yt-dlp/WebFetch; some sites block bots – if a track cannot be fetched legitimately, skip it. Do NOT use ripped commercial music. Earlier Mixkit tracks used on this channel are in ${ROOT}/v3/music (see LICENSE.md there) — you may re-evaluate them but find mostly NEW, more intense ones.
Deliver: v13/music/<slug>.mp3 (or .wav) for each kept track; v13/music/MUSIC.md (table: slug, title, artist, library, page URL, licence name + the licence page URL and a quoted line proving YouTube/commercial use is allowed, attribution requirement and the exact attribution text if any, duration, BPM, vibe tags, loudness (LUFS), and 2-3 recommended start offsets (seconds) with the first downbeat time so cuts can land on beat); v13/music/music.json with the same data machine-readable. Analyse with ffmpeg ebur128 and numpy/scipy (BPM via onset autocorrelation; verify by listening is impossible – state that sound was NOT heard and what the numbers say).
SFX: 8-10 short real-recorded effects from Mixkit SFX (https://mixkit.co/free-sound-effects/) or Freesound CC0: ball strike thud, crowd roar swell (2-3 s), stadium whoosh, deep bass hit, camera shutter, a soft "ding" for cards (no 8-bit beeps), whistle. Save to v13/music/sfx/<name>.wav (44.1 kHz mono/stereo), listed in MUSIC.md with licence info and peak/RMS levels.
Return key_files and caveats (including every source you tried that failed).`,
  },
  {
    key: 'palmier', label: 'lane:palmier',
    prompt: `${COMMON}

LANE = PALMIER (own files: ${ROOT}/v13/PALMIER_RECIPE.md and ${ROOT}/v13/tools/palmier_notes/ ; test exports in ${ROOT}/v13/work/_palmier_test/).
The owner wants Palmier Pro used for the editing. The app is running (/Applications/PalmierPro.app); its MCP tools are named mcp__palmier-pro__* and are deferred: load their schemas with ToolSearch (query like "select:mcp__palmier-pro__manage_project,mcp__palmier-pro__get_media,..."; load in bulk). Do NOT use any paid tool (generate_audio/image/video, upscale_media, manage_masks type=magic, account/top-up). Do not touch existing user projects; create only projects named "v13-*".
Goal: prove and document a reliable route to assemble a finished Short in Palmier and export it, so other agents can follow the recipe for 10 videos.
Do: (1) manage_project list/create "v13-pilot" 9:16 1080p 30 fps (check set_project_settings for 1080x1920 at 30 fps). (2) Prepare test inputs with ffmpeg in v13/work/_palmier_test/: three short 1080x1920 30 fps clips cut from real footage on disk (look in ${ROOT}/v10/production/*/*/media/*.mp4 and ${ROOT}/footage), a voice wav (${ROOT}/v12/voice/*.wav), a music mp3 (${ROOT}/v3/music/126.mp3), and a transparent overlay ProRes 4444 .mov (make with ffmpeg: e.g. moving rounded box with alpha). (3) import_media (path source), add_clips on tracks (clips on V1, overlay on V2 as image/video track, voice and music on separate audio tracks), speed ramp with edit_speed, apply_color (subtle grade), apply_effect (vignette, grain), set_keyframes for volumeDb to duck the music under the voice (e.g. -10 dB while speaking, -4 dB in gaps) and for slow punch-in scale/position, detect_beats on the music then snap cuts to beats, add_captions/add_texts only to learn what presets exist (final subtitles are rendered by Remotion as Impact captions inside the overlay — but check whether Palmier's own caption presets/animations could do plain Impact captions equally well and report). (4) export_project video (H.264 1080p; also try H.265 and ProRes; check resolution/bitrate options; use outputPath inside v13/work/_palmier_test/) and poll manage_exports. ffprobe the result; extract frames and LOOK at them: does the alpha overlay composite correctly, is the grade applied, is audio ducking present, any export artefacts, export speed? (5) Test concurrency: can two different "v13-*" projects be edited and exported at the same time by two agents (are projectId/timelineId calls independent; does export queue serialise)? Report precisely, with timings.
Deliver PALMIER_RECIPE.md: an exact step-by-step recipe (tool names, parameter shapes, frame math at 30 fps, how to place clips from a story timeline, how to place the overlay, ducking keyframe pattern, colour/effect presets that look good on football footage with example values, how to snap to beats, the export call, how to verify), the pitfalls you hit, and a clear verdict: where Palmier is robust and where the assembler should fall back to ffmpeg (v13/build13.py). Return key_files and caveats.`,
  },
  {
    key: 'assembler', label: 'lane:assembler',
    prompt: `${COMMON}

LANE = ASSEMBLER (own files: ${ROOT}/v13/SCHEMA.md, ${ROOT}/v13/voice13.py, ${ROOT}/v13/build13.py, ${ROOT}/v13/work/_asm_test/ ).
Build the story schema, the voice generator and the pure-ffmpeg/numpy fallback assembler (Palmier is a separate lane; your tool must work without it and also expose the audio mix so Palmier-based assemblies can reuse it).
${GFX_JSON}

Deliver:
1) SCHEMA.md + a validated example v13/stories/_example.json. Story file: {id, title, hook, status:{tag,color}, news_date, music:{track, start_s, level}, lines:[{vo (spoken text, storytelling, short sentences), show (optional on-screen caption text override), hi (optional words to emphasise), gap_s, shots:[{clip:"NN" (prepped clip id in work/<id>/clips), dur_s (optional), hold:"freeze_last_s"?}], items:[{type,... t_offset (s from line start), len, props}], sfx:[{name, t_offset, gain}] (max 2 per video overall)}], sources:[{claim,url,name,date}], footage_credits:[...]}. Shots of a line are cut back-to-back to fill that line's duration (voice + lead + gap); define rules for when a clip is longer/shorter than needed (trim around its sidecar event, use freeze/slow, never loop visibly).
2) voice13.py: like ${ROOT}/v12/voice12.py (Kokoro bm_george, faster-whisper word timings) but reading v13/stories/<id>.json, writing v13/voice/<id>_<n>.wav and v13/voice/<id>.json (durs, words). Improve the voice for "luxury storytelling": slightly lower speed (≈0.98-1.02) with natural pauses, light compression + gentle EQ (presence, low shelf), -16 LUFS per line, no clipping; try bm_george vs bm_lewis vs am_michael on one test sentence and keep the best (state honestly: you cannot hear it, judge by spectral/level metrics only). Run it with the kvenv python (<VIDEO_OPS>/research/video_build/kvenv/bin/python). Handle "aboutfootball.uk" pronunciation like v12.
3) build13.py: python3 v13/build13.py <id> [--stage gfxjson|audio|video|all]: (a) gfxjson: build v13/work/<id>/gfx.json from the story + voice timings (captions: 2-4-word Impact cards timed by the whisper word timings, items with absolute times, subject_tracks from the clip sidecars, end_card in the last 1.6 s, hook_title first 1.3 s); (b) audio: mix voice + music + ≤2 SFX — port the idea of v12 mix_audio (${ROOT}/v12/engine.py) but make the music clearly audible: ducked about -9..-11 dB under speech and about -4 dB in gaps relative to voice RMS, smooth envelope (≥80 ms attack, ≥350 ms release), music fade-in 0.4 s and fade-out 1.8 s, a gentle high-pass on music under 60 Hz, loudnorm two-pass to -14 LUFS / TP -1.5, 48 kHz stereo AAC 256k; write the mix to v13/work/<id>/mix.wav; (c) video: concatenate the prepped clips per the story timeline (hard cuts, optional 4-6 frame crossfade/dip where the story asks, optional beat snapping using the music json from v13/music/music.json if present), grade/vignette/grain subtle, overlay v13/work/<id>/gfx.mov (alpha), mux with the mix, encode master (x264 High CRF 14-16 preset slow, 30 fps, +faststart) plus the ≤9.4 MB upload copy (two-pass bitrate), write first-frame PNG, ffprobe checks and a JSON QC report (duration, resolution, fps, LUFS, true peak, black-frame check, number of cuts, music/voice ratio). Run heavy encodes through v13/tools/slot.sh heavy 3 -- .
4) Test everything end-to-end with synthetic inputs: make 3 test clips in v13/work/_asm_test/clips (from real footage on disk, 1080x1920), a tiny alpha overlay mov (ffmpeg-made), a 2-line test story, run voice13.py and build13.py --stage all, and verify with ffprobe + frames you LOOK at + loudness numbers.
Return key_files and caveats.`,
  },
]

const RESEARCH_SCHEMA = {
  type: 'object',
  properties: {
    slice: { type: 'string' },
    stories: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' }, working_title: { type: 'string' }, personalities: { type: 'array', items: { type: 'string' } },
          angle: { type: 'string' }, status: { type: 'string' }, news_date: { type: 'string' }, summary: { type: 'string' },
          facts: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, source_url: { type: 'string' }, source_name: { type: 'string' }, date: { type: 'string' } }, required: ['claim', 'source_url', 'source_name', 'date'] } },
          odds: { type: 'array', items: { type: 'object', properties: { market: { type: 'string' }, value: { type: 'string' }, source: { type: 'string' }, date: { type: 'string' }, url: { type: 'string' } }, required: ['market', 'value', 'source', 'date', 'url'] } },
          outcome_or_rumour: { type: 'string' },
          moments_needed: { type: 'array', items: { type: 'object', properties: { what: { type: 'string' }, match: { type: 'string' }, date: { type: 'string' }, competition: { type: 'string' }, player: { type: 'string' }, minute_hint: { type: 'string' } }, required: ['what', 'player'] } },
          hook_ideas: { type: 'array', items: { type: 'string' } },
          score: { type: 'number' },
        },
        required: ['id', 'working_title', 'personalities', 'angle', 'status', 'news_date', 'summary', 'facts', 'odds', 'outcome_or_rumour', 'moments_needed', 'hook_ideas', 'score'],
      },
    },
    notes: { type: 'string' },
  },
  required: ['slice', 'stories', 'notes'],
}

const HUNT_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' }, verdict: { type: 'string', enum: ['ok', 'partial', 'drop'] }, score: { type: 'number' }, summary: { type: 'string' },
    moments: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, desc: { type: 'string' }, file: { type: 'string' }, src_url: { type: 'string' }, channel: { type: 'string' }, res: { type: 'string' }, fps: { type: 'number' }, t_event: { type: 'number' }, quality: { type: 'number' } }, required: ['id', 'desc', 'file', 'src_url', 'channel', 'res', 'fps', 'quality'] } },
    caveats: { type: 'array', items: { type: 'string' } },
  },
  required: ['id', 'verdict', 'score', 'summary', 'moments', 'caveats'],
}

const SLICES = [
  {
    key: 'R1', prefix: 'p',
    brief: `SLICE "ON THE PITCH": the most-watched, most-famous players' performances and matches from the last 7 days (2026-11-28 to 2026-12-05) in the Premier League, Champions League (matchday 5 was 25-26 Nov or similar — verify dates), La Liga, Serie A, Bundesliga, Ligue 1, MLS, Saudi Pro League, plus the biggest fixtures in the NEXT 7 days (UCL matchday 6 around 8-10 Dec, league weekends) with win probabilities / odds (Opta supercomputer, bookmaker consensus via aggregators such as Oddschecker/OddsPortal, Polymarket/Kalshi) and, where the match already happened, the final outcome vs the prediction. Think: Salah, Vinícius Jr, Rodri, Saka, Palmer, Musiala, Lewandowski, Neymar, Bruno Fernandes, Son, Salah v Slot saga, Cole Palmer, Dembélé, Pedri, Bellingham is DONE (skip), Kane is DONE (skip), Haaland is DONE (skip), Mbappé is DONE (skip). Prefer stories where one famous player scored/starred in a clearly identifiable goal or action that exists as official highlight footage. Ids: p01..p06.`,
  },
  {
    key: 'R2', prefix: 't',
    brief: `SLICE "OFF THE PITCH": January-2027 transfer-window rumours and contract sagas of famous players (use Fabrizio Romano / David Ornstein / The Athletic / Sky / official-club statements; label status honestly CONFIRMED/OFFICIAL/REPORTED/RUMOUR), manager sackings/appointments around big clubs, and market stories: Ballon d'Or 2027 market, Premier League / Champions League winner odds, Golden Boot race, with dated odds snapshots and (where resolved) the actual outcome. Avoid the Yamal-v-Mbappé Ballon d'Or comparison and the Arsenal title-odds story (already published). Each story must still have 3+ concrete on-pitch moments of the featured player(s) for B-roll (e.g. his latest goals) that exist as official highlight footage. Ids: t01..t06.`,
  },
]

const researchPrompt = (s) => `${COMMON}

ROLE = NEWS RESEARCHER. ${s.brief}
Goal: propose SIX candidate Shorts stories, ranked by (a) how famous the personalities are, (b) freshness (news dated 2026-11-28 .. 2026-12-05; older only if it is the base of an odds/outcome story), (c) hot-take / curiosity value ("provocative but provable"), (d) presence of odds/probability AND an outcome or a credible rumour, (e) availability of exact-moment official footage. Use WebSearch (mode "extended" for the freshest items; the news is from the future relative to your training data, so rely on search results only, never memory) and WebFetch to open the pages; verify every key fact in at least two independent sources where possible; record each source with its URL, name and date. Never invent a number, quote, date or probability; if you cannot verify it, leave it out. Dates must be explicit (e.g. "29 Nov"). Odds are dated snapshots with the exact source. Skip anything already published (see BRIEF.md list). Also skip stories whose facts you cannot source.
Write the full structured result also to ${ROOT}/v13/research/${s.key}.json (same content as your final output). Fill moments_needed with the SPECIFIC on-pitch moments (match, date, competition, player, minute) the footage hunter should find. hook_ideas: 3 punchy first-line options (storytelling, open loop). score: 0-10 overall.`

const huntPrompt = (st) => `${COMMON}

ROLE = FOOTAGE HUNTER for candidate story "${st.id}" — ${st.working_title}.
Story facts and the exact moments needed (from the researcher):
${JSON.stringify({ personalities: st.personalities, angle: st.angle, status: st.status, summary: st.summary, moments_needed: st.moments_needed, facts: st.facts.map(f => f.claim) }, null, 1)}

Task: find and download the best-quality real footage of those exact moments (and extra strong visuals of the featured personality: key goals this season, celebrations, close-up reactions, tunnel/entrance, press-conference sound-less cutaways) so the editor can cut a 40-58 s Short mostly from real moments.
Method: yt-dlp (~/.agent-reach-venv/bin/yt-dlp) — search with "ytsearch10:<query>" and --flat-playlist -J to list candidates (prefer official channels: Premier League, TNT Sports, Sky Sports, DAZN, LaLiga, Real Madrid/Barcelona/Arsenal/Liverpool etc. official, UEFA, ESPN FC, beIN, Serie A, Bundesliga, MLS, Saudi league; reject reaction/commentary/watch-along/fan-cam/video-game footage). Check available formats (-F) and take the best video stream up to 2160p (at least 1080p; if only 720p exists say so) and the highest fps. Use --download-sections "*START-END" (windows ≤ 90 s, padded ±4 s around each moment) so you never download a whole match; also keep the original audio only if you need ASR to locate moments (commentary naming the scorer/"goal" via faster-whisper in the kvenv python: <VIDEO_OPS>/research/video_build/kvenv/bin/python). Locate the EXACT frame range of each moment: use scene-cut detection, ASR hits, and contact sheets (ffmpeg thumbnails) that you LOOK at with the Read tool; confirm the right player, the right match (scoreboard graphic, kit, date in the video title) and that no big third-party watermark/lower-third covers the action. Save each raw moment (no audio needed) as ${ROOT}/v13/work/${st.id}/raw/mNN.mp4 (stream copy or CRF≤12, original resolution/fps), and write ${ROOT}/v13/work/${st.id}/moments.json: [{id, desc, file, src_url, title, channel, published, res, fps, duration_s, t_event (seconds inside the file of the strike/goal/key action, if any), in, out (suggested usable range), subject_hint:{t, bbox:[x,y,w,h] normalized, how_identified}, quality (1-5), has_burned_in_graphics, notes}]. Use ${ROOT}/v13/tools/peek.py (frame + numbered person boxes) if it exists by the time you need it; otherwise make a grid overlay with ffmpeg drawgrid to estimate the subject bbox.
Minimum for verdict "ok": at least 4 distinct verified moments featuring the hero player, at least one clear goal/key action with an identifiable subject, at least 25 s of usable footage in total, ≥1080p preferred. "partial" if weaker; "drop" if the story's key moments cannot be sourced. Be honest: do not mark a moment verified unless you looked at its frames. Also write ${ROOT}/v13/work/${st.id}/FOOTAGE_NOTES.md (what was found, what is missing, rights note: uncleared third-party broadcast footage). Score 0-10 for footage strength. Return the structured result with the list of moments (file paths absolute).`

phase('Tooling')
const toolingP = parallel(lanes.map(l => () => agent(l.prompt, { label: l.label, phase: 'Tooling', schema: LANE_SCHEMA })))

phase('Research')
const chainP = pipeline(
  SLICES,
  (s) => agent(researchPrompt(s), { label: `research:${s.key}`, phase: 'Research', schema: RESEARCH_SCHEMA }),
  (res) => parallel((res.stories || []).map(st => () => agent(huntPrompt(st), { label: `hunt:${st.id}`, phase: 'Footage', schema: HUNT_SCHEMA }).then(h => ({ story: st, hunt: h })))),
)

const [tooling, chains] = await Promise.all([toolingP, chainP])
const hunts = chains.filter(Boolean).flat().filter(Boolean)
log(`tooling lanes ok: ${tooling.filter(Boolean).filter(x => x.ok).length}/${lanes.length}; hunted stories: ${hunts.length}`)
return {
  tooling: lanes.map((l, i) => ({ lane: l.key, ok: tooling[i] && tooling[i].ok, summary: tooling[i] && tooling[i].summary, caveats: tooling[i] && tooling[i].caveats, files: tooling[i] && tooling[i].key_files })),
  stories: hunts.map(h => ({ id: h.story.id, title: h.story.working_title, status: h.story.status, personalities: h.story.personalities, research_score: h.story.score, verdict: h.hunt && h.hunt.verdict, footage_score: h.hunt && h.hunt.score, moments: h.hunt && h.hunt.moments.length, summary: h.hunt && h.hunt.summary, caveats: h.hunt && h.hunt.caveats })),
}
