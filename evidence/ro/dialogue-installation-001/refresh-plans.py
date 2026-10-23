from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('fr','011'),('es','009'),('es-419','009'),('de','008'),('it','006'),('pt-BR','005'),('nl','004'),('pl','003'),('cs','002')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan((Path(f'translations/{locale}/dialogue-translation.json')).resolve());assert not r['overflow'];core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True)
