from __future__ import annotations

import base64
import contextlib
import hashlib
import json
import os
import re
import unicodedata
import shutil
import tempfile
import uuid
from pathlib import Path, PurePosixPath

PROJECT = Path(__file__).resolve().parents[1]
BASELINE = PROJECT / 'data/games/helltaker/source-manifest.json'
SOURCE = PROJECT / 'resources/source.json'
LOCALES = tuple(item['code'] for item in json.loads(
    (PROJECT / 'shared/site-locales.json').read_text(encoding='utf-8'))['locales'])
STATE_DIR = '.vnrevival-helltaker'
ASSEMBLY_SHA256 = '19da36048bcae55786e097ad2901ed4cab1937a9268628095218bfb9733819f7'


class LocalizationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise LocalizationError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':')).encode('utf-8'))


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique_pairs)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def relative_path(value):
    require(isinstance(value, str) and '\\' not in value, 'Invalid resource path')
    path = PurePosixPath(value)
    require(len(path.parts) == 2 and path.parts[0] in ('local', 'localHM')
            and re.fullmatch(r'[A-Za-z0-9_]+\.json', path.parts[1])
            and str(path) == value, f'Unsafe resource path: {value}')
    return path


def checked_path(root, relative):
    current = Path(root)
    require(not current.is_symlink(), f'Symlink is not allowed: {current}')
    for part in PurePosixPath(relative).parts:
        require(part not in ('..', '.', '') and not part.startswith('/'), 'Unsafe path')
        current = current / part
        require(not current.is_symlink(), f'Symlink is not allowed: {current}')
    return current


