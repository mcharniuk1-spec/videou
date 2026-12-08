#!/usr/bin/env python3
import json, os, re
OUT='<VIDEO_OPS>/research/football100/v13/music'
sel=json.load(open(OUT+'/_tools/analysis_raw.json'))
sfxl=json.load(open(OUT+'/sfx/sfx_levels.json'))
TODAY='2026-12-05'
def conf(a):
    hb,h8=a['onset_grid_hit_beat'],a['onset_grid_hit_8th']
    if h8>=0.85 and hb>=0.45: return 'high'
    if h8>=0.6 and hb>=0.3: return 'medium'
    return 'low'
tracks=[]
for e in sel:
    a=e['analysis']; slug=e['slug']
    bpm=a['bpm']; beat=a['beat_period_s']
    tempo_note=[]
    if abs(bpm*2-round(bpm*2))<1e9: pass
    half=round(bpm/2,1); dbl=round(bpm*2,1)
    tracks.append(dict(
      slug=slug,file=f'{slug}.mp3',title=e['title'],artist=e['artist'],library=e['library'],page_url=e['page_url'],asset_url=e['asset_url'],
      downloaded=TODAY,
      licence=dict(name=e['licence_name'],url=e['licence_url'],text_url=e['licence_text_url'],quote=e['licence_quote'],extra=e['licence_allowed_list'],restrictions=e['licence_restrictions']),
      attribution_required=e['attribution_required'],attribution_text=e.get('attribution_text'),
      library_tags=e.get('library_tags'),vibe=e['vibe'],
      published_bpm=e.get('published_bpm'),isrc=e.get('isrc'),mixkit_id=e.get('mixkit_id'),
      duration_s=a['duration_s'],usable_end_s=a['usable_end_s'],
      bpm=bpm,bpm_half_time=half,bpm_double_time=dbl,beat_period_s=beat,bar_s_4_4=a['bar_s'],
      bpm_candidates_autocorr=a['bpm_candidates'],
      first_beat_s=a['first_beat_s'],first_downbeat_s=a['first_downbeat_s'],downbeat_confidence=a['downbeat_confidence'],
      grid_validation=dict(onsets_within_35ms_of_beat=a['onset_grid_hit_beat'],onsets_within_35ms_of_8th=a['onset_grid_hit_8th'],
                           onsets_on_half_time_grid=a['onset_grid_hit_halftime'],onsets_on_bar_grid=a['onset_grid_hit_bar'],
                           chance_level_beat=round(0.07/beat,2),comb_score_first_half=a['tempo_comb_first_half'],comb_score_second_half=a['tempo_comb_second_half']),
      bpm_confidence=conf(a),
      loudness=dict(lufs_integrated=a['lufs_i'],lufs_short_term_max=a['lufs_short_term_max'],lra_lu=a['lra'],true_peak_dbtp=a['true_peak_db'],
                    gain_to_minus_22_lufs_bed_db=round(-22-a['lufs_i'],1),gain_for_tp_minus_1_db=round(min(0,-1-a['true_peak_db']),1)),
      spectrum=dict(low_30_120hz=a['low_share'],mid_120_2khz=a['mid_share'],high_2k_plus=a['hi_share'],centroid_hz=a['spectral_centroid_hz']),
      loudness_profile_rms_per_8s=a['rms_profile_8s'],
      recommended_start_offsets=a['start_offsets'],
      sound_heard=False))
