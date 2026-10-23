from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('fr','008'),('es','006'),('es-419','006'),('de','005'),('it','003'),('pt-BR','002')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan((Path(f'translations/{locale}/dialogue-translation.json')).resolve());assert not r['overflow'];core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True)
