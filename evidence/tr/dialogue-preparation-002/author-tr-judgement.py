from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/tr');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''ÖYLECE ÇEKİP GİDEBİLECEĞİNİ GERÇEKTEN SANDIN MI?
BÜTÜN YAPTIKLARINDAN SONRA?
Teninde zincirlerin keskin soğuğunu hissettin. Ardından gelen ateş, etini kemiklerinden sıyırıp yaktı.
Sanki bin kez ölmüştün. Ama alevler söndüğünde... Bir şekilde hâlâ hayattaydın.
SENİ DAHA YENİ BULDUM, DAVETSİZ MİSAFİR!
O YÜZDEN SAKIN HEMEN ÖLEYİM DEME.
SEN VE BEN BİRLİKTE ÇOK VAKİT GEÇİRECEĞİZ.
GÜNAH MAKİNESİNİ ATEŞLEYİN! ACI ÇEKTİRİLMELİ!''')
put('9_1',5,'''GÜNAH MAKİNESİNİ NASIL BULDUN, DAVETSİZ MİSAFİR?
TESLİM OL VE SENİ YUTMASINA İZİN VER!
Hayır, bekle! Vazgeçme! Bizi buradan çıkarman gerek!
Ben de hâlâ kahvemi bekliyorum.
UMUDU KESİN! ONUN KADERİ MÜHÜRLENDİ!
Judgement, canım. Bu adam bilmiyor olabilir ama bana ait. Lütfen ona zarar vermesen?
SESSİZ OLUN! ASIL İŞ ŞİMDİ BAŞLIYOR!''')
put('9_2',5,'''SENİ BAĞLAYAN BU ZİNCİRLER, SENİ BURAYA GETİREN ŞEYLERDEN YAPILDI.
EGONDAN. AÇGÖZLÜLÜĞÜNDEN. ŞEHVETİNDEN. KENDİ İŞKENCECİN KENDİNSİN.
Yeter! Başsavcı, derhâl durmanı emrediyorum!
HİÇBİR MAKAM CEZADAN ÜSTÜN DEĞİLDİR!
Devam et, Judgement! Harika gidiyorsun!
Evet, lütfen devam et. Şimdiye kadarki performansın A+.
Ben lanet olası Cehennem Kraliçesi değil miyim? Neden kimse beni dinlemiyor?''')
put('9_3',5,'''BU PRANGALARDAN KURTULABİLECEĞİNİ GERÇEKTEN DÜŞÜNÜYOR MUSUN?
ŞUNU BİLMELİSİN... UMUT HAYAL KIRIKLIĞINA, HAYAL KIRIKLIĞI DA UMUTSUZLUĞA YOL AÇAR.
UMUTSUZLUK ZİNCİRLERİ EN KEYİFLİ OLANLARIDIR.
Lanetlenmiş olmalısın, Malinka. Daha yeni kendin gibi bir inek buldun, şimdiden işi bitti.
Şansımı biliyorum, zaten Necropolis oynuyordur.
Onu kendime saklamalıydım...
EVET! YAPTIĞIN HER ŞEYDEN PİŞMAN OL!
Saçını böyle yapmana bayıldım.
O kıyafet öldürüyor! On üzerinden on!
YALAAAAAN! BUNLAR SENİ KADERİNDEN KURTARAMAZ!
Biliyorum. O yüzden dürüst olabiliyorum.
Pençeleri de çok beğendim!
ÖYLE Mİ? O ZAMAN TEŞEKKÜRLER! GALİBA?
ŞİMDİ ACI ÇEKTİRMEYE GERİ DÖNELİM!''')
put('9_4',2,'''GERÇEK ACI BAŞLAMADAN ÖNCE SON BİR SÖZÜN VAR MI?
Tek pişmanlığım seni daha önce aramamış olmak.
Senin tarafından cezalandırılmak bütün günahlara değer.
ŞU UCUZ İLTİFATLARI KES! İŞİMİ ZORLAŞTIRIYORSUN!
Ama kahretsin, gözlerin muhteşem.
Saçına ne kadar bayıldığımı söylemiş miydim?
Bak. Bunu pek yapmak istemiyorum. Ama anlaşma mühürlendi. Lanetlenmeni hiçbir şey önleyemez.
Yine de... Çekip gider ve Cehennem’i bir daha rahatsız etmezsen işkenceni birkaç yıl erteleyebilirim.
Kaderimiz bir. Ben seni öldüreceğim, sen de acı çekeceksin. Ama bunun bugün olması gerekmiyor...
O YÜZDEN KENDİNİ ŞANSLI SAY VE GÖZÜMÜN ÖNÜNDEN KAYBOL!
...
... ...
... ... ...
GİTMEKTE ÖZGÜRSÜN DEDİM! DEFOL!
NE? BENİ HAREMİNE Mİ DAVET ETMEK İSTİYORSUN? SAÇMALAMA!
Seni işkenceyle öldürmeye kan yemini etmiş, acının ölümsüz vücut bulmuş hâliyle aynı çatı altında mı yaşayacaksın?
Başka türlüsünü istemem.
İnan bana, haremimde daha beterleri var.
Dur. Ciddi misin?
Usulüne uygun ritüelden zaten bu kadar saptığımıza göre bir de bunu deneyebilirim.''')
put('9h',3,'''Yapamıyorsan duraklatma menüsünden atla gitsin. Bütün gün burada oturmak istemiyorum.
Şu dağınıklığa bak. Görünüşe göre Cehennem kapısını uzun zamandır kimse kullanmamış...
Buraya nasıl geldiğini merak ediyorum doğrusu.
Mucizeler yaratabiliyor gibi. Sonuçta seni bir şekilde ofisinden çıkardı.
Doğru. Köle olma teklifini reddeden ilk kişi o.
Bir anlığına SANA kölesi olmayı teklif etmesini umdum.
Justice... İnsanlara öldürülmelerine yol açacak fikirler verme.
Hadi ama. Hizmetçilik rolü yapmaktan hoşlanacağına eminim.''')
t=compile_wording(source,w,'tr',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
