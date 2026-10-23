from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/hu');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Inkább az elejéről kezdenéd?
Vagy térjek rá a történet későbbi részeire?
Úgy kezdődik, mint a legtöbb mese.
A főhős egy nap egy álommal ébred.
Ám ez lázas rémálom.
Teste és elméje többé nem a sajátja.''')
put('hm_1',4,'''Még egy felébredt! Ráadásul milyen jóképű példány.
Te tetted ezt velem? Azonnal magyarázd meg!
Az ember és a démon tökéletes ötvözetét próbálom létrehozni.
Vessük alá azt az ínycsiklandó testet a következő próbának, jó?
Indítsd a 2. fázist, Lucy.
Ahogy kívánja, Loremaster.''')
put('hm_2',4,'''A következő próba halálozási aránya elég brutális. De ne aggódj, nagy reményeket fűzök hozzád.
Elég ebből! Engedj szabadon, vagy megmutatom, milyen az IGAZI szenvedés!
Az adatok szerint a 66-os alany vagy, a 6. kísérleti sorozatból. Ez nagyon ígéretes.
Három hatos. Igen. Az ilyen számokban erő rejlik. Ha valaki átmehet a vizsgámon, az te vagy.
Szólhatok, Loremaster?
Igen, Lucy? Mi az?
A 66-os alany tegnap meghalt. Ez a 67-es alany.
Hát köszönöm, hogy romba döntötted a reményeimet.''')
put('hm_3',4,'''Még élsz, Nem-66-os alany?
Megyek érted, és ha azt hiszed, megállítanak a játékszereid, nagyon tévedsz!
Persze, ahogy gondolod. Mivel csillagászati mértékben csekély a túlélési esélyed, akár egy titkot is elárulhatok...
Tudod, én nem vagyok igazi démon. Valójában angyal vagyok.
A kutatásomhoz démonnak kellett álcáznom magam, és feljutnom a pokoli ranglétra tetejére.
Meglepődnél, milyen könnyű volt végül átvenni a hatalmat a Pokol felett.
Alábecsülték a kíváncsiságomat. Ugye, Lucy?
...''')
put('hm_4',3,'''Igaz, számtalan szörnyűséget követtem el. De mindet a tudomány nevében.
Hogy minden bűnt elemezhessünk, dokumentálhassunk és archiválhassunk... Talán egy nap meg is gyógyíthassunk...
Ez különbözteti meg az angyalokat a démonoktól. A tetteik mögött rejlő indíték.
Csak beszélj magadban, te szörnyeteg. Hamarosan a torkod köré fonódik a kezem.
Nem hiszed el, hogy angyal vagyok, ugye?
Megmutatnám a glóriámat... Ha tudnám, hová tettem.
Várjunk csak... Nem úgy volt, hogy-
Nem, nem, nem! Az lehetetlen. Biztos a másik köpenyemben hagytam.
A következő teszt különösen szadista. Jó szórakozást.''')
put('hm_5',4,'''Hát vigyen el az ördög! Egész jó vagy ahhoz képest, hogy nem 66 a számod. Eddig csillagos ötös.
Ugye tudod, hogy bármikor átugorhatom a rejtvényeket a menüből?
Szinte újra fiatalnak érzem magam. Naiv angyaldiák, aki dolgozatot ír a Modern Bűnről.
Persze azóta már a feljegyzett történelem minden bűnét alaposan kikutattam. Tízszer is.
Mégis a legártatlanabb célzástól is úgy izzad, mint egy kanos kamasz.
Lucy, kérlek. Megmondtam, hogy kérj engedélyt, mielőtt kigúnyolsz.''')
put('hm_6',3,'''Te jó ég, ezt nem hiszem el. Tényleg eljutottál az utolsó fázisig. Más alany még nem jutott ilyen messzire.
Van almás piténk. Szereted az almás pitét? Álld ki ezt az utolsó próbát, és minden almás pite a tiéd!
Más jutalmat szeretnél? Csak mondd meg, és megkapod!
Elveszek tőled mindent, ami kedves neked. Azt hiszem, az önelégült kis démoncselédeddel kezdem.
Ó! Látom, tudod, mi a jó az életben!
Tanúsíthatom, hogy Lucy a létező legjobb.
Okos, szorgalmas, és hetente csak kétszer próbál meggyilkolni.
A palacsintáiról pedig órákig tudnék áradozni.
De attól tartok, őt nem kaphatod meg. A legjobb lányomat sosem adnám oda.''')
put('hm_7',5,'''Átmentél.
Végre sikerült.
Sikeresen vétkeztünk maga a teremtés ellen.
Fantasztikus. Most térj rá arra a részre, ahol átadod az almás pitéket, jó?
Az almás piték, amiket ígértem? Kicsit túllelkesedtünk, és már megettük őket.
És amikor azt mondom, "mi", Lucyt értem alatta.
...
Meg kell várnod, amíg a vezető almáspite-kutatónk újabbakat készít.
Kész az almás pite!
Emlegetett szamár. Justice ajándék, amely folyton újabb ajándékokat ad.
Szebben nem is mondhattam volna.
Jaj, ugyan már, lányok.
Remélem, megfulladtok tőlük, ti őrült boszorkányok!
Itt az almás pitéd. Megérdemelted.
Lucy, légy szíves, hozz nekünk kávét is.
67-es alany, te vagy egy új démonfaj első egészséges és stabil példánya.
El sem tudod képzelni, mennyit tanulhatunk tőled.
És én MINDENT tudni akarok.''')
put('hm_8',4,'''Tessék.
Most már igazi jóképű démonnak nézel ki.
Szórakoztat a megaláztatásom, te nyomorult ördögfajzat?
Ugyan már. Jól áll. Komolyan.
Nem mintha sok választásod lenne, mit viselsz. Most már a kis "angyalunk" tulajdona vagy.
Ahogy az egész Pokol is. Rohadt nagy szégyen.
Egy nap visszaszerzem a koronámat. Ezt jól jegyezd meg.
De vajon... ha eljön az idő, mellém állsz, vagy mellé?
...
Engem jól ismer. De téged nem.
Kiszámíthatatlan lehetsz, és így hasznos is.
Gondold át, amit mondtam, jó?
Egy férfira emlékeztetsz, akit régen ismertem.
Vajon mi lehet vele mostanában?''')
t=compile_wording(source,w,'hu',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
