from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/nl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Wil je liever bij het begin beginnen?
Of zal ik doorgaan naar de latere delen van het verhaal?
Het begint zoals de meeste verhalen.
Op een dag wordt de hoofdpersoon wakker met een droom.
Maar het is een koortsachtige nachtmerrie.
Zijn lichaam en geest zijn niet langer van hem.''')
put('hm_1',4,'''Er is er weer een wakker! En nog een knap exemplaar ook.
Heb jij me dit aangedaan? Verklaar je onmiddellijk!
Ik probeer een perfecte versmelting van mens en demon te creëren.
Laten we dat heerlijke lichaam aan de volgende proef onderwerpen, goed?
Begin fase 2, Lucy.
Zoals u wenst, Loremaster.''')
put('hm_2',4,'''Het sterftecijfer bij de volgende proef is nogal wreed. Maar geen zorgen, ik heb hoge verwachtingen van je.
Genoeg! Laat me vrij of ik laat je zien hoe ECHT lijden eruitziet!
Volgens de gegevens ben jij Proefpersoon 66 van experimentele reeks 6. Dat is veelbelovend.
Drie zessen. Ja. In zulke getallen schuilt kracht. Als iemand voor mijn examen kan slagen, ben jij het.
Mag ik iets zeggen, Loremaster?
Ja, Lucy? Wat is er?
Proefpersoon 66 is gisteren gestorven. Dit is Proefpersoon 67.
Nou, bedankt dat je mijn hoop de grond in boort.''')
put('hm_3',4,'''Nog in leven, Proefpersoon Niet-66?
Ik kom je halen, en als je denkt dat je speeltjes me tegenhouden, heb je het flink mis!
Ja hoor, wat jij wilt. Aangezien je overlevingskansen astronomisch klein zijn, kan ik je net zo goed een geheim vertellen...
Ik ben namelijk geen echte demon. Ik ben eigenlijk een engel.
Voor mijn onderzoek moest ik me als demon vermommen en naar de top van de helse hiërarchie klimmen.
Je zou versteld staan hoe makkelijk het bleek om de hel over te nemen.
Ze hebben mijn nieuwsgierigheid onderschat. Nietwaar, Lucy?
...''')
put('hm_4',3,'''Ik heb talloze gruweldaden begaan, dat klopt. Maar alles was in naam van de wetenschap.
Zodat alle zonde geanalyseerd, gedocumenteerd en gearchiveerd kan worden... Misschien ooit zelfs genezen...
Dat onderscheidt engelen van demonen. De motivatie achter hun daden.
Blijf maar tegen jezelf praten, monster. Binnenkort zitten mijn handen om je nek.
Je gelooft niet dat ik een engel ben, hè?
Ik zou je mijn aureool laten zien... Als ik maar wist waar ik hem gelaten had.
Wacht even... Had ik niet-
Nee, nee, nee! Dat is onmogelijk. Ik moet hem in mijn andere jas hebben laten zitten.
De volgende test is bijzonder sadistisch. Veel plezier.''')
put('hm_5',4,'''Wel, ik zal verdoemd zijn! Je bent best goed voor een niet-66-nummer. Tot nu toe is dit A+ waard.
Je beseft toch dat ik puzzels altijd via het menu kan overslaan?
Het voelt bijna alsof ik weer jong ben. Een naïeve engelenstudente die een scriptie over Moderne Zonde schrijft.
Natuurlijk heb ik inmiddels alle zonden uit de opgetekende geschiedenis uitvoerig onderzocht. Tien keer zelfs.
Toch begint ze bij het minste of geringste pikante beeld nog te zweten als een hitsige puber.
Lucy, alsjeblieft. Ik zei dat je toestemming moest vragen voordat je me bespot.''')
put('hm_6',3,'''Mijn hemel, ik kan het niet geloven. Je hebt echt de laatste fase bereikt. Geen andere proefpersoon kwam zo ver.
We hebben appeltaarten. Hou je van appeltaart? Doorsta deze laatste proef en je mag alle appeltaarten hebben!
Wil je nog een andere beloning? Zeg het maar en het is van jou!
Ik pak alles van je af wat je dierbaar is. Ik denk dat ik begin met dat zelfingenomen demonendienstmeisje van je.
O! Ik zie dat je weet wat goed is in het leven!
Ik kan bevestigen dat Lucy de allerbeste is.
Ze is slim, ijverig en probeert me maar twee keer per week te vermoorden.
En laat me niet beginnen over de kwaliteit van haar pannenkoeken.
Maar ik vrees dat je haar niet kunt krijgen. Mijn beste meisje zou ik nooit weggeven.''')
put('hm_7',5,'''Je bent geslaagd.
Het is ons eindelijk gelukt.
We hebben met succes tegen de schepping zelf gezondigd.
Fantastisch. Ga nu maar door naar het deel waarin je de appeltaarten afgeeft, ja?
Die appeltaarten die ik je beloofd had? We werden wat te enthousiast en hebben ze al opgegeten.
En met "we" bedoel ik Lucy.
...
Je zult moeten wachten tot onze hoofdwetenschapper voor appeltaarten er meer maakt.
De appeltaart is klaar!
Als je het over de duivel hebt. Justice is een zegen die maar blijft geven.
Ik had het niet beter kunnen zeggen.
Ach, hou toch op, jullie.
Stik er maar in, stel gekke heksen!
Hier is je appeltaart. Je hebt hem verdiend.
Lucy, wees een schat en haal ook wat koffie voor ons.
Proefpersoon 67, jij bent het eerste gezonde en stabiele exemplaar van een nieuwe demonensoort.
Je hebt geen idee hoeveel we van je kunnen leren.
En ik wil ALLES leren.''')
put('hm_8',4,'''Zo.
Nu zie je eruit als een echte knappe demon.
Vind je mijn vernedering grappig, ellendige duivelin?
Ach, kom nou. Het staat je goed. Echt waar.
Je hebt toch weinig keuze in wat je draagt. Je bent nu eigendom van ons "engeltje".
Net als de hele hel, trouwens. Het is verdomme een schande.
Op een dag krijg ik mijn kroon terug. Onthoud mijn woorden.
Toch vraag ik me af... Als het zover is, kies je dan mijn kant of de hare?
...
Ze kent mij goed. Maar jou kent ze niet.
Jij kunt onvoorspelbaar zijn, en dus nuttig.
Denk na over wat ik heb gezegd, goed?
Je doet me denken aan een man die ik ooit kende.
Ik vraag me af hoe het tegenwoordig met hem gaat.''')
t=compile_wording(source,w,'nl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
