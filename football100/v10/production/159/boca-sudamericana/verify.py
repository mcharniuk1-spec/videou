"""Verify the frozen Short, its frame accounting and broadcast files."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
OUT, QA = HERE / 'export', HERE / 'qa'
NAME = '159-boca-first-game.mp4'


def file_hash(source):
    with source.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def srt_stamp(frame, fps):
    milliseconds = round(frame * 1000 / fps)
    seconds, ms = divmod(milliseconds, 1000)
    minutes, s = divmod(seconds, 60)
    hours, m = divmod(minutes, 60)
    return f'{hours:02}:{m:02}:{s:02},{ms:03}'


def media_info(path, *args):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', *args, '-of', 'json', str(path)]))


def render_contact(master, samples, fps):
    columns = 7
    canvas = Image.new('RGB', (columns * 186, 350 * ((len(samples) + columns - 1) // columns)), '#10131d')
    for count, n in enumerate(samples):
        grab = QA / f'frame-{n:03}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{n / fps:.8f}', '-i', str(master),
                        '-frames:v', '1', str(grab)], check=True)
        with Image.open(grab) as frame:
            picture = ImageOps.contain(frame, (184, 330), Image.Resampling.LANCZOS)
        x, y = count % columns * 186, count // columns * 350
        ImageDraw.Draw(canvas).text((x + 4, y + 3), f'FRAME {n:03} · {n / fps:.2f} s', fill='#fffdf8')
        canvas.paste(picture, (x, y + 20))
    canvas.save(QA / 'final-story-contact.jpg', quality=94)


def main():
    master = OUT / NAME
    edit = json.loads((HERE / '159-edl.json').read_text())
    fps = edit['fps']
    assert fps == 24
    probe = media_info(master, '-show_streams', '-show_format')
    video, audio = probe['streams']
    frames = edit['frames']
    expected_duration = frames / fps
    assert (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'],
            int(video['nb_frames'])) == ('h264', 1080, 1920, '24/1', frames)
    assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '44100', 2)
    assert abs(float(probe['format']['duration']) - expected_duration) < .02
    assert 'CC BY-SA 4.0' in probe['format']['tags']['license']
    assert 28 <= expected_duration <= 36

    assert edit['shots'][0]['first'] == 0 and edit['shots'][0]['end'] == 10
    assert edit['shots'][-1]['end'] == frames
    intervals = []
    end = 0
    for shot in edit['shots']:
        assert shot['first'] == end
        count = shot['end'] - shot['first']
        end = shot['end']
        assert 0 < count <= 84
        if not shot['camera']:
            continue
        assert shot['camera'] == 'tribunarola-exterior.mp4'
        reference = media_info(HERE / 'media' / shot['camera'], '-show_format', '-show_streams')
        assert len(reference['streams']) == 1
        assert (reference['streams'][0]['width'], reference['streams'][0]['height']) == (1920,1080)
        lo, hi = shot['source_in'], shot['source_out']
        assert 0 <= lo < hi < float(reference['format']['duration'])
        assert abs(hi - lo - count / fps) < .00001
        live_lo, live_hi = shot['live_in'], shot['live_out']
        assert 8.5 <= live_lo < live_hi < 51.3
        assert abs(live_lo - lo - 7) < .00001
        assert abs(live_hi - hi - 7) < .00001
        assert abs(live_hi - live_lo - count / fps) < .00001
        intervals.append((live_lo, live_hi))
    sorted_windows = sorted(intervals)
    # The public street angles come from separate, nonrepeated source intervals.
    assert all(prev[1] <= curr[0] for prev, curr in zip(sorted_windows, sorted_windows[1:]))
    actual = sum(shot['end'] - shot['first'] for shot in edit['shots'] if shot['camera'])
    overlay = edit['generated_overlay']
    generated = overlay['end'] - overlay['first']
    graphic = edit['graphic_overlay']['end'] - edit['graphic_overlay']['first']
    assert actual / frames >= .9 and (generated + graphic) / frames <= .10
    assert edit['original_audio'] == []

    cues = edit['caption_pulses']
    assert len(cues) == 27 and all(start < end <= frames and words == words.upper() and len(words.split()) <= 3
                                   for start, end, words in cues)
    assert all(first[1] <= second[0] for first, second in zip(cues, cues[1:]))
    srt = OUT / '159.srt'
    srt.write_text('\n\n'.join(f'{i}\n{srt_stamp(start, fps)} --> {srt_stamp(end, fps)}\n{words}'
                               for i, (start, end, words) in enumerate(cues, 1)) + '\n')
    assert all(srt_stamp(a, fps) in srt.read_text() for a, _, _ in cues)
    meta = (HERE / 'metadata.txt').read_text()
    assert meta.splitlines()[1].isupper() and len(meta.splitlines()[1]) <= 100
    assert 'https://AboutFootball.uk' in meta and 'CC BY-SA 4.0' in meta

    for name, dimensions in (('poster-1080x1920.jpg', (1080, 1920)), ('poster-2160x3840.jpg', (2160, 3840))):
        with Image.open(OUT / name) as poster:
            assert poster.size == dimensions
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(master), '-f', 'null', '-'], check=True)
    stats = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(master), '-vn', '-af',
                            'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-'],
                           capture_output=True, check=True, text=True)
    loudness = json.loads(re.search(r'\{[^{}]+\}', stats.stderr, re.S).group())
    assert -18 < float(loudness['input_i']) < -12 and float(loudness['input_tp']) < -1
    render_contact(master, (8, 23, 62, 84, 125, 186, 230, 281, 315, 360, 406, 433, 487, 537, 573, 625, 653, 674), fps)

    deliverables = (NAME, '159.srt', 'poster-1080x1920.jpg', 'poster-2160x3840.jpg')
    digests = {name: file_hash(OUT / name) for name in deliverables}
    (OUT / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name, digest in digests.items()))
    proof = dict(duration_seconds=expected_duration, frames=frames, fps=fps, actual_moving_frames=actual,
                 actual_moving_ratio=actual / frames, generated_frames=generated, generated_ratio=generated / frames, graphic_frames=graphic,
                 any_art_frame_ratio=(generated + graphic) / frames,
                 cover_seconds=.35, caption_cues=len(cues), loudness=loudness, sha256=digests)
    (QA / 'verification.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
