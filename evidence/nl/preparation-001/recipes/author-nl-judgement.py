from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/nl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''DACHT JE ECHT DAT JE ZOMAAR WEG KON LOPEN?
NA ALLES WAT JE HEBT GEDAAN?
Je voelde de bijtende kou van ketenen op je huid. Gevolgd door vuur dat het vlees van je botten brandde.
Het voelde alsof je duizend doden was gestorven. Maar toen de vlammen doofden... leefde je op de een of andere manier nog.
IK HEB JE NOG MAAR NET GEVONDEN, INDRINGER!
DUS GA NU NOG NIET DOOD.
WIJ GAAN VEEL TIJD SAMEN DOORBRENGEN, JIJ EN IK.
ONTSTEEK DE ZONDEMACHINE! ER MOET GELEDEN WORDEN!''')
put('9_1',5,'''HOE BEVALT DE ZONDEMACHINE JE, INDRINGER?
GEEF JE OVER EN LAAT HAAR JE VERTEREN!
Nee, wacht! Geef niet op! Je moet ons hieruit halen!
En ik kijk nog steeds uit naar mijn koffie.
LAAT ALLE HOOP VAREN! ZIJN LOT STAAT VAST!
Judgement, schat. Deze man weet het misschien niet, maar hij is van mij. Zou je hem heel willen laten?
ZWIJG! HET ECHTE WERK GAAT NU BEGINNEN!''')
put('9_2',5,'''DE KETENEN DIE JE BINDEN, ZIJN GEMAAKT VAN WAT JE HIER HEEFT GEBRACHT.
JE EGO. JE HEBZUCHT. JE WELLUST. JE BENT JE EIGEN FOLTERAAR.
Genoeg! Hoofdaanklaagster, ik beveel je onmiddellijk te stoppen!
GEEN GEZAG STAAT BOVEN DE BESTRAFFING!
Ga door, Judgement! Je bent lekker bezig!
Ja, ga alstublieft door. Tot nu toe is dit A+ waard.
Ik ben toch verdomme de Koningin van de Hel! Waarom luistert niemand ooit naar me?''')
put('9_3',5,'''DENK JE ECHT DAT JE DEZE BOEIEN KUNT VERBREKEN?
WEET DAT... HOOP TOT TELEURSTELLING LEIDT, EN TELEURSTELLING TOT WANHOOP.
KETENEN VAN WANHOOP ZIJN HET HEERLIJKST.
Je moet wel vervloekt zijn, Malinka. Je hebt net een medenerd gevonden en hij is er alweer geweest.
Met mijn geluk speelde hij toch Necropolis.
Ik had hem toch voor mezelf moeten houden...
JA! HEB SPIJT VAN ALLES WAT JE OOIT HEBT GEDAAN!
Je haar zit prachtig.
Die outfit is moordend! Tien uit tien!
LEUGEEEEEENS! ZE REDDEN JE NIET VAN JE LOT!
Ik weet het. Daarom kan ik eerlijk zijn.
Ik vind je klauwen ook heel mooi!
IS DAT ZO? IN DAT GEVAL BEDANKT! DENK IK?
NU WEER VERDER MET HET LIJDEN!''')
put('9_4',2,'''NOG LAATSTE WOORDEN VOORDAT DE ECHTE PIJN BEGINT?
Mijn enige spijt is dat ik je niet eerder heb opgezocht.
Door jou gestraft worden maakt alle zonden de moeite waard.
HOU OP MET DIE GOEDKOPE VLEIERIJ! JE MAAKT MIJN WERK MOEILIJK!
Maar verdomme, wat heb jij mooie ogen.
Had ik al gezegd hoe mooi ik je haar vind?
Luister. Ik wil dit eigenlijk niet doen. Maar het pact is gesloten. Niets kan je verdoemenis voorkomen.
Maar... ik kan je kwelling een paar jaar uitstellen, als je vertrekt en de hel nooit meer lastigvalt.
Onze lotsbestemmingen zijn één. Ik zal je doden en jij zult lijden. Maar dat hoeft niet vandaag...
DUS PRIJS JE GELUKKIG EN MAAK DAT JE WEGKOMT!
...
... ...
... ... ...
IK ZEI DAT JE VRIJ BENT OM TE GAAN! VERDWIJN!
WAT? JE WILT ME VOOR JE HAREM UITNODIGEN? DOE NIET ZO BELACHELIJK!
Je wilt onder één dak wonen met een onsterfelijke belichaming van pijn, die met bloed gezworen heeft je dood te martelen?
Ik zou het niet anders willen.
Geloof me, er zitten al ergere in mijn harem.
Wacht. Meen je dat?
We zijn al zo ver van het juiste ritueel afgeweken dat ik het net zo goed kan proberen.''')
put('9h',3,'''Als het je niet lukt, sla het dan over in het pauzemenu. Ik wil hier niet de hele dag zitten.
Kijk toch eens naar deze puinhoop. Het lijkt erop dat de hellepoort al een hele tijd niet gebruikt is...
Ik vraag me af hoe je hier überhaupt bent gekomen.
Het lijkt erop dat hij wonderen kan verrichten. Hij heeft jou tenslotte ook uit je kantoor gekregen.
Dat klopt. Hij is de eerste die niet op het slavenaanbod ingaat.
Even hoopte ik dat hij JOU een slavenaanbod zou doen.
Justice... Breng mensen niet op ideeën die hun het leven kosten.
Ach, kom nou. Volgens mij zou je best graag dienstmeisje spelen.''')
t=compile_wording(source,w,'nl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
