from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/nl');assert not p.exists()
g=Path('data/games/helltaker/locales/nl.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/nl.json')['localeSha256']
w={'locale':'nl','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, de Vermoeide Demon',
'Azazel, the Curious Angel':'Azazel, de Nieuwsgierige Engel',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, de Drievoudige Demon',
'Police':'Politie',
'Justice, the Awesome Demon':'Justice, de Geweldige Demon',
'Lucifer, the CEO of Hell':'Lucifer, de Algemeen Directrice van de Hel',
'Malina, the Sour Demon':'Malina, de Zure Demon',
'Modeus, the Lustful Demon':'Modeus, de Wellustige Demon',
'Pandemonica, the Sadistic Demon':'Pandemonica, de Sadistische Demon',
'Judgement, the High Prosecutor':'Judgement, de Hoofdaanklaagster',
'Zdrada, the Bitch Demon':'Zdrada, de Kreng-Demon',
'Beelzebub, The Great Fly':'Beelzebub, De Grote Vlieg',
'???':'???',
'Ancient Inscription':'Oeroude Inscriptie',
'Loremaster, the Science Demon':'Loremaster, de Wetenschapsdemon',
'Lucifer, the Maid Demon':'Lucifer, de Dienstmeiddemon',
'Subject 67':'Proefpersoon 67',
'Justice, the Apple Pie Demon':'Justice, de Appeltaartdemon'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Dutch glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Mijn naam is Pandemonica, Klantenservice van de Hel.
Waarmee kan ik u van dienst zijn?
Bij mij thuis bedenken we wel iets.
Misschien kan ik JOU van dienst zijn?
U dacht dat u de hel levend zou verlaten? Wat een waanidee.
Ze nam je gezicht in haar handen en brak je nek met professionele zachtheid.
Wat aardig van u. Ik kan wel wat koffie gebruiken.
Zonder ben ik mezelf niet.''')
put('1h',2,'''Je wilt advies, maar hebt niemand om het aan te vragen.
Je hebt nog geen schattige demonen gevonden.
En hoe schattig ik ook mag zijn, ik ben slechts de vertelster.
Zoek wat haremwaardige jongedames, dan kun je ze naar hartenlust om advies lastigvallen.''')
put('2',2,'''Jij en ik. Nu.
Afgesproken. Geen vragen.
Geen tijd. Ik verzamel meisjes.
Dat zeggen ze altijd... en ze proberen altijd weg te rennen.
Ik zal je knieën moeten breken, voor de zekerheid.
Ze haalde een voorhamer tevoorschijn. Dat zou geen fraai gezicht worden.
Een demonenharem? Arme dwaas... Ze zullen je aan stukken scheuren, en dat MOET ik zien.''')
put('2h',2,'''Nu we samen reizen, kan ik net zo goed mijn werk doen.
Merkt u hoeveel wilskracht het kost om de hel te verkennen? In de hel sterft u als uw wilskracht op is.
Over stekels lopen kost twee keer zoveel wilskracht.
De truc is om zo min mogelijk tijd op stekels door te brengen.
Bedankt voor uw vertrouwen in de Klantenservice van de Hel.
Hoe tevreden bent u met de geboden hulp, op een schaal van 1 tot 10?
Bedankt voor uw beoordeling. We zijn u graag van dienst.
Wauw... Nog nooit een tien gekregen...''')
put('3',2,'''Ben jij een mens? Een echt mens? Neem ons alsjeblieft mee.
Afgesproken. Geen vragen.
Dit wordt wel erg makkelijk. Ik heb vragen.
Ja! Eindelijk! Tijd om de wereld der stervelingen te verderven!
We hebben een mens nodig om door de hellepoort te gaan. Maar je hoeft niet heel te blijven.
Ze besprongen je als dolle honden. Inclusief hondengeluiden. Het was zo schattig dat je een hartaanval kreeg.''')
put('3h',3,'''Advies? Simpel. Sla alle puzzels over, verzamel alle wijven en laten we echte haremdingen doen.
Vergeef Modeus alstublieft. De meeste demonen zijn zoals zij. Zondelust zit ons in het bloed en is moeilijk te bedwingen.
Wat de puzzel betreft... Besteed niet te veel tijd aan het wegschoppen van die ondode slaven, dan komt het wel goed.''')
put('4',2,'''Geweldig, nog meer hersenloze idioten... Jouw lelijke kop heb ik nog nooit gezien.
Welk spelletje speel jij?
Ik zou graag met je spelen.
Dit is heerlijk. Beledig me alsjeblieft nog meer.
Wat... videogames? Ja hoor, waarom niet. Als je beurtgebaseerde strategiespellen maar goed vindt.
Fantastisch. Tref ik weer zo’n masochistische engerd.
Ze maakte een uithaal en een fontein van bloed spoot uit je opengereten keel.''')
put('4h',3,'''U lijkt hier geen hulp bij nodig te hebben.
Of wilde u gewoon praten?
Hé, ruik je dat? Sinaasappel, bessen en... wodka?
Geen twijfel mogelijk. Dat moet Malina zijn.
Ze doet moeilijk, maar misschien krijg je haar door.
Dan kunnen we allemaal samen rondhangen en wordt het LEUK!''')
put('5',2,'''Hé. Ik heb over je harem gehoord. Ik doe mee.
Wacht. Ik heb het gevoel dat ik hier spijt van krijg.
Het is niet echt meer een harem. We spelen alleen beurtgebaseerde strategiespellen.
Godverdomme. Laat me je uit je lijden verlossen.
Het duizelde je. Het laatste wat je zag was een mes, tot aan het heft tussen je ribben begraven.
Jammer dan, ik ga toch mee. Toe maar, probeer me tegen te houden.''')
put('5h',3,'''Wat? Nooit een ritmische dungeon crawler gespeeld, zeker?
Als het ritme van de stekels je niet bevalt, schop dan wat stenen rond tot het wel bevalt.
Het stinkt hier naar rook. Zdrada moet in de buurt zijn.
O nee... Alsjeblieft niet...''')
put('6',2,'''Mijn hemel! Wat doet een levend mens in de hel? Zeer ongebruikelijk.
Ik zoek demonen.
Ik zoek engelen.
Die vind je hier niet veel. Gelukkig ken ik een betere plek.
Pak mijn hand maar.
Wie had gedacht dat liegen je in de hemel zou brengen.
Zeg alleen wel je demonenharem vaarwel.
O, jij ook? Laat me raden: een scriptie over Moderne Zonde? Of Demonologie? We moeten samenwerken.''')
put('6h',4,'''Bij mij hoef je niet aan te komen voor puzzeltips. Ik ben geen nerd.
Ga je anders doodsteken aan wat stekels. Dat zou grappig zijn.
Mijn zus is altijd zo. Ik kan niet geloven dat je haar hebt uitgenodigd...
Ja. Wat bezielde je, man?
Maar fijn dat je Malinka hebt uitgenodigd.
Ze zit veel te vaak in haar eentje de nerdachtigste videogames te spelen die ik ooit heb gezien.
Kun je alsjeblieft je bek houden?
Weet je hoe geil ze daarvan wordt?
Die ene keer dat ze...
Dood een van ons. Mij of haar. Alsjeblieft. Snel.
*DOOD ZE ALLEBEI*
*DOOD JEZELF*
Laat ze maar. Uiteindelijk went u eraan.
Wat denk je dat je doet? Hé! W-
Je had er genoeg van. Je besloot Zdrada’s advies op te volgen en doodde jezelf op de stekels.''')
put('7',2,'''Hé, heb jij net die puzzel opgelost? Geweldig!
Het kostte wat moeite. Wil je bij mijn harem?
Ik heb hem gewoon overgeslagen in het menu. Wil je bij mijn harem?
Dat hoef je niet te vragen. Ik zou nooit een feestje missen.
Klinkt precies als iets wat ik zou doen.
Tuurlijk, gaan we. Hoe meer zielen, hoe meer vreugd, toch?''')
put('7h',3,'''Deze lijkt lastig. Misschien moet je wat proberen om de perfecte volgorde van zetten te vinden.
Neem gerust de tijd. Juffrouw Modeus vertelt me over haar nogal verwrongen kijk op liefde.
...het kan gewelddadig worden, dus matiging is belangrijk. Mensen sterven als je te veel van ze houdt.
Wat boeiend. Vertel alsjeblieft verder. Ik wil alle details weten.''')
put('8',2,'''Eindelijk ontmoeten we elkaar. Door al mijn beproevingen te doorstaan, heb je je waardigheid bewezen.
Schenk mij je ziel en ik maak je tot mijn meest gekoesterde slaaf.
Ja, mijn koningin!
Nee, bedankt. Maar je mag bij mijn harem.
Wat een gretig zieltje...
Je knielde, ze kuste je voorhoofd en je leven smolt weg.
Wat probeer je te bereiken? Denk je dat je demonen aan je wil kunt onderwerpen?
Noem me meester. En vraag toestemming voor je spreekt.
Ik kan koffie, beurtgebaseerde strategiespellen en chocoladepannenkoeken aanbieden.
Ik zie dat ik je je plaats moet leren.
Ze maakte een handgebaar en al je bloed veranderde in azijn. Het gevoel is moeilijk te beschrijven.
Echt? Is dat alles? Je komt hier en probeert me met pannenkoeken om te kopen?
Je hebt geluk dat ik een zwak voor pannenkoeken heb.
Volgens mij heb je me overtuigd. Misschien blijkt die harem van je toch vermakelijk.''')
t=compile_wording(source,w,'nl',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
