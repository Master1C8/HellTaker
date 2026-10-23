from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/cs');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Raději bys začal od začátku?
Nebo mám přejít k pozdějším částem příběhu?
Začíná jako většina příběhů.
Hlavní hrdina se jednoho dne probudí se snem.
Je to však horečnatá noční můra.
Jeho tělo ani mysl už mu nepatří.''')
put('hm_1',4,'''Další se probudil! A navíc takový pohledný exemplář.
To tys mi tohle provedla? Okamžitě to vysvětli!
Snažím se vytvořit dokonalé spojení člověka a démona.
Podrobíme to lahodné tělo další zkoušce, co říkáš?
Zahaj fázi 2, Lucy.
Jak si přejete, Loremaster.''')
put('hm_2',4,'''Úmrtnost při další zkoušce je dost krutá. Ale neboj, vkládám do tebe velké naděje.
Dost už! Propusť mě, nebo ti ukážu, jak vypadá OPRAVDOVÉ utrpení!
Podle údajů jsi Subjekt 66 z 6. experimentální série. To je velmi slibné.
Tři šestky. Ano. V takových číslech je síla. Jestli někdo zvládne mou zkoušku, jsi to ty.
Smím promluvit, Loremaster?
Ano, Lucy? Copak?
Subjekt 66 včera zemřel. Tohle je Subjekt 67.
No děkuji, že jsi mi zničila naděje.''')
put('hm_3',4,'''Pořád naživu, Subjekte ne-66?
Jdu si pro tebe, a jestli si myslíš, že mě tvoje hračky zastaví, tak se šeredně pleteš!
Jasně, jak myslíš. Jelikož jsou tvé šance na přežití astronomicky malé, můžu ti rovnou prozradit tajemství...
Víš, nejsem skutečná démonka. Ve skutečnosti jsem anděl.
Můj výzkumný projekt vyžadoval, abych se přestrojila za démonku a vyšplhala na vrchol pekelné hierarchie.
Překvapilo by tě, jak snadné nakonec bylo ovládnout Peklo.
Podcenili mou zvědavost. Viď, Lucy?
...''')
put('hm_4',3,'''Spáchala jsem nespočet zvěrstev, to ano. Ale všechno ve jménu vědy.
Aby se každý hřích dal rozebrat, zdokumentovat a archivovat... Třeba jednou i vyléčit...
Právě to odlišuje anděly od démonů. Pohnutky, které stojí za jejich činy.
Jen si dál mluv pro sebe, zrůdo. Brzy ti sevřu krk rukama.
Nevěříš, že jsem anděl, viď?
Ukázala bych ti svou svatozář... Kdybych jen věděla, kam jsem ji dala.
Počkat... Copak jsem ji-
Ne, ne, ne! To není možné. Musela jsem ji nechat v druhém plášti.
Další test je obzvlášť sadistický. Užij si to.''')
put('hm_5',4,'''No to mě vem čert! Na číslo jiné než 66 jsi docela dobrý. Zatím to vypadá na A+.
Uvědomuješ si, že můžu hádanky kdykoli přeskočit v nabídce, že jo?
Skoro jako bych zase byla mladá. Naivní andělská studentka píšící práci o Moderním Hříchu.
Samozřejmě už jsem důkladně prozkoumala všechny hříchy v zaznamenané historii. Desetkrát.
A přesto se při pohledu na sebemenší dvojsmysl pořád potí jako nadržená puberťačka.
Lucy, prosím. Říkala jsem ti, ať požádáš o svolení, než se mi začneš vysmívat.''')
put('hm_6',3,'''Propána, tomu nemůžu uvěřit. Opravdu ses dostal do poslední fáze. Žádný jiný subjekt tak daleko nedošel.
Máme jablečné koláče. Máš je rád? Zvládni tuhle poslední zkoušku a všechny jablečné koláče jsou tvoje!
Chtěl bys nějakou jinou odměnu? Jen řekni a je tvoje!
Vezmu ti všechno, co je ti drahé. Myslím, že začnu tou tvou samolibou démoní služebnou.
Ó! Vidím, že víš, co je v životě dobré!
Můžu potvrdit, že Lucy je ze všech nejlepší.
Je chytrá, pilná a pokouší se mě zavraždit jen dvakrát týdně.
A o kvalitě jejích palačinek bych mohla mluvit celé hodiny.
Ale tu ti bohužel dát nemůžu. Svou nejlepší holku bych nikdy nedala pryč.''')
put('hm_7',5,'''Prošel jsi.
Konečně se nám to podařilo.
Úspěšně jsme zhřešily proti samotnému stvoření.
Paráda. A teď přejdi k té části, kdy vydáš jablečné koláče, jo?
Ty jablečné koláče, co jsem ti slíbila? Trochu jsme se nechaly unést a už jsme je snědly.
A když říkám "my", myslím tím Lucy.
...
Budeš muset počkat, až naše hlavní vědkyně pro jablečné koláče upeče další.
Jablečný koláč je hotový!
My o čertu. Justice je dar, který nás stále obdarovává.
Líp bych to neřekla.
Ale no tak, holky.
Ať se jimi zadusíte, vy šílené čarodějnice!
Tady máš jablečný koláč. Zasloužíš si ho.
Lucy, buď tak hodná a přines nám i kávu.
Subjekte 67, jsi první zdravý a stabilní exemplář nového druhu démona.
Ani netušíš, kolik se toho od tebe můžeme naučit.
A já chci vědět VŠECHNO.''')
put('hm_8',4,'''Tak.
Teď vypadáš jako správný pohledný démon.
Připadá ti mé ponížení zábavné, ty bídná ďáblice?
Ale no tak. Sluší ti to. Vážně.
Stejně nemáš moc na výběr, co si obléct. Teď patříš našemu "andílkovi".
Vlastně stejně jako celé Peklo. Je to zatracená ostuda.
Jednou získám svou korunu zpátky. Pamatuj na má slova.
Ale zajímalo by mě... Až ta chvíle přijde, postavíš se na mou stranu, nebo na její?
...
Mě zná dobře. Ale tebe nezná.
Můžeš být nepředvídatelný, a tím pádem užitečný.
Zamysli se nad tím, co jsem řekla, ano?
Připomínáš mi muže, kterého jsem kdysi znala.
Zajímalo by mě, jak se mu teď daří.''')
t=compile_wording(source,w,'cs',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
