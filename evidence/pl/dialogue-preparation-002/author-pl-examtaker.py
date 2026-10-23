from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pl');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Wolisz zacząć od początku?
Czy mam przejść do dalszej części opowieści?
Zaczyna się tak jak większość opowieści.
Pewnego dnia bohater budzi się ze snu.
Lecz jest to gorączkowy koszmar.
Jego ciało i umysł nie należą już do niego.''')
put('hm_1',4,'''Kolejny się obudził! I to jaki przystojny okaz.
To ty mi to zrobiłaś? Natychmiast się wytłumacz!
Próbuję stworzyć idealne połączenie człowieka i demona.
Poddajmy to smakowite ciało następnej próbie, dobrze?
Rozpocznij fazę 2, Lucy.
Jak pani sobie życzy, Loremaster.''')
put('hm_2',4,'''Śmiertelność podczas następnej próby jest dość brutalna. Ale nie martw się, wiążę z tobą wielkie nadzieje.
Dość tego! Uwolnij mnie albo pokażę ci, jak wygląda PRAWDZIWE cierpienie!
Według danych jesteś Obiektem 66 z 6. partii eksperymentalnej. To bardzo obiecujące.
Trzy szóstki. Tak. W takich liczbach tkwi moc. Jeśli ktokolwiek zdoła zdać mój egzamin, to właśnie ty.
Czy mogę zabrać głos, Loremaster?
Tak, Lucy? O co chodzi?
Obiekt 66 zmarł wczoraj. To Obiekt 67.
No, dziękuję za zrujnowanie moich nadziei.''')
put('hm_3',4,'''Wciąż żyjesz, Obiekcie nie-66?
Idę po ciebie, a jeśli myślisz, że twoje zabawki mnie powstrzymają, to grubo się mylisz!
Tak, tak, jak sobie chcesz. Skoro twoje szanse przeżycia są astronomicznie małe, mogę ci zdradzić sekret...
Widzisz, nie jestem prawdziwą demonką. Tak naprawdę jestem aniołem.
Mój projekt badawczy wymagał przebrania się za demonkę i wspięcia na szczyt piekielnej hierarchii.
Zdziwiłbyś się, jak łatwe okazało się przejęcie Piekła.
Nie docenili mojej ciekawości. Prawda, Lucy?
...''')
put('hm_4',3,'''Popełniłam niezliczone okrucieństwa, to prawda. Ale wszystko w imię nauki.
By można było przeanalizować, udokumentować i zarchiwizować wszelki grzech... Może nawet kiedyś go wyleczyć...
To właśnie odróżnia anioły od demonów. Motywacja stojąca za czynami.
Gadaj sobie dalej, potworze. Już niedługo zacisnę dłonie na twojej szyi.
Nie wierzysz, że jestem aniołem, prawda?
Pokazałabym ci aureolę... Gdybym tylko wiedziała, gdzie ją położyłam.
Chwileczkę... Czy ja przypadkiem nie-
Nie, nie, nie! To niemożliwe. Musiałam ją zostawić w drugim fartuchu.
Następny test jest wyjątkowo sadystyczny. Baw się dobrze.''')
put('hm_5',4,'''Niech mnie diabli! Jak na numer inny niż 66 radzisz sobie całkiem nieźle. Jak dotąd zasługujesz na A+.
Zdajesz sobie sprawę, że zawsze mogę pominąć zagadki w menu?
Czuję się prawie, jakbym znów była młoda. Naiwna anielska studentka pisząca pracę o Współczesnym Grzechu.
Oczywiście od tamtej pory gruntownie zbadałam wszystkie grzechy w udokumentowanej historii. Dziesięciokrotnie.
A mimo to na widok byle dwuznaczności wciąż poci się jak napalona nastolatka.
Lucy, proszę. Mówiłam, żebyś pytała o pozwolenie, zanim mnie wyśmiejesz.''')
put('hm_6',3,'''Wielkie nieba, nie wierzę. Naprawdę dotarłeś do ostatniej fazy. Żaden inny obiekt nie zaszedł tak daleko.
Mamy szarlotki. Lubisz szarlotki? Przejdź tę ostatnią próbę, a dostaniesz wszystkie szarlotki!
Chcesz jakiejś innej nagrody? Tylko powiedz, a będzie twoja!
Odbiorę ci wszystko, co jest ci drogie. Chyba zacznę od tej twojej zadowolonej z siebie demonicznej pokojówki.
Och! Widzę, że wiesz, co w życiu dobre!
Potwierdzam, Lucy jest absolutnie najlepsza.
Jest bystra, pracowita i próbuje mnie zamordować tylko dwa razy w tygodniu.
A o jakości jej naleśników mogłabym mówić bez końca.
Ale obawiam się, że jej nie dostaniesz. Nigdy nie oddałabym mojej najlepszej dziewczyny.''')
put('hm_7',5,'''Zdałeś.
Wreszcie nam się udało.
Z powodzeniem popełniłyśmy grzech przeciwko samemu stworzeniu.
Fantastycznie. A teraz przejdź do części, w której oddajesz szarlotki, dobra?
Te szarlotki, które ci obiecałam? Trochę nas poniosło i już je zjadłyśmy.
A kiedy mówię "my", mam na myśli Lucy.
...
Musisz poczekać, aż nasza główna badaczka szarlotek upiecze więcej.
Szarlotka gotowa!
O wilku mowa. Justice to dar, który wciąż przynosi nowe dobrodziejstwa.
Lepiej bym tego nie ujęła.
Oj, dziewczyny, zawstydzacie mnie.
Obyście się nimi udławiły, szalone wiedźmy!
Oto twoja szarlotka. Zasłużyłeś na nią.
Lucy, bądź kochana i przynieś nam też kawę.
Obiekcie 67, jesteś pierwszym zdrowym i stabilnym przedstawicielem nowego gatunku demonów.
Nie masz pojęcia, ile możemy się dzięki tobie nauczyć.
A ja chcę się dowiedzieć WSZYSTKIEGO.''')
put('hm_8',4,'''No proszę.
Teraz wyglądasz jak prawdziwy, przystojny demon.
Bawi cię moje upokorzenie, nędzna diablico?
Och, daj spokój. Do twarzy ci w tym. Naprawdę.
I tak nie masz wielkiego wyboru, w co się ubierać. Należysz teraz do naszego "aniołka".
Zresztą tak jak całe Piekło. To cholerna hańba.
Pewnego dnia odzyskam koronę. Zapamiętaj moje słowa.
Zastanawiam się jednak... Gdy nadejdzie ten dzień, staniesz po mojej stronie czy po jej?
...
Mnie zna dobrze. Ale ciebie nie zna.
Możesz być nieprzewidywalny, a więc przydatny.
Przemyśl to, co powiedziałam, dobrze?
Przypominasz mi pewnego mężczyznę, którego kiedyś znałam.
Ciekawe, jak mu się teraz wiedzie.''')
t=compile_wording(source,w,'pl',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
