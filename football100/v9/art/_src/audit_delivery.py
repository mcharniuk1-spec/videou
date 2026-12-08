"""Audit canonical V9 file sets, PNG headers and frame uniqueness."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image

ART = Path(__file__).resolve().parents[1]
ORDER = ('079','097','091','096','010','021','028','059','061','067','069','070','072','074')
PLAN = json.loads((ART.parent / 'plan.json').read_text())


def shot(job):
    vid, sid, expected = job
    folder = ART / vid / sid
    want = {f'f{i:04d}.png' for i in range(1, expected+1)}
    have = {p.name for p in folder.iterdir()} if folder.is_dir() else set()
    missing, extra = sorted(want-have), sorted(have-want)
    digests = set()
    invalid = []
    for name in sorted(want & have):
        try:
            p = folder / name
            with Image.open(p) as im:
                if (im.format, im.mode, im.size) != ('PNG','RGB',(1080,1920)):
                    invalid.append(name)
                    continue
                im.verify()
            digest = sha256(p.read_bytes()).digest()
            if digest in digests:
                invalid.append(name)
            digests.add(digest)
        except (OSError, ValueError, SyntaxError):
            invalid.append(name)
    return {
        'video':vid,'shot':sid,'expected':expected,'present':len(want & have),
        'distinct_valid':len(digests),'missing':missing,'extra':extra,
        'invalid_or_duplicate':invalid,
        'pass':not missing and not extra and not invalid,
    }


def main():
    parser = ArgumentParser()
    parser.add_argument('videos', nargs='*', metavar='NNN')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    if set(args.videos) - set(ORDER):
        parser.error('unknown V9 video ID')
    videos = args.videos or ORDER
    jobs=[(v,s['id'],s['frames']) for v in videos for scene in PLAN[v]['scenes'] for s in scene['shots']]
    with ThreadPoolExecutor(max_workers=4) as executor:
        rows=list(executor.map(shot,jobs))
    summary={
        'passed_shots':sum(r['pass'] for r in rows),
        'expected_shots':len(rows),
        'passed_shot_frames':sum(r['expected'] for r in rows if r['pass']),
        'expected_frames':sum(r['expected'] for r in rows),
        'shots':rows,
    }
    if args.json:
        args.json.write_text(json.dumps(summary,indent=2)+'\n')
    print({k:v for k,v in summary.items() if k != 'shots'})
    return 0 if all(r['pass'] for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
