#!/usr/bin/env python3
"""Builds music/dot_music.json (+ 20 s excerpt WAVs in work/_dot_test/) for the six DOT-style tracks.
usage: python3 -I dot-build.py   (run from anywhere). Sound is NOT heard; numbers only.
Reads dot-*.mp3 in this folder; metadata below was read from the Mixkit listing pages on 2026-12-06."""
import os, sys, json, re, subprocess, hashlib, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
spec = importlib.util.spec_from_file_location('dotan', os.path.join(HERE, 'dot-analyse.py'))
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)

LICENCE = dict(
    name='Mixkit Stock Music Free License',
    url='https://mixkit.co/license/#musicFree',
    text_url='https://mixkit.co/license/modal/musicFree/',
    quote=("Items under the Mixkit Stock Music Free License can be used in your commercial and non-commercial projects for free. "
           "You\u2019re permitted to download, copy, modify, distribute and publicly perform the Music Items on any web or social media platform, "
           "including internet-based video on demand services, podcasts and advertisements."),
    allowed='Podcasts, Social Media video posts, Online marketing ads, Educational Purposes, YouTube videos * (* If you receive a claim, forward the details to team@mixkit.co)',
    not_allowed='CDs & DVDs, TV & Radio Broadcasts, Video Games; no remixing (or incorporating in a music-only track); no claiming as own; no registering on any rights-management service (Content ID).')

T = [
 dict(slug='electro-dreams', mood=['minimal tech pulse','hypnotic','near-silent sparse intro','build-drop-break-drop','very spacious (dyn spread 27.7 dB)'], mixkit_id=190, title='Electro Dreams', artist='Arulo', list_page='https://mixkit.co/free-stock-music/house/',
      tags=['EDM', 'Powerful', 'Hypnotic', 'Driving', 'Bass', 'Drums'],
      recommended_for=['hype', 'quiz', 'odds'], role='best build-and-drop: near-silent sparse intro, full drop, mid-track break, second drop'),
 dict(slug='swish-swed', mood=['tech-house','sub-bass led (84% low band)','tightest grid in pool','break then drop','spacious (24 dB spread)'], mixkit_id=201, title='Swish Swed', artist='Arulo', list_page='https://mixkit.co/free-stock-music/discover/tech/',
      tags=['Tech House', 'EDM', 'Powerful', 'Hypnotic', 'Bass', 'Drums'],
      recommended_for=['hype', 'news', 'odds'], role='cleanest grid of the pool (99% of onsets on 8ths); break 24-40 s then drop'),
 dict(slug='loner', mood=['sparse tech-house','steady and low-key','hypnotic','two lifts','spacious (22.9 dB spread)'], mixkit_id=199, title='Loner', artist='Arulo', list_page='https://mixkit.co/free-stock-music/house/',
      tags=['EDM', 'Powerful', 'Hypnotic', 'Tech House', 'Bass', 'Drums'],
      recommended_for=['news', 'rumour', 'quiz'], role='steady sparse tech-house bed with two lifts; low-key under voice'),
 dict(slug='tech-house-vibes', mood=['warm sub-bass (75% low band)','groove','short intro then full groove','relaxed-confident (library tags)'], mixkit_id=130, title='Tech House vibes', artist='Alejandro Magaña (A. M.)', list_page='https://mixkit.co/free-stock-music/discover/tech/',
      tags=['Electronica', 'Sexy', 'Relaxed', 'Bass', 'Drums', 'Intro'],
      recommended_for=['quiz', 'rumour', 'news'], role='warm sub-bass, solid grid in both halves, 15 s intro then full groove'),
 dict(slug='brainiac', mood=['mechanical','plucky mid-range (68% mid band)','investigative','futuristic','most grid-locked 8ths (95%)'], mixkit_id=167, title='Brainiac', artist='Alejandro Magaña (A. M.)', list_page='https://mixkit.co/free-stock-music/electronic/',
      tags=['Electronica', 'Mechanical', 'Futuristic', 'City', 'Investigation', 'Corporate Music'],
      recommended_for=['rumour', 'news', 'quiz'], role='mid-range plucky, mechanical, 95% of onsets on 8ths; "investigation" feel for rumours/leaks'),
 dict(slug='digital-clouds', mood=['airy futuristic','sparse hi-band (1.8 hits/s)','chillout-tech','lifts at 30 s and 67 s','129 BPM, 4 percent above the 124 target'], mixkit_id=175, title='Digital Clouds', artist='Alejandro Magaña (A. M.)', list_page='https://mixkit.co/free-stock-music/electronic/',
      tags=['Chillout', 'Positive', 'Futuristic', 'Technology', 'Industry', 'Bass', 'Drums'],
      recommended_for=['odds', 'quiz', 'hype'], role='sparsest hi-band (1.8 hits/s), grid confirmed by two estimators at 129 BPM, lifts at 30 s and 67 s'),
]


