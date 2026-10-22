"""Build synthetic Unicode probes. None of these samples is a game translation."""
import hashlib
import json
from pathlib import Path

from helltaker_localization import core as c

samples = {
    'en': 'English Aa Zz café Ω', 'zh': '简体中文 汉字 龍 汉', 'ru': 'Русский Ёё Йй Жж',
    'es': 'Español áéíóú ñ ¿¡', 'es-419': 'Español latinoamericano áéíóú ñ ¿¡',
    'pt-BR': 'Português ãõ ç Áé', 'ja': '日本語 ひらがな カタカナ 漢字',
    'de': 'Deutsch ÄÖÜ äöü ß', 'ko': '한국어 한글 가각 가나다',
    'fr': 'Français éèêë àù ç œ', 'tr': 'Türkçe İı Şş Ğğ Çç',
    'pl': 'Polski Ąą Ćć Ęę Łł Ńń Óó Śś Źź Żż',
    'zh-TW': '繁體中文 龍 臺灣 漢字', 'it': 'Italiano àèéìòù',
    'th': 'ไทย ก ก้ เก เก้า น้ำ', 'vi': 'Tiếng Việt Ắ ấ ệ ộ a\u0306\u0301',
    'id': 'Indonesia Aa Zz', 'uk': 'Українська Ґґ Єє Іі Її',
    'ar': 'العربية لا لَا عَرَبِيّ', 'cs': 'Čeština čďěňřšťůž',
    'hu': 'Magyar áéíóöőúüű', 'nl': 'Nederlands ëéï ĳ',
    'fa': 'فارسی می\u200cروم پ چ ژ گ', 'ro': 'Română ăâîșț',
    'hi': 'हिन्दी कि क्त क्ष ज्ञ प्र', 'fil': 'Filipino Ññ ng',
    'el': 'Ελληνικά άέήίόύώ ΐΰ', 'bg': 'Български Ѝѝ Щщ Ъъ',
    'sr': 'Српски Ђђ Ћћ Љљ Њњ Џџ', 'sw': 'Kiswahili Aa Zz',
    'he': 'עברית שָׁלוֹם אבג',
}
assert set(samples) == set(c.LOCALES)
source = c.validate_source(c.read_json(c.SOURCE))
destination = c.PROJECT/'build/script-probes'
requirement_groups = {
    'ru': 'cyrillic', 'uk': 'cyrillic', 'bg': 'cyrillic', 'sr': 'cyrillic',
    'zh': 'cjk', 'zh-TW': 'cjk', 'ja': 'cjk', 'ko': 'hangul',
    'ar': 'arabic-joining-and-bidi', 'fa': 'persian-joining-and-bidi',
    'he': 'hebrew-bidi-and-marks', 'hi': 'devanagari-shaping', 'th': 'thai-marks-and-breaking',
    'vi': 'vietnamese-combining-marks',
}
matrix = []
for locale in c.LOCALES:
    key = 'local/10_pm.json:L0012'
    text = samples[locale] + ' Helltaker 5:15pm'
    authored = {'locale': locale, 'sourceFingerprint': source['fingerprint'],
                'translations': {key: {'sourceSha256': source['records'][key]['sourceSha256'], 'text': text},
                                  'local/m.json:L0014': {'sourceSha256': source['records']['local/m.json:L0014']['sourceSha256'],
                                                        'text': samples[locale]}}}
    pack = destination/locale
    result = c.build_pack(source, locale, pack, authored, 'probe')
    c.verify_pack(pack)
    matrix.append({'locale': locale, 'requirements': requirement_groups.get(locale, 'latin-and-diacritics'),
                   'sourceFingerprint': source['fingerprint'], 'packFingerprint': result['fingerprint'],
                   'sampleIds': list(authored['translations']), 'sample': text,
                   'textSurface': 'legacy UnityEngine.UI.Text; one menu label and one dialogue line',
                   'staticEncodingAndReadback': 'passed', 'fontGlyphCoverage': 'not-run',
                   'shapingBidiLayout': 'not-run', 'runtimeAndProgression': 'not-run',
                   'feasibility': 'unverified',
                   'nextAction': 'Test this exact probe on the actual game renderer, including wrapping and progression; inspect its font assets.'})
out = c.PROJECT/'evidence/feasibility-matrix.json'
out.write_bytes(c.json_bytes({'schemaVersion': 1, 'game': 'helltaker', 'steamBuildId': '6791993',
                              'assemblySha256': c.ASSEMBLY_SHA256, 'sourceFingerprint': source['fingerprint'],
                              'boundary': 'Synthetic serialization/build probes only; no real game was launched.',
                              'locales': matrix}))
print(f'{len(matrix)} synthetic probe packs built and read back; runtime/rendering remains unverified.')
