"""Verify the complete release container, frame coverage and original camera lineages."""

from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT, QA, MEDIA = HERE / 'export', HERE / 'qa', HERE / 'media'
MASTER = OUT / '144-mexico-away-goals.mp4'
SOURCE_HASHES = {
    'mexico-post.mp4': '067b243de55fbcedbbf5959cd4df74cb16c5c09c955be48ab6c1e4d8afab2526',
    'mexico-pre.mp4': 'b34b5a50370df8a30367f8d7ede0db28c17bfff4f7e597285b7d23fad8a20930',
    'mexico-stadium.mp4': '003feb477a090a41ee4a939eee70a6d0c313c2101847118e49081d36ada885f3',
    'two-away-goals.png': '2896bc575044b60c6af13042c029a47427822f0f69d9b0af507fa58f77ec56e7',
    'corona-porto-2018.jpg': '99245541076940220487e6e770559983a214933f45ce5326bf7b2fd20ccf3acb',
    'marquez-post-portrait.jpg': '7eb70a4f37509108241bc29009f051f9f52e80b76e04c421f0ad5b62915522df',
}


def command(args):
    return subprocess.run(args, check=True, capture_output=True)


SCALE_STRIP = 'scale=270:32:flags=area,format=gray'
PIXELS = 270 * 32


def encoded_strip():
    # Compare source frames by index from the full decode, preserving the odd-y geometry.
    return command(['ffmpeg', '-v', 'error', '-i', str(MASTER), '-an', '-vf',
        f'format=rgb24,crop=1080:126:0:615,{SCALE_STRIP}', '-f', 'rawvideo', '-']).stdout


def compare_window(shot, all_frames):
    count = shot['end'] - shot['first']
    source = command(['ffmpeg', '-v', 'error', '-ss', str(shot['source_in']), '-i', str(MEDIA / shot['camera']),
        '-an', '-vf', f'fps=24,scale=1080:608:flags=lanczos,format=rgb24,crop=1080:126:0:0,{SCALE_STRIP}',
        '-frames:v', str(count), '-f', 'rawvideo', '-']).stdout
    released = all_frames[shot['first'] * PIXELS:shot['end'] * PIXELS]
    assert len(source) == len(released) == count * PIXELS
    return sum(abs(a - b) for a, b in zip(source, released)) / len(source)



def mono_segment(path, start, duration):
    data = command(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(path), '-t', str(duration),
        '-vn', '-af', 'highpass=f=96,lowpass=f=4300', '-ac', '1', '-ar', '12000', '-f', 'f32le', '-']).stdout
    return np.frombuffer(data, dtype=np.float32)


def audio_match(quote):
    duration = quote['source_out'] - quote['source_in']
    source = mono_segment(MEDIA / quote['camera'], quote['source_in'] + .10, duration - .23)
    observed = mono_segment(MASTER, quote['first_frame'] / 24 + .05, duration - .08)
    rms = np.linalg.norm(source) * np.sqrt(np.convolve(observed * observed, np.ones(len(source)), 'valid'))
    similarity = np.correlate(observed, source, 'valid') / rms
    index = int(np.argmax(similarity))
    level = float(similarity[index])
    offset_ms = (index / 12000 - .05) * 1000
    assert level > .50 and abs(offset_ms) < 1000 / 24, (level, offset_ms)
    return {'normalised_waveform_similarity': round(level, 4), 'offset_ms': round(offset_ms, 3)}


