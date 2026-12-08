"""Verify live-action coverage, source integrity, captions and the release container."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
OUT = HERE / 'export'
QA = HERE / 'qa'
MASTER = OUT / '081-cubarsi-golden-boy.mp4'
SOURCE = PRODUCTION / '167/media/white-house-ceremony-480p.webm'
LEGACY = HERE.parent / '081-golden-boy.mp4'
LEGACY_HASH = 'e9e4aab2afce63da721681a7be6828e8b2a017fdfb4e400562470a2797cc9db6'
SOURCE_HASH = 'bf2e526c92798cf2ea89865a988ee5671dc8d8d405b46b9a8f2577ca62984179'


def command(args):
    return subprocess.run(args, check=True, capture_output=True)


def compare_window(shot):
    # Keep the scored caption and July context label out of this direct pixel comparison.
    filters = ('[0:v]fps=24,scale=1080:608,crop=1080:152:0:0,format=yuv420p[o];'
               '[1:v]crop=1080:152:0:656,format=yuv420p[p];[o][p]ssim')
    output = command(['ffmpeg', '-hide_banner', '-ss', str(shot['source_in']), '-i', str(SOURCE),
        '-ss', str(shot['first'] / 24), '-i', str(MASTER), '-filter_complex', filters,
        '-frames:v', str(shot['end'] - shot['first']), '-an', '-f', 'null', '-']).stderr
    return float(re.findall(rb'All:([.0-9]+)', output)[-1])


def save_contact(shots, score, ballot):
    picks = [(8, 'COVER'), *((s['first'] + (s['end'] - s['first']) // 2, s['visual'].upper()) for s in shots[1:])]
    picks.append(((score[0] + score[1]) // 2, '475 / 500'))
    picks.sort()
    expression = '+'.join(f'eq(n,{i[0]})' for i in picks)
    raw = command(['ffmpeg', '-v', 'error', '-i', str(MASTER), '-vf', f"select='{expression}',scale=216:384",
                   '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']).stdout
    step = 216 * 384 * 3
    assert len(raw) == step * len(picks)
    canvas = Image.new('RGB', (7 * 216, 2 * 410), '#111b29')
    draw = ImageDraw.Draw(canvas)
    for i, (n, tag) in enumerate(picks):
        x, y = i % 7 * 216, i // 7 * 410
        canvas.paste(Image.frombytes('RGB', (216, 384), raw[i * step:(i + 1) * step]), (x, y + 26))
        label = 'JULY + BALLOT' if ballot['first'] <= n < ballot['end'] else tag
        draw.text((x + 8, y + 6), f'{n / 24:05.2f} S / {label}')
    canvas.save(QA / 'final-contact.jpg', quality=94)
    command(['ffmpeg', '-v', 'error', '-y', '-ss', '0.35', '-i', str(MASTER), '-frames:v', '1',
             '-q:v', '2', str(QA / 'embedded-cover.jpg')])


def verify():
    assert sha256(LEGACY.read_bytes()).hexdigest() == LEGACY_HASH
    assert sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_HASH
    probes = json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]).stdout)
    picture, audio = probes['streams']
    assert (picture['codec_name'], picture['width'], picture['height'], picture['r_frame_rate'], picture['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['channels'], int(audio['sample_rate'])) == ('aac', 2, 44100)
    assert abs(float(picture['duration']) - float(audio['duration'])) < .03

    timeline = json.loads((HERE / 'edl.json').read_text())
    shots = timeline['shots']
    frames = int(picture['nb_frames'])
    assert frames == timeline['frames'] == shots[-1]['end']
    assert (shots[0]['first'], shots[0]['end'], shots[0]['visual']) == (0, 11, 'cover')
    assert shots[1]['visual'] == 'july' and shots[1]['first'] < 24
    assert 28 <= frames / 24 <= 36 and max(s['end'] - s['first'] for s in shots) <= 84
    assert all(a['end'] == b['first'] for a, b in zip(shots, shots[1:]))
    assert (timeline['score_frames'][1] - timeline['score_frames'][0]) >= 28
    moving = sorted((s for s in shots if s['visual'] == 'july'), key=lambda s: s['source_in'])
    assert all(a['source_out'] <= b['source_in'] for a, b in zip(moving, moving[1:]))
    adjacent = json.loads((PRODUCTION / '167/167-edit-timeline.json').read_text())['shots']
    intervals = [(s['source_in'], s['source_out']) for s in adjacent if s.get('source_in') is not None]
    assert all(all(s['source_out'] <= left or s['source_in'] >= right for left, right in intervals) for s in moving)
    street_frames = sum(s['end'] - s['first'] for s in moving)
    ballot = timeline['generated_overlay']
    assert any(s['first'] <= ballot['first'] < ballot['end'] <= s['end'] for s in moving)
    overlay_frames = ballot['end'] - ballot['first']
    assert .6 <= overlay_frames / 24 <= 1.2 and overlay_frames / frames <= .10
    assert street_frames / frames >= .90
    assert set(s['visual'] for s in shots) == {'july', 'cover', 'defender'}
    similarity = [compare_window(s) for s in moving]
    assert min(similarity) > .94, similarity

    captions = (OUT / '081.srt').read_text().rstrip().split('\n\n')
    spoken = []
    previous = '00:00:00,000'
    for index, cue in enumerate(captions, 1):
        number, span, text = cue.splitlines()
        start, end = span.split(' --> ')
        assert number == str(index) and previous <= start < end
        assert text == text.upper() and 1 <= len(text.split()) <= 3
        previous = end
        spoken.extend(text.split())
    beats = json.loads((HERE / 'render-plan.json').read_text())['beats']
    assert ' '.join(spoken) == ' '.join(beat['narration'] for beat in beats).upper()
    for w, h in ((1080, 1920), (2160, 3840)):
        with Image.open(OUT / f'poster-{w}x{h}.jpg') as scale:
            assert scale.size == (w, h)
            scale.load()

    command(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'])
    meter = command(['ffmpeg', '-hide_banner', '-i', str(MASTER), '-vn', '-af',
        'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-']).stderr.decode()
    meter = json.loads(meter[meter.rindex('{'):meter.rindex('}') + 1])
    content = MASTER.read_bytes()
    assert 0 < content.find(b'moov') < content.find(b'mdat')
    digest = sha256(content).hexdigest()
    summary = {
        'frames': frames, 'duration_seconds': frames / 24, 'aac_sample_rate': int(audio['sample_rate']),
        'shots': len(shots), 'actual_camera_shots': len(moving), 'actual_camera_frames': street_frames,
        'actual_camera_seconds': street_frames / 24, 'actual_camera_percent': round(100 * street_frames / frames, 4),
        'still_only_frames': frames - street_frames, 'generated_only_frames': 0,
        'generated_overlay_frames': overlay_frames, 'generated_overlay_seconds': overlay_frames / 24,
        'generated_overlay_percent': round(100 * overlay_frames / frames, 4),
        'minimum_source_window_ssim': min(similarity), 'caps_cues': len(captions), 'cover_second': .35,
        'lufs': float(meter['input_i']), 'true_peak_dbtp': float(meter['input_tp']), 'sha256': digest,
        'previous_master_sha256_verified': LEGACY_HASH,
    }
    save_contact(shots, timeline['score_frames'], ballot)
    (QA / 'verification.json').write_text(json.dumps(summary, indent=2) + '\n')
    (OUT / '081-master.sha256').write_text(digest + '  ' + MASTER.name + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    verify()
