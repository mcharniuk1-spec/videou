"""Keep the verified Beijing report on screen beneath two short references."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
base = runpy.run_path(str(EPISODE / 'render.py'))
FPS = 24
SHOTS = (
    (44, 17.4), (110, 31.9), (180, 12.87), (251, 21.3), (309, 15.8),
    (365, 41.9), (427, 53.0), (467, 28.1), (510, 34.8),
    (589, 24.44), (671, 44.5), (744, 38.3), (804, 50.0),
)
ACCENT = (427, 467)
SOURCE = EPISODE / 'media/cns-original-pVemUx1g6lg.mp4'


def messi_portrait():
    with Image.open(EPISODE / 'media' / base['PHOTOS']['messi'][0]) as source:
        photo = ImageOps.fit(source.convert('RGB').crop((136, 14, 410, 450)), (260, 291),
                            centering=(.5, .15))
    card = Image.new('RGBA', (272, 330), '#121725')
    card.paste(photo, (6, 6))
    base['centred'](ImageDraw.Draw(card), 'MESSI · 2022', (136, 310), 26, outline=0, italic=False)
    return card


def render():
    timing = json.loads((EPISODE / '173-voice-timing.json').read_text())['beats']
    cues = base['captions'](timing)
    cue_start = [cue[0] for cue in cues]
    movie = HERE / '173-beijing-motion.mp4'
    command = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-video_size',
               '1080x1920', '-framerate', str(FPS), '-i', '-', '-i', str(EPISODE/'media/final-mix.wav'),
               '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-threads', '5', '-preset', 'fast',
               '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '44100', '-b:a', '192k',
               '-movflags', '+faststart', '-t', f'{SHOTS[-1][0]/FPS:.6f}', str(movie)]
    portrait = messi_portrait()
    writer = subprocess.Popen(command, stdin=subprocess.PIPE)
    shots = []
    first = 0
    for end, source_second in SHOTS:
        for n, frame in enumerate(base['crowd_images'](source_second, end - first), first):
            if n < 34:
                frame.paste(portrait, (346, 215), portrait)
            if ACCENT[0] <= n < ACCENT[1]:
                elapsed = (n - ACCENT[0]) / (ACCENT[1] - ACCENT[0] - 1)
                diagram = base['diagram'](elapsed).crop((52, 453, 1028, 1182))
                diagram = diagram.resize((395, 295), Image.Resampling.BICUBIC)
                frame.paste(diagram, (315, 1244))
            i = bisect_right(cue_start, n) - 1
            if i >= 0 and n < cues[i][1]:
                _, _, label, number = cues[i]
                base['centred'](ImageDraw.Draw(frame), label, (540, 541), 117,
                                fill='#ffdb74' if number else 'white', outline=8)
            if n < 34:
                base['centred'](ImageDraw.Draw(frame), 'BEIJING, 2023', (540, 1316), 55, outline=5)
            writer.stdin.write(frame.tobytes())
        shots.append({'first': first, 'end': end, 'source_in': source_second,
                      'source_out': round(source_second+(end-first)/FPS, 6),
                      'source_type': 'real_motion', 'source': str(SOURCE.relative_to(EPISODE))})
        first = end
    writer.stdin.close()
    assert writer.wait() == 0
    edit = {'fps': FPS, 'frames': first, 'shots': shots,
            'generated_overlay_ranges': [dict(first=ACCENT[0], end=ACCENT[1], asset='original shot schematic')]}
    (HERE/'edl.json').write_text(json.dumps(edit, indent=2)+'\n')


if __name__ == '__main__':
    render()
