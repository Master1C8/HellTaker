from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('fr','010'),('es','008'),('es-419','008'),('de','007'),('it','005'),('pt-BR','004'),('nl','003'),('pl','002')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan((Path(f'translations/{locale}/dialogue-translation.json')).resolve());assert not r['overflow'];core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True)
