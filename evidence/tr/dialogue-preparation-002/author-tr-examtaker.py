from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/tr');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''En baştan başlamayı mı tercih edersin?
Yoksa hikâyenin sonraki kısımlarına mı geçeyim?
Çoğu masal gibi başlar.
Kahramanımız bir gün bir düşle uyanır.
Ama bu, ateşli bir kâbustur.
Bedeni ve zihni artık kendine ait değildir.''')
put('hm_1',4,'''Bir tanesi daha uyandı! Hem de ne yakışıklı bir örnek.
Bana bunu yapan sen misin? Hemen açıkla!
İnsanla iblisin kusursuz birleşimini yaratmaya çalışıyorum.
Şu leziz bedeni bir sonraki sınava sokalım mı?
2. aşamayı başlat, Lucy.
Nasıl isterseniz, Loremaster.''')
put('hm_2',4,'''Bir sonraki sınavın ölüm oranı oldukça vahşi. Ama merak etme, senden çok umutluyum.
Yeter artık! Beni serbest bırak, yoksa GERÇEK acının ne olduğunu gösteririm!
Verilere göre sen Denek 66’sın, 6. deney grubundansın. Bu çok umut verici.
Üç tane altı. Evet. Böyle sayılarda güç vardır. Sınavımı biri geçebilirse o sensin.
Konuşabilir miyim, Loremaster?
Evet, Lucy? Ne var?
Denek 66 dün öldü. Bu, Denek 67.
Umutlarımı yıktığın için çok teşekkür ederim.''')
put('hm_3',4,'''Hâlâ hayatta mısın, Denek 66-değil?
Seni almaya geliyorum. Oyuncaklarının beni durduracağını sanıyorsan çok yanılıyorsun!
Tabii, ne dersen. Hayatta kalma şansın akıl almaz derecede düşük olduğuna göre sana bir sır verebilirim...
Bak, ben gerçek bir iblis değilim. Aslında bir meleğim.
Araştırma projem için iblis kılığına girip Cehennem hiyerarşisinin tepesine tırmanmam gerekiyordu.
Cehennem’i ele geçirmenin ne kadar kolay olduğuna şaşarsın.
Merakımı küçümsediler. Öyle değil mi, Lucy?
...''')
put('hm_4',3,'''Sayısız vahşet işlediğim doğru. Ama hepsi bilim adınaydı.
Bütün günahlar incelenip belgelenebilsin ve arşivlenebilsin diye... Belki bir gün tedavi bile edilirler...
Melekleri iblislerden ayıran budur. Eylemlerinin ardındaki niyet.
Sen kendi kendine konuşmaya devam et, canavar. Yakında ellerim boğazında olacak.
Melek olduğuma inanmıyorsun, değil mi?
Sana halemi gösterirdim... Nereye koyduğumu bilseydim tabii.
Bir dakika... Ben onu-
Hayır, hayır, hayır! Bu imkânsız. Diğer önlüğümde bırakmış olmalıyım.
Bir sonraki test özellikle sadistçe. İyi eğlenceler.''')
put('hm_5',4,'''Vay canına! Numarası 66 olmayan biri için gayet iyisin. Şimdiye kadarki performansın A+.
Bulmacaları istediğim zaman menüden atlayabildiğimin farkındasın, değil mi?
Neredeyse yeniden gençmişim gibi. Modern Günah üzerine tez yazan saf bir melek öğrenciyim sanki.
Tabii artık kayıtlı tarihteki bütün günahları en ince ayrıntısına kadar araştırdım. Hem de on kez.
Ama en ufak bir cinsel ima görünce hâlâ azgın bir ergen gibi terliyor.
Lucy, lütfen. Benimle dalga geçmeden önce izin istemeni söylemiştim.''')
put('hm_6',3,'''Aman Tanrım, inanamıyorum. Gerçekten son aşamaya ulaştın. Başka hiçbir denek bu kadar ilerleyemedi.
Elmalı turtalarımız var. Elmalı turta sever misin? Bu son sınavı geç, bütün elmalı turtalar senin olsun!
İstediğin başka bir ödül var mı? Söylemen yeter, senindir!
Değer verdiğin her şeyi elinden alacağım. Sanırım şu kendini beğenmiş küçük iblis hizmetçinle başlayacağım.
Aa! Görüyorum ki hayatın güzelliklerinden anlıyorsun!
Lucy’nin en iyisi olduğunu kesinlikle söyleyebilirim.
Zeki, çalışkan ve beni haftada yalnızca iki kez öldürmeye kalkışıyor.
Yaptığı kreplerin kalitesini anlatmaya başlarsam hiç susmam.
Ama korkarım onu alamazsın. En iyi kızımı asla başkasına vermem.''')
put('hm_7',5,'''Geçtin.
Sonunda başardık.
Yaratılışın kendisine karşı günah işlemeyi başardık.
Harika. Şimdi elmalı turtaları teslim ettiğin kısma geçer misin?
Sana söz verdiğim elmalı turtalar mı? Biraz fazla heyecanlandık ve çoktan yedik.
Biz derken Lucy’yi kastediyorum.
...
Baş elmalı turta bilimcimiz yenilerini yapana kadar beklemen gerekecek.
Elmalı turta hazır!
İti an, çomağı hazırla. Justice’ın bize sunduğu nimetlerin sonu gelmiyor.
Daha iyi söyleyemezdim.
Yapmayın, utandırıyorsunuz beni.
Boğazınızda kalsın, sizi deli cadılar!
Al elmalı turtanı. Bunu hak ettin.
Lucy, tatlım, bize kahve de getir.
Denek 67, sen yeni bir iblis türünün ilk sağlıklı ve kararlı örneğisin.
Senden ne kadar çok şey öğrenebileceğimizi hayal bile edemezsin.
Ben de HER ŞEYİ öğrenmek istiyorum.''')
put('hm_8',4,'''İşte böyle.
Artık gerçekten yakışıklı bir iblise benziyorsun.
Aşağılanmam seni eğlendiriyor mu, seni sefil iblis?
Hadi ama. Yakışmış. Gerçekten.
Ne giyeceğin konusunda pek seçeneğin varmış gibi. Artık küçük "meleğimizin" malısın.
Aslında bütün Cehennem gibi. Lanet olası bir rezalet.
Bir gün tacımı geri alacağım. Bu sözümü unutma.
Ama merak ediyorum... O gün geldiğinde benim yanımda mı olacaksın, onun yanında mı?
...
Beni iyi tanıyor. Ama seni tanımıyor.
Öngörülemez olabilirsin, dolayısıyla işe de yarayabilirsin.
Söylediklerimi düşün, olur mu?
Bana eskiden tanıdığım bir adamı hatırlatıyorsun.
Acaba bugünlerde nasıl?''')
t=compile_wording(source,w,'tr',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
