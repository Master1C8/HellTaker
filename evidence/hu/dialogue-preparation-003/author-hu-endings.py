from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/hu');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('10',1,'''Így hát utad a végéhez ért.
Sikeresen kihoztad a lányokat a Pokolból.
Ettől fogva Helltakerként ismertek.
Ám ez nem volt könnyű élet.
Biztosan rövidnek és szenvedéssel telinek ígérkezett.
De az élet tele van szenvedéssel, akárhogyan éled.
Akkor már legalább szórakozz is egy kicsit közben.''')
put('10_az',3,'''Palacsinta.
Mióta vagyok itt?
Néhány hete.
Egy örökkévalóságnak tűnik.
Amiket láttam...
Amiket tettem...
Lenyűgöző tanulmányt írhatnék erről, de senki sem hinne nekem. Egyszerűen túl szürreális.
Ó...
És a kutatásom még csak a felszínt karcolgatja. Csatlakozol ma a vizsgálódásaimhoz?
Túl sokat tanulsz. Edd meg a palacsintádat.''')
put('10_ce',3,'''Palacsinta.
Elrontottunk valamit.
Már megint a szomszédokat zaklatjátok? Mit csináltatok?
...
Miért van rendőr az ajtóban?''')
put('10_ed',3,'''Rendőrség! Nyissa ki az ajtót.
Kinyitom. (a játék vége)
Nem nyitom ki.
Tudjuk, hogy bent van! MOST nyissa ki az ajtót!
Palacsintát?
Ó, köszönjük. De azért még vannak kérdéseink.
...
Ez volt hát Helltaker története.
Elmesélte neked a jó öreg Beelzebub.
Elég ostoba mese, tudom.
Őszintén szólva... egyenesen visszataszító.
Szörnyű történet szörnyű emberekről.
De talán... leltél benne némi örömöt.
Talán nevettél is egyet-kettőt?
Mindenesetre... köszönöm, hogy társaságot nyújtottál ennek az öreg légynek.
A legközelebbi viszontlátásig.
VÉGE''')
put('10_ju',3,'''Palacsinta.
Menő. De lenne egy kérdésem.
Hallgatlak.
A lányok szerint sosem veszed le a napszemüveged. Miért?
Ugyanezt kérdezhetném tőled.
Ó, én? Mert vak vagyok.
Ez az én történetem. Elmeséled a tiédet?
Talán egyszer...
Ugyan már. A lányok már fogadásokat kötnek.
Bukok 10 dolcsit, ha nem tudsz lézert lőni a szemedből.''')
put('10_lu',3,'''Látom, kész még egy adag palacsinta.
És annnnyira finom...
Köszönöm a segítséget.
Szóra sem érdemes. Ez a legkevesebb, amit megtehetek.
Bár meg kell mondanom, még mindig nem értem, hogy lesz minden alkalommal ilyen tökéletesen vékony.
És ahogy megpörgeted a levegőben. Ebben biztos valami varázslat van.
Tapasztalat.
Ja, persze. Inkább vidd oda mindenkinek a palacsintáját.''')
put('10_ma',3,'''Palacsinta.
Tudod, milyen nehéz új körökre osztott stratégiákat találni, amikkel játszhatnánk?
Szinte minden, amit az emberiség alkotott, vagy egy összecsapott folytatás, vagy egy szar koppintás.
Én azért szívesen játszanék velük.
Sajnos én is.
Sok alkoholra lesz szükségünk.''')
put('10_mo',3,'''Palacsinta.
...
Te... romantikus vígjátékot olvasol?
Sosem hallottam még erről a "romantikáról". Ez a legperverzebb dolog, amit valaha láttam.
Lehet, hogy eddig mindent rosszul csináltam?
Mi az, randizni akarsz?
Mindig is tudtam, hogy elfajzott perverz vagy.''')
put('10_pm',4,'''Palacsinta és kávé.
...
Á! Már nem a "Fáradt Démon".
Megint túlkivonatolt?
Ó, nem... Valójában egész jó. Ezúttal még rendesen le is szűrted.
Csak így tovább, és talán törött ujjak nélkül is túlélheted a napot.
Ja...
De nyugodtan rontsd csak el. A helyi kórház eddig elég hozzáértőnek bizonyult.
A következőt 5:15pm-kor, dupla eszpresszót, jó?
A te dolgod észben tartani. Nem az enyém.''')
put('10_xx',3,'''Palacsinta.
BETOLAKODÓK TÖRNEK A TERÜLETÜNKRE! ELINTÉZZEM ŐKET?
Nem kell. Majd én elintézem.
Rendben, jó szórakozást.''')
put('10_zd',3,'''Palacsinta.
Persze. De egy kis tűz is jól jönne.
A házban nem dohányzunk.
Különben mi lesz? Megbüntetsz? Gyerünk, nagyon rossz kislány voltam.
Azt élveznéd, mi?
Baszd meg.''')
put('11',5,'''Mi ez? Végre kinyitott valaki egy portált?
Üdvözöllek, kicsinyem. Beelzebub vagyok.
Te pedig bizonyára a kiválasztott vagy. A Pokol Királya.
Ez azt jelenti... hogy én csupán alázatos szolgád vagyok.
Lépj át ezen a kapun, és foglald el jogos trónodat.
Hé. Ez egy egyirányú száműzőportál?
Bassza meg.
Beel! Pedig reméltem, hogy soha többé nem látom a képedet.
Az érzés kölcsönös, drága Lucy.
Régi barátnőd?
Egy szavát se hidd el Beelzebubnak, a Száműzöttnek.
A legveszélyesebb démonfajta. Örökre a Mélységbe zárva.
Kérdezd Justice-t. Akkoriban ő volt a Főügyész.
Menő volt. Kár, hogy nem láttad azt az epikus csatát.
Ha átlépsz a portálon, a te lelked is fogságba esik. Csak őrület vár rád odaát.
Már jó ideje itt vagyok, de őrületet még nem találtam. Elég kiábrándító.
Egy kis őrület üdítő lenne. Itt csak sötétséget és magányt találsz.
Ne törődj ezzel a kártevővel. Vacsora után bezárom a portált.
Egy nap kijutok.
Készen fogunk állni.''')
put('11_1',2,'''Az üresség vesz körül.
A sötétség olyan árnyalatai, amelyekről nem is tudtad, hogy léteznek.
Inkább érzed, mint látod őket. A látás fogalma már nem létezik.
Aztán hirtelen beteg leszel. Az emberiség minden ismert betegségében szenvedsz.
De nem halsz meg. Már a halál fogalma sem létezik.
Zümmögést hallasz. Legyek ezrei rajzanak körülötted.
Aztán émelyítő hullám csap meg. Az édes illat mindent betölt. Elviselhetetlen...
Ám az elkövetkező évek során megtanulod szeretni.
Most meg mi van...
Várj, mi...?
Te? Hogy kerültél...
...
Egyszerűen nem hiszem el, hogy ezt megtetted.
Tényleg bevetted azt a Pokol Királya-maszlagot? Nem, az nem lehet. Akkor miért...
Várj. Azt hiszem, nem is akarom tudni.
Mivel belátható időn belül nem jutunk ki innen...
Azt hiszem, illene rendesen bemutatkoznom.
Sok nevem van. A Dögvész Uralkodója, Az Enyészet Őre, A Legyek Úrnője, A...
Várj, hol marad a jó modorom? Vendégem van. Szalonképesebbé kellene tennem magam.
Így ni. Azt hiszem, ezzel az alakkal egy kicsit kellemesebb lesz beszélgetned.
Hol is tartottam? Ó, igen...
...más néven A Legyek Úrnője és A Királynő Karmazsin. Örvendek az ismeretségnek.
Üdvözöllek a Mélységben. Érezd magad otthon.
Van egy ötletem! Körbevezetlek a kastélyomban. Szerintem tetszeni fog, ahogy berendeztem.
Bizony, magam építettem. Meglepődnél, mi mindent lehet készíteni magából a sötétség szövetéből.
A mélységi száműzetés a legfurcsább hobbik felé tereli az embert.
Hé, most veszem észre.
Hoztál valamit. Ha tudtam volna, hogy lehet, édességet kértem volna. A démonok imádják a cukrot.
Csokoládés palacsinta.
Csokoládés palacsinta.
...
Ez életem legszebb napja.
...
Ez volt hát Helltaker története.
Elmesélte neked a jó öreg Beelzebub.
Kérlek, bocsásd meg ezt a kis... önkényes szereplésemet a végén.
Tudom, tudom... Nem rólam kellett volna szólnia. De nem tudtam megállni.
Gondolom, vannak kérdéseid. Tényleg megtörtént? Hol van most Helltaker?
Talán TE vagy Helltaker?
Csak elfelejtetted a Mélységben töltött hosszú évek alatt.
Vagy talán TE nem is létezel?
És én csak egy szegény öreg légy vagyok, aki magában beszél.
Hoho. A történet kedvéért jobb néhány kérdést megválaszolatlanul hagyni.
A legközelebbi viszontlátásig.
VÉGE''')
w['files']['local/m.json']={'34':'Egy rituálé töredéke. Kétségtelenül tiltott tudás.'}
w['files']['local/m1.json']={
'2':'Üdvözöllek, kicsinyem. Kérlek, ne törődj velem.',
'3':'Csak én vagyok, a jó öreg Beelzebub.',
'9':'Megint Helltaker története? Érdekes...',
'10':'Nincs véletlenül szükséged egy mesélőre?',
'11':'Kérlek, engedd meg. Örömömre szolgál.',
'12':'Egy nap egy álommal ébredtél.',
'13':'Egy démonlányokkal teli háremről.',
'14':'Ám ezt az álmot nem volt könnyű megvalósítani.',
'15':'Az életedbe kerülhetett.',
'16':'"Ha démonlányokról van szó, semmi sem túl nagy ár."',
'17':'Mondtad, miközben alászálltál a Pokolba.',
'19':'Sokszor próbáltam már. Eddig nem sok sikerrel.',
'20':'Az üresség vesz körül.',
'21':'A folytatáshoz nyomd meg: [ENTER or A].',
'23':'Kívánsz még valamit?'}
w['files']['localHM/hm_8.json']['18']='VÉGE'
t=compile_wording(source,w,'hu',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