SFX = dict(
    licence=dict(name='Mixkit Sound Effects Free License', url='https://mixkit.co/license/#sfxFree', text_url='https://mixkit.co/license/modal/sfxFree/',
                 note='Free for YouTube/social/commercial; no attribution; cannot be redistributed on its own; no Content ID registration.'),
    default_reveal='music/sfx/card-ding.wav (existing, Mixkit 2864, peak -4 dBFS, 1.54 s) stays the default quiz-reveal sound; SFX limit stays <= 2 per video.',
    status='LISTED ONLY, NOT downloaded into music/. Preview MP3s were fetched to a scratch folder for measurement. Not auditioned; "real-recorded" is inferred from the library titles.',
    candidates=[
        dict(role='soft pop (reveal alt / dot lands)', mixkit_id=2358, title='Long pop', page='https://mixkit.co/free-sound-effects/pop/',
             asset='https://assets.mixkit.co/active_storage/sfx/2358/2358-preview.mp3', dur_s=0.48, peak_at_s=0.03, centroid_hz=1126, note='low-centred soft pop, peak 0.03 s into file'),
        dict(role='single tick (counter tick / dot swing)', mixkit_id=1117, title='Classic click', page='https://mixkit.co/free-sound-effects/click/',
             asset='https://assets.mixkit.co/active_storage/sfx/1117/1117-preview.mp3', dur_s=0.29, peak_at_s=0.13, centroid_hz=7010, note='very short dry click; alt 2585 "On or off light switch tap" (1.11 s file, 20 ms event at 0.00 s, centroid 4.3 kHz)'),
        dict(role='paper / drop (card lands)', mixkit_id=386, title='Newspaper falling to the floor', page='https://mixkit.co/free-sound-effects/paper/',
             asset='https://assets.mixkit.co/active_storage/sfx/386/386-preview.mp3', dur_s=0.61, peak_at_s=0.21, centroid_hz=4882, note='soft paper slap, active 0.03-0.28 s; alt 1530 "Paper slide" (1.09 s)')],
    caveat='All three MP3 previews decode above 0 dBFS peak (+1.0, +1.5, +1.7): trim at least -6 dB before use.')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def ebur(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    blk = r[r.rfind('Summary:'):]
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, blk))
    return dict(lufs_i=g(r'I:\s+(-?[\d.]+)\s+LUFS'), lra=g(r'LRA:\s+(-?[\d.]+)\s+LU'), true_peak_dbtp=g(r'Peak:\s+(-?[\d.]+)\s+dBFS'))


def downbeat_phase(base, drops, breaks, beat):
    """Phrase boundaries (drops and breaks, localised to one beat) normally start a bar. Phase = beat_index mod 4 by vote
    (strongest drop counts double); fallback = analyse.py low-band guess. Returns (phase_beats 0..3, method)."""
    pts = [(d['beat_index'], 2 if i == 0 else 1) for i, d in enumerate(drops) if d['ratio'] >= 1.3]
    pts += [(d['beat_index'], 1) for d in breaks]
    guess = int(round((base['first_downbeat_s'] - base['first_beat_s']) / beat)) % 4
    if pts:
        w = np.zeros(4)
        for k, wt in pts:
            w[k % 4] += wt
        ph = int(np.argmax(w))
        return ph, 'phrase_boundary_vote (weights per phase %s of %d; low-band guess was %d)' % (w.astype(int).tolist(), int(w.sum()), guess)
    return guess, 'low_band_guess (no strong drop; conf %.2f, chance .25)' % base['downbeat_confidence']


