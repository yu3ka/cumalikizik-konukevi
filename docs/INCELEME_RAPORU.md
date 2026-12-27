# Cumalıkızık Konukevi inceleme ve düzeltme raporu

Tarih: 21.12.2026. İnceleme, çalışan sitenin etkileşimlerini, farklı ekranlara uyumunu ve erişilebilirliğini kapsar.
Karşılaştırma tabanı: projenin ilk sürümü.

## Sonuç

Yeşil/krem temeli, DM Sans / Playfair Display yazıları, oda çizimleri ve sayfanın görsel karakteri korundu. Bronz arayüz vurgusu son kontrast revizyonunda açıldı. Mobil gezinme, hover/scroll davranışları, form geri bildirimi, dil geçişi ve erişilebilirlik sorunları düzeltildi. Tasarımda olup ilk HTML'de bulunmayan rehber alanı tamamlandı. Yeni framework veya çalışma zamanı kütüphanesi eklenmedi.

Karşılaştırma: [değiştirilmemiş eski site](onceki-surum/index.html) · [güncel site](../index.html). Eski HTML, ilk sürümdeki dosyayla bayt düzeyinde doğrulandı.

## Figma

- [Kaynak tasarım](https://www.figma.com/design/NlyEkGZM5OPY7JqUb54cK5?node-id=1-3): başlık, hero, odalar, rezervasyon ve rehber bölümleri incelendi.
- [Yeni çalışma dosyası · masaüstü](https://www.figma.com/design/R2p1au40ZMGbA8jGP9JlyD?node-id=3-2).
- [Yeni çalışma dosyası · mobil](https://www.figma.com/design/R2p1au40ZMGbA8jGP9JlyD?node-id=3-1093).

Yeni çalışma dosyasında 1440 px masaüstü ve 390 px mobil ekranları düzenlenebilir katmanlardır.

Figma ekranları ilk aktarımın görsel tasarım çalışma dosyasıdır. Bu turdaki boşluk ve oran revizyonu web koduna uygulandı; Figma ekranlarına henüz aktarılmadı. Hover, scroll, menü ve form davranışları çalışan web sürümündedir.

## Bulunan eksikler ve yapılan değişiklikler

| # | Bulgu | Düzeltme / kanıt |
| --- | --- | --- |
| 1 | 980 px altında ana menü `display:none` oluyor, yerine mobil menü gelmiyordu. | Açılır mobil menü; Enter, Tab, Shift+Tab, aşağı ok, Escape, dışarı tıklama ve ekran büyütmede kapanma. Kapalı bağlantılar odak sırasından çıkarıldı. |
| 2 | 320 px ekranda başlık/iletişim ve dil alanı taşıyor; `overflow-x:hidden` hatayı kırparak saklıyordu. | Sabit minimum genişlikler kaldırıldı; flex çocukları ve uzun metinler daralabilir hâle getirildi. 34 ekran/dil kombinasyonunda yatay taşma kontrolü geçti. |
| 3 | Son oda kartı diğerlerinden daha genişti; 1440 px'de ilk üç kart yaklaşık 381 px, son kart 586 px idi. | Flexbox korunarak genişlikler eşitlendi. Oda kartları 3/2/1 kolon düzenini korur; 768–999 px aralığında üç kart daha kompakt yerleşir. “Tüm 5 oda” oda listesinin dışına alınarak ince ve tam genişlikte bir çağrı bandına dönüştürüldü. |
| 4 | Hover kodu bulunmasına rağmen `.js .reveal.in { transform:none }` kart hareketini eziyordu. | Scroll açılışı `translate`, hover hareketi `transform` üzerinden ayrıldı. Açılmış karta hover uygulanınca hareket ettiğini tarayıcı testi doğruluyor. |
| 5 | Bazı genel `transition` tanımları tüm özellikleri etkiliyor, dokunmatik ekranda hover davranışı kalabiliyordu. | Geçiş özellikleri açıkça tanımlandı. Hover efektleri hassas işaretçili cihazlarla sınırlandı; basma ve klavye odağı ayrı ele alındı. |
| 6 | Otomatik hareketi durduracak kontrol yoktu. SVG içindeki şömine `animateTransform` animasyonu CSS'teki hareket azaltma kuralına uymuyordu. | Hareketi durdur/başlat düğmesi eklendi. Şömine aynı 2,6 saniyelik döngüyü koruyan CSS animasyonuna taşındı. Son karşılaştırmada dönüşüm merkezi de eski SVG ile eşitlendi; alevin hareket aralığı geri getirildi. Sistem tercihi ve durdurma kontrolü onu da durduruyor. |
| 7 | Scroll konumu menüye yansımıyor; sabit başlık, büyük yazıda hedefi örtebiliyordu. | Aktif bölüm, ince ilerleme çizgisi ve yukarı dön bağlantısı eklendi. Anchor hedefi odak alıyor; kaydırma boşluğu gerçek başlık yüksekliğini izliyor. Bölüm ID’leri adres çubuğuna yazılmaz; sayfa içi gezinme geçmişe yeni kayıt eklemez. |
| 8 | JavaScript başlangıcındaki `.js` sınıfı, script veya IntersectionObserver başarısız olursa içeriği görünmez bırakabiliyordu. | İçerik varsayılan olarak görünür. Açılış animasyonu yalnız destek varsa etkinleşir. JavaScript kapalıyken menü ve içerik görünür; form çalışıyormuş gibi davranmaz. |
| 9 | Rezervasyon formu yalnız `preventDefault()` yapıyordu; düğme bir sonuç üretmiyordu. | Tarih/kişi planlayıcısı, doğrulama ve yerel özet eklendi. Düğme “Konaklama Planla” olarak adlandırıldı. Sayfa, talep gönderilmediğini ve canlı müsaitlik sunmadığını açıkça söylüyor. |
| 10 | Tarih sınırı UTC gününden hesaplanıyor, giriş ve çıkış aynı gün olabiliyordu. | Yerel takvim günü kullanılıyor; çıkış en az ertesi gün. Farklı saat dilimi ve aynı gün giriş/çıkış senaryoları test edildi. |
| 11 | Form alanlarında `name`, zorunluluk ve alan yanında hata mesajı eksikti. `outline:0` görünür odağı bastırıyordu. | İsimler, etiket ilişkileri, alan hataları, `aria-invalid`, ilk hataya odak ve görünür odak çerçevesi eklendi. |
| 12 | TR/EN değişimi belge başlığını, açıklamayı, bazı erişilebilir adları ve sayı biçimini güncellemiyordu. | Arayüz, başlık, açıklama, menü adı, görsel açıklamaları, hata/sonuç metinleri ve fiyat biçimi birlikte güncellenir. Tercih ve URL'deki dil korunur; SVG/ikonlar silinmez. |
| 13 | İlk sürümde 18 metin öğesi kontrast taramasından geçmedi. | Küçük bronz metin için koyu bir türev, açıklamalar için daha koyu gri kullanıldı. Koyu düğmenin içindeki yazıyı yanlış renklendiren `.guide span` seçicisi daraltıldı. |
| 14 | Puan alanında geçerli rol olmadan `aria-label` vardı; dekoratif ikonlar ve içeriğe atlama yolu eksikti. | Puan alanı anlamlı rol/ad aldı; dekoratif ikonlar gizlendi; ilk klavye adımı “İçeriğe geç” bağlantısı oldu. Marka, keşfet ve harita bağlantılarında erişilebilir adın görünen yazıyla eşleşmesi sağlandı. |
| 15 | Figma ve README'de bulunan rehber/yan bilgi/konum alanı HTML'de yoktu. | Üç klavyeyle açılabilen rehber, kısa bilgi alanı ve çalışan harita bağlantısı eklendi. Köy/fotoğraf/konum görselleri kaynak Figma'dan alındı. |
| 16 | Yer tutucu telefon gerçek arama bağlantısıydı; örnek fiyat ve yorumlar gerçek veri gibi algılanabilirdi. | Doğrulanmamış telefon/e-posta bağlantıları kaldırılıp bilgi eksikliği yazıldı. Fiyat ve yorumlar örnek içerik olarak işaretlendi. |
| 17 | Favicon isteği 404 dönüyor; CSS ve JavaScript büyük HTML'in içindeydi. | Küçük SVG favicon eklendi; stil ve davranış `assets/site.css` / `assets/site.js` dosyalarına ayrıldı. |
| 18 | Karma metinli dil değişiminde iç içe açıklama iki kez yazılabiliyor; harita görseli altındaki bağlantının üstüne taşıyabiliyordu. | Dil değişimi yalnız ilgili metin düğümünü güncelliyor. Harita sabit ve kırpılan bir görsel alanına alındı; alt yazı görünür. Her iki durum regresyon testine eklendi. |
| 19 | Sayfa sonundaki rezervasyon düğmesinde normal durumda ok, hover durumunda metin zeminle aynı renge geliyordu. Genel iletişim seçicileri düğmenin rengini ve kalınlığını eziyordu. | İletişim satırı ve bağlantı kuralları daraltıldı; düğme kendi yazı/ok stilini korur. Normal, hover, klavye odağı ve basma durumları kontrast ve tıklama açısından test edilir. |

## Animasyon karşılaştırması sonrası düzeltme

İlk düzeltmede şöminenin dönüşüm merkezi SVG başlangıcından alevin altına taşındığı için, aynı ölçek değerlerine rağmen alev ucunun hareketi 13,4 birimden 6,2 birime düşmüştü. Merkez eski konumuna alındı. CSS alevi, eski SVG animasyonuyla döngünün altı noktasında eşleşiyor. Ayın 14 px hareketi ve parıltı döngüsü de geri getirildi; belirme geçişi yeniden 28 px / 0,9 saniye, mevcut hover süreleri eski değerlere döndürüldü. Durdurma ve sistemin hareket azaltma desteği korunuyor.

[Animasyon ölçüm kaydı](evidence/motion-comparison.json). Yeni regresyon testi şömine dönüşümünü ve ayın parıltısını doğrudan orijinal sürümle karşılaştırır.

## Oran ve boşluk revizyonu

| Alan | Önce | Güncel web düzeni |
| --- | --- | --- |
| Tüm 5 oda | Masaüstünde solda 381 × 370 px kart; sağında kullanılmayan alan | Oda listesinin altında 1200 × 100 px çağrı bandı. Mobilde 350 × 183 px; içerik ve düğme kırılarak yerleşir. |
| Rehber dengesi | Solda 2 yazı / 384 px; sağda 615 px | Kahvaltı planlama yazısı eklendi. Üç yazı 586 px, sağ sütun 587 px; yapay boş kart veya sabit sütun yüksekliği kullanılmadı. |
| Bölüm boşlukları | Masaüstünde 128 px iç boşluklar; köy gezisi ile rehber arasında toplam 256 px | Ana boşluk 64–96 px ölçeğinde. Birbirini izleyen köy bölümleri arasında toplam 96 px iç boşluk. |
| Kart ve görsel oranı | Tablet rehber görselleri geniş şeritlere kırpılıyor; mobilde dar ve uzun kalıyordu | Masaüstü/tablette yatay kart; mobilde kare küçük görsel. Oda çizimlerinin 400:260, kahvaltının 1:1 oranı korunur. |
| Tablet oda listesi | 768 px'de üçüncü oda ve çağrı kartı ikinci satırdaydı | Üç oda aynı satırda, altlarında ince çağrı bandı. Daha dar iki kolon düzeninde tek kalan oda ortalanır. |
| Kahvaltı | Çizim bazı ekranlarda metne göre büyük, dört özellik mobilde uzun liste oluşturuyordu | Çizim en fazla 460 px, mobilde 320 px. Özellikler uygun genişlikte iki, gerektiğinde tek kolona geçer. |
| Köy gezisi / olanaklar | Tablet satırlarında tek kalan öğeler ve iki kez eklenen alt boşluklar | Tablet gezi adımları dört, olanaklar beş öğeyi tek satırda tutar; mobilde kendi düzenlerine geçer. |
| Yorumlar ve iletişim | Puan ayrı bir tam satır; başlık/kart ve son çağrı alanında fazla boşluk | Puan masaüstünde başlığın yanında. Başlık aralıkları, kart iç boşlukları ve son çağrı dolgusu ortak ölçeğe alındı. |

900 px tarayıcı yüksekliğinde, Türkçe ve hareket azaltma açıkken ölçülen toplam sayfa yüksekliği: masaüstü 1440 px'de **6872 → 5699 px**, tablet 768 px'de **7138 → 5785 px**, mobil 390 px'de **9068 → 8583 px**. Bu değerler ilgili test görünümüne aittir; font, dil ve ekran yüksekliğiyle değişebilir. Şömine, ay, buhar ve belirme animasyonlarının değerleri bu revizyonda azaltılmadı.

[Önce tam sayfa](evidence/duzen-once-1440.png) · [Sonra tam sayfa](evidence/duzen-sonra-1440.png) · [Oda alanı](evidence/odalar-1440.png) · [Mobil düzen](evidence/duzen-mobil-390.png) · [Ölçümler](evidence/layout-comparison.json). Bölüm görüntülerinde sabit gezinme kontrolleri görseli kapatmaması için gizlendi.

## Kahverengi vurgu ve düğme kontrastı

Arayüzdeki bronz `#B58B55` → `#D7B783`, hover tonu `#E7CEA8`, basma tonu `#D1AF7C` olarak düzenlendi. Üzerindeki metin ve ok `#102D26` koyu yeşil kalır. Açık zeminlerdeki küçük bronz metin ve simgeler ise okunaklı koyu türevi kullanır. Kaynak illüstrasyonların özgün renkleri korundu.

Sayfa sonundaki düğmenin normal ok rengi zeminle aynıydı; hover'da `.contact a:hover` metni de zemin rengine getiriyordu. İletişim stilleri yalnız ilgili satırlara/bağlantılara uygulanacak biçimde daraltıldı; düğme kendi 600 kalınlığını, metin ve ok rengini korur. Gölge yumuşatıldı; dekoratif daire tıklama yakalamaz. İnline hizalama kaldırıldı ve mobil genişlik kuralı sadeleştirildi.

| Durum | Güncel metin ve ok / zemin kontrastı |
| --- | --- |
| Normal | 7,71:1 |
| Hover | 9,68:1 |
| Klavye odağı | 7,71:1; görünür açık odak halkası |
| Basma | 7,11:1 |

390 ve 1440 px'de gerçek hesaplanmış renkler ölçüldü. Regresyon testi tüm ana düğmelerin normal kontrastını, sayfa sonundaki düğmenin dört etkileşim durumunu ve rezervasyon alanına tıklamayla gidişini kapsar.

[Ölçümler](evidence/button-contrast.json) · [Normal](evidence/rezervasyon-normal-1440.png) · [Hover](evidence/rezervasyon-hover-1440.png) · [Mobil klavye odağı](evidence/rezervasyon-odak-390.png).

## Tek sayfa gezinme adresi

Menü, rezervasyon, içeriğe atlama ve yukarı dön bağlantıları artık adres çubuğuna `#odalar` gibi bölüm ID’leri yazmaz. HTML bağlantıları ve hedef ID’leri erişilebilir gezinme için korunur. Kaydırma, hedefe klavye odağı ve aktif menü bildirimi çalışır; bölüm geçişleri tarayıcı geçmişine yeni kayıt eklemez.

Önceden bölüm eki içeren bir adres açılırsa hedef bölüme gidilir ve ek mevcut geçmiş kaydından temizlenir. Sayfa yolu ve dil gibi sorgu parametreleri korunur. Test, temiz adresle gezinmeyi, eski bölüm bağlantısıyla açılışı, sorgu parametresini ve geçmiş uzunluğunu da denetler.

## Doğrulama

- `node --check assets/site.js`: geçti.
- `python3 -m unittest discover -s tests -v`: **15 test geçti**.
- Genişlikler: **320, 360, 390, 639, 640, 767, 768, 899, 900, 999, 1000, 1024, 1100, 1101, 1280, 1440, 1920 px**; Türkçe ve İngilizce birlikte 34 kombinasyon.
- %200 metin boyutunda 320, 390, 768 ve 1440 px düzeni ayrıca kontrol edildi.
- Menü/klavye, Escape, hedefe kaydırma ve odak, hover, hareketi durdurma, sistem tercihi, dil değişimi/yenileme, form hatası/özeti, saat dilimi ve JavaScript kapalı kullanım senaryoları test edildi.
- Kullanılan tarayıcı: Chrome **159.0.8154.108**; ayrı test profili ve yalnız yerel sayfa. Mesaj veya rezervasyon gönderilmedi.
- axe-core **4.14.0**: ilk sınırlı taramada 2 ihlal türü, toplam 19 öğe (18 kontrast + 1 ARIA) bulundu. Son sürümde WCAG 2 A/AA, 2.1 A/AA, 2.2 AA ve best-practice etiketleriyle TR/EN × 390/1440 px dört taramada **0 otomatik ihlal**. Son tarama, hareket azaltma açıkken yapıldı.

Axe, gradyan/şeffaf zeminlerdeki 44 mobil / 51 masaüstü düğümün kontrastına otomatik karar veremedi. Sıfır otomatik ihlal tam WCAG uygunluk belgesi değildir. Safari/Firefox, gerçek telefon ve VoiceOver testi yapılmadı. Bu çalışmada yeni Lighthouse puanı veya saha Core Web Vitals değeri üretilmedi.

[Ölçüm kaydı](evidence/verification.json) · [Önce mobil](evidence/once-mobil-390.png) · [Sonra mobil](evidence/sonra-mobil-390.png) · [Mobil menü](evidence/mobil-menu-390.png) · [Tamamlanan rehber](evidence/rehber-1440.png)

## Kalan içerik / hizmet ihtiyacı

Gerçek rezervasyon servisi, müsaitlik verisi ve doğrulanmış iletişim bilgisi yok. Mevcut form bu yüzden yalnız yerel plan özeti üretir. Gerçek işletme olarak kullanılacaksa fiyat, oda, yorum ve iletişim bilgileri sahibinden doğrulanmalı; rezervasyon entegrasyonu ayrıca tanımlanmalıdır.

## Görsel kaynakları

Köy, fotoğraf ve konum görselleri kaynak Figma dosyasından alınıp `assets/` klasörüne eklendi. Üçüncü rehberin görseli, sayfadaki kahvaltı çiziminin durağan kopyasıdır.
