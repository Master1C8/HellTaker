"""Match a pinned, reviewed locale opening prompt before one Return key."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'evidence/renderer-probe-07/native-window.png'
REFERENCE_SHA256 = 'c089ea4a465b0ac09200f800f2623c99c0e53bb29a4314b639b3f0f3c8ca2307'
PROMPT = (480, 614, 802, 640)  # Reviewed physical pixels at 2x, 1280x776 window.
REFERENCES = {
    'en': (REFERENCE, REFERENCE_SHA256, PROMPT, 'Press [ENTER or A] to continue.'),
    'ru': (ROOT / 'evidence/cyrillic-font-runtime-02-ru/native-window.png',
           '0b9a7fe29f15e11b8e457dbcf65b9e6a00373cfc675ab929746c2a01f9003683',
           (430, 614, 850, 640), 'Нажми [ENTER or A], чтобы продолжить.'),
    'uk-probe': (ROOT / 'evidence/cyrillic-feasibility-runtime-01-uk/native-window.png',
                 'aafc30f408b7a713d250e15091e24c2e2b260d99e4485450e28f53e6ebdcc25d',
                 (510, 580, 790, 642), 'Reviewed Ukrainian letter pairs and Helltaker [ENTER or A] synthetic opening'),
}
RUSSIAN_INTRO = (
    ROOT / 'evidence/cyrillic-font-runtime-03-ru-progress/after-advance.png',
    '39df1ddce80f93b3c6955c224dc9323ab8024994b6cf61bc4c1e0fd5cf0e223c',
    (350, 585, 930, 640),
    'Приветствую, малыш. Не обращай на меня внимания. / Это всего лишь я, старая добрая Вельзевул.',
)


def content_crop(frame, crop):
    # Both observed window formats contain an unchanged 1280x720 game surface.
    # Only native title-bar height differs (56 vs 28); never rescale game pixels.
    if frame.size not in ((1280, 776), (1280, 748)):
        raise ValueError('Unexpected capture scale or dimensions')
    offset = frame.height - 776
    x0, y0, x1, y1 = crop
    if y0 < 56 or y1 > 776:
        raise ValueError('Guard crop must stay within the game content')
    return frame.convert('RGB').crop((x0, y0 + offset, x1, y1 + offset))


def compare(frame, reference, crop=PROMPT):
    actual = content_crop(frame, crop)
    expected = content_crop(reference, crop)
    difference = ImageStat.Stat(ImageChops.difference(actual, expected))
    error = sum(difference.mean) / 3
    if error > 1.0:
        raise ValueError('Opening prompt mismatch: mean pixel difference ' + str(error))
    return error


def detect_russian_entry(frame_path):
    """Select exactly one reviewed entry state; unknown frames never permit input."""
    matches = []
    with Image.open(frame_path) as frame:
        for key, (path, digest, crop, marker) in [('opening-prompt', REFERENCES['ru']),
                                                 ('beelzebub-intro', RUSSIAN_INTRO)]:
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError('Reviewed entry reference changed')
            with Image.open(path) as reference:
                try:
                    compare(frame, reference, crop)
                except ValueError:
                    continue
            matches.append(key)
    if len(matches) != 1:
        raise ValueError('Expected exactly one reviewed Russian entry state')
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame', type=Path)
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--reference-locale', choices=sorted(REFERENCES), default='en')
    parser.add_argument('--state', choices=['opening-prompt', 'beelzebub-intro'], default='opening-prompt')
    args = parser.parse_args()
    if args.state == 'beelzebub-intro' and args.reference_locale != 'ru':
        raise ValueError('Only the Russian intro reference has been reviewed')
    reference_path, expected_hash, crop, marker = REFERENCES[args.reference_locale]
    if args.state == 'beelzebub-intro':
        reference_path, expected_hash, crop, marker = RUSSIAN_INTRO
    if hashlib.sha256(reference_path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError('Reviewed opening reference changed')
    with Image.open(args.frame) as frame, Image.open(reference_path) as reference:
        error = compare(frame, reference, crop)
    print(json.dumps({'status': 'passed', 'pid': args.pid,
                      'marker': marker, 'stateKey': args.state, 'referenceLocale': args.reference_locale,
                      'frameSha256': hashlib.sha256(args.frame.read_bytes()).hexdigest(),
                      'referenceSha256': expected_hash,
                      'meanPixelDifference': error, 'crop': crop}))


if __name__ == '__main__':
    main()
