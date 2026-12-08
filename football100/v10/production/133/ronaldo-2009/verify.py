"""Verify the complete release container, frame coverage and original camera lineages."""

from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT, QA, MEDIA = HERE / 'export', HERE / 'qa', HERE / 'media'
MASTER = OUT / '133-ronaldo-number-nine.mp4'
SOURCE_HASHES = {
    'real-madrid-farewell-source.mp4': '2b16b70414b0ecb661ccf8d4de8c66adeb687c1cad43451abc4ec90e9c0158fa',
    'shirt-switch.png': '0f2698024585f4caa6d7088fb583be1d8ab9b71bcfa76cda761577f9919da9bc',
    'ronaldo-unveiling-face.jpg': 'e4b2a3f115c4241262afd2055e14c70130b6327289dfdd7b9bd3b7926488d15e',
    'ronaldo-unveiling-shirt.jpg': 'b053722f913975b1ccb24996cd4811a355e8ab32adbef8d54c1d3be6c7e8fe9e',
    'raul-jan-s0l0-2009.jpg': '3fe27d65e16493f009b2c3bb64ba8e5782dba92fef5780a51320cea9dfa6aed7',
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


def contact(shots, overlay):
    picks = [(9, 'COVER'), ((overlay['first'] + overlay['end']) // 2, 'SHIRT SWITCH')]
    tags = ('RONALDO SMILES', 'APPLAUSE', 'NO. 9', 'PACKED STANDS', 'FAN GREETING', 'NO. 9 ON STAGE',
            'SALUTE', '2015 TRIBUTE', 'RAÚL + ARCHIVE', 'LATER STAGE', 'BACK TO 2009', 'NO. 7')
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
            original = json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(MEDIA / name)]).stdout)['streams']
            assert len(original) == 1 and (original[0]['codec_type'], original[0]['width'], original[0]['height']) == ('video', 1280, 720)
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
    edit = json.loads((HERE / '133-edl.json').read_text())
    shots = edit['shots']
    assert edit['frames'] == frames == shots[-1]['end'] and 20 <= frames / 24 <= 26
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
    assert any(s['first'] <= overlay['first'] < overlay['end'] <= s['end'] for s in moving)
    assert actual / 24 >= 20 and actual / frames >= .90 and 0 < art / frames <= .10
    captions = (OUT / '133.srt').read_text().rstrip().split('\n\n')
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
        'caps_cues': len(captions),
        'cover_second': .35, 'lufs': float(meter['input_i']), 'true_peak_dbtp': float(meter['input_tp']), 'sha256': digest,
    }
    contact(shots, overlay)
    (QA / 'verification.json').write_text(json.dumps(summary, indent=2) + '\n')
    (OUT / '133-master.sha256').write_text(digest + '  ' + MASTER.name + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    verify()
