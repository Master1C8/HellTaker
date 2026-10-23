"""Guard one reviewed Examtaker introduction page before Return."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.probe_opening_guard import compare
REFERENCES = {
    0: (ROOT / 'evidence/original-repair-runtime-01-examtaker-entry/chapter-entered.png',
        '7ec7b3eef233de4945859dacdabdc7b8f3146a18dffedcac04e2a62a23902acb',
        'Всё начинается, как в большинстве историй. / Однажды главный герой просыпается с мечтой.'),
    1: (ROOT / 'evidence/original-repair-runtime-04-examtaker-intro/examtaker-after-1.png',
        'c2d91c4734988f8c84db9f449d4e71356648188a07174ade09d82f583807f800',
        'Но это лихорадочный кошмар. / Ни тело, ни разум ему больше не принадлежат.'),
}
CROP = (350, 580, 930, 650)


def check(frame_path, page, pid):
    path, digest, marker = REFERENCES[page]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Reviewed Examtaker reference changed')
    with Image.open(frame_path) as frame, Image.open(path) as reference:
        error = compare(frame, reference, CROP)
    return dict(status='passed', stateKey='examtaker-intro', pid=pid, page=page,
                marker=marker, meanPixelDifference=error, crop=CROP,
                frameSha256=hashlib.sha256(frame_path.read_bytes()).hexdigest(), referenceSha256=digest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame', type=Path)
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--page', type=int, choices=sorted(REFERENCES), required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.frame, args.page, args.pid), ensure_ascii=False))
