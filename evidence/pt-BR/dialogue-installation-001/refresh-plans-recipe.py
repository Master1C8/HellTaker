from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('fr','007'),('es','005'),('es-419','005'),('de','004'),('it','002')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan((Path(f'translations/{locale}/dialogue-translation.json')).resolve());assert not r['overflow'];core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True)
