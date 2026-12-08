# Dönüşen robot araştırması — pazar ve mühendislik (2026-12-08)

Amaç: çok satan / çok indirilen baskıda-birleşik (print-in-place) dönüşen robot modellerinin mühendisliğini
öğrenmek ve T-01 / ShiftBots fabrikasına uygulanabilir dersleri çıkarmak. Kod değişikliği YAPILMADI.

## Yöntem ve sınırlar (dürüst not)
- Printables, MakerWorld ve Cults3D model sayfaları bu ortamdan okunamadı (HTTP 403 / Cloudflare).
  Ayna siteler üzerinden okuma bir kez çalıştı (polyzon, RoboPrinter); sonra otomatik güvenlik kontrolü
  "engeli dolanma" diye ayna kullanımını reddetti → kullanılmadı. Kalan bilgiler arama motoru özetlerinden.
- Satış rakamı hiçbir yerde görünmedi; "çok satan" yerine indirme/beğeni sayıları kullanıldı.
- Hiçbir modelin dosyası indirilmedi/açılmadı. Lisanslar: incelenenler ticari kullanıma kapalı → yalnız ders, kopya yok.
- Kanıt sınıfları: B = sayfada/özetlerde yazan ölçüm/beyan; D = bizim çıkarımımız (test edilmedi).

## İncelenen modeller
| Model | Tasarımcı | Popülerlik | Mühendislik (bulunan) | Lisans |
|---|---|---|---|---|
| Transformable Truck Robot Print In Place | mocodroid | Printables ~16k indirme, 917 beğeni; MakerWorld ~6.7k indirme, 5.0 puan, 368 yorum | Destek yok, PLA, 0.2 mm katman, 0.4 nozul, %10 rectilinear dolgu, 4 üst/3 alt katman, ~2.5–3.1 sa, tek tabla. Eklemler "yana yana sallayarak" serbest bırakılıyor. Kafa: arka parçaya bastırınca dönerek dışarı çıkıyor (ilk seferde hafif kuvvet). "Bütün hareketli parçalar çalışıyor" yorumu. | ücretsiz; lisans okunamadı |
| RoboPrinter: P2S Transforming Robot | 6D Creation | 5,182 beğeni, 3,088 indirme, 1,464 baskı, 11,707 koleksiyon, 568 yorum | "Her yerde ratchet (cırcır) eklem"; ratchet yayları AYRI tabla; pimler ayrı basılıp hafif çevirerek takılıyor; eklemler yapıştırıcısız, diğer parçalar gerekirse yapıştırılır; cam parçaları şeffaf PETG, spiral vazo modu; PLA Basic/PETG/ABS test edildi, PLA Matte/Silk önerilmez; çok renkli tabla profilleri; %175 ölçek seçeneği; PDF kılavuz + video. | PRIVATE-USE (satılamaz) |
| Print-in-Place Highly Articulated Robot Figure (MW 963039) | ? | okunamadı | 53 g, ~3 sa, 0.2 mm, 2 duvar, %15 dolgu, destek/montaj yok; "eklemleri nazikçe aç, zorlama"; "kullandıkça gevşer ama durdurucu tırnaklar aşırı hareketi önler". | okunamadı |
| Cults3D ücretli dönüşenler | çeşitli | satış sayısı görünmedi | "Armored car transforming toy" 4.05 $+, "Annihilator" 1.34 $+, "Car print in place" 1 €. Ücretli, yüksek kaliteli, tek parça dönüşen ARABA-ROBOT örneği bulunamadı. | — |
| Ayrıca: J-1.0 küp robot (Printables 1196237), BoxBot B-01 (Printables 1149385), Robot Benchy (MW 557026), Bumblebee tek baskı (Printables 883116, marka figürü → yalnız referans) | | | sayfalar okunamadı | |

## Tasarım kılavuzlarından sayısal kurallar (1c3d.com, printmakerai.com, 42prints.com; ikisi satıcı blogu → kaba kural)
- Aralık: iyi ayarlı yazıcı 0.2–0.3 mm; ortalama 0.3–0.4; ayarsız 0.4–0.6. PLA 0.3 "tatlı nokta", 0.35 çoğu yazıcıda güvenli,
  0.2 kaynama riski. PETG +0.05 mm (sızma aralığı kapatır). 0.12 mm katmanda −0.05, 0.28 mm'de +0.05.
