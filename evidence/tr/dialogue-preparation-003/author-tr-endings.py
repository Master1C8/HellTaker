from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/tr');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('10',1,'''Böylece yolculuğun sona erdi.
Kızları Cehennem’den çıkarmayı başardın.
O günden sonra Helltaker diye anıldın.
Ama bu, yaşaması kolay bir hayat değildi.
Kısa ve acı dolu olacağı kesindi.
Ama nasıl yaşarsan yaşa, hayat acıyla doludur.
Bari bu arada biraz eğlen.''')
put('10_az',3,'''Krep.
Ne zamandır buradayım?
Birkaç haftadır.
Sanki bir ömür geçti.
Gördüklerim...
Yaptıklarım...
Bunlar üzerine muhteşem bir makale yazabilirim ama kimse bana inanmaz. Fazla gerçeküstü.
Ah...
Üstelik araştırmamda daha yüzeyi ancak kazıdım. Bugün çalışmalarıma katılmak ister misin?
Çok çalışıyorsun. Kreplerini ye.''')
put('10_ce',3,'''Krep.
Batırdık.
Yine komşuları mı rahatsız ediyorsunuz? Ne yaptınız?
...
Kapıda neden polis var?''')
put('10_ed',3,'''Polis! Kapıyı açın.
Aç. (oyunun sonu)
Açma.
İçeride olduğunuzu biliyoruz! Kapıyı HEMEN açın!
Krep?
Teşekkürler. Ama hâlâ sorularımız var.
...
İşte Helltaker’ın hikâyesi böyleydi.
Sana anlatan da eski dostun Beelzebub’dı.
Oldukça saçma bir hikâye, biliyorum.
Dürüst olmak gerekirse... düpedüz iğrenç aslında.
Korkunç insanlar hakkında korkunç bir hikâye.
Ama belki... bundan biraz keyif almışsındır.
Belki bir iki kez de gülmüşsündür?
Yine de... bu yaşlı sineğe arkadaşlık ettiğin için teşekkürler.
Bir dahaki sefere görüşmek üzere.
SON''')
put('10_ju',3,'''Krep.
Müthiş. Ama bir sorum var.
Sor.
Kızlar güneş gözlüğünü hiç çıkarmadığını söylüyor. Neden?
Aynı soruyu ben de sana sorabilirim.
Ben mi? Çünkü körüm.
Benim hikâyem bu. Seninkini de anlatır mısın?
Belki bir gün...
Hadi ama. Kızlar şimdiden bahse tutuştu.
Gözlerinden lazer çıkmıyorsa 10 dolar kaybedeceğim.''')
put('10_lu',3,'''Bir parti krep daha hazır galiba.
Hem de çooook güzel...
Yardımın için teşekkürler.
Lafı bile olmaz. Bu kadarcık olsun yapayım.
Ama söylemeliyim, her seferinde nasıl bu kadar kusursuz incelikte yaptığını hâlâ çözemedim.
Bir de onları havada döndürüşün. Bu işte bir büyü olmalı.
Tecrübe.
Tabii, tabii. Hadi, herkesin kreplerini götür.''')
put('10_ma',3,'''Krep.
Birlikte oynayabileceğimiz yeni sıra tabanlı strateji oyunları bulmanın ne kadar zor olduğunu biliyor musun?
İnsanlığın ürettiği neredeyse her şey ya yarım yamalak bir devam oyunu ya da boktan bir çakma.
Ben yine de oynamak isterim.
Maalesef ben de.
Çok içkiye ihtiyacımız olacak.''')
put('10_mo',3,'''Krep.
...
Romantik komedi mi... okuyorsun?
Bu "romantizm" denen şeyi daha önce hiç duymamıştım. Hayatımda gördüğüm en sapkın şey.
Acaba bunca zamandır her şeyi yanlış mı yapıyordum?
Ne yani, randevuya mı çıkmak istiyorsun?
Sapkın bir yozlaşmış olduğunu hep biliyordum.''')
put('10_pm',4,'''Krep ve kahve.
...
Ah! Artık "Yorgun İblis" değilsin.
Yine fazla mı demlenmiş?
Yok, hayır... Aslında gayet iyi. Bu kez düzgün süzmüşsün bile.
Böyle devam et, belki günü tek bir parmağın bile kırılmadan atlatırsın.
Evet...
Ama kötü yapmaktan da çekinme. Yerel hastane şimdiye kadar gayet yetkin çıktı.
Bir sonraki 5:15pm’de, duble espresso, tamam mı?
Hatırlamak senin işin. Benim değil.''')
put('10_xx',3,'''Krep.
DAVETSİZ MİSAFİRLER TOPRAKLARIMIZI İŞGALE KALKIŞIYOR! ONLARI YOK EDEYİM Mİ?
Gerek yok. Ben hallederim.
Peki, iyi eğlenceler.''')
put('10_zd',3,'''Krep.
Olur. Ama bir ateş de iyi giderdi.
Evde sigara içmek yasak.
Yoksa ne olur? Beni cezalandırır mısın? Hadi, çok yaramaz bir kızdım.
Hoşuna giderdi, değil mi?
Siktir git.''')
put('11',5,'''Bu da ne? Sonunda biri portal mı açtı?
Selam, küçüğüm. Ben Beelzebub.
Sen de seçilmiş kişi olmalısın. Cehennem Kralı.
Bu da demek oluyor ki... ben yalnızca senin mütevazı hizmetkârınım.
Bu geçitten içeri gir ve hakkın olan tahta otur.
Hey. Bu tek yönlü bir sürgün portalı mı?
Siktir.
Beel! Yüzünü bir daha görmemeyi umuyordum.
Duygularımız karşılıklı, sevgili Lucy.
Eski bir arkadaşın mı?
Sürgün Beelzebub’ın tek bir sözüne bile inanma.
İblislerin en tehlikelisi. Sonsuza dek Uçurum’a hapsedildi.
Justice’a sor. O zamanlar Başsavcı oydu.
Müthişti. Keşke o destansı savaşı görseydin.
Portaldan geçersen senin ruhun da hapsolur. Orada seni sadece delilik bekliyor.
Uzun zamandır buradayım ama henüz deliliğe rastlamadım. Açıkçası oldukça hayal kırıklığına uğradım.
Biraz delilik ferahlatıcı olurdu. Burada bulabileceğin tek şey karanlık ve yalnızlık.
Bu haşereyi boş ver. Yemekten sonra portalı kapatırım.
Bir gün çıkacağım.
Hazır olacağız.''')
put('11_1',2,'''Kendini boşlukla çevrili buluyorsun.
Varlığından haberdar olmadığın karanlık tonları.
Onları görmekten çok hissediyorsun. Görme diye bir kavram artık yok.
Sonra birden hastalanıyorsun. İnsanlığın bildiği bütün hastalıklara yakalanıyorsun.
Ama ölmüyorsun. Ölüm diye bir kavram da artık yok.
Vızıltıyı duyuyorsun. Binlerce sinek etrafında uçuşuyor.
Sonra iç bayıcı bir dalga çarpıyor sana. Tatlı koku her şeyi kaplıyor. Dayanılmaz...
Ama gelecek yıllarda onu sevmeyi öğreneceksin.
Şimdi ne var...
Dur, ne...?
Sen mi? Nasıl...
...
Bunu yaptığına inanamıyorum.
O Cehennem Kralı zırvasını gerçekten yuttun mu? Hayır, olamaz. O zaman neden...
Dur. Sanırım bilmek istemiyorum.
Öngörülebilir bir gelecek boyunca burada mahsur kaldığımıza göre...
Sanırım kendimi usulünce tanıtmalıyım.
Birçok adım var. Salgınların Hükümdarı, Çürümenin Muhafızı, Sineklerin Hanımı, şu...
Dur, terbiyem nerede kaldı? Misafirim var. Kendime biraz çekidüzen vermeliyim.
İşte böyle. Sanırım bu suretle konuşmak senin için biraz daha rahat olacak.
Nerede kalmıştım? Ah, evet...
...Sineklerin Hanımı ve Kraliçe Kızıl olarak da bilinirim. Tanıştığımıza memnun oldum.
Uçurum’a hoş geldin. Kendini evinde hisset.
Bir fikrim var! Sana şatomu gezdireyim. Burayı nasıl döşediğime bayılacaksın bence.
Evet, kendim yaptım. Karanlığın dokusundan neler yapılabildiğine şaşarsın.
Uçurum’daki sürgün insana tuhaf mı tuhaf hobiler aratıyor.
Hey, şimdi fark ettim.
Yanında bir şey getirmişsin. Yapabildiğini bilsem biraz tatlı isterdim. İblisler şekeri sever.
Çikolatalı krep.
Çikolatalı krep.
...
Hayatımın en güzel günü.
...
İşte Helltaker’ın hikâyesi böyleydi.
Sana anlatan da eski dostun Beelzebub’dı.
Lütfen sondaki şu küçük... kendimi hikâyeye katma işini mazur gör.
Biliyorum, biliyorum... Bu benim hikâyem olmayacaktı. Ama kendimi tutamadım.
Sanırım soruların vardır. Bunlar gerçekten oldu mu? Helltaker şimdi nerede?
Belki de Helltaker SENSİN?
Uçurum’da geçen bunca yıldan sonra unuttun sadece.
Yoksa belki SEN hiç var olmadın mı?
Ben de kendi kendine konuşan zavallı, yaşlı bir sineğimdir.
Ho ho. Hikâyenin hatırına bazı soruları cevapsız bırakmak daha iyidir.
Bir dahaki sefere görüşmek üzere.
SON''')
w['files']['local/m.json']={'34':'Bir ritüelin parçası. Şüphesiz yasak bilgi.'}
w['files']['local/m1.json']={
'2':'Selam, küçüğüm. Lütfen bana aldırma.',
'3':'Sadece ben, eski dostun Beelzebub.',
'9':'Yine Helltaker’ın hikâyesi mi? İlginç...',
'10':'Acaba bir anlatıcıya ihtiyacın var mı?',
'11':'Lütfen, izin ver. Memnuniyet duyarım.',
'12':'Bir gün bir düşle uyandın.',
'13':'İblis kızlarla dolu bir harem.',
'14':'Ama bu düşü gerçekleştirmek kolay değildi.',
'15':'Hayatına mal olabilirdi.',
'16':'"İblis kızlar söz konusuysa hiçbir bedel fazla değildir."',
'17':'Dedin, Cehennem’e doğru inerken.',
'19':'Birçok kez denedim. Şimdiye kadar pek başarılı olamadım.',
'20':'Kendini boşlukla çevrili buluyorsun.',
'21':'Devam etmek için [ENTER or A] tuşuna bas.',
'23':'Arzuladığın başka bir şey var mı?'}
w['files']['localHM/hm_8.json']['18']='SON'
t=compile_wording(source,w,'tr',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
