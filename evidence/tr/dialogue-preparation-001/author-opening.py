from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/tr');assert not p.exists()
g=Path('data/games/helltaker/locales/tr.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/tr.json')['localeSha256']
w={'locale':'tr','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, Yorgun İblis',
'Azazel, the Curious Angel':'Azazel, Meraklı Melek',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, Üçlü İblis',
'Police':'Polis',
'Justice, the Awesome Demon':'Justice, Müthiş İblis',
'Lucifer, the CEO of Hell':'Lucifer, Cehennem’in CEO’su',
'Malina, the Sour Demon':'Malina, Huysuz İblis',
'Modeus, the Lustful Demon':'Modeus, Şehvetli İblis',
'Pandemonica, the Sadistic Demon':'Pandemonica, Sadist İblis',
'Judgement, the High Prosecutor':'Judgement, Başsavcı',
'Zdrada, the Bitch Demon':'Zdrada, Sürtük İblis',
'Beelzebub, The Great Fly':'Beelzebub, Büyük Sinek',
'???':'???',
'Ancient Inscription':'Kadim Yazıt',
'Loremaster, the Science Demon':'Loremaster, Bilim İblisi',
'Lucifer, the Maid Demon':'Lucifer, Hizmetçi İblis',
'Subject 67':'Denek 67',
'Justice, the Apple Pie Demon':'Justice, Elmalı Turta İblisi'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Turkish glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Ben Pandemonica, Cehennem Müşteri Hizmetleri’nden.
Size nasıl hizmet edebilirim?
Benim evde bir şeyler düşünürüz.
Belki de ben SANA hizmet edebilirim?
Cehennem’den sağ çıkacağınızı mı sandınız? Ne büyük bir yanılgı.
Yüzünü avuçlarına aldı ve profesyonel bir nezaketle boynunu kırdı.
Teklifiniz çok nazik. Bir kahveye gerçekten ihtiyacım var.
Kahvesiz kendimde olamıyorum.''')
put('1h',2,'''Tavsiye istiyorsun ama sorabileceğin kimse yok.
Henüz hiç sevimli iblis bulamadın.
Ben ne kadar sevimli olursam olayım, sadece anlatıcıyım.
Git de haremine layık birkaç genç kız bul. Sonra canın istediği kadar tavsiye isteyip başlarının etini yiyebilirsin.''')
put('2',2,'''Sen ve ben. Şimdi.
Anlaştık. Soru sormak yok.
Vaktim yok. Kız toplamakla meşgulüm.
Hep böyle derler... ve hep kaçmaya çalışırlar.
Ne olur ne olmaz, dizlerini kırmam gerekecek.
Bir balyoz çıkardı. Hiç hoş olmayacaktı.
İblis haremi mi? Seni zavallı aptal... Seni paramparça edecekler ve bunu MUTLAKA görmeliyim.''')
put('2h',2,'''Birlikte yolculuk ettiğimize göre işimi yapayım bari.
Cehennem’i keşfetmenin ne kadar irade gerektirdiğini fark ettiniz mi? Cehennem’de iradeniz tükenirse ölürsünüz.
Dikenlerin üzerinde yürümek iki kat irade harcar.
İşin püf noktası, dikenlerin üzerinde olabildiğince az zaman geçirmek.
Cehennem Müşteri Hizmetleri’ne güvendiğiniz için teşekkür ederiz.
Aldığınız yardımdan genel memnuniyetinizi 1 ile 10 arasında nasıl değerlendirirsiniz?
Geri bildiriminiz için teşekkürler. Size hizmet etmek için buradayız.
Vay... Daha önce hiç on almamıştım...''')
put('3',2,'''Sen insan mısın? Gerçek bir insan mı? Lütfen bizi de yanına al.
Anlaştık. Soru sormak yok.
Bu iş fazla kolay olmaya başladı. Sorularım var.
Evet! Sonunda! Ölümlüler âlemini yozlaştırma vakti!
Cehennem kapısından geçmek için bir insana ihtiyacımız var. Ama tek parça olman şart değil.
Kuduz köpekler gibi üzerine atladılar. Köpek sesleri de eksik değildi. O kadar sevimlilerdi ki kalp krizi geçirdin.''')
put('3h',3,'''Tavsiye mi? Kolay. Bütün bulmacaları atla, bütün sürtükleri topla da adam gibi harem işlerine girişelim.
Lütfen Modeus’u mazur görün. İblislerin çoğu onun gibidir. Günaha duyulan şehvet kanımızda var, dizginlemek zor.
Bulmacaya gelince... O yaşayan ölü köleleri tekmeleyerek fazla vakit harcamayın, gerisi kolay.''')
put('4',2,'''Harika, daha fazla beyinsiz salak... Senin çirkin suratını daha önce görmedim.
Ne oyun peşindesin?
Seninle oynamayı çok isterim.
Bu enfes. Lütfen bana daha çok hakaret et.
Yani... video oyunu falan mı? Olur, neden olmasın. Sıra tabanlı strateji oyunları sana uyarsa tabii.
Muhteşem. Başka bir mazoşist sapığa rastlamak da benim şansım.
Elini savurdu ve parçalanan boğazından kan fışkırdı.''')
put('4h',3,'''Bunda yardıma ihtiyacınız varmış gibi görünmüyorsunuz.
Yoksa sadece konuşmak mı istediniz?
Hey, şu kokuyu alıyor musun? Portakal, orman meyveleri ve... votka?
Hiç şüphe yok. Bu kesin Malina.
Kendini ağırdan satıyor ama belki onu çözersin.
Sonra hep birlikte takılırız ve çok EĞLENCELİ olur!''')
put('5',2,'''Selam. Haremini duydum. Ben de varım.
Dur. Pişman olacağımı hissediyorum.
Artık pek harem sayılmaz. Sadece sıra tabanlı strateji oynuyoruz.
Hassiktir. Dur da seni bu sefaletten kurtarayım.
Gözlerin karardı. Fark ettiğin son şey, kaburgalarının arasına sapına kadar gömülmüş bir bıçaktı.
Çok yazık, yine de geliyorum. Hadi, durdurmayı dene.''')
put('5h',3,'''Ne? Hiç ritim tabanlı zindan keşif oyunu oynamadın mı?
Dikenlerin ritmi hoşuna gitmiyorsa istediğin ritme gelene kadar birkaç kayayı tekmele.
Burası duman kokuyor. Zdrada yakınlarda olmalı.
Olamaz... Lütfen hayır...''')
put('6',2,'''Aman Tanrım! Yaşayan bir insanın Cehennem’de ne işi var? Çok sıra dışı.
İblis arıyorum.
Melek arıyorum.
Burada pek bulamazsın. Şansına, daha iyi bir yer biliyorum.
Lütfen elimi tut.
Yalan söyleyerek cennete gireceğin kimin aklına gelirdi?
Ama iblis haremine veda et.
Sen de mi? Dur tahmin edeyim, Modern Günah üzerine tez mi? Yoksa Demonoloji mi? Güçlerimizi birleştirmeliyiz.''')
put('6h',4,'''Bulmaca ipucu için bana bakma. İnek değilim ben.
Git de kendini dikenlerin üstünde öldür bari. Eğlenceli olur.
Kız kardeşim hep böyledir. Onu davet ettiğine inanamıyorum...
Aynen. Ne düşünüyordun sen be?
Ama Malinka’yı davet etmene sevindim.
Hayatımda gördüğüm en inek işi video oyunlarını oynayarak tek başına çok fazla vakit geçiriyor.
Kapa çeneni artık, olur mu?
Oynarken ne kadar azdığını biliyor musun?
Bir keresinde şöyle...
İkimizden birini öldür. Beni ya da onu. Lütfen. Çabuk.
*İKİSİNİ DE ÖLDÜR*
*KENDİNİ ÖLDÜR*
Bırakın onları. Zamanla alışırsınız.
Ne yaptığını sanıyorsun? Hey! D-
Artık yetmişti. Zdrada’nın tavsiyesine uymaya karar verdin ve kendini dikenlerin üstünde öldürdün.''')
put('7',2,'''Hey, o bulmacayı az önce sen mi çözdün? Müthiş!
Biraz uğraştırdı. Haremime katılmak ister misin?
Menüden atladım geçtim. Haremime katılmak ister misin?
Bana sormana bile gerek yok. Partileri asla kaçırmam.
Tam benim yapacağım bir şey.
Tabii, gidelim. Ne kadar kalabalık, o kadar eğlenceli, değil mi?''')
put('7h',3,'''Bu zor görünüyor. Hamlelerin kusursuz sırasını bulmak için biraz deneme gerekebilir.
Lütfen acele etme. Bayan Modeus bana aşka dair epey çarpık görüşlerini anlatıyor.
...iş şiddete dökülebilir, o yüzden ölçülü olmak önemli. Fazla seversen insanlar ölür.
Ne kadar ilginç! Lütfen biraz daha anlat. Bütün ayrıntıları bilmek istiyorum.''')
put('8',2,'''Nihayet karşılaştık. Bütün sınavlarımı geçerek değerini kanıtladın.
Ruhunu bana ada, seni en kıymetli kölem yapayım.
Evet, kraliçem!
Hayır, teşekkürler. Ama haremime katılabilirsin.
Ne hevesli küçük bir ruh...
Sen diz çökerken alnına bir öpücük kondurdu ve hayatın eriyip gitti.
Neyi başarmaya çalışıyorsun? İblisleri iradene boyun eğdirebileceğini mi sanıyorsun?
Bana efendim de. Konuşmadan önce de izin iste.
Kahve, sıra tabanlı strateji oyunları ve çikolatalı krep sunabilirim.
Görüyorum ki sana haddini bildirmem gerekecek.
Elini oynattı ve bütün kanın sirkeye dönüştü. Hissini tarif etmek zor.
Gerçekten mi? Hepsi bu mu? Buraya gelip beni kreple satın almaya mı çalışıyorsun?
Şanslısın, kreplere zaafım var.
Sanırım beni ikna ettin. Şu haremin eğlenceli olabilir aslında.''')
t=compile_wording(source,w,'tr',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
