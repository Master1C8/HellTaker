from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''NAPRAWDĘ MYŚLAŁEŚ, ŻE MOŻESZ TAK PO PROSTU ODEJŚĆ?
PO TYM WSZYSTKIM, CO ZROBIŁEŚ?
Poczułeś na skórze kąśliwy chłód łańcuchów. Potem ogień, który wypalał ciało aż do kości.
Jakbyś umarł tysiącem śmierci. A jednak, gdy płomienie opadły... jakimś cudem wciąż żyłeś.
DOPIERO CIĘ ZNALAZŁAM, INTRUZIE!
WIĘC JESZCZE MI TU NIE UMIERAJ.
SPĘDZIMY ZE SOBĄ MNÓSTWO CZASU, TY I JA.
ROZPALIĆ MASZYNĘ GRZECHU! NIECH NASTANIE CIERPIENIE!''')
put('9_1',5,'''JAK CI SIĘ PODOBA MASZYNA GRZECHU, INTRUZIE?
PODDAJ SIĘ I DAJ SIĘ JEJ POCHŁONĄĆ!
Nie, czekaj! Nie poddawaj się! Musisz nas stąd wydostać!
A ja wciąż czekam na swoją kawę.
PORZUĆCIE NADZIEJĘ! JEGO LOS JEST PRZESĄDZONY!
Judgement, kochana. Ten człowiek może o tym nie wiedzieć, ale należy do mnie. Mogłabyś go nie uszkodzić?
CISZA! PRAWDZIWA PRACA DOPIERO SIĘ ZACZNIE!''')
put('9_2',5,'''ŁAŃCUCHY, KTÓRE CIĘ WIĘZĄ, POWSTAŁY Z TEGO, CO CIĘ TU SPROWADZIŁO.
TWOJE EGO. TWOJA CHCIWOŚĆ. TWOJA ŻĄDZA. SAM JESTEŚ SWOIM KATEM.
Dość! Najwyższa Prokuratorko, rozkazuję ci natychmiast przestać!
ŻADNA WŁADZA NIE STOI PONAD KARĄ!
Tak trzymaj, Judgement! Idziesz jak burza!
Tak, proszę kontynuować. Jak dotąd zasługuje to na A+.
Przecież to ja jestem cholerną Królową Piekła! Czemu nikt nigdy mnie nie słucha?''')
put('9_3',5,'''NAPRAWDĘ MYŚLISZ, ŻE ZDOŁASZ ZERWAĆ TE KAJDANY?
WIEDZ, ŻE... NADZIEJA PROWADZI DO ROZCZAROWANIA, A ROZCZAROWANIE DO ROZPACZY.
ŁAŃCUCHY ROZPACZY SĄ NAJROZKOSZNIEJSZE.
Chyba ciąży na tobie klątwa, Malinko. Dopiero znalazłaś drugiego nerda, a już po nim.
Znając moje szczęście, i tak grał Nekropolią.
Jednak powinnam była zatrzymać go dla siebie...
TAK! ŻAŁUJ WSZYSTKIEGO, CO KIEDYKOLWIEK ZROBIŁEŚ!
Uwielbiam twoją fryzurę.
Ten strój jest zabójczy! Dziesięć na dziesięć!
KŁAAAAAAMSTWA! NIE OCALĄ CIĘ PRZED LOSEM!
Wiem. Dlatego mogę być szczery.
Pazury też bardzo mi się podobają!
NAPRAWDĘ? W TAKIM RAZIE DZIĘKUJĘ! CHYBA?
A TERAZ WRACAJMY DO CIERPIENIA!''')
put('9_4',2,'''OSTATNIE SŁOWA, ZANIM ZACZNIE SIĘ PRAWDZIWY BÓL?
Żałuję tylko, że nie poszukałem cię wcześniej.
Dla kary z twojej ręki warto popełnić każdy grzech.
SKOŃCZ Z TYMI TANIMI POCHLEBSTWAMI! UTRUDNIASZ MI PRACĘ!
Ale cholera, masz niesamowite oczy.
Mówiłem już, jak bardzo podobają mi się twoje włosy?
Słuchaj. Tak naprawdę nie chcę tego robić. Ale pakt został przypieczętowany. Nic nie zapobiegnie twojemu potępieniu.
Jednak... mogłabym odroczyć twoje męki o kilka lat, jeśli odejdziesz i nigdy więcej nie zakłócisz spokoju Piekła.
Nasze losy są splecione. Ja cię zabiję, a ty będziesz cierpiał. Ale nie musi to nastąpić dzisiaj...
WIĘC UZNAJ, ŻE MASZ SZCZĘŚCIE, I ZEJDŹ MI Z OCZU!
...
... ...
... ... ...
POWIEDZIAŁAM, ŻE MOŻESZ ODEJŚĆ! WYNOŚ SIĘ!
CO? CHCESZ MNIE ZAPROSIĆ DO SWOJEGO HAREMU? NIE BĄDŹ ŚMIESZNY!
Chcesz dzielić dach z nieśmiertelnym wcieleniem bólu, które przysięgło krwią zamęczyć cię na śmierć?
Nie wyobrażam sobie inaczej.
Uwierz mi, mam już gorsze w swoim haremie.
Czekaj. Mówisz poważnie?
Skoro i tak tak daleko odeszliśmy od właściwego rytuału, mogę spróbować.''')
put('9h',3,'''Jeśli nie dajesz rady, pomiń to w menu pauzy. Nie chcę tu siedzieć cały dzień.
Spójrz tylko na ten bałagan. Wygląda na to, że dawno nikt nie korzystał z bramy Piekła...
Aż się zastanawiam, jak w ogóle się tu dostałeś.
Wygląda na to, że potrafi czynić cuda. W końcu jakoś wyciągnął cię z biura.
To prawda. Jest pierwszym, który nie przyjął oferty zostania niewolnikiem.
Przez chwilę miałam nadzieję, że to TOBIE zaproponuje bycie niewolnicą.
Justice... Nie podsuwaj ludziom pomysłów, przez które zginą.
Och, daj spokój. Na pewno spodobałoby ci się odgrywanie pokojówki.''')
t=compile_wording(source,w,'pl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
