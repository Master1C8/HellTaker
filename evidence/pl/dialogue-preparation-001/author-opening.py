from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pl');assert not p.exists()
g=Path('data/games/helltaker/locales/pl.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/pl.json')['localeSha256']
w={'locale':'pl','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, Zmęczona Demonka',
'Azazel, the Curious Angel':'Azazel, Ciekawski Anioł',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, Potrójna Demonka',
'Police':'Policja',
'Justice, the Awesome Demon':'Justice, Odjazdowa Demonka',
'Lucifer, the CEO of Hell':'Lucifer, Dyrektorka Generalna Piekła',
'Malina, the Sour Demon':'Malina, Zgorzkniała Demonka',
'Modeus, the Lustful Demon':'Modeus, Lubieżna Demonka',
'Pandemonica, the Sadistic Demon':'Pandemonica, Sadystyczna Demonka',
'Judgement, the High Prosecutor':'Judgement, Najwyższa Prokuratorka',
'Zdrada, the Bitch Demon':'Zdrada, Demonka-Suka',
'Beelzebub, The Great Fly':'Beelzebub, Wielka Mucha',
'???':'???',
'Ancient Inscription':'Pradawna Inskrypcja',
'Loremaster, the Science Demon':'Loremaster, Demonka Nauki',
'Lucifer, the Maid Demon':'Lucifer, Demonka Pokojówka',
'Subject 67':'Obiekt 67',
'Justice, the Apple Pie Demon':'Justice, Demonka Szarlotki'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Polish glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Pandemonica, Piekielna Obsługa Klienta.
Czym mogę panu służyć?
U mnie coś wymyślimy.
Może to ja mógłbym służyć TOBIE?
Myślał pan, że wyjdzie z Piekła żywy? Co za urojenia.
Ujęła twoją twarz w dłonie i skręciła ci kark z zawodową delikatnością.
Miło, że pan proponuje. Naprawdę przydałaby mi się kawa.
Bez niej nie jestem sobą.''')
put('1h',2,'''Szukasz porady, lecz nie masz kogo zapytać.
Nie znalazłeś jeszcze żadnych uroczych demonek.
A choćbym była nie wiem jak urocza, jestem tylko narratorką.
Znajdź panny godne haremu, a będziesz mógł zamęczać je pytaniami do woli.''')
put('2',2,'''Ty i ja. Teraz.
Zgoda. Bez pytań.
Nie mam czasu. Zbieram dziewczyny.
Zawsze tak mówią... i zawsze próbują uciec.
Na wszelki wypadek muszę ci połamać kolana.
Wyciągnęła młot. Nie zapowiadało się to ładnie.
Harem demonek? Biedny głupcze... Rozerwą cię na strzępy, a ja MUSZĘ to zobaczyć.''')
put('2h',2,'''Skoro podróżujemy razem, równie dobrze mogę wykonywać swoją pracę.
Zauważył pan, ile siły woli pochłania zwiedzanie Piekła? Tutaj, gdy siła woli się kończy, pan umiera.
Chodzenie po kolcach pochłania dwa razy więcej siły woli.
Sztuka polega na tym, by spędzać na kolcach jak najmniej czasu.
Dziękujemy za skorzystanie z Piekielnej Obsługi Klienta.
Jak ocenia pan zadowolenie z udzielonej pomocy w skali od 1 do 10?
Dziękujemy za opinię. Jesteśmy do usług.
Ojej... Jeszcze nigdy nie dostałam dziesiątki...''')
put('3',2,'''Jesteś człowiekiem? Prawdziwym człowiekiem? Prosimy, zabierz nas ze sobą.
Zgoda. Bez pytań.
Robi się zbyt łatwo. Mam pytania.
Tak! Nareszcie! Czas zdeprawować świat śmiertelników!
Potrzebujemy człowieka, żeby przekroczyć bramę Piekła. Nie musisz jednak być w jednym kawałku.
Rzuciły się na ciebie jak wściekłe psy. Z psimi odgłosami włącznie. Było to tak urocze, że dostałeś zawału.''')
put('3h',3,'''Porada? Proste. Pomiń wszystkie zagadki, zbierz wszystkie suki i zajmijmy się tym, do czego służy harem.
Proszę wybaczyć Modeus. Większość demonów jest taka jak ona. Żądzę grzechu mamy we krwi, trudno ją poskromić.
A co do zagadki... Proszę nie tracić zbyt wiele czasu na kopanie tych nieumarłych niewolników, a wszystko pójdzie dobrze.''')
put('4',2,'''Świetnie, kolejni bezmózdzy idioci... Twojej paskudnej gęby jeszcze nie widziałam.
W co ty pogrywasz?
Chętnie bym z tobą pograł.
Cudowne uczucie. Proszę, obrażaj mnie dalej.
Że co... w gry wideo? Jasne, czemu nie. Byle pasowały ci turowe gry strategiczne.
Fantastycznie. Mam szczęście do kolejnych zboczonych masochistów.
Zamachnęła się i z twojego rozszarpanego gardła trysnęła fontanna krwi.''')
put('4h',3,'''Nie wygląda pan na kogoś, kto potrzebuje tu pomocy.
A może chciał pan tylko porozmawiać?
Hej, czujesz to? Pomarańcza, jagody i... wódka?
Nie ma wątpliwości. To musi być Malina.
Udaje niedostępną, ale może ją rozgryziesz.
Wtedy wszyscy razem spędzimy czas i będzie FAJNIE!''')
put('5',2,'''Siema. Słyszałam o twoim haremie. Wchodzę w to.
Czekaj. Coś czuję, że tego pożałuję.
To już właściwie nie harem. Gramy tylko w turowe gry strategiczne.
Ja pierdolę. Pozwól, że skrócę twoje męki.
Obraz zaczął ci się rozmywać. Ostatnie, co dostrzegłeś, to nóż wbity po rękojeść między twoje żebra.
Trudno, i tak idę z tobą. No dalej, spróbuj mnie powstrzymać.''')
put('5h',3,'''Co? Nigdy nie grałeś w rytmiczne dungeon crawlery?
Jeśli rytm kolców ci nie pasuje, pokop trochę kamieni, aż zacznie pasować.
Śmierdzi tu dymem. Zdrada musi być blisko.
O nie... Tylko nie to...''')
put('6',2,'''Wielkie nieba! Co żywy człowiek robi w Piekle? Niezwykłe.
Szukam demonek.
Szukam aniołów.
Niewielu tu znajdziesz. Na szczęście znam lepsze miejsce.
Proszę, chwyć mnie za rękę.
Kto by pomyślał, że kłamstwo zaprowadzi cię do nieba.
Pożegnaj się jednak ze swoim haremem demonek.
Och, ty też? Niech zgadnę, praca o Współczesnym Grzechu? A może Demonologia? Powinniśmy połączyć siły.''')
put('6h',4,'''Nie licz na mnie, jeśli chodzi o podpowiedzi do zagadek. Nie jestem nerdem.
Może idź się zabić na jakichś kolcach. Będzie zabawnie.
Moja siostra zawsze taka jest. Nie wierzę, że ją zaprosiłeś...
No właśnie. Co ci strzeliło do głowy, stary?
Ale dobrze, że zaprosiłeś Malinkę.
Za dużo czasu spędza sama, grając w najbardziej nerdowskie gry, jakie w życiu widziałam.
Możesz się łaskawie zamknąć?
Wiesz, jak ją to podnieca?
Kiedyś, jak ona...
Zabij jedną z nas. Mnie albo ją. Proszę. Szybko.
*ZABIJ OBIE*
*ZABIJ SIĘ*
Proszę dać im spokój. Z czasem pan przywyknie.
Co ty wyprawiasz? Hej! Cze-
Miałeś dość. Postanowiłeś posłuchać rady Zdrady i zabiłeś się na kolcach.''')
put('7',2,'''Ej, rozwiązałeś tę zagadkę? Ale odjazd!
Trochę się namęczyłem. Dołączysz do mojego haremu?
Po prostu pominąłem ją w menu. Dołączysz do mojego haremu?
Nie musisz pytać. Nie przepuściłabym żadnej imprezy.
Sama bym dokładnie tak zrobiła.
Jasne, chodźmy. Im nas więcej, tym weselej, co?''')
put('7h',3,'''Ta wygląda na trudną. Znalezienie idealnej kolejności ruchów może wymagać trochę prób.
Proszę się nie spieszyć. Panna Modeus dzieli się ze mną swoim mocno wypaczonym poglądem na miłość.
...może dojść do przemocy, więc umiar jest ważny. Ludzie umierają, jeśli kochasz ich za mocno.
Fascynujące. Proszę, rozwiń tę myśl. Chcę poznać wszystkie szczegóły.''')
put('8',2,'''Nareszcie się spotykamy. Przeszedłeś wszystkie moje próby i dowiodłeś, że jesteś godzien.
Oddaj mi swoją duszę, a uczynię cię moim najcenniejszym niewolnikiem.
Tak, moja królowo!
Nie, dziękuję. Ale możesz dołączyć do mojego haremu.
Cóż za gorliwa duszyczka...
Gdy uklęknąłeś, pocałowała cię w czoło, a twoje życie rozpłynęło się bez śladu.
Co próbujesz osiągnąć? Myślisz, że podporządkujesz demony swojej woli?
Nazywaj mnie panem. I pytaj o pozwolenie, zanim się odezwiesz.
Mogę zaoferować kawę, turowe gry strategiczne i czekoladowe naleśniki.
Widzę, że muszę ci pokazać, gdzie twoje miejsce.
Wykonała gest dłonią, a cała twoja krew zamieniła się w ocet. Trudno opisać to uczucie.
Naprawdę? To wszystko? Przychodzisz tu i próbujesz mnie przekupić naleśnikami?
Masz szczęście, że mam słabość do naleśników.
Chyba mnie przekonałeś. Ten twój harem może się jednak okazać zabawny.''')
t=compile_wording(source,w,'pl',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
