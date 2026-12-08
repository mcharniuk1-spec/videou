"""Check rendered episode streams, image sequences, metadata, and caption coverage."""

from hashlib import sha256
import json
from pathlib import Path
import re

from PIL import Image

HERE = Path(__file__).resolve().parent

def read(name):
    return json.loads((HERE / name).read_text())

def millis(timecode):
    h, m, s, ms = map(int, re.split('[:,]', timecode))
    return (h*3600 + m*60 + s) * 1000 + ms

def verify():
    probe, edl = read('qa/ffprobe.json'), read('101-proof-edl.json')
    video, audio = probe['streams']
    duration = float(probe['format']['duration'])
    assert (video['codec_name'], video['width'], video['height'], video['r_frame_rate'], video['pix_fmt']) == (
        'h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '48000', 2)
    assert (edl['frames'], edl['exact_event_moving_video_seconds']) == (int(video['nb_frames']), 0)
    assert 45 <= duration <= 58
    assert abs(float(video['duration'])-float(audio['duration'])) <= .025
    for name, size in [('poster.png', (1080, 1920)), ('poster-4k.jpg', (2160, 3840))]:
        with Image.open(HERE / name) as image:
            image.load()
            assert image.size == size
    rows = edl['asset_use']
    assert len(rows) == 19 and rows[0]['first_frame'] == 0 and rows[-1]['end_frame'] == edl['frames']
    assert all(previous['end_frame'] == current['first_frame'] for previous, current in zip(rows, rows[1:]))
    frame_counts = {}
    for shot in (row for row in rows if row['source_type'] == 'illustration'):
        name = shot['visual']
        count = shot['end_frame']-shot['first_frame']
        folder = HERE / 'frames' / name
        assert {file.name for file in folder.glob('*.png')} == {f'{i:04d}.png' for i in range(count)}
        for path in folder.glob('*.png'):
            with Image.open(path) as image:
                image.load()
                assert image.size == (1080, 1920)
        frame_counts[name] = count
    assert set(frame_counts) == {'head', 'right', 'left'}
    subtitles = (HERE / '101.srt').read_text().rstrip().split('\n\n')
    caption_words, previous_end = [], 0
    for number, group in enumerate(subtitles, 1):
        index, timecodes, text = group.split('\n')
        assert index == str(number) and text.upper() == text
        start, end = map(millis, timecodes.split(' --> '))
        assert previous_end <= start < end <= duration*1000, (index, previous_end, start, end)
        previous_end = end
        caption_words.extend(text.split())
    narration = ' '.join(beat['narration'] for beat in read('render-plan.json')['beats'])
    assert len(subtitles) == 41 and caption_words == narration.upper().split()
    real_seconds = sum(shot['end_frame']-shot['first_frame'] for shot in rows
                       if shot['source_type'] != 'illustration') / 24
    title = (HERE/'metadata.txt').read_text().splitlines()[1]
    assert title == title.upper() and len(title) < 100
    stats = {
        'duration_s': duration, 'frames': edl['frames'], 'frame_counts': frame_counts,
        'captions': len(subtitles), 'last_caption_end_s': previous_end / 1000,
        'archive_photo_and_poster_seconds': real_seconds,
        'archive_photo_and_poster_percent': round(100*real_seconds/duration, 1),
        'exact_event_seconds': 0, 'metadata_title_length': len(title),
        'mp4_sha256': sha256((HERE/'101-archive-proof.mp4').read_bytes()).hexdigest(),
    }
    summary = json.dumps(stats, indent=2)
    (HERE/'qa/verification.json').write_text(summary + '\n')
    print(summary)

if __name__ == '__main__':
    verify()
