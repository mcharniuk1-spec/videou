#!/usr/bin/env python3
"""Tie a manually reviewed real-motion edit list to its final encoded master."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def count_frames(ranges, total):
    ordered = sorted(ranges)
    previous_end = 0
    count = 0
    for start, end in ordered:
        if type(start) is not int or type(end) is not int or not previous_end <= start < end <= total:
            raise ValueError(f'Invalid or overlapping frame range: {start}:{end}')
        count += end - start
        previous_end = end
    return count


def remaining_ranges(motion, exclusions):
    remaining = list(motion)
    for lower, upper in sorted(exclusions):
        split = []
        for start, end in remaining:
            if start < lower:
                split.append((start, min(end, lower)))
            if end > upper:
                split.append((max(start, upper), end))
        remaining = split
    return remaining


def inspect(master, real_motion, generated):
    command = ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
               'stream=nb_frames,avg_frame_rate,r_frame_rate', '-of', 'json', str(master)]
    video, = json.loads(subprocess.check_output(command))['streams']
    frames = int(video['nb_frames'])
    if frames <= 0 or video['avg_frame_rate'] != '24/1' or video['r_frame_rate'] != '24/1':
        raise ValueError('Expected a nonempty 24 fps final master.')
    motion_count = count_frames(real_motion, frames)
    generated_count = count_frames(generated, frames)
    if 10 * motion_count < 9 * frames or 10 * generated_count > frames:
        raise ValueError(f'90/10 requirement failed: {motion_count}/{frames} visible real motion, '
                         f'{generated_count}/{frames} generated.')
    with master.open('rb') as file:
        digest = hashlib.file_digest(file, 'sha256').hexdigest()
    return {
        'master': master.name, 'sha256': digest, 'fps': 24, 'frames': frames,
        'real_motion_ranges': [list(pair) for pair in sorted(real_motion)],
        'generated_ranges': [list(pair) for pair in sorted(generated)],
        'real_motion_frames': motion_count, 'generated_frames': generated_count,
        'real_motion_pct': round(100 * motion_count / frames, 4),
        'generated_pct': round(100 * generated_count / frames, 4),
    }


def check(master, record):
    expected = json.loads(record.read_text(encoding='utf-8'))
    result = inspect(master, expected['real_motion_ranges'], expected['generated_ranges'])
    if expected != result:
        raise ValueError('The real-motion evidence does not match the final master.')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master', type=Path)
    parser.add_argument('record', type=Path)
    args = parser.parse_args()
    report = check(args.master, args.record)
    print(f"{report['master']}: {report['real_motion_pct']}% real motion, "
          f"{report['generated_pct']}% generated")


if __name__ == '__main__':
    main()
