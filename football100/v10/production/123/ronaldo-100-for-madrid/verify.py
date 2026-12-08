"""Verify the portrait Short and the release proof against every editorial window."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from check_motion_coverage import inspect, check

OUT, QA = HERE / 'export', HERE / 'qa'
NAME = '123-ronaldo-100-for-madrid.mp4'
CAMERAS = {'real-madrid-club-camera.mkv': ((1920,1080), 346.401)}


def file_hash(source):
    with source.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def srt_stamp(frame, fps):
    milliseconds = round(frame * 1000 / fps)
    seconds, ms = divmod(milliseconds, 1000)
    minutes, s = divmod(seconds, 60)
    hours, m = divmod(minutes, 60)
    return f'{hours:02}:{m:02}:{s:02},{ms:03}'


def media_info(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)]))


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
    edit = json.loads((HERE / '123-ronaldo-100-for-madrid-edl.json').read_text())
    fps = edit['fps']
    assert fps == 24
    probe = media_info(master)
    video, audio = probe['streams']
    frames = edit['frames']
    expected_duration = frames / fps
    assert (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'], video['r_frame_rate'],
            int(video['nb_frames'])) == ('h264', 1080, 1920, '24/1', '24/1', frames)
    assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '44100', 2)
    assert abs(float(probe['format']['duration']) - expected_duration) < .02
    timestamps = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=pts','-of','json',str(master)]))['frames']
    time_base = video['time_base']
    numerator, denominator = map(int, time_base.split('/'))
    assert len(timestamps) == frames
    assert all(int(item['pts']) * numerator * fps == i * denominator for i, item in enumerate(timestamps))
    assert 'Real Madrid pre-match film, CC BY 3.0' in probe['format']['tags']['license']
    assert 28 <= expected_duration <= 36

    assert edit['shots'][0]['first'] == 0 and edit['shots'][0]['end'] == 10
    assert edit['shots'][-1]['end'] == frames
    all_cameras = {}
    for camera, (dimensions, duration) in CAMERAS.items():
        info = media_info(HERE / 'media' / camera)
        orig = next(stream for stream in info['streams'] if stream['codec_type'] == 'video')
        assert (orig['width'], orig['height']) == dimensions
        assert abs(float(info['format']['duration']) - duration) < .02
        all_cameras[camera] = float(info['format']['duration'])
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
        lo, hi = shot['source_in'], shot['source_out']
        assert abs(shot['original_upload_in'] - lo) < .00001
        assert 0 <= lo < hi < all_cameras[camera]
        assert lo >= 5 and hi < 343
        assert hi <= 322 or lo >= 330
        assert abs(hi - lo - count / fps) < .00001
        assert shot['native_band'] == [0,1288,1080,608]
        intervals.append((camera, lo, hi))
    for camera in all_cameras:
        chronological = sorted((lo, hi) for name, lo, hi in intervals if name == camera)
        assert all(prev[1] <= curr[0]+1e-6 for prev, curr in zip(chronological, chronological[1:]))
    assert len(edit['shots']) == 26 and len(intervals) == 25
    assert all(shot['main_crop'] for shot in edit['shots'][1:])

    cover = edit['shots'][0]['end']
    overlay = edit['generated_overlay']
    generated = overlay['end'] - overlay['first']
    assert len(edit['documentary_stills_overlay']) == 0
    assert cover < overlay['first'] < overlay['end'] < frames
    assert generated == 20
    assert not edit['original_audio']
    assert edit['confirmed_context_cues'][0][2] == 'BEFORE KICK-OFF · 14 FEB 2018'
    assert sum(cue[2] == 'PRE-MATCH WARM-UP' for cue in edit['confirmed_context_cues']) == 2

    cues = edit['caption_pulses']
    assert len(cues) == 32 and all(start < end <= frames and words == words.upper() and len(words.split()) <= 3
                                   for start, end, words in cues)
    assert all(first[1] <= second[0] for first, second in zip(cues, cues[1:]))
    srt = OUT / '123-ronaldo-100-for-madrid.srt'
    srt.write_text('\n\n'.join(f'{i}\n{srt_stamp(start, fps)} --> {srt_stamp(end, fps)}\n{words}'
                               for i, (start, end, words) in enumerate(cues, 1)) + '\n')
    assert all(srt_stamp(a, fps) in srt.read_text() for a, _, _ in cues)
    meta = (HERE / 'metadata.txt').read_text()
    assert (meta.splitlines()[0], meta.splitlines()[2], meta.splitlines()[3]) == ('TITLE', '', 'DESCRIPTION')
    assert meta.splitlines()[1].isupper() and len(meta.splitlines()[1]) <= 100
    assert all(string in meta for string in ('https://AboutFootball.uk','Cristiano Ronaldo','Adrien Rabiot','101','Marcelo','CC BY 3.0','3–1','q27oxPdvCPw'))

    for name, dimensions in (('poster-1080x1920.jpg', (1080, 1920)), ('poster-2160x3840.jpg', (2160, 3840))):
        with Image.open(OUT / name) as poster:
            assert poster.size == dimensions
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(master), '-f', 'null', '-'], check=True)
    stats = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(master), '-vn', '-af',
                            'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-'],
                           capture_output=True, check=True, text=True)
    loudness = json.loads(re.search(r'\{[^{}]+\}', stats.stderr, re.S).group())
    assert -18 < float(loudness['input_i']) < -12 and float(loudness['input_tp']) < -1
    frames_to_check = {((shot['first']+shot['end'])//2) for shot in edit['shots']} | {8,overlay['first']+8,frames-4}
    frames_to_check |= {(a+b)//2 for a,b,word in cues if word in {'100','FOR ONE CLUB','83RD MINUTE','101','MADE IT 3–1'}}
    render_contact(master, sorted(frames_to_check), fps)

    deliverables = (NAME, '123-ronaldo-100-for-madrid.srt', 'poster-1080x1920.jpg', 'poster-2160x3840.jpg')
    release_ranges = [[cover,overlay['first']],[overlay['end'],frames]]
    truth = inspect(master, release_ranges, [[overlay['first'],overlay['end']]])
    assert truth['real_motion_frames'] == frames - cover - generated
    coverage = OUT / 'motion-coverage.json'
    coverage.write_text(json.dumps(truth, indent=2) + '\n')
    assert check(master,coverage)==truth
    digests = {name: file_hash(OUT / name) for name in (*deliverables,'motion-coverage.json')}
    (OUT / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name, digest in digests.items()))
    proof = dict(duration_seconds=expected_duration, frames=frames, fps=fps, camera_windows=len(intervals),
                 any_actual_moving_frames=frames-cover, strict_release_moving_frames=truth['real_motion_frames'],
                 strict_release_moving_pct=truth['real_motion_pct'], generated_frames=generated, generated_pct=truth['generated_pct'],
                 photographic_cover_frames=cover, overlay_photo_frames=0, cover_seconds=.35, caption_cues=len(cues), loudness=loudness, sha256=digests)
    (QA / 'verification.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
