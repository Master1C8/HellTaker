from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/cs');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''OPRAVDU SIS MYSLEL, ŽE MŮŽEŠ JEN TAK ODEJÍT?
PO TOM VŠEM, CO JSI UDĚLAL?
Na kůži jsi ucítil kousavý chlad řetězů. Pak oheň, který ti spaloval maso z kostí.
Jako bys zemřel tisícerou smrtí. Když ale plameny opadly... nějakým zázrakem jsi byl stále naživu.
TEPRVE JSEM TĚ NAŠLA, VETŘELČE!
TAK MI JEŠTĚ NEUMÍREJ.
STRÁVÍME SPOLU SPOUSTU ČASU, TY A JÁ.
ZAŽEHNĚTE STROJ HŘÍCHU! MUSÍ NASTAT UTRPENÍ!''')
put('9_1',5,'''JAK SE TI LÍBÍ STROJ HŘÍCHU, VETŘELČE?
VZDEJ SE A NECH SE JÍM POHLTIT!
Ne, počkej! Nevzdávej to! Musíš nás odsud dostat!
A já se pořád těším na svou kávu.
ZANECHTE NADĚJÍ! JEHO OSUD JE ZPEČETĚN!
Judgement, drahá. Tenhle muž to možná neví, ale patří mně. Mohla bys ho prosím nepoškodit?
MLČTE! TEĎ ZAČNE SKUTEČNÁ PRÁCE!''')
put('9_2',5,'''ŘETĚZY, KTERÉ TĚ POUTAJÍ, JSOU Z TOHO, CO TĚ SEM PŘIVEDLO.
TVÉ EGO. TVÁ CHAMTIVOST. TVŮJ CHTÍČ. JSI SVÝM VLASTNÍM MUČITELEM.
Dost! Nejvyšší Žalobkyně, nařizuji ti okamžitě přestat!
ŽÁDNÁ AUTORITA NESTOJÍ NAD TRESTEM!
Jen tak dál, Judgement! Máš to pěkně rozjeté!
Ano, prosím pokračujte. Zatím to vypadá na A+.
Já mám být ta zatracená Královna Pekla! Proč mě nikdy nikdo neposlouchá?''')
put('9_3',5,'''OPRAVDU SI MYSLÍŠ, ŽE SE Z TĚCH POUT VYMANÍŠ?
MĚL BYS VĚDĚT... NADĚJE VEDE KE ZKLAMÁNÍ A ZKLAMÁNÍ K ZOUFALSTVÍ.
ŘETĚZY ZOUFALSTVÍ JSOU TY NEJROZKOŠNĚJŠÍ.
Musíš být prokletá, Malinko. Sotva sis našla dalšího nerda, už je po něm.
Při mém štěstí stejně hrál za Nekropoli.
Měla jsem si ho přece jen nechat pro sebe...
ANO! LITUJ VŠEHO, CO JSI KDY UDĚLAL!
Moc se mi líbí, jak sis upravila vlasy.
Ten obleček je zabijácký! Deset z deseti!
LŽIIIIIII! TY TĚ PŘED OSUDEM NEZACHRÁNÍ!
Já vím. Proto můžu být upřímný.
Taky se mi moc líbí ty drápy!
OPRAVDU? V TOM PŘÍPADĚ DĚKUJI! ASI?
A TEĎ ZPÁTKY K UTRPENÍ!''')
put('9_4',2,'''NĚJAKÁ POSLEDNÍ SLOVA, NEŽ ZAČNE OPRAVDOVÁ BOLEST?
Lituji jen toho, že jsem tě nevyhledal dřív.
Za trest od tebe stojí všechny hříchy.
NECH SI TY LACINÉ LICHOTKY! KOMPLIKUJEŠ MI PRÁCI!
Ale sakra, ty máš nádherné oči.
Už jsem říkal, jak moc se mi líbí tvoje vlasy?
Poslyš. Vlastně to nechci dělat. Ale pakt je zpečetěn. Tvému zatracení už nic nezabrání.
Mohla bych ale... tvá muka o pár let odložit, pokud odejdeš a už nikdy nebudeš rušit Peklo.
Naše osudy jsou spojené. Já tě zabiju a ty budeš trpět. Ale nemusí to být dnes...
TAK BUĎ RÁD, ŽE MÁŠ ŠTĚSTÍ, A ZMIZ MI Z OČÍ!
...
... ...
... ... ...
ŘEKLA JSEM, ŽE MŮŽEŠ JÍT! ZMIZ!
COŽE? CHCEŠ MĚ POZVAT DO SVÉHO HARÉMU? NEBUĎ SMĚŠNÝ!
Chtěl bys žít pod jednou střechou s nesmrtelným ztělesněním bolesti, které krví přísahalo, že tě umučí k smrti?
Jinak bych to ani nechtěl.
Věř mi, v harému už mám horší.
Počkat. Ty to myslíš vážně?
Když už jsme se od řádného rituálu tak odchýlili, můžu to rovnou zkusit.''')
put('9h',3,'''Jestli to nezvládáš, prostě to přeskoč v nabídce pauzy. Nechci tu sedět celý den.
Jen se podívej na ten nepořádek. Zdá se, že bránu Pekla už dlouho nikdo nepoužil...
Zajímalo by mě, jak ses sem vůbec dostal.
Vypadá to, že umí dělat zázraky. Vždyť tě nějak dostal z kanceláře.
To je pravda. Je první, kdo nepřijal nabídku stát se otrokem.
Na okamžik jsem doufala, že nabídne otroctví TOBĚ.
Justice... Nedávej lidem nápady, kvůli kterým je někdo zabije.
Ale no tak. Určitě by se ti líbilo hrát si na služebnou.''')
t=compile_wording(source,w,'cs',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
