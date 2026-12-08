"""Check every encoded frame, subtitle boundaries, and all in-scope duplicate ledgers."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import sys

import numpy as np
from PIL import Image

import render


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from check_motion_coverage import inspect, remaining_ranges

ROOT = HERE.parents[3]
MASTER = render.MASTER
TIME = re.compile(r'\d\d:\d\d:\d\d,\d\d\d')
COLLISION = re.compile(
    r'1958-02-19-harry-gregg-munich-return-clean-sheet|Britain_Mourns.{0,50}Soccer_Champs|'
    r'(?=.*harry.gregg)(?=.*(?:munich|clean sheet|sheffield wednesday|1958))', re.I)



def read_patch(total, rect, size):
    x,y,width,height = rect
    target_width,target_height = size
    command = ['ffmpeg', '-v', 'error', '-i', str(MASTER), '-an', '-vf',
               f'crop={width}:{height}:{x}:{y},scale={target_width}:{target_height}:flags=lanczos',
               '-frames:v', str(total), '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    return np.frombuffer(sp.check_output(command), dtype=np.uint8).reshape((total,target_height,target_width,3))


def camera_check(edl):
    total = edl['total_frames']
    wide_size, companion_size, portrait_size = (104,34),(86,65),(108,114)
    wide_patch = read_patch(total,(20,642,1040,340),wide_size)
    # The complete smaller companion retains the original Alyaoum24 borders and marks.
    companion_patch = read_patch(total,render.COMPANION,companion_size)
    portrait_patch = read_patch(total,render.PORTRAIT_STAGE,portrait_size)
    results, matched, active, tested, repeated = [], 0, 0, 0, 0
    portrait_frames = 0
    next_expected = 0
    for shot in edl['camera_windows']:
        start, end = shot['start_frame'], shot['end_frame']
        assert start == next_expected < end
        next_expected = end
        source_id = shot['source_id']
        assert list(render.CAMERAS[source_id][1]) == shot['source_rectangle']
        decoded = list(render.native_picture(source_id, shot['source_start_seconds'], end-start))
        if 'portrait_window' in shot:
            assert shot['full_source_rectangle'] == list(render.COMPANION)
            assert shot['portrait_rectangle'] == list(render.PORTRAIT_STAGE)
            expected_patch = np.stack([np.asarray(native.resize(companion_size,Image.Resampling.LANCZOS),
                                                 dtype='float32') for native in decoded])
            master_patch = companion_patch[start:end].astype('float32')
            expected_portrait = np.stack([
                np.asarray(native.crop(render.crop_window(index,shot)).resize(portrait_size,Image.Resampling.LANCZOS),
                           dtype='float32') for index,native in enumerate(decoded,start)
            ])
            portrait_error = np.abs(portrait_patch[start:end].astype('float32')-expected_portrait).mean(axis=(1,2,3))
            assert portrait_error.max() < 7,(shot,float(portrait_error.max()))
            portrait_frames += end-start
        else:
            assert shot['full_source_rectangle'] == list(render.CAM)
            expected_patch = np.stack([np.asarray(native.crop((20,191,1060,531)).resize(wide_size,Image.Resampling.LANCZOS),
                                                 dtype='float32') for native in decoded])
            master_patch = wide_patch[start:end].astype('float32')
        error = np.abs(master_patch-expected_patch).mean(axis=(1,2,3))
        assert error.max() < 7,(shot,float(error.max()))
        matched += int(np.count_nonzero(error < 7))
        source_delta = np.abs(np.diff(expected_patch,axis=0)).mean(axis=(1,2,3))
        master_delta = np.abs(np.diff(master_patch,axis=0)).mean(axis=(1,2,3))
        present_change = source_delta > .15
        found_change = master_delta > .15
        changes = int(present_change.sum())
        decoded_changed = int((present_change & found_change).sum())
        active += decoded_changed
        tested += changes
        repeated += len(source_delta)-changes
        row=dict(frames=[start,end],source=source_id,source_fps=shot['native_fps'],
                 source_seconds=[shot['source_start_seconds'],shot['source_end_seconds']],
                 per_frame_max_mean_error=round(float(error.max()),4),
                 full_source_rectangle=shot['full_source_rectangle'],
                 source_change_steps=changes,recovered_changes=decoded_changed,
                 repeated_or_low_motion_steps=len(source_delta)-changes)
        if 'portrait_window' in shot:
            row.update(portrait_frames=end-start,portrait_max_mean_error=round(float(portrait_error.max()),4))
        results.append(row)
    assert next_expected == matched == total
    assert active/tested >= .90,(active,tested)
    assert sum('portrait_frames' in record for record in results) >= 8
    return results, matched, tested, active, repeated, portrait_frames


def in_ms(value):
    assert TIME.fullmatch(value)
    h,m,s,ms = map(int,re.split('[:,]',value))
    return (h*3600+m*60+s)*1000+ms


def caption_check(total):
    expected = [cue for beat in json.loads((HERE/'story.json').read_text())['beats'] for cue in beat['groups']]
    actual = [part.splitlines() for part in (HERE/'033-en-GB.srt').read_text().strip().split('\n\n')]
    assert [r[2] for r in actual] == expected
    previous_end = 0
    shortest = 10000
    for i,(index,bounds,txt) in enumerate(actual,1):
        start,end = map(in_ms,bounds.split(' --> '))
        assert int(index) == i and previous_end <= start < end <= total*1000/render.FPS
        assert txt == txt.upper() and len(txt.split()) <= 3
        previous_end = end
        shortest = min(shortest,end-start)
    assert shortest >= 299, shortest
    return dict(cues=len(actual),shortest_ms=shortest,last_cue_seconds=previous_end/1000)


def catalogue_check():
    files = {
        'queue': ('v10/production/QUEUE.tsv','\t'),
        'legacy': ('v10/audit/legacy_stories.csv',','),
        'public_snapshot': ('v10/audit/public_channel_metadata_20261201.jsonl','jsonl'),
        'public_v10': ('publish/published_v10.json','json'),
        'v9': ('publish/published_v9_full.json','json'),
    }
    report = {}
    for key,(path,mode) in files.items():
        with (ROOT/path).open() as stream:
            if mode == 'jsonl':
                rows = [json.loads(line) for line in stream if line.strip()]
            elif mode == 'json':
                rows = json.load(stream)
                if isinstance(rows,dict):
                    rows = [dict(index=k,value=value) for k,value in rows.items()]
            else:
                rows = list(csv.DictReader(stream,delimiter=mode))
        if key == 'queue':
            own_master = MASTER.relative_to(ROOT).as_posix()
            rows = [row for row in rows if (row['id'], row['artifact']) != ('033', own_master)]
        matches = [row for row in rows if COLLISION.search(json.dumps(row,ensure_ascii=False))]
        assert not matches,(key,matches)
        report[key] = dict(rows=len(rows),same_event_matches=len(matches))
    return report


def main():
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    edl = json.loads((HERE/'edl.json').read_text())
    probe = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    assert len(probe['streams']) == 2
    video,audio = probe['streams']
    assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'],video['avg_frame_rate'],video['pix_fmt']) == ('h264',1080,1920,'24/1','24/1','yuv420p')
    assert (audio['codec_name'],audio['sample_rate'],audio['channels']) == ('aac','44100',2)
    total = int(video['nb_frames'])
    assert 28*24 <= total == edl['total_frames'] <= 36*24
    assert len(edl['camera_windows'])-1 >= 17
    segments,matched,steps,active,repeated,portrait = camera_check(edl)
    overlays = {}
    frames_by_kind = set()
    for key in ('art_overlay','photo_inset','companion_photo'):
        start,end = (edl[key][k] for k in ('start_frame','end_frame'))
        frames_by_kind.update(range(start,end))
        overlays[key] = end-start
    assert len(frames_by_kind)/total <= .10
    cels = sorted((HERE/'frames').glob('gregg-back-in-goal-*.png'))
    assert len(cels) == overlays['art_overlay']
    for cel in cels:
        with Image.open(cel) as img:
            assert img.size == (1080,1920) and img.mode == 'RGBA' and img.getchannel('A').getextrema()[0] == 0
    for name,size in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(HERE/name) as img:
            assert img.size == size
    captions = caption_check(total)
    titles = (HERE/'metadata.txt').read_text()
    assert titles.splitlines()[0] == json.loads((HERE/'story.json').read_text())['title']
    assert 'https://aboutfootball.uk' in titles and 'https://www.archives.gov/research/motion-pictures/newsreels' in titles
    sha = hashlib.sha256(MASTER.read_bytes()).hexdigest()
    key = json.loads((HERE/'story.json').read_text())['event_key']
    report = dict(master=MASTER.name,sha256=sha,event_key=key,event_key_sha256=hashlib.sha256(key.encode()).hexdigest(),
                  decoded_frames=total,duration_seconds=total/24,edit_cuts=len(segments)-1,subtitles=captions,
                  catalogue=catalogue_check(),camera=dict(verified_authentic_frames=matched,
                  frames_with_still_or_illustration=overlays,union_frames_with_static_or_original_illustration=len(frames_by_kind),
                  camera_only_frame_count=total-len(frames_by_kind),
                  portrait_crop_count=sum('portrait_frames' in row for row in segments),
                  verified_portrait_and_full_companion_frames=portrait,
                  verified_wide_frames=total-portrait,decoded_source_change_matches=active,
                  reference_source_change_steps=steps,source_cadence_repeats_or_low_motion_steps=repeated),per_cut=segments)
    (HERE/'qa'/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    motion = [(shot['start_frame'], shot['end_frame']) for shot in edl['camera_windows']]
    generated = [(edl['art_overlay']['start_frame'], edl['art_overlay']['end_frame'])]
    exclusions = [(edl[key]['start_frame'], edl[key]['end_frame']) for key in overlays]
    coverage = inspect(MASTER, remaining_ranges(motion, exclusions), generated)
    assert coverage['real_motion_frames'] == report['camera']['camera_only_frame_count']
    (HERE/'qa'/'motion-camera-qa.json').write_text(json.dumps(report['camera'],indent=2)+'\n')
    (HERE/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/f'{MASTER.stem}.sha256').write_text(f'{sha}  {MASTER.name}\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'per_cut'},indent=2))


if __name__ == '__main__':
    main()
