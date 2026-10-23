from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('10',1,'''Tak oto twoja podróż dobiegła końca.
Udało ci się wyprowadzić dziewczyny z Piekła.
Odtąd znano cię jako Helltakera.
Nie było to jednak łatwe życie.
Z pewnością miało być krótkie i pełne cierpienia.
Ale życie jest pełne cierpienia niezależnie od tego, jak je przeżyjesz.
Więc równie dobrze możesz przy tym trochę się zabawić.''')
put('10_az',3,'''Naleśniki.
Jak długo już tu jestem?
Kilka tygodni.
Mam wrażenie, że wieczność.
To, co widziałam...
To, co robiłam...
Mogłabym napisać o tym znakomitą pracę, ale nikt by mi nie uwierzył. To zbyt surrealistyczne.
Och...
A moje badania ledwie musnęły powierzchnię. Dołączysz dziś do moich studiów?
Za dużo się uczysz. Jedz naleśniki.''')
put('10_ce',3,'''Naleśniki.
Narozrabiałyśmy.
Znowu nękałyście sąsiadów? Co zrobiłyście?
...
Czemu przed drzwiami stoi policja?''')
put('10_ed',3,'''Policja! Otwierać drzwi.
Otwórz. (koniec gry)
Nie otwieraj.
Wiemy, że tam jesteś! Otwieraj, NATYCHMIAST!
Naleśniki?
Och, dziękujemy. Ale nadal mamy pytania.
...
I taka była historia Helltakera.
Opowiedziana wam przez starą, dobrą Beelzebub.
Dość niemądra opowiastka, wiem.
Szczerze mówiąc... wręcz odrażająca.
Okropna historia o okropnych ludziach.
Ale może... sprawiła ci trochę radości.
Może raz czy dwa się zaśmiałeś?
Tak czy inaczej... dziękuję, że dotrzymałeś towarzystwa tej starej musze.
Do następnego razu.
KONIEC''')
put('10_ju',3,'''Naleśniki.
Odjazd. Ale mam pytanie.
Wal śmiało.
Dziewczyny mówią, że nigdy nie zdejmujesz okularów. Czemu?
Mógłbym zapytać cię o to samo.
Och, ja? Bo jestem niewidoma.
Taka moja historia. Podzielisz się swoją?
Może kiedyś...
No weź. Dziewczyny już robią zakłady.
Stracę 10 dolców, jeśli nie strzelasz laserami z oczu.''')
put('10_lu',3,'''Widzę, że kolejna porcja naleśników gotowa.
I są taaakie dobre...
Dzięki za pomoc.
Nie ma o czym mówić. Tyle mogę zrobić.
Ale muszę przyznać, że nadal nie wiem, jak za każdym razem udaje ci się zrobić je idealnie cienkie.
I to, jak obracasz je w powietrzu. Muszą w tym być jakieś czary.
Doświadczenie.
Tak, jasne. Lepiej idź rozdać wszystkim naleśniki.''')
put('10_ma',3,'''Naleśniki.
Wiesz, jak trudno znaleźć nowe turowe gry strategiczne, w które moglibyśmy pograć?
Prawie wszystko, co stworzyła ludzkość, to albo odwalona na pół gwizdka kontynuacja, albo gówniana podróbka.
I tak chętnie bym w nie pograł.
Niestety ja też.
Będziemy potrzebować dużo alkoholu.''')
put('10_mo',3,'''Naleśniki.
...
Czytasz... komedię romantyczną?
Nigdy wcześniej nie słyszałam o tym całym "romantyzmie". To najbardziej zboczona rzecz, jaką widziałam.
Może przez cały ten czas źle się za to zabierałam?
Co, chcesz iść na randkę?
Zawsze wiedziałam, że jesteś zboczonym degeneratem.''')
put('10_pm',4,'''Naleśniki i kawa.
...
Ach! Już nie "Zmęczona Demonka".
Znowu zbyt mocno zaparzona?
Och, nie... Właściwie jest całkiem dobra. Tym razem nawet porządnie ją przefiltrowałeś.
Tak trzymaj, a może przeżyjesz ten dzień bez połamanych palców.
Ta...
Ale śmiało możesz coś zepsuć. Miejscowy szpital jak dotąd całkiem dobrze sobie radzi.
Następna o 5:15pm, podwójne espresso, tak?
To twoim zadaniem jest pamiętać. Nie moim.''')
put('10_xx',3,'''Naleśniki.
INTRUZI PRÓBUJĄ WEDRZEĆ SIĘ DO NASZEJ DOMENY! MAM SIĘ ICH POZBYĆ?
Nie trzeba. Zajmę się tym.
Jasne, baw się dobrze.''')
put('10_zd',3,'''Naleśniki.
Jasne. Ale przydałby mi się ogień.
W domu się nie pali.
Bo co? Ukarzesz mnie? No dalej, byłam bardzo niegrzeczną dziewczynką.
To by ci się spodobało, prawda?
Pierdol się.''')
put('11',5,'''Co to? Czy ktoś wreszcie otworzył portal?
Witaj, maleńki. Jestem Beelzebub.
A ty musisz być wybrańcem. Królem Piekła.
To znaczy... że jestem jedynie twoją pokorną służką.
Przejdź przez tę bramę i zajmij należny ci tron.
Hej. Czy to portal wygnania bez powrotu?
Kurwa.
Beel! A miałam nadzieję, że już nigdy nie zobaczę twojej gęby.
Z wzajemnością, moja droga Lucy.
Twoja stara znajoma?
Nie wierz ani słowu Beelzebub Wygnanej.
Najniebezpieczniejszy rodzaj demona. Na zawsze uwięziona w Otchłani.
Zapytaj Justice. Była wtedy Najwyższą Prokuratorką.
Było odjazdowo. Szkoda, że nie widziałeś tej epickiej bitwy.
Jeśli przejdziesz przez portal, twoja dusza też zostanie uwięziona. Czeka tam na ciebie tylko szaleństwo.
Jestem tu już od dawna i jeszcze nie znalazłam żadnego szaleństwa. Doprawdy rozczarowujące.
Odrobina obłędu byłaby ożywcza. Można tu znaleźć tylko ciemność i samotność.
Zignoruj tego szkodnika. Zamknę portal po kolacji.
Pewnego dnia się wydostanę.
Będziemy gotowe.''')
put('11_1',2,'''Otacza cię pustka.
Odcienie mroku, o których istnieniu nie miałeś pojęcia.
Raczej je czujesz, niż widzisz. Wzrok przestał mieć znaczenie.
Nagle dopadają cię choroby. Wszystkie znane człowiekowi.
Ale nie umierasz. Śmierć też przestała mieć znaczenie.
Słyszysz brzęczenie. Wokół ciebie roją się tysiące much.
Potem uderza cię mdląca fala. Słodki zapach przytłacza. Jest nie do zniesienia...
Lecz przez nadchodzące lata nauczysz się go kochać.
Co znowu...
Zaraz, co...?
Ty? Jak ty...
...
Nie mogę uwierzyć, że naprawdę to zrobiłeś.
Naprawdę uwierzyłeś w te bzdury o Królu Piekła? Nie, to niemożliwe. Więc dlaczego...
Czekaj. Chyba wcale nie chcę wiedzieć.
Skoro utknęliśmy tu na najbliższą przyszłość...
Chyba wypadałoby się należycie przedstawić?
Mam wiele imion. Władczyni Zarazy, Strażniczka Rozkładu, Pani Much, Ta...
Zaraz, gdzie moje maniery? Mam gościa. Powinnam zadbać o wygląd.
Proszę. Myślę, że z tą postacią będzie ci się nieco wygodniej rozmawiało.
Na czym skończyłam? Ach, tak...
...znana również jako Pani Much i Królowa Karmazynowa. Miło mi cię poznać.
Witaj w Otchłani. Czuj się jak u siebie.
Mam pomysł! Oprowadzę cię po moim zamku. Myślę, że spodoba ci się, co zrobiłam z tym miejscem.
Owszem, sama go zbudowałam. Zdziwiłbyś się, co można zrobić z samej materii ciemności.
Wygnanie do Otchłani skłania do szukania najdziwniejszych hobby.
Hej, właśnie zauważyłam.
Coś ze sobą przyniosłeś. Gdybym wiedziała, że możesz, poprosiłabym o słodycze. Demony uwielbiają cukier.
Czekoladowe naleśniki.
Czekoladowe naleśniki.
...
To najlepszy dzień mojego życia.
...
I taka była historia Helltakera.
Opowiedziana wam przez starą, dobrą Beelzebub.
Wybacz, że na końcu... wplotłam w nią samą siebie.
Wiem, wiem... To nie miała być opowieść o mnie. Ale nie mogłam się powstrzymać.
Pewnie masz pytania. Czy to naprawdę się wydarzyło? Gdzie teraz jest Helltaker?
Może to TY jesteś Helltakerem?
Po prostu zapomniałeś po tylu latach w Otchłani.
A może TY w ogóle nie istniejesz?
A ja jestem tylko biedną, starą muchą, która mówi do siebie.
Ho, ho. Dla dobra opowieści lepiej pozostawić pewne pytania bez odpowiedzi.
Do następnego razu.
KONIEC''')
w['files']['local/m.json']={'34':'Fragment rytuału. Bez wątpienia zakazana wiedza.'}
w['files']['local/m1.json']={
'2':'Witaj, maleńki. Nie zwracaj na mnie uwagi.',
'3':'To tylko ja, stara, dobra Beelzebub.',
'9':'Znowu historia Helltakera? Ciekawe...',
'10':'Czy przypadkiem nie potrzebujesz narratorki?',
'11':'Och, proszę, pozwól mi. Z przyjemnością.',
'12':'Pewnego dnia obudziłeś się z marzeniem.',
'13':'O haremie pełnym demonek.',
'14':'Nie było to jednak łatwe marzenie do spełnienia.',
'15':'Mogło kosztować cię życie.',
'16':'"Gdy chodzi o demonki, żadna cena nie jest zbyt wysoka."',
'17':'Powiedziałeś, wyruszając w głąb Piekła.',
'19':'Próbowałam wiele razy. Jak dotąd bez większych sukcesów.',
'20':'Otacza cię pustka.',
'21':'Naciśnij [ENTER or A], aby kontynuować.',
'23':'Czy pragniesz czegoś jeszcze?'}
w['files']['localHM/hm_8.json']['18']='KONIEC'
t=compile_wording(source,w,'pl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
