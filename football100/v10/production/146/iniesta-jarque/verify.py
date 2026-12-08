"""Verify the complete encoded edit against the original camera and exact caption ranges."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
movie = ROOT / 'export/146-iniesta-jarque.mp4'
production = ROOT.parents[1]
playback = runpy.run_path(str(ROOT / 'render.py'))
edit = json.loads((ROOT / '146-edl.json').read_text())
shots = edit['shots']
proof = ROOT / 'qa'
probe = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(movie)]))
video, audio = probe['streams']
assert (video['codec_name'], video['width'], video['height'], video['pix_fmt']) == ('h264', 1080, 1920, 'yuv420p')
assert video['r_frame_rate'] == video['avg_frame_rate'] == '24/1' and int(video['nb_frames']) == edit['frames']
assert 28 * 24 <= edit['frames'] <= 36 * 24
assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '44100', 2)
sp.run(['ffmpeg', '-xerror', '-v', 'error', '-i', str(movie), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], check=True)

W, H, Y = (playback[k] for k in ('PANEL_WIDTH', 'PANEL_HEIGHT', 'PANEL_TOP'))
size = (135, 76)
raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', str(movie), '-vf', f'crop={W}:{H}:0:{Y},scale=135:76:flags=area,format=gray', '-f', 'rawvideo', '-'])
output = np.frombuffer(raw, dtype=np.uint8).reshape((edit['frames'], size[1], size[0]))
max_difference = 0
previous = 0
last_motion = None
still_pairs = 0
rows = []
for cut in shots:
    begin, end = cut['first'], cut['end']
    assert begin == previous and begin < end
    assert cut['camera'] in playback['CAMERAS']
    expected = playback['camera_rgb24'](cut['camera'], cut['source_in'], end - begin)
    differences = []
    for i, orig in zip(range(begin, end), expected, strict=True):
        gray = np.asarray(orig.convert('L').resize(size, Image.Resampling.BOX), dtype=np.int16)
        differences.append(float(np.abs(gray - output[i]).mean()))
        if last_motion is not None and i > begin and np.abs(gray - last_motion).mean() < .045:
            still_pairs += 1
        last_motion = gray
    assert max(differences) < 8, (cut, max(differences))
    max_difference = max(max_difference, max(differences))
    rows.append(dict(first=begin, end=end, camera=cut['camera'], source_in=cut['source_in'], maximum_pixel_mean_difference=round(max(differences), 5)))
    previous = end
assert previous == edit['frames']
for name in playback['CAMERAS']:
    ordered = sorted((cut for cut in shots if cut['camera'] == name), key=lambda x: x['source_in'])
    for left, right in zip(ordered, ordered[1:]):
        assert left['source_out'] <= right['source_in']
record = runpy.run_path(str(production / 'check_motion_coverage.py'))['inspect']
real = [(cut['first'], cut['end']) for cut in shots]
generated = [(edit['generated_overlay']['first'], edit['generated_overlay']['end'])]
verified = record(movie, real, generated)
(movie.parent / 'motion-coverage.json').write_text(json.dumps(verified, indent=2) + '\n')
verified.update(picture_comparisons=rows, highest_camera_difference=round(max_difference, 5), adjacent_near_identical_source_pairs=still_pairs,
    source_sha256={name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in playback['CAMERAS'].items()})
(proof / 'verification.json').write_text(json.dumps(verified, indent=2) + '\n')

sheet = Image.new('RGB', (1080, 768), '#1f242a')
draw = ImageDraw.Draw(sheet)
for i, cut in enumerate(shots):
    middle = (cut['first'] + cut['end']) / 48
    frame = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(middle), '-i', str(movie), '-frames:v', '1',
        '-vf', 'scale=135:240:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    x, y = (i % 6) * 180 + 22, (i // 6) * 384 + 14
    sheet.paste(Image.frombytes('RGB', (135, 240), frame), (x, y))
    draw.text((x, y + 245), f'{middle:05.2f}s', fill='white')
sheet.save(proof / 'final-contact.jpg', quality=92)
print(json.dumps(verified, ensure_ascii=False))
