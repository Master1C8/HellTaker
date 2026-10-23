from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/ro');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Ai prefera să începem de la început?
Sau să trec la părțile de mai târziu ale poveștii?
Începe ca majoritatea poveștilor.
Protagonistul se trezește într-o zi cu un vis.
Dar este un coșmar febril.
Trupul și mintea nu-i mai aparțin.''')
put('hm_1',4,'''S-a trezit încă unul! Și ce exemplar chipeș!
Tu mi-ai făcut asta? Explică-te imediat!
Încerc să creez fuziunea perfectă dintre om și demon.
Să supunem trupul acela delicios următoarei probe, ce zici?
Începe faza 2, Lucy.
Cum doriți, Loremaster.''')
put('hm_2',4,'''Rata mortalității la următoarea probă e destul de brutală. Dar nu-ți face griji, am mari speranțe în tine.
Ajunge! Eliberează-mă sau îți arăt eu ce înseamnă suferința ADEVĂRATĂ!
Conform datelor, ești Subiectul 66 din al 6-lea lot experimental. Foarte promițător.
Trei de șase. Da. Asemenea numere au putere. Dacă poate cineva să-mi treacă examenul, tu ești acela.
Îmi permiteți să vorbesc, Loremaster?
Da, Lucy? Ce este?
Subiectul 66 a murit ieri. Acesta este Subiectul 67.
Ei bine, mulțumesc că mi-ai spulberat speranțele.''')
put('hm_3',4,'''Încă trăiești, Subiectul nu-66?
Vin după tine și, dacă crezi că mă opresc jucăriile tale, te înșeli amarnic!
Sigur, cum zici tu. Cum șansele tale de supraviețuire sunt astronomic de mici, pot să-ți spun un secret...
Vezi tu, nu sunt o demoniță adevărată. De fapt, sunt un înger.
Proiectul meu de cercetare cerea să mă deghizez în demoniță și să urc în vârful ierarhiei Iadului.
Te-ar surprinde cât de ușor a fost să preiau controlul asupra Iadului.
Mi-au subestimat curiozitatea. Nu-i așa, Lucy?
...''')
put('hm_4',3,'''Am comis nenumărate atrocități, e adevărat. Dar totul a fost în numele științei.
Ca fiecare păcat să poată fi analizat, documentat și arhivat... Poate chiar vindecat într-o zi...
Asta deosebește îngerii de demoni. Motivația din spatele faptelor.
Vorbește singură în continuare, diavolițo. Curând îmi voi încleșta mâinile în jurul gâtului tău.
Nu crezi că sunt înger, așa-i?
Ți-aș arăta aureola... Dacă aș ști unde am pus-o.
Stai puțin... Nu cumva am-
Nu, nu, nu! Imposibil. Sigur am lăsat-o în celălalt halat.
Următorul test e deosebit de sadic. Distracție plăcută.''')
put('hm_5',4,'''Să mă ia naiba! Te descurci bine pentru un număr diferit de 66. Până acum meriți un zece cu felicitări.
Îți dai seama că pot oricând să sar peste puzzle-uri din meniu, nu?
Aproape că mă simt din nou tânără. O studentă angelică naivă, scriind o teză despre Păcatul Modern.
Desigur, până acum am cercetat exhaustiv toate păcatele din istoria consemnată. De zece ori.
Și tot transpiră ca o adolescentă în călduri la cea mai mică aluzie.
Lucy, te rog. Ți-am spus să ceri voie înainte să-ți bați joc de mine.''')
put('hm_6',3,'''Sfinte ceruri, nu-mi vine să cred. Chiar ai ajuns în faza finală. Niciun alt subiect n-a ajuns atât de departe.
Avem plăcinte cu mere. Îți plac? Treci această ultimă probă și toate plăcintele cu mere sunt ale tale!
Vrei altă răsplată? Spune ce vrei și e a ta!
Îți voi lua tot ce ai mai drag. Cred că încep cu demonița aia îngâmfată de menajeră.
O! Văd că știi ce-i bun în viață!
Pot confirma că Lucy e cea mai bună dintre toate.
E inteligentă, harnică și încearcă să mă asasineze doar de două ori pe săptămână.
Și nici să nu mă pornești despre calitatea clătitelor ei.
Dar mă tem că n-o poți avea. N-aș renunța niciodată la fata mea preferată.''')
put('hm_7',5,'''Ai trecut.
În sfârșit am reușit.
Am păcătuit cu succes împotriva creației înseși.
Fantastic. Acum treci la partea în care predai plăcintele cu mere, bine?
Plăcintele cu mere pe care ți le-am promis? Ne-am entuziasmat puțin prea tare și le-am mâncat deja.
Iar când spun "noi", mă refer la Lucy.
...
Trebuie să aștepți până când cercetătoarea noastră șefă în plăcinte cu mere mai face câteva.
Plăcinta cu mere e gata!
Vorbești de lup. Justice e o binecuvântare care nu încetează să ne bucure.
N-aș fi putut spune mai bine.
Ei, haideți, fetelor.
Sper să vă înecați cu ele, vrăjitoare nebune!
Poftim plăcinta cu mere. Ai meritat-o.
Lucy, fii drăguță și adu-ne și niște cafea.
Subiectul 67, ești primul exemplar sănătos și stabil al unei noi specii de demon.
Nici nu-ți imaginezi câte putem învăța de la tine.
Iar eu vreau să aflu TOTUL.''')
put('hm_8',4,'''Așa.
Acum arăți ca un demon chipeș în toată regula.
Te amuză umilirea mea, drăcușoară nenorocită?
Hai, nu fi așa. Îți stă bine. Serios.
Oricum n-ai prea multe opțiuni vestimentare. Acum ești proprietatea micului nostru "înger".
Ca tot Iadul, de altfel. E o rușine nenorocită.
Într-o zi îmi voi recăpăta coroana. Ține minte ce-ți spun.
Dar mă întreb... Când va veni vremea, vei fi de partea mea sau de partea ei?
...
Pe mine mă cunoaște bine. Dar pe tine nu te cunoaște.
Poți fi imprevizibil și, prin urmare, util.
Gândește-te la ce ți-am spus, bine?
Îmi amintești de un bărbat pe care l-am cunoscut cândva.
Oare ce mai face acum?''')
t=compile_wording(source,w,'ro',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
