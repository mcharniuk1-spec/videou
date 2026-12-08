"""Verify the final vertical MP4, all source windows, covers and captions."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
QA = HERE / 'qa'
MASTER = OUT / '163-mbappe-paris.mp4'
ASSET_HASHES = {
    'france-winners.jpg': '69af3a70e54659435b6dd57b50d85d23fe5ded24d32b11d8daa9eced2709f9a0',
    'mbappe-trophy.jpg': 'e6c4e6f4905e8aae345e9abbc91ad947ba92ffbf2e372beef8807555d6c8b2f2',
    'ouda-paris-2018.mp4': 'd9c1cc38910a9f5b7d4df584bcd711ec5b0ce1c14d0fda0d790d4e5ceb166bd8',
    'paris-team-bus.jpg': 'b6ea3d53e56123d7a5da15778fb0c58f821fdf79f7f4c59835c31ec9a6935ba6',
}


def command(args):
    return subprocess.run(args, check=True, capture_output=True)


def compare_street(shot):
    filters = ('[0:v]fps=24,scale=1080:608,crop=1080:150:0:0,format=yuv420p[o];'
               '[1:v]crop=1080:150:0:656,format=yuv420p[p];[o][p]ssim')
    process = command(['ffmpeg', '-hide_banner', '-ss', str(shot['source_in']), '-i',
        str(HERE / 'media' / shot['camera']), '-ss', str(shot['first'] / 24), '-i', str(MASTER),
        '-filter_complex', filters, '-frames:v', str(shot['end'] - shot['first']), '-an', '-f', 'null', '-'])
    return float(re.findall(rb'All:([.0-9]+)', process.stderr)[-1])


def evidence(shots):
    frames = [8, *((s['first'] + s['end']) // 2 for s in shots[1:])]
    selected = '+'.join(f'eq(n,{i})' for i in frames)
    raw = command(['ffmpeg', '-v', 'error', '-i', str(MASTER), '-vf', f"select='{selected}',scale=216:384",
                   '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']).stdout
    stride = 216 * 384 * 3
    assert len(raw) == stride * len(frames)
    result = Image.new('RGB', (7 * 216, 2 * 410), '#111b29')
    draw = ImageDraw.Draw(result)
    for i, frame in enumerate(frames):
        x, y = i % 7 * 216, i // 7 * 410
        result.paste(Image.frombytes('RGB', (216, 384), raw[i * stride:(i + 1) * stride]), (x, y + 26))
        draw.text((x + 8, y + 6), f'{frame / 24:05.2f} S / {shots[i]["visual"].upper()}')
    result.save(QA / 'final-contact.jpg', quality=94)
    command(['ffmpeg', '-v', 'error', '-y', '-ss', '0.35', '-i', str(MASTER), '-frames:v', '1',
             '-q:v', '2', str(QA / 'embedded-cover.jpg')])


def verify():
    for key, digest in ASSET_HASHES.items():
        assert sha256((HERE / 'media' / key).read_bytes()).hexdigest() == digest, key
    probes = json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]).stdout)
    picture, audio = probes['streams']
    assert (picture['codec_name'], picture['width'], picture['height'], picture['r_frame_rate'], picture['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['channels'], int(audio['sample_rate'])) == ('aac', 2, 44100)
    assert abs(float(picture['duration']) - float(audio['duration'])) < .03

    edl = json.loads((HERE / '163-edl.json').read_text())
    frames = int(picture['nb_frames'])
    shots = edl['shots']
    assert frames == edl['frames'] == shots[-1]['end'] and shots[0]['first'] == 0
    assert shots[0]['end'] >= 10 and all(a['end'] == b['first'] for a, b in zip(shots, shots[1:]))
    assert 29 <= frames / 24 <= 34
    assert max(s['end'] - s['first'] for s in shots) <= 84
    motion = [s for s in shots if s['visual'] == 'street']
    assert all(a['source_out'] <= b['source_in'] for a, b in zip(motion, motion[1:]))
    verified = [compare_street(s) for s in motion]
    assert min(verified) > .94, verified
    authentic = sum(s['end'] - s['first'] for s in motion)
    assert authentic / frames > .60

    captions = (OUT / '163.srt').read_text().rstrip().split('\n\n')
    previous = '00:00:00,000'
    script = []
    for i, item in enumerate(captions, 1):
        number, timing, phrase = item.splitlines()
        start, end = timing.split(' --> ')
        assert str(i) == number and previous <= start < end
        assert phrase == phrase.upper() and 1 <= len(phrase.split()) <= 3
        script.extend(phrase.split())
        previous = end
    beats = json.loads((HERE / 'render-plan.json').read_text())['beats']
    assert ' '.join(script) == ' '.join(x['narration'] for x in beats).upper()
    for dims in ((1080, 1920), (2160, 3840)):
        with Image.open(OUT / f'poster-{dims[0]}x{dims[1]}.jpg') as poster:
            assert poster.size == dims
            poster.load()

    command(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'])
    meter = command(['ffmpeg', '-hide_banner', '-i', str(MASTER), '-vn', '-af',
        'loudnorm=I=-14.5:TP=-1.7:LRA=7:print_format=json', '-f', 'null', '-']).stderr.decode()
    meter = json.loads(meter[meter.rindex('{'):meter.rindex('}') + 1])
    file = MASTER.read_bytes()
    assert 0 < file.find(b'moov') < file.find(b'mdat')
    digest = sha256(file).hexdigest()
    payload = {
        'frames': frames, 'duration_seconds': frames / 24, 'aac_sample_rate': int(audio['sample_rate']),
        'shots': len(shots), 'first_hand_street_shots': len(motion), 'first_hand_street_seconds': authentic / 24,
        'first_hand_street_pct': round(100 * authentic / frames, 2), 'minimum_source_window_ssim': min(verified),
        'caps_cues': len(captions), 'cover_second': .35, 'lufs': float(meter['input_i']),
        'true_peak_dbtp': float(meter['input_tp']), 'sha256': digest,
    }
    evidence(shots)
    (QA / 'verification.json').write_text(json.dumps(payload, indent=2) + '\n')
    (OUT / '163-master.sha256').write_text(digest + '  ' + MASTER.name + '\n')
    print(json.dumps(payload, indent=2))


if __name__ == '__main__':
    verify()
