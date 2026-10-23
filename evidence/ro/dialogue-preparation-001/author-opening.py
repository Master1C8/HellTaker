from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/ro');assert not p.exists()
g=Path('data/games/helltaker/locales/ro.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/ro.json')['localeSha256']
w={'locale':'ro','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, Demonița Obosită',
'Azazel, the Curious Angel':'Azazel, Îngerul Curios',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, Demonița Triplă',
'Police':'Poliția',
'Justice, the Awesome Demon':'Justice, Demonița Grozavă',
'Lucifer, the CEO of Hell':'Lucifer, Directoarea Generală a Iadului',
'Malina, the Sour Demon':'Malina, Demonița Morocănoasă',
'Modeus, the Lustful Demon':'Modeus, Demonița Desfrânată',
'Pandemonica, the Sadistic Demon':'Pandemonica, Demonița Sadică',
'Judgement, the High Prosecutor':'Judgement, Marea Procuroare',
'Zdrada, the Bitch Demon':'Zdrada, Demonița Scorpie',
'Beelzebub, The Great Fly':'Beelzebub, Marea Muscă',
'???':'???',
'Ancient Inscription':'Inscripție Străveche',
'Loremaster, the Science Demon':'Loremaster, Demonița Științei',
'Lucifer, the Maid Demon':'Lucifer, Demonița Menajeră',
'Subject 67':'Subiectul 67',
'Justice, the Apple Pie Demon':'Justice, Demonița Plăcintelor cu Mere'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Romanian glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Mă numesc Pandemonica, de la Serviciul pentru Clienți al Iadului.
Cu ce vă pot servi?
Găsim noi ceva de făcut la mine acasă.
Poate te pot servi eu pe TINE?
Credeați că ieșiți viu din Iad? Ce iluzie absurdă.
Ți-a luat fața în mâini și ți-a frânt gâtul cu o delicatețe profesionistă.
Drăguț din partea dumneavoastră. Chiar mi-ar prinde bine o cafea.
Nu sunt eu însămi fără ea.''')
put('1h',2,'''Vrei un sfat, dar n-ai cui să-l ceri.
Încă n-ai găsit nicio demoniță drăguță.
Și oricât de drăguță aș fi eu, nu sunt decât naratoarea.
Du-te și caută fete demne de un harem, ca să le poți sâcâi cu cereri de sfaturi după pofta inimii.''')
put('2',2,'''Tu și cu mine. Acum.
S-a făcut. Fără întrebări.
N-am timp. Adun fete.
Așa spun mereu... și mereu încearcă să fugă.
Va trebui să-ți zdrobesc genunchii, ca să fiu sigură.
A scos un baros. Nu avea să fie o priveliște plăcută.
Un harem de demonițe? Biet nebun... Te vor sfâșia, iar eu TREBUIE să văd asta.''')
put('2h',2,'''Dacă tot călătorim împreună, pot să-mi fac și treaba.
Ați observat câtă voință consumă explorarea Iadului? Aici, dacă rămâneți fără voință, muriți.
Mersul peste țepi consumă de două ori mai multă voință.
Secretul e să petreceți cât mai puțin timp pe țepi.
Vă mulțumim că apelați la Serviciul pentru Clienți al Iadului.
Pe o scară de la 1 la 10, cât de mulțumit sunteți de ajutorul oferit?
Vă mulțumim pentru părere. Suntem aici să vă servim.
Uau... N-am mai primit niciodată un zece...''')
put('3',2,'''Ești om? Un om adevărat? Te rugăm, ia-ne cu tine.
S-a făcut. Fără întrebări.
Devine prea ușor. Am niște întrebări.
Da! În sfârșit! E timpul să corupem lumea muritorilor!
Ne trebuie un om ca să trecem prin poarta Iadului. Dar nu trebuie să rămâi întreg.
Au sărit pe tine ca niște câini turbați. Cu tot cu sunete canine. Au fost atât de drăguțe, încât ai făcut infarct.''')
put('3h',3,'''Un sfat? Simplu. Sari peste toate puzzle-urile, adună toate curvele și să trecem la activități adevărate de harem.
Vă rog s-o iertați pe Modeus. Majoritatea demonilor sunt ca ea. Pofta de păcat ne e în sânge și greu de stăpânit.
Cât despre puzzle... Nu pierdeți prea mult timp șutând sclavii aceia morți-vii și totul ar trebui să fie bine.''')
put('4',2,'''Minunat, alți idioți fără creier... Nu ți-am mai văzut mutra aia hidoasă.
Ce jocuri faci?
Mi-ar plăcea să mă joc cu tine.
Ce deliciu. Te rog, mai insultă-mă.
Adică... jocuri video? Sigur, de ce nu. Dacă n-ai nimic împotriva strategiilor pe ture.
Fantastic. Ce noroc pe mine, încă un pervers masochist.
A făcut o mișcare bruscă, iar din gâtul tău sfâșiat a țâșnit o fântână de sânge.''')
put('4h',3,'''Nu păreți să aveți nevoie de ajutor la acesta.
Sau voiați doar să stăm de vorbă?
Hei, simți mirosul? Portocale, fructe de pădure și... vodcă?
Fără îndoială. Trebuie să fie Malina.
Face pe inabordabila, dar poate îi dai de cap.
Apoi vom sta cu toții împreună și o să fie DISTRACTIV!''')
put('5',2,'''Salut. Am auzit de haremul tău. Mă bag.
Stai. Am impresia că o să regret.
Nu prea mai e harem. Doar jucăm strategii pe ture.
Să-mi bag pula. Lasă-mă să-ți curm suferința.
Privirea ți s-a încețoșat. Ultimul lucru observat a fost un cuțit înfipt până la mâner între coastele tale.
Ghinion, vin oricum. Hai, încearcă să mă oprești.''')
put('5h',3,'''Ce? N-ai mai jucat prin temnițe în ritmul muzicii?
Dacă nu-ți convine ritmul țepilor, șutează niște pietre până când îți convine.
Pute a fum aici. Zdrada trebuie să fie aproape.
O, nu... Te rog, nu...''')
put('6',2,'''Sfinte ceruri! Ce caută un om viu în Iad? Foarte neobișnuit.
Caut demonițe.
Caut îngeri.
Nu prea găsești pe aici. Din fericire, știu un loc mai bun.
Te rog, ia-mă de mână.
Cine ar fi crezut că minciuna te duce în rai.
Dar ia-ți adio de la haremul de demonițe.
O, și tu? Să ghicesc: teză despre Păcatul Modern? Sau despre Demonologie? Ar trebui să ne unim forțele.''')
put('6h',4,'''Nu-mi cere mie indicii pentru puzzle. Nu sunt tocilară.
Mai bine du-te și omoară-te în niște țepi. O să fie amuzant.
Sora mea e mereu așa. Nu-mi vine să cred că ai invitat-o...
Da. Ce-a fost în capul tău, omule?
Dar mă bucur că ai invitat-o pe Malinka.
Stă prea mult singură, jucând cele mai tocilărești jocuri video pe care le-am văzut vreodată.
Vrei să taci din gură, te rog?
Știi cât de tare se excită când le joacă?
Odată, când ea...
Omoară una dintre noi. Pe mine sau pe ea. Te rog. Repede.
*OMOARĂ-LE PE AMÂNDOUĂ*
*OMOARĂ-TE*
Lăsați-le în pace. Până la urmă vă obișnuiți.
Ce crezi că faci? Hei! S-
Ți-a ajuns. Ai decis să urmezi sfatul Zdradei și te-ai omorât în țepi.''')
put('7',2,'''Hei, tocmai ai rezolvat puzzle-ul ăla? Grozav!
Mi-a dat ceva de lucru. Vrei în haremul meu?
L-am sărit din meniu. Vrei în haremul meu?
Nici nu trebuie să mă întrebi. N-aș rata o petrecere.
Exact asta aș fi făcut și eu.
Sigur, să mergem. Cu cât mai mulți, cu atât mai bine, nu?''')
put('7h',3,'''Acesta pare complicat. Poate trebuie să experimentezi puțin ca să găsești ordinea perfectă a mutărilor.
Nu te grăbi. Domnișoara Modeus îmi împărtășește viziunea ei destul de deformată despre iubire.
...se poate ajunge la violență, deci moderația e importantă. Oamenii mor dacă îi iubești prea mult.
Fascinant. Te rog, dezvoltă ideea. Vreau să știu toate detaliile.''')
put('8',2,'''În sfârșit ne întâlnim. Te-ai dovedit vrednic trecând toate încercările mele.
Dăruiește-mi sufletul și te voi face cel mai prețuit sclav al meu.
Da, regina mea!
Nu, mulțumesc. Dar poți intra în haremul meu.
Ce suflețel nerăbdător...
Când ai îngenuncheat, te-a sărutat pe frunte, iar viața ți s-a topit.
Ce urmărești? Crezi că poți supune demonii voinței tale?
Spune-mi stăpâne. Și cere voie înainte să vorbești.
Pot oferi cafea, strategii pe ture și clătite cu ciocolată.
Văd că trebuie să te învăț care ți-e locul.
A făcut un gest cu mâna și tot sângele tău s-a transformat în oțet. Senzația e greu de descris.
Serios? Asta-i tot? Vii aici și încerci să mă cumperi cu clătite?
Ai noroc că am o slăbiciune pentru clătite.
Cred că m-ai convins. Haremul tău s-ar putea dovedi distractiv, până la urmă.''')
t=compile_wording(source,w,'ro',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
