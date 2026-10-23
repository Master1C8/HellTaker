from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/ro');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''CHIAR CREDEAI CĂ POȚI PLECA PUR ȘI SIMPLU?
DUPĂ TOT CE AI FĂCUT?
Ai simțit frigul mușcător al lanțurilor pe piele. Apoi focul, arzându-ți carnea de pe oase.
Ai simțit că mori de o mie de ori. Dar când flăcările s-au potolit... cumva, încă erai viu.
ABIA TE-AM GĂSIT, INTRUSULE!
AȘA CĂ NU-MI MURI ÎNCĂ.
VOM PETRECE MULT TIMP ÎMPREUNĂ, TU ȘI CU MINE.
APRINDEȚI MAȘINA PĂCATULUI! SUFERINȚA TREBUIE PRICINUITĂ!''')
put('9_1',5,'''CUM ÎȚI PLACE MAȘINA PĂCATULUI, INTRUSULE?
RENUNȚĂ ȘI LAS-O SĂ TE MISTUIE!
Nu, stai! Nu renunța! Trebuie să ne scoți de aici!
Iar eu încă îmi aștept cafeaua.
LEPĂDAȚI SPERANȚA! SOARTA LUI E PECETLUITĂ!
Judgement, draga mea. Omul acesta poate nu știe, dar îmi aparține. Ai putea să nu mi-l strici, te rog?
TĂCERE! ADEVĂRATA MUNCĂ E PE CALE SĂ ÎNCEAPĂ!''')
put('9_2',5,'''LANȚURILE CARE TE LEAGĂ SUNT FĂCUTE DIN CELE CE TE-AU ADUS AICI.
ORGOLIUL TĂU. LĂCOMIA TA. DESFRÂUL TĂU. EȘTI PROPRIUL TĂU CĂLĂU.
Ajunge! Mare Procuroare, îți ordon să te oprești imediat!
NICIO AUTORITATE NU E MAI PRESUS DE PEDEAPSĂ!
Continuă, Judgement! Ești pe val!
Da, te rog, continuă. Până acum e de zece cu felicitări.
Eu ar trebui să fiu afurisita de Regină a Iadului! De ce nu mă ascultă nimeni niciodată?''')
put('9_3',5,'''CHIAR CREZI CĂ POȚI SCĂPA DIN ACESTE CĂTUȘE?
AFLĂ CĂ... SPERANȚA DUCE LA DEZAMĂGIRE, IAR DEZAMĂGIREA LA DISPERARE.
LANȚURILE DISPERĂRII SUNT CELE MAI ÎNCÂNTĂTOARE.
Sigur ești blestemată, Malinka. Abia ai găsit un alt tocilar și deja e terminat.
La norocul meu, oricum juca cu Necropolis.
Trebuia să-l păstrez numai pentru mine...
DA! REGRETĂ TOT CE AI FĂCUT VREODATĂ!
Îmi place la nebunie cum ți-ai aranjat părul.
Ținuta asta e mortală! Zece din zece!
MINCIUUUUNI! NU TE VOR SALVA DE SOARTA TA!
Știu. De aceea pot fi sincer.
Îmi plac mult și ghearele!
SERIOS? ÎN CAZUL ĂSTA, MULȚUMESC! CRED?
ACUM SĂ REVENIM LA SUFERINȚĂ!''')
put('9_4',2,'''ULTIMELE CUVINTE ÎNAINTE SĂ ÎNCEAPĂ ADEVĂRATA DURERE?
Regret doar că nu te-am căutat mai devreme.
Dacă tu mă pedepsești, toate păcatele merită.
TERMINĂ CU LINGUȘELILE IEFTINE! ÎMI ÎNGREUNEZI MUNCA!
Dar, fir-ar, ce ochi minunați ai.
Ți-am spus cât de mult îmi place părul tău?
Ascultă. Nu prea vreau să fac asta. Dar pactul e pecetluit. Nimic nu-ți mai poate împiedica osânda.
Totuși... aș putea să-ți amân chinul câțiva ani, dacă pleci și nu mai tulburi niciodată Iadul.
Destinele noastre sunt legate. Eu te voi ucide, iar tu vei suferi. Dar nu trebuie să fie astăzi...
AȘA CĂ SOCOTEȘTE-TE NOROCOS ȘI DISPARI DIN FAȚA MEA!
...
... ...
... ... ...
AM SPUS CĂ EȘTI LIBER SĂ PLECI! DISPARI!
CE? VREI SĂ MĂ INVIȚI ÎN HAREMUL TĂU? NU FI RIDICOL!
Ai locui cu o întruchipare nemuritoare a durerii, care a jurat cu sânge să te tortureze până la moarte?
Nici n-aș vrea altfel.
Crede-mă, am deja mai rău în harem.
Stai. Vorbești serios?
Dacă tot ne-am abătut atât de mult de la ritual, aș putea să încerc.''')
put('9h',3,'''Dacă nu reușești, sari peste din meniul de pauză. N-am chef să stau aici toată ziua.
Ia uite ce dezordine. Se pare că n-a mai folosit nimeni poarta Iadului de ceva vreme...
Mă întreb cum ai ajuns tu aici, de fapt.
Se pare că poate face minuni. Doar a reușit cumva să te scoată din birou.
Adevărat. E primul care n-a acceptat oferta de sclavie.
Pentru o clipă am sperat că o să-ți ofere ȚIE să-i fii sclavă.
Justice... Nu le da oamenilor idei care îi vor costa viața.
Hai, nu fi așa. Sigur ți-ar plăcea să joci rolul de menajeră.''')
t=compile_wording(source,w,'ro',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
