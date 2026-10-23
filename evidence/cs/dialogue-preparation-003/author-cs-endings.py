from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/cs');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('10',1,'''A tak tvá cesta dospěla ke konci.
Podařilo se ti vyvést dívky z Pekla.
Od té doby ti říkali Helltaker.
Nebyl to však snadný život.
Jistě měl být krátký a plný utrpení.
Život je ale plný utrpení, ať ho žiješ jakkoli.
Tak se u toho můžeš aspoň trochu pobavit.''')
put('10_az',3,'''Palačinky.
Jak dlouho už tu jsem?
Pár týdnů.
Připadá mi to jako věčnost.
Co všechno jsem viděla...
Co všechno jsem udělala...
Mohla bych o tom napsat úžasnou práci, ale nikdo by mi nevěřil. Je to až moc neskutečné.
Ach...
A můj výzkum zatím sotva pronikl pod povrch. Přidáš se dnes k mému bádání?
Moc studuješ. Jez palačinky.''')
put('10_ce',3,'''Palačinky.
Něco jsme provedly.
Zase obtěžujete sousedy? Co jste udělaly?
...
Proč je u dveří policie?''')
put('10_ed',3,'''Policie! Otevřete dveře.
Otevřít. (konec hry)
Neotvírat.
Víme, že jste tam! OKAMŽITĚ otevřete!
Palačinky?
Ó, děkujeme. Ale pořád máme pár otázek.
...
A to byl příběh Helltakera.
Vyprávěla ti ho stará dobrá Beelzebub.
Dost hloupá historka, já vím.
Upřímně... vlastně přímo odporná.
Hrozný příběh o hrozných lidech.
Ale třeba... ti přinesl trochu radosti.
Možná i zasmání?
Přesto... děkuji, že jsi téhle staré mouše dělal společnost.
Tak zase příště.
KONEC''')
put('10_ju',3,'''Palačinky.
Paráda. Ale mám otázku.
Sem s ní.
Holky říkají, že si nikdy nesundáváš sluneční brýle. Proč?
Mohl bych se tě zeptat na totéž.
Já? Protože jsem slepá.
To je můj příběh. Podělíš se o ten svůj?
Možná jednou...
Ale no tak. Holky už uzavírají sázky.
Přijdu o 10 babek, jestli nemáš laserový zrak.''')
put('10_lu',3,'''Vidím, že další várka palačinek je hotová.
A jsou tááák dobré...
Díky za pomoc.
Nestojí to za řeč. To je to nejmenší, co můžu udělat.
Ale musím říct, že pořád nechápu, jak se ti vždycky povedou tak dokonale tenké.
A jak je otáčíš ve vzduchu. V tom musí být nějaké čáry.
Zkušenosti.
Jo, jasně. Radši běž všem rozdat palačinky.''')
put('10_ma',3,'''Palačinky.
Víš, jak těžké je najít nové tahové strategie, které bychom mohli hrát?
Skoro všechno, co lidstvo vytvořilo, je buď odfláknuté pokračování, nebo posraná vykrádačka.
Stejně bych si je rád zahrál.
Já bohužel taky.
Budeme potřebovat spoustu alkoholu.''')
put('10_mo',3,'''Palačinky.
...
Ty čteš... romantickou komedii?
O téhle "romantice" jsem nikdy neslyšela. Je to ta nejzvrácenější věc, jakou jsem kdy viděla.
Možná jsem na to celou dobu šla špatně?
Co, chceš jít na rande?
Vždycky jsem věděla, že jsi zvrhlý úchyl.''')
put('10_pm',4,'''Palačinky a káva.
...
Á! Už žádná "Unavená Démonka".
Zase je přelouhovaná?
Ale ne... Vlastně je docela dobrá. Tentokrát jsi ji dokonce pořádně přefiltroval.
Jen tak dál a možná dnešek přežiješ bez zlomených prstů.
Jo...
Ale klidně to pokaz. Místní nemocnice se zatím ukázala jako docela schopná.
Další v 5:15pm, dvojité espresso, ano?
Pamatovat si to máš ty. Ne já.''')
put('10_xx',3,'''Palačinky.
VETŘELCI CHTĚJÍ VNIKNOUT NA NAŠE ÚZEMÍ! MÁM SE JICH ZBAVIT?
Není třeba. Postarám se o to.
Jasně, užij si to.''')
put('10_zd',3,'''Palačinky.
Jasně. Ale hodil by se mi oheň.
V domě se nekouří.
Nebo co? Potrestáš mě? Jen do toho, byla jsem moc zlobivá holka.
To by se ti líbilo, co?
Jdi do prdele.''')
put('11',5,'''Co to? Konečně někdo otevřel portál?
Buď zdráv, maličký. Jsem Beelzebub.
A ty musíš být vyvolený. Král Pekla.
To znamená... že nejsem nic než tvá pokorná služebnice.
Vstup do této brány a zaujmi trůn, který ti právem náleží.
Hej. Je tohle jednosměrný portál vyhnanství?
Kurva.
Beel! A já doufala, že už tvou tvář nikdy neuvidím.
Nápodobně, má drahá Lucy.
Tvoje stará známá?
Nevěř Beelzebub Vyhnané ani slovo.
Nejnebezpečnější druh démona. Navždy uvězněná v Propasti.
Zeptej se Justice. Tehdy byla Nejvyšší Žalobkyní.
Bylo to úžasné. Škoda, že jsi tu velkolepou bitvu neviděl.
Jestli projdeš portálem, uvězní i tvou duši. Čeká tam na tebe jen šílenství.
Jsem tu už dlouho a na žádné šílenství jsem ještě nenarazila. Je to docela zklamání.
Trocha šílenství by byla osvěžující. Najdeš tu jen tmu a samotu.
Toho škůdce si nevšímej. Po večeři portál zavřu.
Jednou se dostanu ven.
Budeme připravené.''')
put('11_1',2,'''Obklopuje tě prázdnota.
Odstíny tmy, o jejichž existenci jsi neměl tušení.
Spíš je cítíš, než vidíš. Pojem zraku už neexistuje.
Náhle onemocníš. Všemi nemocemi, které lidstvo zná.
Ale neumíráš. Ani pojem smrti už neexistuje.
Slyšíš bzučení. Kolem tebe se rojí tisíce much.
Pak tě zasáhne přeslazená vlna. Sladká vůně tě zaplaví. Je nesnesitelná...
Během příštích let si ji však zamiluješ.
Co je zase...
Počkat, co...?
Ty? Jak jsi...
...
Nemůžu uvěřit, že jsi to opravdu udělal.
Vážně jsi spolkl ty kecy o Králi Pekla? Ne, to přece nemůže být ono. Tak proč...
Počkej. Myslím, že to vlastně nechci vědět.
Když už jsme tu na dohlednou dobu uvázli...
Asi bych se měla řádně představit?
Mám mnoho jmen. Vládkyně Moru, Strážkyně Rozkladu, Paní Much, ta...
Počkat, kde mám vychování? Mám hosta. Měla bych se trochu upravit.
Tak. Myslím, že s touhle podobou se ti bude mluvit o něco příjemněji.
Kde jsem to skončila? Ach ano...
...známá také jako Paní Much a Královna Karmínová. Těší mě, že tě poznávám.
Vítej v Propasti. Chovej se tu jako doma.
Mám nápad! Provedu tě svým hradem. Myslím, že se ti bude líbit, jak jsem to tu zařídila.
Ano, postavila jsem ho sama. Překvapilo by tě, co všechno se dá udělat ze samotné podstaty tmy.
Vyhnanství v Propasti tě přiměje hledat ty nejpodivnější záliby.
Hej, právě jsem si všimla.
Něco sis přinesl. Kdybych věděla, že to jde, poprosila bych o sladkosti. Démoni milují cukr.
Čokoládové palačinky.
Čokoládové palačinky.
...
Tohle je nejlepší den mého života.
...
A to byl příběh Helltakera.
Vyprávěla ti ho stará dobrá Beelzebub.
Odpusť mi prosím, že jsem se na konci... tak trochu vetřela do příběhu.
Já vím, já vím... Neměl to být příběh o mně. Ale nemohla jsem si pomoct.
Předpokládám, že máš otázky. Opravdu se to stalo? Kde je Helltaker teď?
Možná jsi Helltaker TY?
Jen jsi na to po všech těch letech v Propasti zapomněl.
Nebo možná TY ani neexistuješ?
A já jsem jen ubohá stará moucha, která si povídá sama se sebou.
Hoho. Pro dobro příběhu je lepší nechat některé otázky bez odpovědi.
Tak zase příště.
KONEC''')
w['files']['local/m.json']={'34':'Část rituálu. Nepochybně zakázané vědění.'}
w['files']['local/m1.json']={
'2':'Buď zdráv, maličký. Prosím, nevšímej si mě.',
'3':'To jsem jen já, stará dobrá Beelzebub.',
'9':'Zase příběh Helltakera? Zajímavé...',
'10':'Nepotřebuješ náhodou vypravěčku?',
'11':'Tak mi to prosím dovol. Bude mi potěšením.',
'12':'Jednoho dne ses probudil se snem.',
'13':'O harému plném démoních dívek.',
'14':'Nebyl to však snadno splnitelný sen.',
'15':'Mohl tě stát život.',
'16':'"Když jde o démoní dívky, žádná cena není příliš vysoká."',
'17':'Řekl jsi a vydal ses dolů do Pekla.',
'19':'Zkoušela jsem to mnohokrát. Zatím bez většího úspěchu.',
'20':'Obklopuje tě prázdnota.',
'21':'Pokračuj stisknutím [ENTER or A].',
'23':'Přeješ si ještě něco?'}
w['files']['localHM/hm_8.json']['18']='KONEC'
t=compile_wording(source,w,'cs',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