# provenance / failures
failed=[
 dict(source='Pixabay Music (pixabay.com/music)',result='curl -> HTTP 403 (bot protection) on /music/ and /service/license-summary/. WebFetch could read a search listing (titles, artists, durations) but no direct cdn.pixabay.com/audio MP3 URL is exposed in the page; no browser automation / bot-check bypass was attempted. Nothing used.'),
 dict(source='Uppbeat (uppbeat.io)',result='curl -> HTTP 429 on /browse/music. Free tier needs an account and per-track attribution rules; skipped.'),
 dict(source='Free Music Archive (freemusicarchive.org)',result='Search and track pages load; licence verified as CC BY 4.0 for the Alex Morgan drill/phonk/trap tracks, but /track/<handle>/download/ redirects to a Sign-in page (no account was created) and the player stream URL was not ripped. The uploader also flags those tracks "AI generated: Yes". Nothing used.'),
 dict(source='YouTube Audio Library',result='Only reachable through YouTube Studio, which this lane must not touch. Skipped.'),
 dict(source='Mixkit per-track pages',result='https://mixkit.co/free-stock-music/<slug>/ now 301-redirects to a search page, so page_url in this file is the Mixkit category/tag listing that shows the track; the exact asset URL and numeric Mixkit id are given instead. Per-track licence is declared in the listing JSON-LD ("copyrightNotice": "Mixkit Stock Music Free License", "license": "https://mixkit.co/license/#musicFree").'),
 dict(source='Mixkit id 462 (blind guess)',result='A guessed asset id that is not in any listing I parsed; downloaded then deleted because its title/artist/licence could not be verified.'),
 dict(source='incompetech.com/music/royalty-free/licenses.html',result='HTTP 404; the FAQ page https://incompetech.com/music/royalty-free/faq.html was used for the licence quote and credit format.'),
]
not_kept=[
 dict(name='Hitman (Kevin MacLeod)',reason='Orchestra is not click-locked: only 22% of strong onsets fall within 35 ms of the 76 BPM grid (37% on the 8th grid) and the second-half comb score collapses, so beat-synced cuts would drift. Dropped in favour of Aggressor.'),
 dict(name='Volatile Reaction (Kevin MacLeod)',reason='Published as 7/4 time (4/4 bar logic would be wrong). Loudest candidate (-7.9 LUFS) if odd metre is acceptable.'),
 dict(name='Black Vortex (Kevin MacLeod)',reason='Published as 7/8 time.'),
 dict(name='Crossing the Chasm / Hero Down / Cut and Run / Cyborg Ninja / Lagoa v2 / Neon Laser Horizon / Deep Haze / Hot Pursuit (Kevin MacLeod)',reason='Analysed; either weaker beat-grid evidence, bright/cheerful feel (Neon Laser Horizon), or duplicate vibe of a kept track.'),
 dict(name='Mixkit 404 Greed, 363 UK, 313 Highklassified, 768 Hip-Hop Beat, 318 Thunder, 304 Torey, 399 Billy the Kid',reason='Trap/hip-hop alternates. 404 has a good grid (0.37/0.63) and is the best spare; 363 and 313 have weak grid evidence (<0.3 on-beat) and 313 is almost pure sub-bass.'),
 dict(name='Mixkit 678/679/680 Epical Drums 03/05/04, 871 Fright Night, 677 Epical Drums 02, 552 Masking the Masters, 846 I Won\'t Surrender',reason='Orchestral/percussion-trailer alternates; weaker beat grid (<0.4 on-beat) or very quiet (-16 to -18 LUFS). Epical Drums 04 (679, 125 BPM) is the best spare.'),
 dict(name='Mixkit 974 Spanish Heart, 991 Esperanza, 339 Villa Penthouse, 1165 Back to East, 274 Reggaetton, 284 Mi Gente, 239 Be This Way, 435 Uncontrollable, 1071 Oscar el Asesino',reason='Latin/reggaeton alternates, softer or more lounge-like by loudness/spectrum; A Sexy Assassin (bass-heavy, -12.9 LUFS) and Latin Industries (-9.0 LUFS) were the most intense.'),
 dict(name='Mixkit 464 Sci-Fi Score, 114 Kodama Night Town',reason='Synth alternates; no dark pulse / too ambient.'),
 dict(name='Earlier channel tracks (Mixkit 369, 370, 357, 293, 706, 777, 836, 126, 124, 301 in v3/music)',reason='Not re-evaluated; the brief asked for mostly new tracks. None of the 10 kept tracks overlaps with them.'),
]
sfx_src={
 'ball-strike-thud':('https://mixkit.co/free-sound-effects/ball/',2108),'crowd-roar-swell':('https://mixkit.co/free-sound-effects/stadium/',3022),
 'stadium-whoosh':('https://mixkit.co/free-sound-effects/whoosh/',1489),'bass-hit-deep':('https://mixkit.co/free-sound-effects/bass/',2299),
 'camera-shutter':('https://mixkit.co/free-sound-effects/camera/',1430),'card-ding':('https://mixkit.co/free-sound-effects/ding/',2864),
 'whistle-short':('https://mixkit.co/free-sound-effects/whistle/',614),'heartbeat-single':('https://mixkit.co/free-sound-effects/boom/',490),
 'crowd-chant-bed':('https://mixkit.co/free-sound-effects/stadium/',438),'impact-cinematic':('https://mixkit.co/free-sound-effects/boom/',2902)}
