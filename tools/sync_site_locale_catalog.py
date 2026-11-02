"""Export the unchanged shared site catalog, never define game-specific languages."""
import hashlib
import json
import re
from pathlib import Path

source = Path('/Users/antonkrutov/Desktop/SiteForMods/lib/language-data/site-locales.ts')
text = source.read_text()
codes = re.findall(r'"([a-zA-Z0-9-]+)"', text.split('SITE_LOCALE_CODES = [', 1)[1].split(']', 1)[0])
native = text.split('SITE_LOCALE_NATIVE_NAMES:', 1)[1].split('= {', 1)[1].split('};', 1)[0]
names = dict((a or b, value) for a, b, value in re.findall(r'^\s*(?:"([^"]+)"|([\w-]+)):\s*"([^"]+)"', native, re.M))
assert set(names) == set(codes) and len(codes) == 31
target = Path(__file__).resolve().parents[1]/'shared/site-locales.json'
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps({'provenance': {'canonicalSource': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                                           'type': 'unchanged derived snapshot of the shared site catalog'},
                              'locales': [{'code': c, 'nativeName': names[c]} for c in codes]}, ensure_ascii=False, indent=2)+'\n')
print(f'Exported {len(codes)} unchanged shared locale definitions.')