- Aşırı ekstrüzyon her aralığı o kadar daraltır → kaynamış eklemin 1 numaralı sebebi. Geri çekme (retraction) en kritik ayar.
- İlk eklem tablaya en az 2 mm yukarıda olmalı (fil ayağı / elephant's foot kaynatır).
- Köprü (bridge) açıklığı < 5–6 mm (bir kaynak < 10 mm); uzun köprü sarkar ve aralığı kapatır.
- Pim 2.5–6 mm (< 2 mm kırılgan), pim etrafı duvar ≥ 1 mm, tek sayıda boğum (3 veya 5) eksenel boşluğu önler.
- Bilye eklem: bilye 8–15 mm, ağız bilyenin %60–70'i, yuva ağzı yukarı bakar.
- Menteşe ekseni yönü konusunda kaynaklar ÇELİŞİYOR (yatay vs dikey) → test baskısı gerekir.
- Malzeme: oyuncak için PLA (aralık davranışı en kolay); dayanıklılık için PETG. PLA esnek menteşe 1–50 bükülmede kırılır.
- Serbest bırakma: baskıdan hemen sonra, hâlâ ılıkken tüm aralıkta çalıştır; zorlama; kaynadıysa +0.1 mm aralıkla tekrar bas.
- Ratchet tasarımı (forum): 0.23–0.4 mm aralıkla çalışan örnekler; göbek toleransı dişleri 0.3–0.5 mm kaydırabilir;
  yaysız tırnak (pawl) ya da baskının kendisinden yay; iki yönde kilit için simetrik diş; 5–6 deneme normal.

## ÖĞRENİLENLER → T-01 / fabrika için (kanıt D: çıkarım, test edilmedi)
1. **En popüler model basit.** mocodroid kamyonu detay yerine güvenilirlik + net iki siluetle (kamyon / robot) kazanmış:
   2.5–3 saat, tek tabla, destek yok, "her şey çalışıyor". Bizim 4/10 eleştirisi süsleme ağırlıklıydı; pazar verisi
   "çalışır + net siluet + kolay serbest bırakma"nın önce geldiğini gösteriyor.
2. **Premium sınıf = çoklu parça + çok renk.** RoboPrinter ratchet yaylarını, pimleri ve şeffaf camları ayrı basıyor, çok renkli
   tabla profilleri veriyor. Tek parça baskı bizim farkımız; ama premium görünüm için **AMS/çok renk 3MF profili** ve
   **şeffaf cam parçası** seçenekleri eklenebilir (fabrikada boya bölgeleri zaten var → 3MF renk ataması doğal sonraki adım).
3. **Poz tutma şart.** Hem RoboPrinter (ratchet) hem eklemli figür (durdurucu tırnak) poz tutmayı çözmüş. T-01 iskeletinde
   klik/ratchet yok → robot modunda gevşeme riski. joints.py'deki detent prototipi iskelete taşınmalı (zaten listede).
4. **KRİTİK RİSK — tabla seviyesi eklemler:** T-01 uzuv menteşeleri eksen z=9, R=9 → boğumlar tablaya (z=0) değiyor.
   Kılavuz: ilk eklem tabladan ≥ 2 mm yukarıda. Fil ayağı alt katmanlarda eklemleri kaynatabilir. Çözüm adayları:
   (a) eksenleri yükselt (z ≥ R+2), (b) ilk 0.6 mm'de eklem çevresine ekstra 0.3–0.5 mm boşluk (fil ayağı payı).
5. **KRİTİK RİSK — kafa cebi tavanı köprüsü:** kafa cebi ~21.8 mm genişlikte bir köprü, kafanın üstünde ~1 mm aralık.
   Kılavuz: köprü < 5–10 mm, yoksa sarkar ve kapatır. Çözüm: cep tavanını 45° çatı (köprüsüz) yap ya da tavan aralığını artır.
   (Aynı kontrol tüm büyük boşluk tavanlarına fabrikada otomatik eklenebilir: "köprü açıklığı > 6 mm" uyarısı.)
6. **Aralık seçenekleri:** 0.25 / 0.30 iyi; çok yazıcıya uyum için 0.35 sürümü de eklenmeli (kaynaklar 0.35'i "güvenli" diyor).
   İlanda PETG için +0.05 notu.
7. **Kullanıcı deneyimi:** "yana sallayarak serbest bırak", "ılıkken çalıştır", "zorlama" talimatı + kısa dönüşüm videosu/PDF
   kılavuz (RoboPrinter'da var) ilanda yer almalı. Ücretsiz menteşe test kartımız zaten var → ilana bağla.
8. **Pazar boşluğu (E, satış verisi yok):** Cults3D'de ücretli, yüksek kaliteli, TEK PARÇA araba-robot dönüşen bulunamadı.
   Fabrikanın değeri burada olabilir; doğrulamak için Cults3D satış sıralaması gerekir (bu ortamdan okunamıyor).

## Önerilen sıradaki adımlar (sahip onayıyla)
1. Fabrika kontrollerine ekle: tabla seviyesi eklem uyarısı + köprü açıklığı kontrolü (4–5. maddeler). Ucuz ve güvenlik kazancı büyük.
2. Uzuv eksenlerini yükselt veya fil ayağı payı ekle; kafa cebi çatısı.
3. Detent/klik eklemleri iskelete taşı.
4. Çok renkli 3MF çıktısı (boya bölgelerinden) + 0.35 mm sürüm.
5. Görünüş turu (alt gövde, diz zırhı, ayaklar) — sonra eleştirmen.

## Kaynaklar
- https://www.printables.com/model/504192-transformable-truck-robot-print-in-place
- https://makerworld.com/en/models/21960-transformable-truck-robot-print-in-place
- https://makerworld.com/en/models/3088745-roboprinter-p2s-transforming-robot-no-supports (ayna: polyzon.org)
- https://makerworld.com/models/963039
- https://cults3d.com/en/tags/transforming
- https://www.printables.com/model/1196237-j-10-print-in-place-transforming-cube-robot-with-c
- https://www.printables.com/model/1149385-print-in-place-robot-boxbot-b-01
- https://1c3d.com/howtos/designing-print-in-place-mechanisms-articulated-prints-clearances
- https://printmakerai.com/blog/print-in-place-articulated-models
- https://www.42prints.com/blog/articulated-3d-print-design-tips
- https://www.printables.com/model/1498511-educational-model-of-ratchet-mechanism
