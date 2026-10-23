from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/nl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
w['shared'].update({'THE END':'EINDE','Pancakes.':'Pannenkoeken.'})
put('10',1,'''Zo kwam je reis ten einde.
Je had de meisjes met succes uit de hel gehaald.
En stond voortaan bekend als de Helltaker.
Het was echter geen makkelijk leven.
Het zou zeker kort zijn en vol lijden.
Maar het leven is vol lijden, hoe je het ook leidt.
Dus kun je er maar beter wat plezier aan beleven.''')
put('10_az',4,'''Hoelang ben ik hier al?
Een paar weken.
Het lijkt een eeuwigheid.
Wat ik allemaal heb gezien...
Wat ik allemaal heb gedaan...
Ik zou hier een spectaculair artikel over kunnen schrijven, maar niemand zou me geloven. Het is te onwerkelijk.
O...
En mijn onderzoek heeft nog maar het topje van de ijsberg blootgelegd. Wil je me vandaag helpen met mijn studie?
Je studeert te veel. Eet je pannenkoeken.''')
put('10_ce',4,'''We hebben het verknald.
Weer de buren lastiggevallen? Wat hebben jullie gedaan?
...
Waarom staat de politie voor de deur?''')
put('10_ed',3,'''Politie! Doe de deur open.
Opendoen. (einde van het spel)
Niet opendoen.
We weten dat je binnen bent! Doe NU de deur open!
Pannenkoeken?
O, bedankt. Maar we hebben nog steeds vragen.
...
En dat was het verhaal van de Helltaker.
Verteld door je goede oude Beelzebub.
Een nogal dwaas verhaal, ik weet het.
Om eerlijk te zijn... eigenlijk ronduit afschuwelijk.
Een vreselijk verhaal over vreselijke mensen.
Maar misschien... heb je er toch wat plezier aan beleefd.
Misschien een keer of twee gelachen?
Hoe dan ook... bedankt dat je deze oude vlieg gezelschap hebt gehouden.
Tot de volgende keer.''')
put('10_ju',4,'''Geweldig. Maar ik heb een vraag.
Zeg het maar.
De meisjes zeggen dat je je zonnebril nooit afzet. Waarom eigenlijk?
Dat kan ik jou ook vragen.
O, ik? Omdat ik blind ben.
Dat is mijn verhaal. Wil je het jouwe vertellen?
Misschien ooit...
Ach, kom nou. De meisjes zijn al weddenschappen aan het afsluiten.
Ik verlies 10 piek als je geen laserogen hebt.''')
put('10_lu',3,'''Weer een stapel pannenkoeken klaar, zie ik.
En ze zijn zooooo lekker...
Bedankt voor je hulp.
Graag gedaan. Het is het minste wat ik kan doen.
Maar ik snap nog steeds niet hoe je ze elke keer zo perfect dun krijgt.
En hoe je ze in de lucht ronddraait. Daar moet tovenarij bij komen kijken.
Ervaring.
Ja, tuurlijk. Ga iedereen maar zijn pannenkoeken brengen.''')
put('10_ma',4,'''Weet je hoe moeilijk het is om nieuwe beurtgebaseerde strategiespellen te vinden die we samen kunnen spelen?
Bijna alles wat de mensheid heeft gemaakt is een afgeraffeld vervolg of een waardeloze kopie.
Ik zou ze toch graag spelen.
Ik ook, helaas.
We gaan veel alcohol nodig hebben.''')
put('10_mo',4,'''...
Lees jij... een romantische komedie?
Nog nooit van dat hele "romantiek"-gedoe gehoord. Het is het perversste wat ik ooit heb gezien.
Misschien heb ik het al die tijd verkeerd aangepakt?
Wat, wil je op een date?
Ik wist altijd al dat je een perverse ontaarde was.''')
put('10_pm',4,'''Pannenkoeken en koffie.
...
Ah! Niet langer de "Vermoeide Demon".
Is de koffie weer te lang doorgelopen?
O nee... Hij is eigenlijk heel behoorlijk. Deze keer heb je hem zelfs goed gefilterd.
Ga zo door en misschien overleef je de dag nog zonder gebroken vingers.
Ja...
Maar maak gerust fouten. Het plaatselijke ziekenhuis is tot nu toe behoorlijk bekwaam gebleken.
De volgende om 5:15pm, een dubbele espresso, toch?
Dat moet jij onthouden. Niet ik.''')
put('10_xx',4,'''INDRINGERS WILLEN ONS DOMEIN BINNENVALLEN! ZAL IK ZE UIT DE WEG RUIMEN?
Niet nodig. Ik regel dit wel.
Prima, veel plezier.''')
put('10_zd',4,'''Prima. Maar ik kan wel een vuurtje gebruiken.
Niet roken in huis.
Of wat? Ga je me straffen? Toe maar, ik ben een heel stout meisje geweest.
Dat zou je wel lekker vinden, hè?
Flikker op.''')
put('11',5,'''Wat is dit? Heeft iemand eindelijk een portaal geopend?
Gegroet, kleintje. Ik ben Beelzebub.
En jij moet de uitverkorene zijn. De Koning van de Hel.
Dat betekent... dat ik slechts je nederige dienares ben.
Ga door deze poort en bestijg je rechtmatige troon.
Hé. Is dit een verbanningsportaal zonder terugweg?
Kut.
Beel! En ik maar hopen dat ik je gezicht nooit meer zou zien.
Dat gevoel is wederzijds, mijn beste Lucy.
Een oude vriendin van je?
Geloof geen woord van Beelzebub de Verbannene.
Het gevaarlijkste soort demon. Voor eeuwig opgesloten in de Afgrond.
Vraag Justice maar. Zij was toen de Hoofdaanklaagster.
Het was geweldig. Had je die epische strijd maar gezien.
Als je door het portaal stapt, wordt jouw ziel ook opgesloten. Daar wacht je alleen waanzin.
Ik zit hier al een hele tijd en heb nog geen waanzin gevonden. Nogal teleurstellend, eigenlijk.
Een beetje waanzin zou verfrissend zijn. Hier vind je alleen duisternis en eenzaamheid.
Negeer dat ongedierte maar. Ik sluit het portaal na het eten.
Op een dag kom ik hieruit.
We zullen klaarstaan.''')
put('11_1',2,'''Je bent omringd door de leegte.
Schakeringen van duisternis waarvan je het bestaan niet kende.
Je voelt ze eerder dan dat je ze ziet. Zicht bestaat niet meer als begrip.
Dan word je plotseling ziek. Van elke ziekte die de mensheid kent.
Maar je sterft niet. Ook de dood bestaat niet meer als begrip.
Je hoort gezoem. Duizenden vliegen zwermen om je heen.
Dan overvalt je een weeë golf. De zoete geur is overweldigend. Ondraaglijk...
Maar in de komende jaren zul je ervan leren houden.
Wat is er nu weer...
Wacht, wat...?
Jij? Hoe heb je...
...
Ik kan niet geloven dat je dat echt hebt gedaan.
Heb je die onzin over de Koning van de Hel echt geloofd? Nee, dat kan het niet zijn. Dus waarom...
Wacht. Volgens mij wil ik het niet weten.
Nu we hier voorlopig samen vastzitten...
Lijkt een fatsoenlijke kennismaking me wel op zijn plaats.
Ik heb vele namen. De Vorstin van de Pestilentie, De Bewaakster van het Verval, De Meesteres der Vliegen, De...
Wacht, waar zijn mijn manieren? Ik heb bezoek. Ik moet me wat toonbaarder maken.
Zo. Ik denk dat je deze gedaante wat prettiger vindt om mee te praten.
Waar was ik? O ja...
...ook bekend als De Meesteres der Vliegen en De Koningin Karmozijn. Aangenaam kennis te maken.
Welkom in de Afgrond. Doe alsof je thuis bent.
Ik heb een idee! Ik laat je mijn kasteel zien. Volgens mij zul je prachtig vinden wat ik ermee gedaan heb.
Jazeker, ik heb het zelf gebouwd. Je zou versteld staan van wat je uit de duisternis zelf kunt maken.
Verbanning naar de Afgrond brengt je op de vreemdste hobby’s.
Hé, ik zie het nu pas.
Je hebt iets meegenomen. Als ik wist dat dat kon, had ik om snoep gevraagd. Demonen houden van suiker.
Chocoladepannenkoeken.
Chocoladepannenkoeken.
...
Dit is de beste dag van mijn leven.
...
En dat was het verhaal van de Helltaker.
Verteld door je goede oude Beelzebub.
Vergeef me dat ik mezelf aan het einde even... in het verhaal heb geschreven.
Ik weet het, ik weet het... Het zou geen verhaal over mij worden. Maar ik kon het niet laten.
Je hebt vast vragen. Is dit echt gebeurd? Waar is de Helltaker nu?
Misschien ben JIJ de Helltaker?
Je bent het alleen vergeten na al die jaren in de Afgrond.
Of misschien besta JIJ niet eens?
En ben ik maar een arme oude vlieg die tegen zichzelf praat.
Hoho. Voor het verhaal kunnen sommige vragen maar beter onbeantwoord blijven.
Tot de volgende keer.''')
w['files']['local/m.json']={'34':'Een deel van een ritueel. Ongetwijfeld verboden kennis.'}
w['files']['local/m1.json']={str(k):v for k,v in {
2:'Gegroet, kleintje. Let maar niet op mij.',3:'Ik ben het maar, je goede oude Beelzebub.',
9:'Weer het verhaal van de Helltaker? Interessant...',10:'Heb je toevallig een vertelster nodig?',11:'Ach, laat mij maar. Het zal me een genoegen zijn.',
12:'Op een dag werd je wakker met een droom.',13:'Een harem vol demonenmeisjes.',14:'Het was echter geen makkelijke droom om waar te maken.',15:'Het kon je je leven kosten.',
16:'"Als het om demonenmeisjes gaat, is geen prijs te hoog."',17:'Zei je, terwijl je afdaalde naar de hel.',
19:'Ik heb het vaak geprobeerd. Tot nu toe met weinig succes.',20:'Je bent omringd door de leegte.',21:'Druk op [ENTER or A] om verder te gaan.',23:'Is er nog iets anders wat je verlangt?'
}.items()}
t=compile_wording(source,w,'nl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])==set(scope['included'])-{'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
