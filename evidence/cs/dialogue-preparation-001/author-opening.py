from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/cs');assert not p.exists()
g=Path('data/games/helltaker/locales/cs.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/cs.json')['localeSha256']
w={'locale':'cs','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, Unavená Démonka',
'Azazel, the Curious Angel':'Azazel, Zvědavý Anděl',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, Trojitá Démonka',
'Police':'Policie',
'Justice, the Awesome Demon':'Justice, Úžasná Démonka',
'Lucifer, the CEO of Hell':'Lucifer, Generální Ředitelka Pekla',
'Malina, the Sour Demon':'Malina, Nevrlá Démonka',
'Modeus, the Lustful Demon':'Modeus, Chlípná Démonka',
'Pandemonica, the Sadistic Demon':'Pandemonica, Sadistická Démonka',
'Judgement, the High Prosecutor':'Judgement, Nejvyšší Žalobkyně',
'Zdrada, the Bitch Demon':'Zdrada, Démonka-Mrcha',
'Beelzebub, The Great Fly':'Beelzebub, Velká Moucha',
'???':'???',
'Ancient Inscription':'Prastarý Nápis',
'Loremaster, the Science Demon':'Loremaster, Démonka Vědy',
'Lucifer, the Maid Demon':'Lucifer, Démonka-Služebná',
'Subject 67':'Subjekt 67',
'Justice, the Apple Pie Demon':'Justice, Démonka Jablečného Koláče'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Czech glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Jmenuji se Pandemonica, Zákaznická podpora Pekla.
Čím vám mohu posloužit?
U mě doma už něco vymyslíme.
Co kdybych místo toho posloužil já TOBĚ?
Myslel jste, že z Pekla vyváznete živý? Jak bláhové.
Vzala tvou tvář do dlaní a s profesionální jemností ti zlomila vaz.
To je od vás milé. Káva by mi opravdu bodla.
Bez ní nejsem ve své kůži.''')
put('1h',2,'''Chceš radu, ale nemáš se koho zeptat.
Ještě jsi nenašel žádné roztomilé démonky.
A ať jsem seberozkošnější, jsem jen vypravěčka.
Najdi si slečny hodné harému a můžeš je otravovat s prosbami o radu, co hrdlo ráčí.''')
put('2',2,'''Ty a já. Teď.
Platí. Bez otázek.
Nemám čas. Sbírám holky.
To říkají vždycky... a vždycky se pokusí utéct.
Pro jistotu ti budu muset přerazit kolena.
Vytáhla palici. Tohle nebude pěkný pohled.
Harém démonek? Ty ubohý hlupáku... Roztrhají tě na kusy a to MUSÍM vidět.''')
put('2h',2,'''Když už cestujeme spolu, mohu rovnou dělat svou práci.
Všiml jste si, kolik vůle stojí průzkum Pekla? Když vám tu vůle dojde, zemřete.
Chůze přes bodce stojí dvojnásobek vůle.
Trik je strávit na bodcích co nejméně času.
Děkujeme, že se spoléháte na Zákaznickou podporu Pekla.
Jak byste ohodnotil celkovou spokojenost s poskytnutou pomocí na stupnici od 1 do 10?
Děkujeme za zpětnou vazbu. Jsme vám k službám.
Páni... Desítku jsem ještě nikdy nedostala...''')
put('3',2,'''Jsi člověk? Opravdový člověk? Prosím, vezmi nás s sebou.
Platí. Bez otázek.
Začíná to být moc snadné. Mám pár otázek.
Ano! Konečně! Je čas zkazit svět smrtelníků!
K průchodu bránou Pekla potřebujeme člověka. Nemusíš ale zůstat v jednom kuse.
Vrhnuly se na tebe jako vzteklí psi. I s psími zvuky. Bylo to tak roztomilé, až jsi dostal infarkt.''')
put('3h',3,'''Rada? Snadné. Přeskoč všechny hádanky, posbírej všechny děvky a pusťme se do pořádných harémových radovánek.
Prosím, odpusťte Modeus. Většina démonů je jako ona. Touhu po hříchu máme v krvi a těžko se krotí.
Co se hádanky týče... Neztrácejte moc času kopáním do těch nemrtvých otroků a mělo by to jít.''')
put('4',2,'''Skvělé, další vymatlaní idioti... Tvůj hnusný ksicht jsem tu ještě neviděla.
Na co si hraješ?
S tebou bych si rád zahrál.
To je slast. Prosím, urážej mě dál.
Jako co... videohry? Jasně, proč ne. Pokud ti nevadí tahové strategie.
Paráda. Zase mám štěstí na dalšího masochistického úchyla.
Švihla rukou a z tvého rozervaného hrdla vytryskl gejzír krve.''')
put('4h',3,'''Nevypadáte, že byste s touhle potřeboval pomoc.
Nebo jste si jen chtěl popovídat?
Hej, cítíš to? Pomeranč, lesní plody a... vodka?
Není pochyb. To musí být Malina.
Dělá nedostupnou, ale třeba na ni přijdeš.
Pak budeme všichni spolu a bude to ZÁBAVA!''')
put('5',2,'''Čau. Slyšela jsem o tvém harému. Jdu do toho.
Počkej. Mám pocit, že toho budu litovat.
Už to vlastně není harém. Jen hrajeme tahové strategie.
Do prdele. Radši tě zbavím trápení.
Rozmazalo se ti vidění. Poslední, čeho sis všiml, byl nůž vražený až po rukojeť mezi tvá žebra.
Smůla, stejně jdu s tebou. Jen do toho, zkus mě zastavit.''')
put('5h',3,'''Co? Tos nikdy nehrál rytmický dungeon crawler?
Jestli ti rytmus bodců nesedí, prostě chvíli kopej do kamenů, dokud ti sedět nezačne.
Smrdí to tu kouřem. Zdrada musí být blízko.
Ale ne... Prosím, to ne...''')
put('6',2,'''Propána! Co dělá živý člověk v Pekle? Nanejvýš neobvyklé.
Hledám démonky.
Hledám anděly.
Těch tu moc nenajdeš. Naštěstí znám lepší místo.
Prosím, chyť mě za ruku.
Kdo by řekl, že tě lhaní dostane do nebe.
Se svým harémem démonek se ale rozluč.
Ach, ty taky? Hádám, že píšeš práci o Moderním Hříchu? Nebo je to Démonologie? Měli bychom spojit síly.''')
put('6h',4,'''O rady k hádankám si mně neříkej. Nejsem žádný nerd.
Radši se běž zabít na nějaké bodce. To bude zábava.
Moje sestra je taková pořád. Nechápu, že jsi ji pozval...
Jo. Cos měl v hlavě, chlape?
Ale jsem ráda, že jsi pozval Malinku.
Tráví až moc času o samotě hraním těch nejnerdštějších videoher, jaké jsem kdy viděla.
Můžeš už laskavě držet hubu?
Víš, jak ji to hraní vzrušuje?
Jednou, když ona...
Zabij jednu z nás. Mě nebo ji. Prosím. Rychle.
*ZABÍT OBĚ*
*ZABÍT SE*
Prostě je nechte být. Časem si zvyknete.
Co si myslíš, že děláš? Hej! P-
Už jsi toho měl dost. Rozhodl ses poslechnout Zdradinu radu a zabil ses na bodcích.''')
put('7',2,'''Hej, tys právě vyřešil tu hádanku? To je paráda!
Dalo to práci. Přidáš se k mému harému?
Prostě jsem ji přeskočil v nabídce. Přidáš se k mému harému?
Mě se ptát nemusíš. Párty bych si nikdy nenechala ujít.
To zní přesně jako něco, co bych udělala já.
Jasně, jdeme. Čím víc nás bude, tím líp, ne?''')
put('7h',3,'''Tahle vypadá složitě. Najít ideální pořadí tahů možná bude chtít pár pokusů.
Nespěchej. Slečna Modeus se se mnou dělí o svůj značně pokřivený pohled na lásku.
...může dojít i na násilí, takže je důležitá střídmost. Lidé umírají, když je miluješ moc.
Fascinující. Prosím, rozveď to. Chci znát všechny podrobnosti.''')
put('8',2,'''Konečně se setkáváme. Prošel jsi všemi mými zkouškami a prokázal svou hodnotu.
Odevzdej mi svou duši a udělám z tebe svého nejcennějšího otroka.
Ano, má královno!
Ne, díky. Ale můžeš se přidat k mému harému.
To je ale dychtivá dušička...
Když jsi poklekl, políbila tě na čelo a tvůj život se rozplynul.
Čeho chceš dosáhnout? Myslíš, že si podrobíš démony své vůli?
Říkej mi pane. A než promluvíš, požádej o svolení.
Můžu nabídnout kávu, tahové strategie a čokoládové palačinky.
Vidím, že ti musím ukázat, kde je tvé místo.
Mávla rukou a všechna tvá krev se změnila v ocet. Ten pocit se těžko popisuje.
Vážně? To je všechno? Přijdeš sem a chceš si mě koupit palačinkami?
Máš štěstí, že mám pro palačinky slabost.
Myslím, že jsi mě přesvědčil. Ten tvůj harém by nakonec mohl být zábavný.''')
t=compile_wording(source,w,'cs',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
