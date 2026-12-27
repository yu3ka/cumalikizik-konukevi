# Cumalıkızık Konukevi

Bursa Cumalıkızık'ta, 700 yıllık Osmanlı köyünde restore edilmiş beş odalı butik konukevi için hazırlanmış Türkçe/İngilizce ana sayfa. Bu bir **grup projesidir**.

**Canlı site:** [cumalikizikkonukevi.asyaglryzz.com.tr](https://cumalikizikkonukevi.asyaglryzz.com.tr)

Konukevinin sahipleri Fatma ve Osman Erdem'dir. Misafirlerin yarısından fazlası yabancı turist olduğu için tasarımda az yazı, çok görsel ve simge kullanıldı. Simgelerin yanında her zaman metin etiketi vardır ve sayfa Türkçe ile İngilizce okunabilir.

## Figma ve inceleme

- [Yeni çalışma dosyası · masaüstü](https://www.figma.com/design/R2p1au40ZMGbA8jGP9JlyD?node-id=3-2)
- [Yeni çalışma dosyası · mobil](https://www.figma.com/design/R2p1au40ZMGbA8jGP9JlyD?node-id=3-1093)
- [Kaynak tasarım](https://www.figma.com/design/NlyEkGZM5OPY7JqUb54cK5?node-id=1-3)
- [Eksikler, düzeltmeler ve test raporu](docs/INCELEME_RAPORU.md)
- [Değişikliklerden önceki site](docs/onceki-surum/index.html)

Yeni dosyada yazılar, çizimler ve kartlar düzenlenebilir katmanlardır. Tek parça ekran görüntüsü kullanılmadı. Figma ilk aktarımı gösterir; son boşluk ve oran revizyonu web sürümündedir.

## Yerelde açma

Proje klasöründe:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Ardından [localhost:4173](http://127.0.0.1:4173) adresini açın. Derleme veya npm kurulumu gerekmez.

## Dosyalar

- `index.html`: sayfa yapısı, içerik ve mevcut SVG çizimleri.
- `assets/site.css`: tasarım, etkileşim durumları ve responsive kırılımlar.
- `assets/site.js`: mobil menü, kaydırma, dil ve tarih planlayıcısı.
- `assets/*-guide.svg`, `assets/location-map.png`: kaynak Figma'dan alınan rehber görselleri.
- `tests/test_site.py`: tarayıcı regresyon testleri.

## Davranışlar

Mobil menü klavye ve Escape ile kullanılabilir. Sayfa içi bağlantılar adres çubuğuna bölüm ID’si eklemez; mevcut bölüm bağlantısıyla açılışta da adres temizlenir. Scroll sırasında aktif bölüm ve ilerleme görünür; yukarı dön bağlantısı vardır. Hover, basma ve odak durumları birbirini bozmaz. Hareketler durdurulabilir ve sistemin hareket azaltma tercihi dikkate alınır. İçerik JavaScript kapalıyken de görünür.

TR/EN geçişi arayüz, başlık, erişilebilir adlar, tarih/hata/sonuç metinleri ve sayı biçimini günceller. Oda kartları Flexbox ile masaüstü/tablet/telefon düzenine uyum sağlar. “Tüm 5 oda” alanı, kartların altında ince bir çağrı bandıdır. Üç köy rehberi kartı yerinde açılır; harita bağlantısının gerçek hedefi vardır.

Form yalnız yerel konaklama planı hazırlar; rezervasyon veya mesaj göndermez, canlı müsaitlik göstermez. Fiyat/yorumlar örnektir; iletişim bilgileri henüz doğrulanıp eklenmemiştir.

## Stil

| Rol | Değer |
| --- | --- |
| Ana yeşil | `#173C32` |
| Koyu zemin | `#102D26` |
| Açık bronz vurgu / düğme | `#D7B783` |
| Düğme hover | `#E7CEA8` |
| Düğmeye basma | `#D1AF7C` |
| Açık krem | `#F7F5EF` |
| Ana metin | `#30362F` |
| İkincil metin | `#5C665C` |
| Açık zemindeki küçük vurgu metni | `#816039` |

Başlıklarda Playfair Display, gövdede DM Sans kullanılır.

## Zorluk: kimler zorlanabilir, tasarım ne yapıyor?

| Kullanıcı | Olası zorluk | Tasarımdaki çözüm |
| --- | --- | --- |
| Renk körlüğü olan kullanıcı | Renkle verilen bilgiyi ayırt edememe | Hiçbir bilgi yalnızca renkle verilmez. Her simgenin yanında metin vardır (örneğin "2 kişi", "Kahvaltı dahil"). Metin ve zemin arasında yüksek kontrast kullanılır. |
| Büyük yazı isteyen kullanıcı | Küçük yazıyı okuyamama | Yazı boyutları `rem` ve `clamp()` ile tanımlıdır, tarayıcıda yazı büyütüldüğünde düzen bozulmaz. Gövde metni 16 px ve üzeridir. |
| Yaşlı kullanıcı | Karmaşık menü, küçük butonlar, hızlı hareket | Menü beş net öğeden oluşur. Butonlar ve form alanları geniş dokunma alanına sahiptir. Sistem "hareketi azalt" ayarındaki kullanıcılar için animasyonlar kapatılır. Klavye ile gezinirken odak çerçevesi görünür. |
| Yabancı turist | Türkçe bilmeme | Sayfa Türkçe ve İngilizce okunabilir. Anlatım simgeler ve görsellerle desteklenir. |

## Erişilebilirlik raporu (ilk sürüm)

Müşteri sitesi Chrome Lighthouse (F12 → Lighthouse → Accessibility) ile tarandı.

| | Puan |
| --- | --- |
| Düzeltmeden önce | **73 / 100** |
| Düzelttikten sonra | **90 / 100** |

### Düzeltilen 3 sorun

1. **Açık zeminde bronz renkli yazıların kontrastı düşüktü.** Bölüm üst başlıkları ve makale etiketleri `#B58B55` renginde, `#F7F5EF` zeminde yaklaşık 2,8:1 kontrasta sahipti (en az 4,5:1 gerekir). Bu yazılarda paletten türetilen `--vurgu-koyu` kullanıldı, kontrast yaklaşık 6:1'e çıktı.
2. **İkincil açıklama metninin gri tonu yeterince koyu değildi.** `#777B73` rengi açık zeminde yaklaşık 4:1 kontrastla sınırın altında kalıyordu. Bu renk yerine `--metin` ve `--acik` karışımı olan `--metin-soluk` kullanıldı, kontrast yaklaşık 6:1 oldu.
3. **Koyu yeşil zeminde küçük bronz yazılar ve soluk ipucu metni zor okunuyordu.** Hero ve koyu bölümlerdeki üst başlıklar açık bronz tona (`--vurgu-acik`) taşındı, "Kaydır" ipucunun opaklığı artırıldı.

## Sayfa bölümleri

1. Üst bant: logo, menü, TR/EN geçişi, rezervasyon butonu
2. Hero: köy silüeti, başlık, butonlar, kısa bilgi etiketleri
3. Rezervasyon çubuğu: giriş, çıkış, kişi sayısı
4. Olanaklar: kahvaltı, Wi-Fi, otopark, köy gezisi, fotoğraf köşeleri
5. Odalar: Ihlamur Odası, Ceviz Odası, Kızık Süiti (Flexbox ile sarmalanan kartlar)
6. Köy kahvaltısı
7. Köy gezisi
8. İçerik + yan sütun: köy rehberi makaleleri, hızlı bilgi ve konum
9. Misafir yorumları
10. İletişim ve alt bilgi

## Kontrol

Python Playwright ve yüklü Google Chrome bulunan ortamda:

```sh
python3 -m unittest discover -s tests -v
```

21.12.2026 kontrolü: 15 test geçti. 320–1920 px aralığında 17 genişlik × 2 dil sınandı. Dört axe taramasında otomatik ihlal bulunmadı; kapsam ve sınırlamalar raporda yazılıdır. Yukarıdaki ilk sürüm Lighthouse puanı bu çalışmanın ölçümü olarak kullanılmamıştır.
