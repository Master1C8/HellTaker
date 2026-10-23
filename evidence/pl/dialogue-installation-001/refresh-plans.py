from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('fr','009'),('es','007'),('es-419','007'),('de','006'),('it','004'),('pt-BR','003'),('nl','002')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan((Path(f'translations/{locale}/dialogue-translation.json')).resolve());assert not r['overflow'];core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True)
