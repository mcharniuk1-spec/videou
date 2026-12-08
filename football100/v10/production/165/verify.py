"""Verify every marked interview cut, frame inventory and caption block for 165."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MOVIE = HERE / '165-turin-ovation.mp4'
SOURCE = HERE / 'media/realmadrid-original.mp4'

def sample(path, time, filters):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{time:.8f}', '-i', str(path),
                                    '-vf', filters, '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])


def verify():
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MOVIE)]))
    main, sound = probe['streams']
    assert (main['codec_name'], main['width'], main['height'], main['r_frame_rate'], main['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (sound['codec_name'], sound['sample_rate'], sound['channels']) == ('aac', '44100', 2)
    edl = json.loads((HERE / '165-edl.json').read_text())
    clips = edl['shots']
    assert clips[0]['first'] == 0 and clips[0]['end'] == 14
    assert all(prev['end'] == curr['first'] for prev, curr in zip(clips, clips[1:]))
    frames = edl['total_frames']
    assert clips[-1]['end'] == frames == int(main['nb_frames']) and 45 <= frames / 24 <= 58
    source_total = 0
    illustration_total = 0
    match = []
    for clip in clips:
        length = clip['end'] - clip['first']
        assert 0 < length <= 84
        if clip['source_type'] == 'real_motion':
            source_total += length
            centre = length // 2
            t_source = clip['source_in'] + centre / 24
            t_media = (clip['first'] + centre) / 24
            reference = sample(SOURCE, t_source, 'scale=992:558')
            rendered = sample(MOVIE, t_media, 'crop=992:558:44:596')
            assert len(reference) == len(rendered) == 992 * 558 * 3
            a = np.frombuffer(reference, dtype=np.uint8).astype(np.int16)
            b = np.frombuffer(rendered, dtype=np.uint8).astype(np.int16)
            delta = float(np.mean(np.abs(a - b)))
            assert delta < 12.0, (clip['first'], delta)
            match.append({'frame': clip['first'] + centre, 'source_second': t_source, 'mean_rgb_absolute_error': round(delta, 4)})
        elif clip['source_type'] == 'ai_illustration':
            illustration_total += length
            images = sorted((HERE / 'frames' / clip['visual']).glob('*.png'))
            assert [image.name for image in images] == [f'{i:04d}.png' for i in range(length)]
            assert len({hashlib.sha256(image.read_bytes()).digest() for image in images}) == length
    assert source_total / frames >= .70
    subtitles = (HERE / '165.srt').read_text().strip().split('\n\n')
    srt_words = []
    stamp = r'(\d\d):(\d\d):(\d\d),(\d\d\d)'
    previous_end = 0
    for number, item in enumerate(subtitles, 1):
        seq, times, text = item.splitlines()
        assert int(seq) == number and text == text.upper()
        matched = re.fullmatch(stamp + ' --> ' + stamp, times)
        assert matched
        a, b = [int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)
                for h, m, s, ms in [matched.groups()[:4], matched.groups()[4:]]]
        assert previous_end <= a < b < 1000 * frames / 24
        previous_end = b
        srt_words.append(text)
    script = json.loads((HERE / 'story.json').read_text())
    assert ' '.join(srt_words) == ' '.join(beat['vo'].upper() for beat in script['beats'])
    assert Image.open(HERE / 'poster.jpg').size == (1080, 1920)
    assert Image.open(HERE / 'poster-4k.jpg').size == (2160, 3840)
    assert all((HERE / name).stat().st_size < 50_000_000 for name in ('poster.jpg', 'poster-4k.jpg'))
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MOVIE), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], check=True)
    data = {'frames': frames, 'seconds': frames / 24, 'real_motion': source_total / 24,
            'real_photo': (frames - source_total - illustration_total) / 24,
            'animation': illustration_total / 24, 'animation_frames': illustration_total,
            'caps_cues': len(subtitles), 'full_interview_windows_verified': match,
            'master_sha256': hashlib.sha256(MOVIE.read_bytes()).hexdigest()}
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(data, indent=2) + '\n')
    print({k: len(v) if isinstance(v, list) else v for k, v in data.items()})


if __name__ == '__main__':
    verify()