def contact(shots, overlay):
    picks = [(9, 'COVER'), ((overlay['first'] + overlay['end']) // 2, 'TWO AWAY GOALS')]
    tags = ('MÁRQUEZ POST-MATCH', 'PRE-MATCH', 'MONTES', 'MÁRQUEZ', 'VENUE ANNOUNCEMENT', 'CORONA PORTRAIT',
            'SCORECARDS', 'PRE-MATCH', 'POST-MATCH', 'MÁRQUEZ QUOTE', 'USA NEXT', 'MÁRQUEZ CLOSE')
    picks.extend(((shot['first'] + shot['end']) // 2, label) for shot, label in zip(shots[1:], tags))
    picks.sort()
    expr = '+'.join(f'eq(n,{n})' for n, _ in picks)
    rgb = command(['ffmpeg', '-v', 'error', '-i', str(MASTER), '-vf', f"select='{expr}',scale=216:384",
                   '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']).stdout
    chunk = 216 * 384 * 3
    assert len({n for n, _ in picks}) == len(picks) and len(rgb) == chunk * len(picks)
    canvas = Image.new('RGB', (7 * 216, 2 * 410), '#11151a')
    draw = ImageDraw.Draw(canvas)
    for i, (n, tag) in enumerate(picks):
        x, y = i % 7 * 216, i // 7 * 410
        canvas.paste(Image.frombytes('RGB', (216, 384), rgb[i * chunk:(i + 1) * chunk]), (x, y + 26))
        draw.text((x + 8, y + 6), f'{n / 24:05.2f} S / {tag}')
    canvas.save(QA / 'final-contact.jpg', quality=94)
    command(['ffmpeg', '-v', 'error', '-y', '-ss', '0.35', '-i', str(MASTER), '-frames:v', '1',
             '-q:v', '2', str(QA / 'embedded-cover.jpg')])


def verify():
    for name, digest in SOURCE_HASHES.items():
        assert sha256((MEDIA / name).read_bytes()).hexdigest() == digest, name
    for name in SOURCE_HASHES:
        if name.endswith('.mp4'):
            tracks = json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(MEDIA / name)]).stdout)['streams']
            assert len(tracks) == 2 and (tracks[0]['codec_type'], tracks[0]['width'], tracks[0]['height']) == ('video', 1280, 720)
            assert tracks[1]['codec_type'] == 'audio'
    probe = json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]).stdout)
    video, audio = probe['streams']
    assert (video['codec_name'], video['width'], video['height'], video['r_frame_rate'], video['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['channels'], int(audio['sample_rate'])) == ('aac', 2, 44100)
    assert abs(float(video['duration']) - float(audio['duration'])) < .03
    frames = int(video['nb_frames'])
    stamp_data = json.loads(command(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_frames',
        '-show_entries', 'frame=best_effort_timestamp', '-of', 'json', str(MASTER)]).stdout)
    steps = [int(f['best_effort_timestamp']) for f in stamp_data['frames']]
    assert len(steps) == frames and all(Fraction(b - a) * Fraction(video['time_base']) == Fraction(1, 24) for a, b in zip(steps, steps[1:]))
    edit = json.loads((HERE / '144-edl.json').read_text())
    shots = edit['shots']
    assert edit['frames'] == frames == shots[-1]['end'] and 28 <= frames / 24 <= 36
    assert (shots[0]['first'], shots[0]['end'], shots[0]['camera']) == (0, 10, None)
    assert all(a['end'] == b['first'] for a, b in zip(shots, shots[1:]))
    moving = shots[1:]
    sources = defaultdict(list)
    for shot in moving:
        sources[shot['camera']].append(shot)
        assert shot['first'] < shot['end'] and shot['end'] - shot['first'] <= 85
    for name, source_shots in sources.items():
        assert name in SOURCE_HASHES
        sorted_shots = sorted(source_shots, key=lambda x: x['source_in'])
        assert all(a['source_out'] <= b['source_in'] for a, b in zip(sorted_shots, sorted_shots[1:]))
    strips = encoded_strip()
    assert len(strips) == frames * PIXELS
    camera_mae = [compare_window(s, strips) for s in moving]
    assert max(camera_mae) < 5.0, camera_mae
    actual = sum(s['end'] - s['first'] for s in moving)
    overlay = edit['generated_overlay']
    art = overlay['end'] - overlay['first']
    assert set(range(overlay['first'], overlay['end'])) <= set(range(moving[0]['first'], shots[-1]['end']))
    assert actual / frames >= .90 and 0 < art / frames <= .10
    scorecards = edit['scorecard_overlay']
    graphic_frames = set(range(scorecards['first'], scorecards['end'])) | set(range(overlay['first'], overlay['end']))
    assert len(graphic_frames) / frames <= .10
    live_quotes = edit['original_audio']
    spoken_actors = ['Rafael Márquez']
    assert [q['actor'] for q in live_quotes] == spoken_actors
    for q in live_quotes:
        window = next(s for s in moving if s['first'] == q['first_frame'])
        assert window['camera'] == q['camera'] and window['source_in'] == q['source_in']
        assert q['source_out'] <= window['source_out'] and q['end_seconds'] <= window['end'] / 24
        q.update(audio_match(q))
    captions = (OUT / '144.srt').read_text().rstrip().split('\n\n')
    final_words, previous = [], '00:00:00,000'
    for index, cue in enumerate(captions, 1):
        number, span, text = cue.splitlines()
        start, end = span.split(' --> ')
        assert number == str(index) and previous <= start < end
        assert text == text.upper() and 1 <= len(text.split()) <= 3
        previous = end
        final_words.extend(text.split())
    beats = json.loads((HERE / 'render-plan.json').read_text())['beats']
    assert ' '.join(final_words) == ' '.join(beat['narration'] for beat in beats).upper()
    for w, h in ((1080, 1920), (2160, 3840)):
        with Image.open(OUT / f'poster-{w}x{h}.jpg') as cover:
            assert cover.size == (w, h)
            cover.load()
    title = (HERE / 'metadata.txt').read_text().splitlines()[1]
    assert title == title.upper() and len(title) < 100
    command(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'])
    meter = command(['ffmpeg', '-hide_banner', '-i', str(MASTER), '-vn', '-af',
        'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-']).stderr.decode()
    meter = json.loads(meter[meter.rindex('{'):meter.rindex('}') + 1])
    content = MASTER.read_bytes()
    assert 0 < content.find(b'moov') < content.find(b'mdat')
    digest = sha256(content).hexdigest()
    summary = {
        'frames': frames, 'duration_seconds': frames / 24, 'aac_sample_rate': int(audio['sample_rate']),
        'shots': len(shots), 'actual_camera_files': sorted(sources), 'actual_camera_shots': len(moving), 'actual_camera_frames': actual,
        'actual_camera_seconds': actual / 24, 'actual_camera_percent': round(100 * actual / frames, 4),
        'still_only_frames': frames - actual, 'generated_only_frames': 0,
        'generated_overlay_frames': art, 'generated_overlay_seconds': art / 24,
        'generated_overlay_percent': round(100 * art / frames, 4), 'generated_overlay_range': [overlay['first'], overlay['end']],
        'maximum_source_window_greyscale_mae_0_to_255': max(camera_mae), 'source_window_mae': camera_mae,
        'scorecard_and_generated_union_frames': len(graphic_frames), 'scorecard_and_generated_union_percent': round(100 * len(graphic_frames) / frames, 4),
        'caps_cues': len(captions), 'synchronised_original_quotes': live_quotes,
        'cover_second': .35, 'lufs': float(meter['input_i']), 'true_peak_dbtp': float(meter['input_tp']), 'sha256': digest,
    }
    contact(shots, overlay)
    (QA / 'verification.json').write_text(json.dumps(summary, indent=2) + '\n')
    (OUT / '144-master.sha256').write_text(digest + '  ' + MASTER.name + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    verify()
