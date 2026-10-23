from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/hu');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''TÉNYLEG AZT HITTED, CSAK ÚGY ELSÉTÁLHATSZ?
MINDAZOK UTÁN, AMIT TETTÉL?
Láncok metsző hidegét érezted a bőrödön. Aztán tüzet, amely leégette a húst a csontjaidról.
Mintha ezerszer haltál volna meg. De amikor a lángok elültek... valahogy még mindig éltél.
MÉG CSAK MOST TALÁLTAM RÁD, BETOLAKODÓ!
ÚGYHOGY NE HALJ MEG NEKEM ILYEN HAMAR.
SOK IDŐT FOGUNK EGYÜTT TÖLTENI, TE MEG ÉN.
IZZÍTSÁTOK BE A BŰNGÉPEZETET! SZENVEDÉST KELL OKOZNUNK!''')
put('9_1',5,'''HOGY TETSZIK A BŰNGÉPEZET, BETOLAKODÓ?
ADD FEL, ÉS HAGYD, HOGY FELEMÉSSZEN!
Ne, várj! Ne add fel! Ki kell juttatnod minket innen!
És én még mindig várom a kávémat.
MONDJATOK LE A REMÉNYRŐL! A SORSA MEGPECSÉTELŐDÖTT!
Judgement, drágám. Ez a férfi talán nem tudja, de hozzám tartozik. Megtennéd, hogy nem rongálod meg?
CSENDET! MOST KEZDŐDIK AZ IGAZI MUNKA!''')
put('9_2',5,'''A TÉGED BÉKLYÓZÓ LÁNCOK ABBÓL VANNAK, AMI IDEHOZOTT.
AZ EGÓDBÓL. A KAPZSISÁGODBÓL. A KÉJVÁGYADBÓL. ÖNMAGAD KÍNZÓJA VAGY.
Elég! Főügyész, megparancsolom, hogy azonnal hagyd abba!
SEMMILYEN HATALOM NEM ÁLL A BÜNTETÉS FELETT!
Csak így tovább, Judgement! Nagyon belejöttél!
Igen, kérlek, folytasd. Ez eddig csillagos ötös.
Elvileg én vagyok a Pokol rohadt Királynője! Miért nem hallgat rám soha senki?''')
put('9_3',5,'''TÉNYLEG AZT HISZED, KISZABADULHATSZ EZEKBŐL A BILINCSEKBŐL?
TUDNOD KELL... A REMÉNY CSALÓDÁSHOZ VEZET, A CSALÓDÁS PEDIG KÉTSÉGBEESÉSHEZ.
A KÉTSÉGBEESÉS LÁNCAI A LEGGYÖNYÖRTELIBBEK.
Biztos el vagy átkozva, Malinka. Épp találtál egy másik kockát, és máris vége van.
Amilyen szerencsém van, úgyis a Nekropolisszal játszott.
Mégiscsak meg kellett volna tartanom magamnak...
IGEN! BÁND MEG MINDEN TETTEDET!
Imádom, ahogy megcsináltad a hajad.
Ez a szerelés gyilkos! Tízből tíz!
HAZUGSÁÁÁÁÁG! EZ NEM MENT MEG A SORSODTÓL!
Tudom. Ezért lehetek őszinte.
A karmok is nagyon tetszenek!
TÉNYLEG? AKKOR KÖSZÖNÖM! AZT HISZEM?
ÉS MOST VISSZA A SZENVEDÉSHEZ!''')
put('9_4',2,'''UTOLSÓ SZAVAK, MIELŐTT KEZDŐDIK AZ IGAZI FÁJDALOM?
Csak azt bánom, hogy nem kerestelek meg hamarabb.
Ha te büntetsz meg, minden bűn megéri.
ELÉG AZ OLCSÓ HÍZELGÉSBŐL! MEGNEHEZÍTED A MUNKÁMAT!
De a fenébe is, gyönyörű szemed van.
Mondtam már, mennyire imádom a hajad?
Figyelj. Nem igazán akarom ezt. De a paktum megköttetett. A kárhozatodat már semmi sem akadályozhatja meg.
Viszont... elhalaszthatnám a kínzásodat pár évvel, ha elmész, és soha többé nem háborgatod a Poklot.
A sorsunk összefonódott. Én megöllek, te pedig szenvedni fogsz. De nem kell ma megtörténnie...
ÚGYHOGY ÖRÜLJ A SZERENCSÉDNEK, ÉS TŰNJ EL A SZEMEM ELŐL!
...
... ...
... ... ...
AZT MONDTAM, SZABADON ELMEHETSZ! TAKARODJ!
MI? MEG AKARSZ HÍVNI A HÁREMEDBE? NE LÉGY NEVETSÉGES!
Egy fedél alatt élnél a fájdalom halhatatlan megtestesülésével, aki vérrel esküdött arra, hogy halálra kínoz?
Másképp nem is akarnám.
Hidd el, vannak már rosszabbak is a hárememben.
Várj. Ezt komolyan gondolod?
Ha már ennyire eltértünk az előírt rituálétól, akár meg is próbálhatom.''')
put('9h',3,'''Ha nem megy, ugord át a szünetmenüből. Nem akarok itt ülni egész nap.
Nézd ezt a felfordulást. Úgy látszik, jó ideje senki sem használta a Pokol kapuját...
Vajon te hogy jutottál ide egyáltalán?
Úgy tűnik, csodákra képes. Hiszen valahogy téged is kicsalt az irodádból.
Igaz. Ő az első, aki nem fogadta el, hogy rabszolga legyen.
Egy pillanatra azt reméltem, hogy majd TÉGED hív rabszolgának.
Justice... Ne adj az embereknek olyan ötleteket, amik miatt megölik őket.
Ugyan már. Biztos élveznél egy kis cselédes szerepjátékot.''')
t=compile_wording(source,w,'hu',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