def main():
    out_dir = os.path.join(ROOT, 'work', '_dot_test')
    os.makedirs(out_dir, exist_ok=True)
    tracks = []
    for t in T:
        f = f"dot-{t['slug']}.mp3"
        p = os.path.join(HERE, f)
        r = D.run(p)
        b = r['base']
        beat = b['beat_period_s']
        fb = b['first_beat_s']
        ph, meth = downbeat_phase(b, r['drops'], r['breaks'], beat)
        first_down = fb + ph * beat
        bar = 4 * beat
        downbeats = [round(first_down + k * bar, 3) for k in range(40)]
        # main drop: strongest drop with ratio >= 1.3; else strongest
        drops = r['drops']
        early = [d for d in drops if d['ratio'] >= 1.3 and d['t'] <= 60]
        main = min(early, key=lambda d: d['t']) if early else drops[0]
        drop_s = main['t']
        # 20 s excerpt: start 8 s (snapped to the beat grid) before the main drop
        start = drop_s - 8.0
        start = fb + round((start - fb) / beat) * beat
        start = max(0.0, min(start, b['duration_s'] - 20.0))
        wav = os.path.join(out_dir, f"music_{t['slug']}.wav")
        D.excerpt(p, start, wav, 20.0)
        ex = ebur(wav)
        full = ebur(p)
        gain_tp = round(-1.0 - full['true_peak_dbtp'], 1) if full['true_peak_dbtp'] is not None and full['true_peak_dbtp'] > -1 else 0.0
        tracks.append(dict(
            file=f, slug=t['slug'], title=t['title'], artist=t['artist'], library='Mixkit',
            source_url=f"https://assets.mixkit.co/music/{t['mixkit_id']}/{t['mixkit_id']}.mp3", listing_page=t['list_page'], mixkit_id=t['mixkit_id'],
            downloaded='2026-12-06', size_bytes=os.path.getsize(p), sha256=sha(p), codec='mp3 44.1 kHz stereo 256 kbps',
            licence=LICENCE['name'], licence_url=LICENCE['url'], licence_text_url=LICENCE['text_url'],
            attribution='NONE required (Mixkit Stock Music Free License). Courtesy credit optional: "%s - %s, Mixkit".' % (t['title'], t['artist']),
            library_tags=t['tags'],
            bpm=b['bpm'], bpm_beatgrid_py=r['beatgrid_check']['bpm'], bpm_candidates=b['bpm_candidates'],
            beat_period_s=beat, beat_offset_s=fb, downbeat_phase_beats=ph, downbeat_method=meth, downbeats_s=downbeats,
            grid_hit_beat=b['onset_grid_hit_beat'], grid_hit_8th=b['onset_grid_hit_8th'],
            comb_first_half=b['tempo_comb_first_half'], comb_second_half=b['tempo_comb_second_half'],
            duration_s=b['duration_s'], usable_end_s=b['usable_end_s'],
            drop_s=drop_s, drops=drops, breaks=r['breaks'],
            lufs=full['lufs_i'], lufs_short_term_max=b['lufs_short_term_max'], lra=full['lra'], true_peak_dbtp=full['true_peak_dbtp'], gain_for_tp_minus_1_db=gain_tp,
            spectrum=dict(low_share=b['low_share'], mid_share=b['mid_share'], hi_share=b['hi_share'], centroid_hz=b['spectral_centroid_hz']),
            space=r['space'], energy_profile_4s_db=r['profile_4s_db'],
            excerpt=dict(file=os.path.relpath(wav, ROOT), start_s=round(start, 3), dur_s=20.0, drop_in_excerpt_s=round(drop_s - start, 3),
                         beat_offset_in_excerpt_s=round((fb - start) % beat, 3), lufs=ex['lufs_i'], true_peak_dbtp=ex['true_peak_dbtp']),
            mood_tags=t['mood'], role=t['role'], recommended_for=t['recommended_for']))
        print(t['slug'], 'bpm', b['bpm'], 'drop', drop_s, 'phase', ph, meth, 'excerpt', round(start, 2), ex, flush=True)
    doc = dict(
        generated='2026-12-06', lane='MUSIC POOL FOR THE DOT STYLE',
        listening_note='NO HUMAN OR MODEL HAS LISTENED TO THESE TRACKS. Mood tags come from library tags plus tempo/spectrum/energy numbers only. Audition before first use.',
        method='ffmpeg ebur128 (LUFS/LRA/true peak); numpy/scipy STFT onset envelope + autocorrelation + comb refinement (music/_tools/analyse.py); cross-check tools/palmier_notes/beat_grid.py; drop = beat-aligned time with max energy(next 8 beats)/energy(previous 8 beats) after a below-median stretch; downbeat = beat index of strong drops mod 4 (phrase starts) with low-band guess as fallback.',
        notes=['Beat grid (beat_offset_s + k*beat_period_s) is the reliable part; bar phase (downbeats_s) is +-1 beat unless downbeat_method says several drops agree.',
               'true_peak > -1 dBTP in the library MP3s: apply gain_for_tp_minus_1_db or a limiter before export.',
               'ID3 TBPM of brainiac and digital-clouds says 140; measured grids (118 / 129, two estimators agree) are used instead. Verify in Palmier detect_beats before beat-snapped cuts.',
               'The reels\' original audio was NOT downloaded or used. None of these tracks is a real GTA or Shakira recording.',
               'Instrumental: Mixkit lists no vocals for these tracks; not verified by ear.'],
        licence=LICENCE, tracks=tracks, ui_sfx=SFX)
    json.dump(doc, open(os.path.join(HERE, 'dot_music.json'), 'w'), indent=1, ensure_ascii=False)
    print('wrote dot_music.json')


if __name__ == '__main__':
    main()
