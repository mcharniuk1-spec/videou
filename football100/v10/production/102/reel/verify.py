"""Check picture framing, encoded master, caps timing, and artefact identity."""

import hashlib
import io
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MASTER = HERE / '102-penalty-to-red.mp4'
SOURCE = HERE.parent / 'media/soudi-original.mp4'


def frame(path, second):
    jpg = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(second), '-i', str(path),
                                   '-vf', 'scale=180:320', '-frames:v', '1', '-c:v', 'mjpeg', '-f', 'image2pipe', '-'])
    return Image.open(io.BytesIO(jpg)).convert('RGB')


def verify():
    data = json.loads((HERE / 'edl.json').read_text())
    rate, total, shots = (data[key] for key in ('fps', 'frames', 'shots'))
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]))
    video, audio = probe['streams']
    assert (video['codec_name'], video['width'], video['height'], video['r_frame_rate'], video['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '44100', 2)
    assert shots[0]['first'] == 0 and shots[-1]['end'] == total == int(video['nb_frames'])
    assert all(a['end'] == b['first'] for a, b in zip(shots, shots[1:]))
    assert 28 <= float(probe['format']['duration']) <= 36

    captions = [item.splitlines()[-1] for item in (HERE / '102.srt').read_text().strip().split('\n\n')]
    assert len(captions) == 33 and all(value == value.upper() for value in captions)
    assert all(value in captions for value in ('1–2 DOWN', '87′', '88′', 'SECOND YELLOW.', 'RED.'))
    assert Image.open(HERE / 'poster.jpg').size == (1080, 1920)
    assert Image.open(HERE / 'poster-4k.jpg').size == (2160, 3840)

    errors = []
    contact = Image.new('RGB', (960, 1026), '#101215')
    canvas = ImageDraw.Draw(contact)
    for i, cut in enumerate(shots):
        start, end = cut['first'], cut['end']
        mid = (start + (end - start) // 2) / rate
        encoded = frame(MASTER, mid)
        point = ((i % 5) * 192, (i // 5) * 342)
        contact.paste(encoded, point)
        canvas.text((point[0] + 4, point[1] + 323), f'{mid:05.2f}s {cut["visual"]}', fill='white')
        if cut['visual'] == 'motion':
            at = cut['source_second']
            assert at >= 45 or at + (end - start) / rate < 32
            raw = frame(SOURCE, at + mid - start / rate)
            delta = np.abs(np.asarray(raw, dtype=np.int16) - np.asarray(encoded, dtype=np.int16))
            # Keep the new centre captions out of the picture-geometry comparison.
            outside_caption = np.concatenate((delta[:135], delta[195:]))
            errors.append(round(float(np.mean(outside_caption)), 3))
            assert errors[-1] < 16, (i, errors[-1])
    contact.save(HERE / 'qa' / 'encoded-contact.jpg', quality=92)
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], check=True)
    duration_motion = sum(c['end'] - c['first'] for c in shots if c['visual'] == 'motion') / rate
    stats = {'seconds': total / rate, 'cuts': len(shots), 'frames': total, 'real_match_seconds': duration_motion,
             'caption_pulses': len(captions), 'geometry_check': errors,
             'sha256': hashlib.sha256(MASTER.read_bytes()).hexdigest()}
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(stats, indent=2) + '\n')
    print(stats)


if __name__ == '__main__':
    verify()