def atomic_write(path, data):
    path = Path(path)
    require(not path.is_symlink(), f'Refusing symlink: {path}')
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    fd, name = tempfile.mkstemp(prefix='.vnr-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(name, mode)
        os.replace(name, path)
        if hasattr(os, 'O_DIRECTORY'):
            parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def game_root(path):
    path = Path(path).expanduser().absolute()
    require(not path.is_symlink(), 'Game location must not be a symlink')
    if path.suffix.lower() in ('.app', '.exe'):
        require(path.exists(), f'Game application not found: {path}')
        path = path.parent
    require(path.is_dir(), f'Game directory not found: {path}')
    for folder in ('local', 'localHM'):
        require(checked_path(path, folder).is_dir(), f'Missing {folder} in {path}')
    return path


def split_table(data):
    require(data.startswith(b'\xff\xfe'), 'Expected UTF-16LE with BOM')
    text = data[2:].decode('utf-16-le', errors='strict')
    result = []
    for match in re.finditer(r'([^\r\n]*)(\r\n|\r|\n|$)', text):
        value, ending = match.groups()
        if match.start() == len(text) and not value and not ending:
            continue
        result.append((value, ending))
    return result


def join_table(lines):
    return b'\xff\xfe' + ''.join(value + ending for value, ending in lines).encode('utf-16-le')


PROTECTED_TEXT_PATTERN = (r'\[[^\[\]]+\]|https?://[^\s)]+|'
                          r'(?<![\w@])(?:[A-Za-z0-9-]+\.)+(?:com|info|io|net|org)(?:/[^\s)]*)?|'
                          r'(?<![A-Za-z0-9_])\d+(?::\d+)?(?:am|pm)?(?![A-Za-z0-9_])')


def protected_values(text):
    # These are visible input prompts, URLs and numeric values, not runtime branches.
    return [match.group() for match in re.finditer(PROTECTED_TEXT_PATTERN, text)
            if not _word_internal_digit(text, match)]


def _word_internal_digit(text, match):
    # CJK and other unspaced scripts may put quantities next to prose. Keep those
    # quantities, while excluding Latin/Greek/Cyrillic letter substitutions such
    # as the authored Russian ЖИЗН3ННЫЙ initial label.
    if not match.group()[0].isdigit() or match.start() == 0 or match.end() == len(text):
        return False
    def alphabet(char):
        if not char.isalpha(): return None
        name = unicodedata.name(char, '')
        return next((script for script in ('LATIN', 'GREEK', 'CYRILLIC') if script in name), None)
    before, after = alphabet(text[match.start()-1]), alphabet(text[match.end()])
    return before is not None and before == after


def protected_display_values(text):
    # English display ordinals contain a translatable suffix: 6th -> 6-й.
    # Compare the numeric value as well as all existing controls/URLs/numbers.
    pattern = PROTECTED_TEXT_PATTERN + r'|(?<![A-Za-z0-9_])(?P<ordinal>\d+)(?:st|nd|rd|th)(?![A-Za-z0-9_])'
    # Consume complete URLs and bracket prompts before considering ordinal suffixes.
    # Otherwise normalizing /6th inside a URL could hide a changed protected link.
    return [match.group('ordinal') or match.group() for match in re.finditer(pattern, text)
            if not _word_internal_digit(text, match)]


def record_role(text):
    if not text.strip() or text.strip() == '-':
        return 'preserve-exactly'
    if re.fullmatch(r'https?://\S+', text):
        return 'preserve-exactly'
    return 'visible-text'


def inspect_source(root, baseline=BASELINE):
    root = game_root(root)
    baseline = read_json(baseline)
    expected = baseline['files']
    actual = {str(p.relative_to(root).as_posix()) for folder in ('local', 'localHM')
              for p in checked_path(root, folder).iterdir() if p.suffix == '.json'}
    require(actual == set(expected), 'Source file set differs from the supported build')
    result = {'schemaVersion': 1, 'game': 'helltaker', 'steamBuildId': '6791993',
              'sourceLocale': 'en', 'files': {}, 'records': {}}
    for name in sorted(expected):
        relative_path(name)
        raw = checked_path(root, name).read_bytes()
        require(sha(raw) == expected[name], f'Original source mismatch: {name}')
        lines = split_table(raw)
        require(join_table(lines) == raw, f'Round-trip mismatch: {name}')
        result['files'][name] = {'sha256': sha(raw), 'rawBase64': base64.b64encode(raw).decode(),
                                 'lineCount': len(lines)}
        for number, (text, ending) in enumerate(lines, 1):
            key = f'{name}:L{number:04d}'
            result['records'][key] = {'path': name, 'line': number, 'text': text,
                                     'ending': ending, 'role': record_role(text),
                                     'protected': protected_values(text),
                                     'sourceSha256': sha(text.encode('utf-8'))}
    result['fingerprint'] = fingerprint(result)
    return result


def validate_source(source):
    require(isinstance(source, dict) and source.get('schemaVersion') == 1,
            'Unsupported source schema')
    require(source.get('game') == 'helltaker' and source.get('sourceLocale') == 'en'
            and source.get('steamBuildId') == '6791993', 'Unsupported source identity')
    body = {k: v for k, v in source.items() if k != 'fingerprint'}
    require(source.get('fingerprint') == fingerprint(body), 'Source fingerprint mismatch')
    expected = read_json(BASELINE)['files']
    require(set(source['files']) == set(expected), 'Unexpected source file set')
    reconstructed = {}
    for name, entry in source['files'].items():
        relative_path(name)
        raw = base64.b64decode(entry['rawBase64'], validate=True)
        require(sha(raw) == entry['sha256'] == expected[name], f'Source hash mismatch: {name}')
        lines = split_table(raw)
        require(len(lines) == entry['lineCount'], 'Source line count mismatch')
        for number, (text, ending) in enumerate(lines, 1):
            key = f'{name}:L{number:04d}'
            reconstructed[key] = {'path': name, 'line': number, 'text': text, 'ending': ending,
                                  'role': record_role(text), 'protected': protected_values(text),
                                  'sourceSha256': sha(text.encode('utf-8'))}
    require(source['records'] == reconstructed, 'Source records do not match original bytes')
    return source


def template(source, locale):
    validate_source(source)
    require(locale in LOCALES and locale != 'en', 'Choose a declared non-source locale')
    return {'schemaVersion': 1, 'locale': locale, 'sourceFingerprint': source['fingerprint'],
            'status': 'template-not-translated',
            'translations': {key: {'sourceSha256': r['sourceSha256'], 'text': r['text']}
                             for key, r in source['records'].items() if r['role'] == 'visible-text'}}


def validate_text(record, value):
    require(isinstance(value, str), 'Translated text must be a string')
    require(not any(c in value for c in ('\r', '\n', '\x00')), 'Newlines/NUL would change runtime rows')
    require(not re.search(r'[\u202a-\u202e\u2066-\u2069]', value),
            'Author logical Unicode, not preordered bidi control sequences')
    require(bool(value.strip()), 'A visible source line cannot become empty')
    value.encode('utf-16-le', errors='strict')
    source = record['text']
    require(protected_display_values(value) == protected_display_values(source),
            'Controls, URLs or numbers changed')
    roman = re.match(r'^(?:Chapter )?([IVX]+)(?:\.\s| -)', source)
    if roman:
        literal = roman.group(1)
        pattern = r'(?<![A-Za-z0-9_])' + re.escape(literal) + r'(?![A-Za-z0-9_])'
        require(len(re.findall(pattern, value)) == len(re.findall(pattern, source)),
                'Chapter/phase Roman numeral changed')
    if source.startswith('•') or source.endswith('•'):
        prefix = re.match(r'^•\s*', source)
        suffix = re.search(r'\s*•$', source)
        require(prefix and suffix and value.startswith(prefix.group()) and value.endswith(suffix.group()),
                'Speaker-header framing must be preserved')
    if source.startswith('*') and source.endswith('*'):
        require(value.startswith('*') and value.endswith('*'), 'Choice framing must be preserved')
    require(re.findall(r'</?[A-Za-z][^>]*>', source) == re.findall(r'</?[A-Za-z][^>]*>', value),
            'Unreviewed rich-text markup change')
    # Credit names/work titles are attribution, not translated runtime identities.
    for credit in ('Łukasz Piskorz', 'Patryk Karwat', 'Mittsies', 'Apropos', 'Vitality',
                   'Epitomize', 'Luminescent', 'Alchemy', 'Titanium'):
        require(source.count(credit) == value.count(credit), f'Credit attribution changed: {credit}')


def build_pack(source, locale, output, authored=None, kind='translation'):
    validate_source(source)
    require(locale in LOCALES, 'Unknown locale; no fallback is selected')
    require(kind in ('identity', 'probe', 'draft', 'translation'), 'Unknown pack kind')
    require(kind != 'identity' or locale == 'en', 'Identity pack is English only')
    authored = authored or {}
    require(isinstance(authored, dict), 'Authoring input must be a JSON object')
    translations = authored.get('translations', {})
    require(isinstance(translations, dict), 'Translations must be keyed by stable ID')
    visible = {key for key, r in source['records'].items() if r['role'] == 'visible-text'}
    if kind != 'identity':
        require(authored.get('locale') == locale, 'Explicit locale does not match authoring input')
        require(authored.get('sourceFingerprint') == source['fingerprint'], 'Stale translation source')
        require(set(translations) <= visible, 'Unknown/protected translation ID')
    if kind in ('draft', 'translation'):
        require(set(translations) == visible, 'Translation must cover every visible source ID')
        if kind == 'translation':
            require(authored.get('status') == 'editor-reviewed', 'A template/draft is not a reviewed translation')
        else:
            require(authored.get('status') in ('draft', 'author-reviewed'), 'Expected a declared draft')
    elif kind == 'identity':
        require(not translations, 'Identity pack cannot contain translated values')
    result = {'schemaVersion': 1, 'game': 'helltaker', 'steamBuildId': '6791993', 'locale': locale,
              'kind': kind, 'sourceFingerprint': source['fingerprint'], 'files': {},
              'rendering': 'unverified in the real game; logical Unicode is not shaping proof'}
    payload = {}
    for name, file in source['files'].items():
        rows = []
        for number, (old, ending) in enumerate(split_table(base64.b64decode(file['rawBase64'])), 1):
            key = f'{name}:L{number:04d}'
            value = old
            if key in translations:
                row = translations[key]
                require(isinstance(row, dict), f'Invalid translation record: {key}')
                require(row.get('sourceSha256') == source['records'][key]['sourceSha256'], f'Stale row: {key}')
                value = row['text']
                validate_text(source['records'][key], value)
                if kind in ('draft', 'translation') and value == old:
                    require(bool(row.get('unchangedReason', '').strip()), f'Explain unchanged visible text: {key}')
            rows.append((value, ending))
        raw = join_table(rows)
        require(len(split_table(raw)) == file['lineCount'], 'Built row count changed')
        payload[name] = raw
        result['files'][name] = {'sourceSha256': file['sha256'], 'sha256': sha(raw),
                                 'lineCount': file['lineCount']}
    result['fingerprint'] = fingerprint(result)
    output = Path(output).absolute()
    require(not output.exists(), 'Output already exists; use a new build directory')
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.helltaker-pack-', dir=str(output.parent)))
    try:
        for name, raw in payload.items():
            atomic_write(staging / 'files' / name, raw)
        atomic_write(staging / 'pack.json', json_bytes(result))
        verify_pack(staging)
        os.replace(staging, output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return result


def verify_pack_payload(info, payload):
    """Validate the same table contract for directory and composed payloads."""
    require(isinstance(info, dict), 'Pack manifest must be an object')
    require(info.get('schemaVersion') == 1 and info.get('game') == 'helltaker', 'Wrong pack schema/game')
    require(info.get('locale') in LOCALES, 'Unknown pack locale')
    require(info.get('kind') in ('identity', 'probe', 'draft', 'translation'), 'Unknown pack kind')
    require(info.get('fingerprint') == fingerprint({k: v for k, v in info.items() if k != 'fingerprint'}),
            'Pack manifest fingerprint mismatch')
    expected = read_json(BASELINE)['files']
    source = validate_source(read_json(SOURCE))
    require(info.get('steamBuildId') == source['steamBuildId'], 'Pack build identity mismatch')
    require(info.get('sourceFingerprint') == source['fingerprint'], 'Pack source fingerprint mismatch')
    require(info['kind'] != 'identity' or info['locale'] == 'en', 'Invalid identity locale')
    require(set(info['files']) == set(expected), 'Pack file set mismatch')
    require(set(payload) == set(expected), 'Payload has missing/extra files')
    for name, row in info['files'].items():
        relative_path(name)
        raw = payload[name]
        require(row['sourceSha256'] == expected[name], f'Wrong supported source: {name}')
        require(sha(raw) == row['sha256'], f'Pack payload changed: {name}')
        lines = split_table(raw)
        require(len(lines) == row['lineCount'] == source['files'][name]['lineCount'], 'Pack line count mismatch')
        for number, (value, ending) in enumerate(lines, 1):
            record = source['records'][f'{name}:L{number:04d}']
            require(ending == record['ending'], 'Original line endings changed')
            if record['role'] == 'preserve-exactly' or info['kind'] == 'identity':
                require(value == record['text'], 'Protected or identity line changed')
            else:
                validate_text(record, value)
    return info


def verify_pack(pack):
    pack = Path(pack).absolute()
    require(not pack.is_symlink(), 'Pack directory must not be a symlink')
    info = read_json(checked_path(pack, 'pack.json'))
    actual = {str(p.relative_to(pack / 'files').as_posix()) for p in (pack / 'files').rglob('*') if p.is_file()}
    expected = set(read_json(BASELINE)['files'])
    require(actual == expected, 'Payload has missing/extra files')
    payload = {name: checked_path(pack, 'files/' + name).read_bytes() for name in sorted(actual)}
    return verify_pack_payload(info, payload)


@contextlib.contextmanager
def lock(root):
    directory = checked_path(root, STATE_DIR)
    directory.mkdir(mode=0o700, exist_ok=True)
    file = checked_path(directory, 'lock')
    with file.open('a+b') as stream:
        stream.seek(0, 2)
        if stream.tell() == 0:
            stream.write(b'0')
            stream.flush()
        stream.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (OSError, BlockingIOError) as error:
            raise LocalizationError('Another localization operation holds the lock') from error
        try:
            yield directory
        finally:
            if os.name == 'nt':
                import msvcrt
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def current_hashes(root):
    expected = read_json(BASELINE)['files']
    actual = {str(p.relative_to(root).as_posix()) for folder in ('local', 'localHM')
              for p in checked_path(root, folder).iterdir() if p.suffix == '.json'}
    require(actual == set(expected), 'Game table file set changed')
    return {name: sha(checked_path(root, name).read_bytes()) for name in expected}


def load_state(directory):
    file = checked_path(directory, 'state.json')
    if not file.exists():
        return None
    state = read_json(file)
    expected = read_json(BASELINE)['files']
    require(state.get('schemaVersion') == 1 and state.get('originalHashes') == expected, 'Invalid backup state')
    require(set(state['activeHashes']) == set(expected), 'Invalid active file state')
    require(state.get('locale') in LOCALES, 'Invalid active locale')
    require(all(re.fullmatch(r'[a-f0-9]{64}', v) for v in state['activeHashes'].values()), 'Invalid active hashes')
    if state.get('pending'):
        pending = state['pending']
        require(isinstance(pending, dict) and set(pending['afterHashes']) == set(expected), 'Invalid journal')
        require(pending.get('locale') in LOCALES, 'Invalid journal locale')
    for name, digest in expected.items():
        require(sha(checked_path(directory, 'original/' + name).read_bytes()) == digest,
                f'Original backup changed: {name}')
    return state


def initialize(root, directory):
    expected = read_json(BASELINE)['files']
    require(current_hashes(root) == expected, 'Game is modified or unsupported; originals will not be overwritten')
    for name in expected:
        backup = checked_path(directory, 'original/' + name)
        if backup.exists():
            require(sha(backup.read_bytes()) == expected[name], f'Orphaned backup changed: {name}')
        else:
            atomic_write(backup, checked_path(root, name).read_bytes())
    state = {'schemaVersion': 1, 'originalHashes': expected, 'activeHashes': expected, 'locale': 'en'}
    atomic_write(checked_path(directory, 'state.json'), json_bytes(state))
    return state


def recover_locked(root, directory, state):
    pending = state.get('pending')
    require(pending, 'No interrupted transaction')
    require(re.fullmatch(r'[a-f0-9]{32}', pending['id']), 'Invalid transaction ID')
    transaction = checked_path(directory, 'transactions/' + pending['id'])
    live = current_hashes(root)
    for name, digest in state['activeHashes'].items():
        require(live[name] in (digest, pending['afterHashes'][name]), f'External change prevents recovery: {name}')
        require(sha(checked_path(transaction, 'before/' + name).read_bytes()) == digest,
                f'Transaction backup changed: {name}')
    for name in state['activeHashes']:
        atomic_write(checked_path(root, name), checked_path(transaction, 'before/' + name).read_bytes())
    require(current_hashes(root) == state['activeHashes'], 'Recovery verification failed')
    state = {k: v for k, v in state.items() if k != 'pending'}
    atomic_write(checked_path(directory, 'state.json'), json_bytes(state))
    return state


def transact(root, directory, state, payload, locale, pack_fingerprint=None):
    require(not state.get('pending'), 'Interrupted transaction: run recover first')
    require(current_hashes(root) == state['activeHashes'], 'Files changed outside this adapter; refusing overwrite')
    require(set(payload) == set(state['activeHashes']), 'Incomplete transaction')
    after = {name: sha(raw) for name, raw in payload.items()}
    if after == state['activeHashes'] and locale == state['locale']:
        return {'status': 'current', 'locale': locale, 'files': len(payload)}
    identifier = uuid.uuid4().hex
    transaction = checked_path(directory, 'transactions/' + identifier)
    for name in payload:
        atomic_write(checked_path(transaction, 'before/' + name), checked_path(root, name).read_bytes())
    pending = {**state, 'pending': {'id': identifier, 'afterHashes': after, 'locale': locale}}
    atomic_write(checked_path(directory, 'state.json'), json_bytes(pending))
    try:
        for name, raw in payload.items():
            require(sha(checked_path(root, name).read_bytes()) == state['activeHashes'][name],
                    f'Concurrent change detected: {name}')
            atomic_write(checked_path(root, name), raw)
        require(current_hashes(root) == after, 'Post-write verification failed')
        final = {**state, 'activeHashes': after, 'locale': locale, 'packFingerprint': pack_fingerprint}
        atomic_write(checked_path(directory, 'state.json'), json_bytes(final))
    except Exception:
        recover_locked(root, directory, pending)
        raise
    return {'status': 'applied', 'locale': locale, 'files': len(payload)}


def install(root, pack, allow_probe=False):
    root = game_root(root)
    info = verify_pack(pack)
    require(info['kind'] != 'draft', 'Draft is review-only; editorial/resource gates are pending')
    require(info['kind'] != 'probe' or allow_probe, 'Probe pack requires explicit allow_probe for lab use')
    payload = {name: checked_path(Path(pack), 'files/' + name).read_bytes() for name in info['files']}
    with lock(root) as directory:
        state = load_state(directory) or initialize(root, directory)
        return transact(root, directory, state, payload, info['locale'], info['fingerprint'])


def restore(root):
    root = game_root(root)
    with lock(root) as directory:
        state = load_state(directory)
        require(state is not None, 'No original backup exists')
        payload = {name: checked_path(directory, 'original/' + name).read_bytes() for name in state['originalHashes']}
        return transact(root, directory, state, payload, 'en')


def recover(root):
    root = game_root(root)
    with lock(root) as directory:
        state = load_state(directory)
        if state is None:
            return initialize(root, directory)
        return recover_locked(root, directory, state)


def status(root):
    root = game_root(root)
    directory = checked_path(root, STATE_DIR)
    if not directory.exists():
        pristine = current_hashes(root) == read_json(BASELINE)['files']
        return {'status': 'original' if pristine else 'modified-or-unsupported', 'locale': 'en' if pristine else None}
    with lock(root) as directory:
        state = load_state(directory)
        if state is None:
            return {'status': 'initialization-incomplete', 'locale': None}
        live = current_hashes(root)
        return {'status': 'recovery-required' if state.get('pending') else
                'current' if live == state['activeHashes'] else 'external-change',
                'locale': state['locale'], 'files': len(live)}