SFXQ="Items under the Mixkit Sound Effects Free License can be used in your commercial and non-commercial projects for free. ... You’re permitted to download, copy, modify, distribute and publicly perform the Sound Effect Items on any web or social media platform, in podcasts and in video games, as well as in films and presentations distributed on CDs, DVDs, via TV or radio broadcast or internet based video on demand services."
sfx=[]
for d in sfxl:
    p,mid=sfx_src[d['slug']]
    d=dict(d); d.update(library='Mixkit',page_url=p,asset_url=f'https://assets.mixkit.co/active_storage/sfx/{mid}/{mid}.wav',
      licence=dict(name='Mixkit Sound Effects Free License',url='https://mixkit.co/license/#sfxFree',text_url='https://mixkit.co/license/modal/sfxFree/',quote=SFXQ,
                   restrictions='No redistribution of the item on its own / as stock / in a tool or template / with source files; no claiming as own; no registering with rights-management services.'),
      attribution_required=False,attribution_text=None,downloaded=TODAY,sound_heard=False)
    sfx.append(d)
J=dict(generated=TODAY,lane='MUSIC + SFX',how_analysed='ffmpeg ebur128 (LUFS/LRA/true peak); numpy/scipy STFT onset envelope -> autocorrelation tempo (log-gaussian prior ~105 BPM, hinted with published BPM for Incompetech tracks) -> comb refinement of BPM/first-beat -> downbeat guess by low-band onset strength mod 4 -> bar-aligned offsets from per-bar RMS. SOUND WAS NOT HEARD; spectrogram images were inspected visually.',
       notes=['first_downbeat_s is a guess (downbeat_confidence ~0.3-0.55, chance = 0.25); the beat grid (first_beat_s + k*beat_period_s) is the reliable part. Treat bar phase as +-1 beat.',
              'Cut points: time_in_music = first_beat_s + k*beat_period_s; recommended_start_offsets are bar-aligned on that grid and chosen from loudness structure.',
              'bpm is the grid that fits onsets best; trap/drill tracks in half-time feel have a second pulse at bpm_half_time (see grid_validation.onsets_on_half_time_grid).',
              'true_peak > 0 dBTP appears in several MP3 decodes; apply loudness.gain_for_tp_minus_1_db or a limiter before export.',
              'synth-sun-in-your-eyes.mp3 is 48 kHz (all other MP3s 44.1 kHz); Palmier/ffmpeg resample on import.','sample-peak/LUFS are of the library MP3 as downloaded (Mixkit previews are what the site serves as the MP3 download); no re-encode was done.'],
       tracks=tracks,sfx=sfx,sources_failed_or_skipped=failed,candidates_not_kept=not_kept,
       candidate_pool_analysed=53)
