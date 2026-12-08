"""Verify the frozen Short, its frame accounting and broadcast files."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
OUT, QA = HERE / 'export', HERE / 'qa'
NAME = '128-rapinoe-equal-pay.mp4'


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
    edit = json.loads((HERE / '128-rapinoe-equal-pay-edl.json').read_text())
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
    assert 'public domain' in probe['format']['tags']['license'] and 'CC BY 2.0' in probe['format']['tags']['license']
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
        camera = shot['camera']
        bounds = {
            'whitehouse-2021-03-24-stage.webm': ((30, 34), (37, 45), (50, 56), (74, 81), (88, 102), (105, 109), (498, 502), (514, 519), (553, 559),
                                              (616, 620), (624, 632), (637, 644), (724, 732), (734, 741)),
            'whitehouse-2021-03-24-oval-office.webm': ((19, 22), (24, 29), (38, 44), (44, 49), (89, 95)),
        }
        dimensions = {'whitehouse-2021-03-24-stage.webm': (1280,720), 'whitehouse-2021-03-24-oval-office.webm': (1920,1080)}
        assert camera in bounds
        reference = media_info(HERE / 'media' / camera, '-show_format', '-show_streams')
        video = next(stream for stream in reference['streams'] if stream['codec_type'] == 'video')
        assert (video['width'], video['height']) == dimensions[camera]
        lo, hi = shot['source_in'], shot['source_out']
        assert 0 <= lo < hi < float(reference['format']['duration'])
        assert abs(hi - lo - count / fps) < .00001
        assert any(low <= lo < hi <= high for low, high in bounds[camera]), (camera, lo, hi)
        intervals.append((camera, lo, hi))
    for camera in {camera for camera, _, _ in intervals}:
        chronological = sorted((lo, hi) for name, lo, hi in intervals if name == camera)
        assert all(prev[1] <= curr[0] for prev, curr in zip(chronological, chronological[1:]))
    actual = sum(shot['end'] - shot['first'] for shot in edit['shots'] if shot['camera'])
    overlay = edit['generated_overlay']
    generated = overlay['end'] - overlay['first']
    graphic = sum(end - start for start, end, *_ in edit['documentary_stills_overlay'])
    cover = edit['shots'][0]['end']
    assert (cover + graphic + generated) / frames <= .10
    assert actual / frames >= .9 and generated / frames <= .10
    assert [item['speaker'] for item in edit['original_audio']] == ['Megan Rapinoe', 'Midge Purce']
    for item in edit['original_audio']:
        timeline = [shot for shot in edit['shots'] if item['first'] <= shot['first'] < item['end']]
        assert len(timeline) >= 3
        assert all(shot['camera'] == item['camera'] and abs(shot['source_in'] - (
            item['source_in'] + (shot['first'] - item['first'])/fps)) < .00001 for shot in timeline)
    assert len(edit['shots']) == 26
    assert sum(bool(shot['main_crop']) for shot in edit['shots']) >= 16
    assert all(shot['native_band'] in ([0, 509, 1080, 608], [145, 66, 790, 445]) for shot in edit['shots'][1:])

    cues = edit['caption_pulses']
    assert len(cues) == 36 and all(start < end <= frames and words == words.upper() and len(words.split()) <= 3
                                   for start, end, words in cues)
    assert all(first[1] <= second[0] for first, second in zip(cues, cues[1:]))
    srt = OUT / '128-rapinoe-equal-pay.srt'
    srt.write_text('\n\n'.join(f'{i}\n{srt_stamp(start, fps)} --> {srt_stamp(end, fps)}\n{words}'
                               for i, (start, end, words) in enumerate(cues, 1)) + '\n')
    assert all(srt_stamp(a, fps) in srt.read_text() for a, _, _ in cues)
    meta = (HERE / 'metadata.txt').read_text()
    assert meta.splitlines()[1].isupper() and len(meta.splitlines()[1]) <= 100
    assert 'https://AboutFootball.uk' in meta and 'Midge Purce' in meta and '90%' in meta and 'CC BY 2.0' in meta

    for name, dimensions in (('poster-1080x1920.jpg', (1080, 1920)), ('poster-2160x3840.jpg', (2160, 3840))):
        with Image.open(OUT / name) as poster:
            assert poster.size == dimensions
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(master), '-f', 'null', '-'], check=True)
    stats = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(master), '-vn', '-af',
                            'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-'],
                           capture_output=True, check=True, text=True)
    loudness = json.loads(re.search(r'\{[^{}]+\}', stats.stderr, re.S).group())
    assert -18 < float(loudness['input_i']) < -12 and float(loudness['input_tp']) < -1
    render_contact(master, (8, 19, 45, 80, 119, 147, 179, 207, 258, 298, 328, 351, 381, 404, 430, 468, 492, 523, 544, 576, 623, 657, 681, 728, 749, 769), fps)

    deliverables = (NAME, '128-rapinoe-equal-pay.srt', 'poster-1080x1920.jpg', 'poster-2160x3840.jpg')
    digests = {name: file_hash(OUT / name) for name in deliverables}
    (OUT / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name, digest in digests.items()))
    proof = dict(duration_seconds=expected_duration, frames=frames, fps=fps, actual_moving_frames=actual,
                 actual_moving_ratio=actual / frames, generated_frames=generated, generated_ratio=generated / frames, graphic_frames=graphic,
                 any_art_frame_ratio=generated / frames, all_cover_photo_art_frame_ratio=(cover + graphic + generated) / frames,
                 cover_seconds=.35, caption_cues=len(cues), loudness=loudness, sha256=digests)
    (QA / 'verification.json').write_text(json.dumps(proof, indent=2) + '\n')
    coverage = dict(master=NAME, sha256=digests[NAME], fps=fps, frames=frames,
                    real_motion_ranges=[[shot['first'], shot['end']] for shot in edit['shots'] if shot['camera']],
                    photo_overlay_ranges=[item[:2] for item in edit['documentary_stills_overlay']],
                    generated_ranges=[[overlay['first'], overlay['end']]], real_motion_frames=actual,
                    generated_frames=generated, real_motion_pct=round(100*actual/frames, 4),
                    generated_pct=round(100*generated/frames, 4))
    (OUT / 'motion-coverage.json').write_text(json.dumps(coverage, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
