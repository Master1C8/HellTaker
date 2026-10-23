from pathlib import Path
from tools.plan_original_font_dialogue import plan
from helltaker_localization import core
for locale,version in [('hu','001'),('ro','002'),('fr','012'),('es','010'),('es-419','010'),('de','009'),('it','007'),('pt-BR','006'),('nl','005'),('pl','004'),('cs','003')]:
 out=Path(f'build/{locale}-dialogue-layout-{version}.json');assert not out.exists()
 r=plan(Path(f'translations/{locale}/dialogue-translation.json').resolve());core.atomic_write(out,core.json_bytes(r));print(locale,r['counts'],flush=True);assert not r['overflow'],r['overflow']