json.dump(J,open(OUT+'/music.json','w'),indent=1,ensure_ascii=False)
# ------------- MUSIC.md
L=[]
L.append('# v13 music + SFX (open-library only)\n')
L.append(f'Built {TODAY}. Folder: `v13/music/`. Machine-readable twin: `music.json`. Sound was **NOT heard** by the agent (no audio playback is possible). Every statement about vibe is from library metadata plus numbers (LUFS, spectrum, onsets) and visual review of spectrograms (`_tools/spectrograms/*.png`).\n')
L.append('## Quick pick\n')
L.append('| Use | Slug | Why (numbers) |\n|---|---|---|')
pick={'trap-daylight-robbery':'dark trap / crime-mission hook (120 grid, 56% sub/low energy)','trap-city-of-sins':'steady 808 pulse, big mid-track drop at 96 s (loudness x4.5)','drill-king-paranoia':'hot takes: sparse, 85% low-band energy, strong grid (99% of onsets on 8ths)',
 'orch-aggressor':'tension/payoff: 150 BPM locked grid (87% on-beat), -10.6 LUFS','orch-killers':'hype opener: starts big, -7.6 LUFS short-term peak','hybrid-shark-thank':'pulsing-bass orchestral-hybrid with a mid-track lift',
 'synth-sun-in-your-eyes':'Vice-City night-drive, locked 100 BPM grid (70% on-beat), loud (-10.6)','synth-cyberpunk-city':'darker synth bed with pulsed bass section after ~20 s','latin-a-sexy-assassin':'reggaeton/dembow feel at 90 BPM, 80% low energy','latin-industries':'stadium Latin-electro, loudest track (-9.0 LUFS), 122 BPM'}
for t in tracks: L.append(f"| {', '.join(t['vibe'][:2])} | `{t['slug']}` | {pick[t['slug']]} |")
L.append('\n## Tracks (10 kept of 53 analysed)\n')
L.append('| slug | title | artist | library | licence | attribution | dur (s) / usable end | BPM (grid) / half / conf | first beat / first downbeat (s) | LUFS-I / ST-max / LRA / TP | vibe tags |\n|---|---|---|---|---|---|---|---|---|---|---|')
for t in tracks:
    att='NONE required' if not t['attribution_required'] else '**REQUIRED** (see below)'
    L.append(f"| `{t['slug']}.mp3` | [{t['title']}]({t['page_url']}) | {t['artist']} | {t['library']} | [{t['licence']['name']}]({t['licence']['url']}) | {att} | {t['duration_s']} / {t['usable_end_s']} | {t['bpm']} / {t['bpm_half_time']} / {t['bpm_confidence']} | {t['first_beat_s']} / {t['first_downbeat_s']} (conf {t['downbeat_confidence']}) | {t['loudness']['lufs_integrated']} / {t['loudness']['lufs_short_term_max']} / {t['loudness']['lra_lu']} / {t['loudness']['true_peak_dbtp']} | {'; '.join(t['vibe'])} |")
L.append('\n## Recommended start offsets (seconds into the track; all on the beat grid)\n')
L.append('Cut grid: `t = first_beat_s + k * beat_period_s`. Bar phase (which beat is the "1") is a guess, so line up the strike/goal on any beat, not necessarily a downbeat. `plays_cleanly_for_s` = time left before the track fades/ends.\n')
L.append('| slug | beat period (s) | offset 1 | offset 2 | offset 3 | offset 4 |\n|---|---|---|---|---|---|')
for t in tracks:
    cells=[f"{o['offset_s']} s ({o['kind']}, {o['plays_cleanly_for_s']} s left)" for o in t['recommended_start_offsets']]
    cells+=['']*(4-len(cells))
    L.append(f"| `{t['slug']}` | {t['beat_period_s']} | "+' | '.join(cells)+' |')
L.append('\nFor 40-58 s videos pick an offset whose `plays_cleanly_for_s` is at least the video length plus fade (about 62 s).\n')
L.append('## Licence proof per library\n')
mk=[t for t in tracks if t['library']=='Mixkit'][0]; ic=[t for t in tracks if t['library']!='Mixkit'][0]
L.append(f"**Mixkit Stock Music Free License** ({mk['licence']['url']}; text served at {mk['licence']['text_url']}), 7 tracks. Quote: \"{mk['licence']['quote']}\"\n")
L.append(f"- Allowed list on the licence card: {mk['licence']['extra']}\n- {mk['licence']['restrictions']}\n- Attribution: none required. Per-track declaration in the Mixkit listing JSON-LD: `\"copyrightNotice\":\"Mixkit Stock Music Free License\"`, `\"license\":\"https://mixkit.co/license/#musicFree\"`.\n- Practical rule: use the track only as a bed under voice/picture (no remix), do not register it with Content ID. If YouTube raises a claim, Mixkit asks you to forward it to team@mixkit.co.\n")
L.append(f"**Creative Commons Attribution 4.0** (Kevin MacLeod / Incompetech; {ic['licence']['url']}; FAQ {ic['licence']['text_url']}), 3 tracks. Quote from the FAQ: \"{ic['licence']['quote']}\"\n")
L.append('- Attribution is REQUIRED. Put this in the YouTube description of every video that uses the track (copy-paste; FAQ format is `Title Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 https://creativecommons.org/licenses/by/4.0/`):\n')
for t in tracks:
    if t['attribution_required']:
        L.append(f"  - `{t['slug']}`:\n\n    ```text\n    "+t['attribution_text'].replace('\n','\n    ')+'\n    ```\n')
