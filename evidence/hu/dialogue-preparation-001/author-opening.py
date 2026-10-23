from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/hu');assert not p.exists()
g=Path('data/games/helltaker/locales/hu.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/hu.json')['localeSha256']
w={'locale':'hu','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, a Fáradt Démon',
'Azazel, the Curious Angel':'Azazel, a Kíváncsi Angyal',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, a Hármas Démon',
'Police':'Rendőrség',
'Justice, the Awesome Demon':'Justice, a Menő Démon',
'Lucifer, the CEO of Hell':'Lucifer, a Pokol Vezérigazgatója',
'Malina, the Sour Demon':'Malina, a Mogorva Démon',
'Modeus, the Lustful Demon':'Modeus, a Kéjsóvár Démon',
'Pandemonica, the Sadistic Demon':'Pandemonica, a Szadista Démon',
'Judgement, the High Prosecutor':'Judgement, a Főügyész',
'Zdrada, the Bitch Demon':'Zdrada, a Ribanc Démon',
'Beelzebub, The Great Fly':'Beelzebub, A Nagy Légy',
'???':'???',
'Ancient Inscription':'Ősi Felirat',
'Loremaster, the Science Demon':'Loremaster, a Tudomány Démona',
'Lucifer, the Maid Demon':'Lucifer, a Cseléd Démon',
'Subject 67':'67-es alany',
'Justice, the Apple Pie Demon':'Justice, az Almáspite Démon'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Hungarian glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Pandemonica vagyok, a Pokol Ügyfélszolgálatától.
Mivel szolgálhatok?
Nálam majd kitalálunk valamit.
Mi lenne, ha inkább én szolgálnálak ki TÉGED?
Azt hitte, élve távozhat a Pokolból? Micsoda téveszme.
Kezébe fogta az arcodat, és szakszerű gyengédséggel kitörte a nyakadat.
Kedves, hogy felajánlja. Egy kávé igazán jólesne.
Nélküle nem vagyok önmagam.''')
put('1h',2,'''Tanácsot szeretnél, de nincs kitől kérned.
Még egyetlen aranyos démont sem találtál.
És bármilyen aranyos is vagyok, én csak a mesélő vagyok.
Keress a háremedbe illő leányokat, aztán kedvedre nyaggathatod őket tanácsért.''')
put('2',2,'''Te meg én. Most.
Áll az alku. Semmi kérdés.
Nincs időm. Lányokat gyűjtök.
Mindig ezt mondják... és mindig megpróbálnak elszökni.
A biztonság kedvéért el kell törnöm a térdedet.
Elővett egy pörölyt. Nem ígérkezett szép látványnak.
Démonhárem? Te szegény bolond... Darabokra szaggatnak, és ezt LÁTNOM KELL.''')
put('2h',2,'''Ha már együtt utazunk, akár a munkámat is végezhetem.
Észrevette, mennyi akaraterőt emészt fel a Pokol felfedezése? Ha itt elfogy az akaraterő, meghal.
A tüskéken járás kétszer annyi akaraterőbe kerül.
A trükk az, hogy a lehető legkevesebb időt töltse a tüskéken.
Köszönjük, hogy a Pokol Ügyfélszolgálatát választotta.
Egy 1-től 10-ig terjedő skálán mennyire elégedett a kapott segítséggel?
Köszönjük visszajelzését. Azért vagyunk, hogy szolgáljuk.
Hű... Még sosem kaptam tízest...''')
put('3',2,'''Ember vagy? Igazi ember? Kérlek, vigyél magaddal minket.
Áll az alku. Semmi kérdés.
Ez kezd túl könnyű lenni. Vannak kérdéseim.
Igen! Végre! Ideje megrontani a halandók világát!
Ember kell ahhoz, hogy átjussunk a Pokol kapuján. De nem kell egy darabban maradnod.
Veszett kutyákként vetették rád magukat. Kutyahangokkal együtt. Olyan aranyosak voltak, hogy szívrohamot kaptál.''')
put('3h',3,'''Tanács? Egyszerű. Ugorj át minden rejtvényt, gyűjtsd össze az összes ribancot, és csináljunk végre rendes háremdolgokat.
Kérem, bocsásson meg Modeusnak. A legtöbb démon ilyen. A bűn iránti vágy a vérünkben van, nehéz kordában tartani.
A rejtvényt illetően... Ne töltsön túl sok időt azoknak az élőhalott rabszolgáknak a rugdosásával, és menni fog.''')
put('4',2,'''Remek, még több agyhalott idióta... A te ronda pofádat még nem láttam.
Mire megy ki a játék?
Veled szívesen játszanék.
Ez mennyei. Kérlek, sértegess még.
Mármint... videojátékokra gondolsz? Persze, miért ne. Ha nem bánod a körökre osztott stratégiákat.
Fantasztikus. Az én szerencsém, hogy megint egy mazochista perverzbe botlok.
Egyetlen suhintására vérszökőkút tört fel a szétmarcangolt torkodból.''')
put('4h',3,'''Nem úgy tűnik, hogy ehhez segítségre lenne szüksége.
Vagy csak beszélgetni szeretett volna?
Hé, érzed ezt? Narancs, erdei gyümölcsök és... vodka?
Kétség sem fér hozzá. Ez csak Malina lehet.
Adja a nehezen kaphatót, de talán ki tudod ismerni.
Aztán mind együtt lóghatunk, és az MÓKÁS lesz!''')
put('5',2,'''Hali. Hallottam a háremedről. Benne vagyok.
Várj. Az az érzésem, hogy ezt megbánom.
Ez már nem igazán hárem. Csak körökre osztott stratégiákkal játszunk.
A kurva életbe. Hadd szabadítsalak meg a szenvedéstől.
Elhomályosult a látásod. Utoljára egy kést vettél észre, amely markolatig állt a bordáid között.
Pech. Akkor is veled megyek. Gyerünk, próbálj megállítani.''')
put('5h',3,'''Mi van? Sosem játszottál még ritmusalapú kazamatás játékkal?
Ha nem tetszik a tüskék ritmusa, rugdoss köveket, amíg megfelelő nem lesz.
Bűzlik ez a hely a füsttől. Zdrada biztos a közelben van.
Jaj, ne... Kérlek, ne...''')
put('6',2,'''Te jó ég! Mit keres egy élő ember a Pokolban? Felettébb szokatlan.
Démonokat keresek.
Angyalokat keresek.
Itt nem sokat találsz. Szerencsédre tudok egy jobb helyet.
Kérlek, fogd meg a kezem.
Ki hitte volna, hogy hazugsággal a mennyországba jutsz.
A démonháremednek viszont búcsút inthetsz.
Ó, te is? Hadd találjam ki: dolgozat a Modern Bűnről? Vagy Démonológiáról? Össze kellene fognunk.''')
put('6h',4,'''Tőlem ne várj tippeket a rejtvényekhez. Nem vagyok kocka.
Inkább nyírd ki magad valami tüskén. Az vicces lenne.
A testvérem mindig ilyen. Nem hiszem el, hogy meghívtad...
Ja. Mégis mit gondoltál, haver?
Annak viszont örülök, hogy Malinkát is meghívtad.
Túl sok időt tölt egyedül, a legkockább videojátékokkal, amiket valaha láttam.
Befognád végre a szád?
Tudod, mennyire felizgul tőlük játék közben?
Egyszer, amikor éppen...
Öld meg egyikünket. Engem vagy őt. Kérlek. Gyorsan.
*ÖLD MEG MINDKETTŐT*
*ÖLD MEG MAGAD*
Hagyja csak őket. Idővel megszokja.
Mégis mit művelsz? Hé! V-
Eleged lett. Úgy döntöttél, megfogadod Zdrada tanácsát, és megölted magad a tüskéken.''')
put('7',2,'''Hé, most oldottad meg azt a rejtvényt? Ez menő!
Volt vele munka. Beszállsz a háremembe?
Csak átugrottam a menüből. Beszállsz a háremembe?
Kérdezned sem kell. Egy bulit sem hagynék ki.
Pont úgy hangzik, mintha én csináltam volna.
Persze, menjünk. Minél többen vagyunk, annál jobb, nem?''')
put('7h',3,'''Ez fogósnak tűnik. Lehet, hogy kísérletezni kell a lépések tökéletes sorrendjével.
Csak nyugodtan. Modeus kisasszony épp a szerelemről alkotott meglehetősen torz nézeteit osztja meg velem.
...erőszakossá is válhat a dolog, ezért fontos a mértékletesség. Az emberek meghalnak, ha túl erősen szereted őket.
Milyen lenyűgöző! Kérlek, fejtsd ki. Minden részletet tudni akarok.''')
put('8',2,'''Végre találkozunk. Minden próbámat kiálltad, és méltónak bizonyultál.
Ajánld fel nekem a lelked, és a legbecsesebb rabszolgámmá teszlek.
Igen, királynőm!
Nem, köszönöm. De csatlakozhatsz a hárememhez.
Milyen buzgó kis lélek...
Ahogy letérdeltél, homlokon csókolt, és elillant belőled az élet.
Mit akarsz elérni? Azt hiszed, az akaratod alá hajthatod a démonokat?
Szólíts uramnak. És kérj engedélyt, mielőtt beszélsz.
Kávét, körökre osztott stratégiákat és csokoládés palacsintát kínálhatok.
Úgy látom, meg kell tanítanom, hol a helyed.
Intett a kezével, és az összes véred ecetté változott. Nehéz leírni az érzést.
Tényleg? Ennyi? Idejössz, és palacsintával akarsz megvenni?
Szerencséd, hogy a palacsinta a gyengém.
Azt hiszem, meggyőztél. Talán mégis szórakoztató lesz az a háremed.''')
t=compile_wording(source,w,'hu',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
