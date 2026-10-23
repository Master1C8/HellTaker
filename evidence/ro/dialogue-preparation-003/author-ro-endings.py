from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/ro');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('10',1,'''Și astfel, călătoria ta a ajuns la sfârșit.
Ai reușit să scoți fetele din Iad.
De atunci, ai fost cunoscut drept Helltaker.
Totuși, nu era o viață ușoară.
Avea să fie scurtă și plină de suferință.
Dar viața e plină de suferință, oricum ai trăi-o.
Așa că măcar poți să te și distrezi puțin.''')
put('10_az',3,'''Clătite.
De cât timp sunt aici?
De câteva săptămâni.
Parcă a trecut o veșnicie.
Câte am văzut...
Câte am făcut...
Aș putea scrie o lucrare spectaculoasă, dar nimeni nu m-ar crede. E prea ireal.
Of...
Iar cercetarea mea abia a zgâriat suprafața. Vrei să cercetăm împreună astăzi?
Studiezi prea mult. Mănâncă-ți clătitele.''')
put('10_ce',3,'''Clătite.
Am făcut o prostie.
Iar hărțuiți vecinii? Ce-ați făcut?
...
De ce e poliția la ușă?''')
put('10_ed',3,'''Poliția! Deschideți ușa.
Deschide. (sfârșitul jocului)
Nu deschide.
Știm că sunteți acolo! Deschideți ușa ACUM!
Clătite?
O, mulțumim. Dar tot avem niște întrebări.
...
Și aceasta a fost povestea lui Helltaker.
Povestită pentru tine de buna și bătrâna Beelzebub.
O poveste cam prostească, știu.
Sincer... de-a dreptul respingătoare.
O poveste oribilă despre oameni oribili.
Dar poate... ți-a adus puțină bucurie.
Poate chiar un râset sau două?
Oricum... îți mulțumesc că i-ai ținut companie acestei muște bătrâne.
Pe data viitoare.
SFÂRȘIT''')
put('10_ju',3,'''Clătite.
Grozav. Dar am o întrebare.
Spune.
Fetele zic că nu-ți dai niciodată jos ochelarii de soare. De ce?
Te-aș putea întreba același lucru.
Eu? Pentru că sunt oarbă.
Asta e povestea mea. Ne-o spui și pe a ta?
Poate într-o zi...
Hai, nu fi așa. Fetele deja pun pariuri.
Pierd 10 dolari dacă n-ai privire laser.''')
put('10_lu',3,'''Văd că e gata încă o porție de clătite.
Și sunt atââât de bune...
Mulțumesc pentru ajutor.
N-ai pentru ce. E cel mai mic lucru pe care-l pot face.
Dar trebuie să spun că tot nu înțeleg cum îți ies perfect de subțiri de fiecare dată.
Și cum le învârți în aer. Sigur e ceva vrăjitorie la mijloc.
Experiență.
Da, sigur. Mai bine du-te și împarte clătitele tuturor.''')
put('10_ma',3,'''Clătite.
Știi cât de greu e să găsești strategii pe ture noi pe care să le jucăm?
Aproape tot ce-a produs omenirea e fie o continuare de mântuială, fie o imitație de căcat.
Eu tot aș vrea să le joc.
Și eu, din păcate.
O să ne trebuiască mult alcool.''')
put('10_mo',3,'''Clătite.
...
Citești... o comedie romantică?
N-am auzit de "romantismul" ăsta. E cel mai pervers lucru pe care l-am văzut vreodată.
Oare am procedat greșit în tot timpul ăsta?
Ce, vrei să ieșim la o întâlnire?
Am știut mereu că ești un degenerat pervers.''')
put('10_pm',4,'''Clătite și cafea.
...
Aha! Nu mai ești "Demonița Obosită".
E iar supraextrasă?
O, nu... De fapt, e chiar bună. De data asta ai și filtrat-o cum trebuie.
Ține-o tot așa și poate supraviețuiești zilei fără degete rupte.
Da...
Dar nu te sfii să dai greș. Spitalul de aici s-a dovedit destul de competent până acum.
Următoarea la 5:15pm, espresso dublu, da?
Tu trebuie să ții minte. Nu eu.''')
put('10_xx',3,'''Clătite.
INTRUȘII VOR SĂ NE INVADEZE DOMENIUL! SĂ SCAP DE EI?
Nu-i nevoie. Mă ocup eu.
Sigur, distracție plăcută.''')
put('10_zd',3,'''Clătite.
Sigur. Dar mi-ar prinde bine un foc.
Nu se fumează în casă.
Altfel ce? Mă pedepsești? Hai, am fost o fată foarte rea.
Ți-ar plăcea, nu-i așa?
Du-te dracu'.''')
put('11',5,'''Ce-i asta? A deschis cineva, în sfârșit, un portal?
Salutări, micuțule. Sunt Beelzebub.
Iar tu trebuie să fii alesul. Regele Iadului.
Asta înseamnă... că eu nu sunt decât umila ta slujitoare.
Intră prin această poartă și ocupă tronul care ți se cuvine.
Hei. Ăsta e un portal de exil fără întoarcere?
Căcat.
Beel! Și eu care speram să nu-ți mai văd fața niciodată.
Sentimentul e reciproc, draga mea Lucy.
O veche prietenă de-a ta?
Să nu crezi niciun cuvânt spus de Beelzebub Exilata.
Cel mai periculos fel de demon. Închisă pentru totdeauna în Abis.
Întreab-o pe Justice. Pe atunci ea era Marea Procuroare.
A fost grozav. Păcat că n-ai văzut bătălia aia epică.
Dacă treci prin portal, și sufletul tău va fi întemnițat. Doar nebunia te așteaptă acolo.
Sunt aici de ceva vreme și încă n-am găsit nebunie. Destul de dezamăgitor, sincer.
Puțină nebunie ar fi înviorătoare. Aici nu găsești decât întuneric și singurătate.
Ignoră stârpitura asta. Închid portalul după cină.
Într-o zi voi ieși.
Vom fi pregătite.''')
put('11_1',2,'''Te trezești înconjurat de vid.
Nuanțe de întuneric despre care nici nu știai că există.
Le simți mai degrabă decât le vezi. Văzul nu mai există ca noțiune.
Apoi te îmbolnăvești brusc. De toate bolile cunoscute omului.
Dar nu mori. Nici moartea nu mai există ca noțiune.
Auzi bâzâitul. Mii de muște roiesc în jurul tău.
Apoi te izbește un val înecăcios. Mirosul dulce e copleșitor. Insuportabil...
Dar în anii ce vor urma vei învăța să-l iubești.
Acum ce mai e...
Stai, ce...?
Tu? Cum ai...
...
Pur și simplu nu-mi vine să cred că ai făcut asta.
Chiar ai înghițit prostia aia cu Regele Iadului? Nu, nu poate fi asta. Atunci de ce...
Stai. Nu cred că vreau să știu.
Din moment ce vom rămâne blocați aici o bună bucată de vreme...
Cred că ar trebui să mă prezint cum se cuvine?
Am multe nume. Suverana Molimei, Păzitoarea Descompunerii, Stăpâna Muștelor, cea...
Stai, unde mi-s manierele? Am un oaspete. Ar trebui să mă fac mai prezentabilă.
Așa. Cred că-ți va fi ceva mai comod să vorbești cu mine în forma aceasta.
Unde rămăsesem? A, da...
...cunoscută și ca Stăpâna Muștelor și Regina Stacojie. Încântată de cunoștință.
Bun venit în Abis. Simte-te ca acasă.
Am o idee! Îți voi arăta castelul meu. Cred că o să-ți placă felul în care l-am amenajat.
Da, l-am construit singură. Te-ar surprinde ce se poate face din însăși țesătura întunericului.
Exilul în Abis te împinge spre cele mai ciudate pasiuni.
Hei, abia acum am observat.
Ai adus ceva. Dacă știam că poți, ți-aș fi cerut dulciuri. Demonii adoră zahărul.
Clătite cu ciocolată.
Clătite cu ciocolată.
...
E cea mai frumoasă zi din viața mea.
...
Și aceasta a fost povestea lui Helltaker.
Povestită pentru tine de buna și bătrâna Beelzebub.
Te rog să-mi ierți mica... apariție în propria poveste, la sfârșit.
Știu, știu... Nu trebuia să fie o poveste despre mine. Dar nu m-am putut abține.
Presupun că ai întrebări. Chiar s-a întâmplat? Unde e Helltaker acum?
Poate că TU ești Helltaker?
Doar ai uitat, după atâția ani în Abis.
Sau poate că TU nici nu exiști?
Iar eu sunt doar o biată muscă bătrână care vorbește singură.
Hoho. De dragul poveștii, unele întrebări e mai bine să rămână fără răspuns.
Pe data viitoare.
SFÂRȘIT''')
w['files']['local/m.json']={'34':'Fragment de ritual. Cunoaștere interzisă, fără îndoială.'}
w['files']['local/m1.json']={
'2':'Salutări, micuțule. Te rog, nu mă lua în seamă.',
'3':'Sunt doar eu, buna și bătrâna Beelzebub.',
'9':'Iar povestea lui Helltaker? Interesant...',
'10':'Ai cumva nevoie de o naratoare?',
'11':'Te rog, îngăduie-mi mie. Va fi o plăcere.',
'12':'Te-ai trezit într-o zi cu un vis.',
'13':'Un harem plin de demonițe.',
'14':'Dar nu era un vis ușor de împlinit.',
'15':'Te putea costa viața.',
'16':'"Când e vorba de demonițe, niciun preț nu e prea mare."',
'17':'Ai spus, în timp ce te aventurai în Iad.',
'19':'Am încercat de multe ori. Fără prea mult succes până acum.',
'20':'Te trezești înconjurat de vid.',
'21':'Apasă [ENTER or A] pentru a continua.',
'23':'Mai dorești ceva?'}
w['files']['localHM/hm_8.json']['18']='SFÂRȘIT'
t=compile_wording(source,w,'ro',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