L.append('- Per-track evidence page (shows title, ISRC and the CC logo, as the FAQ advises printing): '+'; '.join(f"{t['title']}: {t['page_url']}" for t in tracks if t['attribution_required'])+'\n')
L.append('## SFX (v13/music/sfx/)\n')
L.append('All from Mixkit Sound Effects (free licence, no attribution). WAV, 44.1 kHz, 16-bit PCM, mono where both channels were identical, otherwise stereo. Cut from the original Mixkit WAVs, short fades, peak-normalised as listed. Peak/RMS are dBFS; "active RMS" is the RMS of samples within 20 dB of the peak (more meaningful for hits). Use 1-2 per video, quiet.\n')
L.append(f"Licence: **Mixkit Sound Effects Free License**, {sfx[0]['licence']['url']}. Quote: \"{SFXQ}\"\n")
L.append('| file | source (Mixkit id: title) | page | dur (s) | ch | peak | RMS | active RMS | use |\n|---|---|---|---|---|---|---|---|---|')
for d in sfx:
    L.append(f"| `{d['file']}` | {d['mixkit_id']}: {d['title']} (cut {d['source_cut_s'][0]}-{d['source_cut_s'][1]} s) | [{d['page_url'].split('/')[-2]}]({d['page_url']}) | {d['duration_s']} | {d['channels']} | {d['peak_dbfs']} | {d['rms_dbfs']} | {d['active_rms_dbfs']} | {d['note']} |")
L.append('\nHonest notes: `bass-hit-deep`, `impact-cinematic` and `heartbeat-single` are library sound-design/foley samples, not stadium field recordings. `crowd-roar-swell` is the first 3.4 s of a real stadium-crowd recording (natural rise, 0.9 s fade-out); `crowd-chant-bed` is an 8 s excerpt with 0.6 s fades. None of the files was auditioned by ear; spectrograms were checked (`_tools/spectrograms/sfx_final.png`).\n')
L.append('## Sources tried that failed or were skipped\n')
for f in failed: L.append(f"- **{f['source']}**: {f['result']}")
L.append('\n## Candidates analysed but not kept\n')
for n in not_kept: L.append(f"- **{n['name']}**: {n['reason']}")
L.append('\n## Method and limits\n')
L.append('- LUFS/LRA/true peak: `ffmpeg -af ebur128=peak=true` on the MP3 as downloaded.\n- BPM: onset envelope from a log-compressed STFT (22.05 kHz, hop 256), autocorrelation with a tempo prior, then comb refinement of BPM and first beat (+-3%). Incompetech tracks were seeded with the published BPM (Aggressor 150, Killers 105, Latin Industries 122). `grid_validation` in music.json shows how many strong onsets land within 35 ms of the beat / 8th / half-time / bar grid (chance for the beat grid is about 0.07 / beat period, i.e. 0.13-0.2) and a comb score for each half of the track (tempo drift check).\n- Confidence: `high` if >=85% of onsets are on the 8th grid and >=45% on the beat; `medium` if >=60% / >=30%; else `low`. '+', '.join('`%s`'%t['slug'] for t in tracks if t['bpm_confidence']!='high')+' are not `high` (dembow/808/syncopated patterns put many onsets off the main beat), so verify cut points against the waveform in Palmier (`mcp__palmier-pro__detect_beats` exists and is free) before relying on the grid.\n- Not verified: actual listening, Content ID behaviour on YouTube, the true downbeat of any track.\n')
open(OUT+'/MUSIC.md','w').write('\n'.join(L))
print('written', len(tracks), len(sfx))
