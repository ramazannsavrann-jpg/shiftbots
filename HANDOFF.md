# HANDOFF — read this first (for any Claude session/account continuing this work)

Owner: Ramazan (Turkish, beginner, mostly phone; PC with Chrome + Claude in Chrome for uploads).
Store: **Savranne Studio** on **Cults3D** (account rmznsvrn). Listings in English, talk to owner in short Turkish.
Rules: original designs only; show only polished results; never type passwords; publish only with owner OK
(owner said 2026-11-23: "upload everything except the flexi animals", then "produce and upload, produce and upload").

## >>> GÜNCEL KARAR 2026-12-14 (önce bunu oku) <<<

### t08d AI vitrin kiti (2026-12-14) — sahip seçti, buradan devam et
- Sahip (14 Ara): "Tamam vitrin kitiyle devam edelim puanlamasi cok yuksek olsun". Temel araba: figures/out/t08ai_car_b/concept.webp (sahip beğendi).
- Kuyruk: t08ai_robot_c..f (FLUX konsept, öncelik -1, logosuz/yazısız istem), t08ai_car_b (TRELLIS 3D, öncelik 0).
- 14 Ara: HF ZeroGPU ücretsiz kotası bitti ("exceeded your ZeroGPU runs limit"). figure.yml artık 4 saatte bir kendiliğinden dener (cron); sadece log değişirse commit atmaz.
- hf_scan (figures/out/_hfscan.json): ücretli GPU'da çalışan herkese açık TRELLIS alanı yok; CPU'daki "TRELLIS" alanları başka servislere aracılık ediyor, kullanılmadı. Kaggle hesabı silinmiş (satır ~262), kullanma.
- Araba B kaputunda küçük bir amblem var: 3D temizlikte zımparala/sil.
- Sonraki adım: model.glb gelince system/figure_post.py ile temizlik, parçalara bölme, studio render, 2 eleştirmen (critic_rubric.md), ayrıntılı döküm.

### t08c + KÖK NEDEN (2026-12-14) — buradan devam et
- t08c (tekerler sırta/baldır arkasına, iki gözlü kafa + yan kanatlar, bükülü kol, adım, büyük teker, bağlı etek, koyu cam): A 5.4, B 5.1, ort 5.25. t08b 5.4 idi -> 2 tur artış yok = plato.
- Kalibrasyon (sınıf B): sahibin mavi örnek görseli (/mnt/project-files/shiftbots/ref/owner_ref_blue.jpg) aynı eleştirmen + rubrikle A 7.6, B 7.3 (ort 7.45). Kalite kalemleri 7.5-9.0, özgünlük 2.5-3.0 (Transformers kesintisi -3.5). Kesintisiz ort ~8.0.
- Kök neden 1: kodla kutu/loft modelleme kalite kalemlerinde (siluet, detay, malzeme) ~5-6 tavan; örnekle fark ~3 puan.
- Kök neden 2: "Transformers'a benzesin" kararı ile özgünlük kalemi çakışıyor; örnek bile 8.5'i geçemiyor. Puan raporunda kesintili ve kesintisiz ikisi birden yazılmalı.
- Yeni yol (deneme): repo'daki AI hattı. FLUX.1-schnell (Apache-2.0) konsept -> TRELLIS (MIT) görselden 3D. İşler figures/jobs/t08ai_*.json (concept_only, priority 0). Sonuç: t08ai_car_b iyi; t08ai_robot_b'de logo ve bozuk yazı var (kullanma, prompta "no logo, no text" ekle); robot_a kötü.
- Dikkat: figure_job.py concept_only olmayan ilk işte döngüyü kırar; öncelik ver. Kaggle hattı (kaggle_job.py) Hunyuan3D-2 kullanıyor: lisansı AB/İngiltere/G.Kore'yi hariç tutuyor, Cults3D (Fransa) satışı için riskli -> TRELLIS (MIT) kullan.

### t08b (2026-12-14) — ücretsiz kaynak + sonuç
- Kaynak: Blender ile gelen Poly Haven HDRI'leri (datafiles/studiolights/world/*.exr, license.txt: "All HDRIs are licensed as CC0", Greg Zaal / polyhaven.com). Ticari kullanım serbest. Sadece yansıma için (kamera arka planı koyu kalır): blockout_t08.py `hdri_world()`.
- polyhaven.com ve dl.polyhaven.org bu oturumun ağında kapalı (proxy 403); Blender içindeki kopya kullanıldı.
- Değişiklik: `shell()` ile arabanın arka çamurluk kesiti uyluk/baldıra, ön çamurluk omza, burun kesiti ön kola taşındı; cıvata, piston, büyük ayak, gövde dönüşü; boya pürüzlülüğü 0.36, cam koyu parlak.
- Puan (2 eleştirmen): A 5.5, B 5.3, ort 5.4 (t08a 5.35). Malzeme 6.25 (+0.25), özgünlük 4.25 (Transformers kesintisi -1.75, kesintisiz 6.0). Kazanç neredeyse yok.
- Eleştirmenlerin ortak isteği: kahraman duruş (contrapposto, bükülü kol), robot hacmi arabayla tutarlı olsun, omuz tekerleri ve vizör kafa klişe, panel çizgileri/menteşe, arabada etek/ön kanat gövdeye bağlansın, tekerler daha büyük, cam yansımalı, ikili görselde robot önde 3/4.
- Ders: saf bpy kutu+loft yöntemi ~5.5'te tıkanıyor (sınıf B, 3 tur ölçüm). 8.5 için yöntem değişikliği gerekebilir.

- Sahip 2026-12-14'te yönü değiştirdi (kendi sözleri, thread'de):
  - "Tek parca baskı yapmayalim o zaman tek parcada inatlaşmayalim" → tek parça print-in-place ŞART DEĞİL; parçalı, takılan kit serbest.
  - "Benzerse benzesin transformersa. Böyle kaliteli yap" → Transformers tarzına benzemesi kabul (isim/karakter kopyası yine YOK).
  - Referans: mavi spor araba + robot ürün görseli (kavisli kaporta, gri iç iskelet, katmanlı zırh, ışıklı vizör). Hedef bu kalite.
  - Puan raporu biçimi: her kalem ayrı, özgünlükte "Transformers kesintisi" açıkça, en sonda toplam.
  - Sonraya fikir: F-35 ve Türk insansız savaş uçağı modeli (satışta marka izni gerekebilir).
- T-07 (pilotlu çöl mekası, eklemsiz kaba model `system/blockout_t07.py`): t07a 4.6, t07b 5.3. Bırakıldı (yön değişti).
- T-08 (spor araba robot, parçalı kit, kaba model `system/blockout_t08.py`, saf bpy):
  - Araba: 14 noktalı halka kafesi, 12 istasyon loft + subsurf 3 + kemer çizgisine crease. Çamurluk kemerleri tek tek boolean
    (kesici sadece dış yanda; tam genişlik kesici kaputu delip geçiyordu).
  - Robot: arabanın burun loft'u 90° döndürülüp göğüs; omuz = ön çamurluk + teker; baldır = arka teker; kask kafa.
  - t08a eleştirmen: A 5.3, B 5.4 (siluet 5.75, detay 5.0, malzeme 6.0, okunurluk 6.25, özgünlük 3.25 [Transformers -2.25,
    kesintisiz 5.5], sunum 6.0). Ana açık: robot kutu gibi, arabanın kavisli panellerini taşımıyor; ikili görselde araba küçük.
- GitHub taraması (yalnız yöntem, kod/model kopyası yok): BOSL2 (BSD-2; yuvarlatma, menteşe), fogleman/sdf (MIT; yumuşak SDF yüzey),
  FlexiRex (CC-BY-SA; eklem gücü = mil deliği çevresinde malzeme, gereğinden fazla boşluk bırakma, dolgu değil duvar sayısı),
  Procedural_hardsurface (MIT; kes, içe ofset, böl, özyinele ile detay).

## >>> SON DURUM 2026-12-13 — YENİ HESAP/OTURUM BURADAN BAŞLAR (ShiftBots dönüşen robot) <<<
Bu bölüm tek başına yeterli olacak şekilde yazıldı. Aşağıdaki tarihli bölümler ayrıntı/geçmiş içindir.

### Kurulum ve komutlar
- `pip install --break-system-packages manifold3d trimesh scipy numpy bpy build123d mujoco`
- Hızlı kontrol (~5 s, aile adı ilk argüman): `ROUND=0 python3 system/factory.py <aile> --name <ad>q --step 15 --clear 0.30 --no-export`
  Aileler: `pickup` (T-01), `ridgeback` (T-03), `sirocco` (T-04), `sirocco2` (T-05). Çıkış kodu 1 = hiçbir şey gösterilmez/satılmaz.
- Tam kontrol + STL/3MF + ilan: `python3 system/factory.py <aile> --name <ad>` (T-01 için `--render` ile görseller de).
- Premium render: `ROUND=0.6 python3 system/render_pro.py <aile> --name <ad> --res 1000 --spp 72 --only robot,vehicle,rear,terrain,steps,colors,anim`
  (çıktı system/out/pro/<ad>/). Hızlı önizleme: `ROUND=0 python3 system/preview.py /tmp/pv.png`.
- Görsel taslaklar (onaysız): renders/wip/t03, t04, t05. Onaylı T-01 görselleri: renders/t01_*.

### Sahibin geçerli kuralları (Ramazan)
- Ona HER ZAMAN Türkçe, kısa yaz; yazması gereken her değer ayrı kopyalanabilir satırda.
- 2026-12-13 19:53 sahip: "8.9 da olur yeterki güzel detaylı bir şey çıksın"; 19:55: "8.5'u geçsin ilk hedef bu olsun".
  → İlk hedef: eleştirmen ortalaması > 8.5 (geçince görseller sahibe gösterilir), sonra 8.9'a devam. Eski kural:
- Eleştirmen puanı **9**'un altındaki hiçbir görseli ona gösterme (eşik önce 9.5'ti, 12-13'te "en yüksek puanı hangi yöntem
  veriyorsa onu kullan, 9 da olur" dedi; "hedefi düşürme, 9'a nasıl ulaşılır araştır" dedi).
- Beklemeden kendin yinele: her turda en zayıf noktayı düzelt, tekrar ölç ("yüksek hedefle, kendin yinele").
- STL/3MF üretimi ancak o görselleri onayladıktan sonra. Cults3D'de yayın ancak onun tam metin/görsel onayıyla.
- PR'ları kontroller geçince kendin birleştir (squash). Force push / geçmiş yeniden yazma yok.
- Limit bitince kaydet, notları güncelle, sıfırlanınca devam et.
- T-01 Cults3D ilanı (5 USD) onun Chrome'unda yarıya kadar dolduruldu, YAYINLANMADI. "Made with AI" kutusu işaretli bırakıldı.

### Denemeler ve puanlar (bağımsız eleştirmen ajanı, 10 üzerinden)
| Model | Ne denendi | Puan | Eleştirmenin ana itirazları |
|---|---|---|---|
| T-01 pickup (PR #8, main) | Robot-önce iskelet, tek parça print-in-place, klik eklemler, dönen tekerlek | 5–6 → 6–7 | Kabin gövde büyük, kollar kısa blok, kafa küçük/arkada; araçta çamurluk yok, kasa iki yarım; menteşe yığınları açıkta |
| T-03 Ridgeback | Yeni oranlar, kafes kask, büyük teker, kaput omurgası, foto-gerçek render_pro | 5.6 → 5.8 → 6.3 → 6.3 | Araçta kabin hacmi yok (tavan = robot karnı), tekerlekler gövde dışında, göğüste ön cam (G1 kalıbı), ilk kafa Optimus'a benzedi |
| T-04 Sirocco | Araç tipini değiştirdi: çöl buggy'si (kabin/ön cam yok, dış teker doğal) | 6.4 → 6.2 | Aynı bant; omuz/baldır tekerleği + kaput=göğüs formülü, ilkel kutu formlar, açık menteşeler |
| T-04 hibrit | Print-in-place çekirdek + takılır zırh (omuzluk, baldır, diz, ayak), yeni gözlük/maske kafa | 5.4 | Araç modunda arka aksın arkasında iki bacak kutusu görünüyor; G1 formülü; ilkel formlar |
| T-05a Sirocco Mk2 | ÖNCE ARAÇ: SDF ile tek parça yumuşak buggy gövdesi, panel ek yerlerinden zırha bölündü | 5.8 / 5.8 (2 eleştirmen) | Arkada iki bacak bloğu + orta boşluk, alçak şasi, önde kalın tambur, ortada çift şerit (Bumblebee çağrışımı), ince ayak |
| T-05b | R19 teker, bash-bar, LED bar, kuyruk paneli (kontroller 0.25/0.30/0.35 GEÇTİ) | 5.2 / 4.4 → 4.8 | Çamurluk parçaları kopuk/havada, boya lekeleri, araç arkasında iki ayak bloğu, yan tarafta yumruk, kokpit/roll-cage yok, G1 formülü |
| T-06a Dune Runner (dal t06) | YENİ DÜZEN: bacaklar şasi altına katlanır, omuz tekeri yok, robot sırtı = araç tavanı + roll-cage, eller önkola gizlenir, 4 teker kollarda. `dune` ailesi, system/shell_t06.py. Kontroller 0.25/0.30/0.35 GEÇTİ | 4.7 / 4.8 | Arka kalça/diz tamburları araçta açıkta, kollardaki 4 teker dağınık ve omuz-tekeri klişesine yakın, düz koyu göğüs, blok ayak/kafa, tek renk |
| T-06b | Arka etek, göğüs çizgileri, yeni kafa, uzuv panelleri, turuncu boya + arazi sahnesi | 4.8 / 5.1 | Araç altında/arkasında katlı bacak ruloları, ön yüzde menteşe tamburu, kutu gövde (çamurluk/teker kemeri yok), tekerler robotta asimetrik, ilkel yüzeyler, arazi kamerası kafesi kesiyor |
| T-05c | Zırhta küçük adacıklar silindi (her zırh tek parça), çamurluk dudağı boyası kaldırıldı | 5.1 / 4.9 → 5.0 | Aynı yapısal itirazlar; kaputun ön kenarında yırtık görünüm, arka çıkartmalar bozuk. PLATO → T-06'ya geçildi. |


### T-06'dan öğrenilenler (2026-12-14)
- Yapılacak: Boşlukları (bacak kanalı, kafa cebi, el yuvası) menteşe (knuckles) döngüsünden ÖNCE kes; yoksa çatallar kopar, gövde 9 parçaya bölünür.
- Yapılacak: 180° katlanan çocuklarda (kalça, kafa) çatalın eksen altındaki yarım kutusunu sil, kuyruğu R+0.6'da kırp, çatalı tavana +Z köprüyle bağla (köprü z+R-1.5'ten başlasın, pim deliğini kapatmasın).
- Yapılacak: Kafanın gerçek süpürme hacmini (minkowski, 0..180 adım 4) gövdeden sadece y >= eksen bölgesinde kes; burun ön duvarı kalsın.
- Yapma: Ön tekerin aks kökünü omuz katlanma bandına koyma (sh -90'da çakışma). Topuk eğimi stabilite payını 2.6'dan 1.1'e düşürdü, kaldırıldı.
- Yapma: 4 tekeri kollara koymak eleştirmende omuz-tekeri klişesi gibi okunuyor ve robotu dağınık gösteriyor.
- Sonuç: 2 turda 4.75 → 4.95. Bu düzen 8.5'a çok uzak. Ana engel: katlı bacak/kalça tamburlarının araçta görünmesi ve kutu gövde. Aday T-07: tekerler baldırda, kollar tavanda roll-cage olur, gövdeye teker kemeri/çamurluk, tamburları tamamen saklayan etek.

### Sabit eleştirmen ölçütü
- research/critic_rubric.md (2026-12-13): 6 madde + puan çapaları (5 = sıradan baskı modeli, 7 = Cults3D'nin en iyi %10'u,
  9 = perakende oyuncak fotoğrafı). Her turda aynı metinle 2 bağımsız eleştirmen, ortalama. Bu çapalarla puanlar önceki
  tablodan ~1 puan düşük çıkıyor (T-05a 5.8 eski ölçüt).

### Öğrenilenler
- **Ne puanı artırmadı:** boya, ışık, kamera, renk şeması, küçük detay/çıkartma eklemek. 6.3 civarında tavan yapıyor.
- **Ne artırdı:** yalnızca yapısal yerleşim değişiklikleri (oranlar, teker çapı/konumu, gövde hacmi). Puanı belirleyen siluet.
- **Kök neden:** robotu önce tasarlayıp aracı ondan türetiyorduk → araç modunda bacaklar, göğüs, omuz tekerleği görünüyor.
  Sektör (Hasbro) önce aracı tasarlar, robotu araç panellerinden türetir. T-05 bu yüzden "önce araç" yöntemine geçti.
- **Pazar:** en çok indirilen print-in-place dönüşenler basit ve kutu gibi (ör. Mocodroid truck ~5.4k indirme). Eleştirmen
  ise perakende oyuncakları (Hasbro) ölçüt alıyor → 9 = piyasadaki baskı modellerinin çok üstü demek. 3 eleştirmenin tahmini
  tavanı bu yöntemle 7.8–8.9; 9 garantisi yok. Ayrıntı: research/2026-12-08_transforming_robots_market_and_engineering.md.
- **Eleştirmen gürültüsü:** sıfırdan başlatılan eleştirmenler arasında ±0.5–1 puan oynama var. Her turda SABİT tek ölçüt
  (6 maddelik rubrik) kullan ve 2–3 eleştirmenin ortalamasını al; tek puanla karar verme.
- **Yöntemler:** SDF modelleme manifold3d `Manifold.level_set` ile çalışıyor (~35 s/parça, sonuç out/sdf_cache'de önbellekli,
  SDF_VERSION değişince yeniden hesap). GitHub'daki hazır bir SDF kütüphanesini git-URL ile pip kurmak güvenlik kontrolüne
  takıldı (kurulmadı). CadQuery bozuk → build123d kullan. Blender bpy 5.3 headless render çalışıyor.
- **9 için gerekenler (eleştirmenlerin ortak görüşü):** bacakların şasi altına katlandığı yeni yerleşim, çok parçalı takılır
  zırh (pim/yuva), gerçek yüzey modelleme (subdivision / SDF), omuz tekerleği + kaput=göğüs (G1) formülünden çıkmak.

### Teknik tuzaklar
- Otomatik boşluk (auto_clear): "her açıda tüm parçaların birleşimini oy" sürümü 15 GB belleği aştı (OOM). HEDEFLİ sürüm:
  eklemi süpür, yalnız çarpışan çiftte hareket eden parçayı ±yarım adım zırhtan oy → ~2 dk.
- Boşluklar: eklemler 0.25 / 0.30 / 0.35 mm üç ayrı sürüm (hepsi kontrolden geçmeli). Zırh ile diğer parçalar arası 0.35 mm
  (6 yönlü öteleme ile oyma). Son ölçümde zırh–kafa arası ~0.95 mm³ temas kaldı → kafaya karşı da 0.35 mm boşluk şart.
- Arka çamurluk uçları tabana inmemeli (robot y-min yüzünde duruyor; tabanda plaka kalırsa denge bozulur).
- Kafa menteşe dili (HEAD_MID) kafa cebinden geniş olmalı; yoksa klik tümseği değmez (max_click_interference 0 = bozuk klik).
- CrossSection çokgeni saat yönündeyse alanı 0 çıkar (sessizce boş kesim) → alan > 0 kontrol et.
- Uzuvlardaki detay eklem süpürmesini değiştirir: her kabuk değişikliğinden sonra factory'yi yeniden çalıştır.
- Bilinen kusurlar: T-04 arka teker içinde gri üçgen (boolean artığı); T-01/T-03 kafası katlıyken z≈0.5'ten başlıyor
  (zararsız, ileride HEAD_DZ ile z_min=0). Zırh pim/yuva bağlantısı ve zırhın ayrı STL dışa aktarımı YAZILMADI.

### Bu oturumda öğrenilenler (2026-12-13 akşam, T-05b/T-05c → T-06 kararı)
- **YAPMA — yüzey temizliği ile puan arama:** T-05b'den T-05c'ye kopuk zırh adacıkları silindi, boya lekeleri azaldı → 4.8'den
  5.0'a (eleştirmen gürültüsü içinde, yani artış YOK). Neden: eleştirmenler her seferinde aynı YAPISAL itirazları yazıyor;
  kusur temizlemek bu itirazların hiçbirini kaldırmıyor. Plato kuralı burada devreye girdi.
- **YAPMA — aynı yerleşimde detay eklemek:** R19 teker, bash-bar, LED bar, kuyruk paneli (T-05b) puanı düşürdü (5.8 → 4.8).
  Yeni parçalar yeni kusur (kopuk çamurluk, leke) getirdi; siluet değişmedi.
- **YAP — her turda 5 sabit yapısal itirazı kontrol et** (T-03'ten T-05c'ye her eleştirmende tekrarlandı):
  1. Araç modunda kokpit/roll-cage yok → araç "yassı kızak" gibi okunuyor.
  2. Araç arkasında iki ayak bloğu, yanda yumruk görünüyor (robot araçtan sızıyor).
  3. G1 formülü: omuzda teker + kaput = göğüs + gözlüklü kafa → özgün sayılmıyor, Transformers çağrışımı.
  4. İlkel kutu formlar, yırtık kaput kenarı.
  5. Robot duruşu dar/sert, ayaklar eğik; süspansiyon kolu, yerden yükseklik, alt koruma plakası yok.
  Bu beşi çözülmeden boya/ışık/kamera/detay işine girme.
- **Sabit ölçüt işe yaradı:** research/critic_rubric.md ile iki eleştirmen arası fark 0.2–0.8'e indi (önce ±1).
- **Sahibin eşiği (13 Aralık 19:53/19:55):** ilk hedef ortalama > 8.5 → görseller sahibe gösterilir; sonra 8.9.
- **Push izni nasıl çözüldü:** oturumun depo listesinde shiftbots yoktu → push 403 ("not in this session's authorized
  repository set"). Otomatik mod add_repo(push) isteğini ilk seferde engelledi. Sahip açıkça "yazma izni veriyorum" yazınca
  add_repo(owner, repo, access=push) yeniden çağrıldı ve push çalıştı. Ders: izin yoksa işi yerel dalda tut,
  /mnt/project-files/shiftbots/ altına patch kopyala, sahipten açık yazılı izin iste; aynı isteği izinsiz tekrar etme.

### T-06 KARARI (sahip 2026-12-13: "T-06'ya başla") — SIRADAKİ ADIM BURADAN
Gerekçe: T-01..T-05c'de puanı yalnız yerleşim değiştirdi; T-05 yerleşimi 2 turdur artmıyor (plato). Yukarıdaki 5 yapısal
itirazı doğrudan hedefleyen YENİ yerleşim:
- Bacaklar şasinin ALTINA katlanır (araç arkasında ayak bloğu kalmaz; ayaklar alt koruma plakası olur).
- Tekerlekler omuzda DEĞİL: sırtta/kalçada (G1 kalıbından çıkış).
- Robotun sırtından açılan kokpit + roll-cage (araç modunda gerçek kabin hacmi).
- Eller önkol içine gizlenir (araç yanında yumruk görünmez).
- Kaput ≠ göğüs; özgün kafa (gözlük + maske değil). Kimlik: çöl buggy'si.
Yapılacaklar: system/shell_t06.py + factory FAMILIES'e yeni aile, gerekirse skeleton'a yeni eklem → hızlı kontrol 0.25/0.30/0.35
→ render → 2 eleştirmen (aynı rubrik) → en zayıf maddeyi düzelt. >8.5 olunca koordinatöre bildir (sahibe gösterilir), 8.9'a devam.
Onaydan sonra: zırh pim/yuva + ayrı zırh STL'i, tam kontrol, STL/3MF, ilan, Cults3D (sahibin onayıyla).

## Current goal (2026-11-23)
1. Upload ready products (models/MORNING.md table) to Cults3D.
2. Make ARTIST-QUALITY products: detailed sculpted dragons, very realistic human figures
   (e.g. beer-belly man drinking beer). Owner explicitly does NOT want simple AI-looking things;
   high price is fine if it is artist-level. Use design-critic agent before showing anything.

## What exists (all in this repo)
- models/QUEUE.md — every product, price, status. models/MORNING.md — upload table (files, renders, listings).
- upload/ — zipped STL packs + JPG images per product, ready for the Cults3D form.
- Terrain: models/terrain (sci-fi Vol.1 pieces.py, Vol.2 pieces2.py), models/fantasy (medieval pieces_f.py,
  graveyard.py, dungeon.py, camp.py), export_*.py -> stl folders, lineup_*.py -> renders.
- Dice towers: models/dicetower/build.py (sci-fi), build_fantasy.py, build_crypt.py (same proven ramps).
- Bases: models/bases/gen.py (manifold3d). Markers: models/markers/gen.py (build123d + DejaVu fonts).
- Flexi (print-in-place): models/flexi/gecko2.py (joint system + builder), dragon.py, axolotl.py, shark.py.
  design-critic said v1 looked mechanical; v2 domed. Owner: redo dragons much more detailed before upload.
- Robot ShiftBots: see "SON DURUM 2026-12-13" at the top.

## Pipeline that works
- Geometry: Blender bpy 5.3 headless via system/kit.py helpers (box/cyl/prism/cut/groove_ring, studio()),
  or manifold3d / build123d for exact solids.
- Export + checks: system/printexport.py export_root() -> single watertight body, split_parts must be [],
  components_dropped must be [] (non-empty = floating part: overlap it 0.3-0.5 mm into its support),
  overhang_area_mm2 small (bed-edge bevels are fine; big numbers = real overhang, find faces with trimesh normals z<-0.71).
- Render: Cycles, AgX, studio() infinity backdrop, 60-72 mm lens, RES/SPP env vars. Make contact sheets with PIL.
- Review: design-critic agent on renders BEFORE showing owner. mech-qa for print files.

## Lessons (hard-won)
- Build primitives at origin, transform mesh, then set location (else parts orbit world origin).
- Through-slab groove cutters split walls (hidden by corner posts) -> use groove_ring + split_parts check.
- Floating details: anything merely touching is dropped -> always overlap.
- Print-in-place flexi joint: vertical barrel knuckle (45 deg bulge) in a C-clamp disc centred on the pin,
  discs 2*Rc+0.5 apart, 0.35 mm clearance, neck only in the mid band near the knuckle,
  hole open above the knuckle. Validate: sweep each joint +/-35 deg against the WHOLE rest (dragon.validate_full).
- Bookcase-type recesses: print on the back (no bridges). Cornices: 45 deg taper boxes, never flat ledges.
- Fonts: build123d default "1" glyph looks wrong -> use /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf.
- Cults3D form: creation[name], creation[description], creation[details], category select, keywords,
  two file inputs (models, images). Price is set in a later step. Upload via Claude in Chrome file_upload (<=3.8 MB per call).
- Cults3D best-seller pages are behind Cloudflare (WebFetch fails); use WebSearch.
- Claude in Chrome only works on desktop Chrome (not phone). PC sleeping disconnects the extension.

## AI FIGURE PIPELINE (added 2026-11-23, owner approved; continue here if the session ends)
Owner wants artist-level, realistic figures (see examples: stylised collectible figurines). Code-modelling is not enough,
so the pipeline is: concept image (FLUX.1-schnell) -> image-to-3D (Microsoft TRELLIS.2, MIT) -> printable cleanup -> renders -> upload.
- Runs on **GitHub Actions** (.github/workflows/figure.yml, tools_ci/figure_job.py) with the repo secret **HF_TOKEN**
  (owner's Hugging Face token). NEVER put a token in chat, files or code; the sandbox safety system blocks that anyway.
- Add a job: figures/jobs/<name>.json {"prompt": ..., "seed": N, "concept_only": true|false}. Push -> workflow runs ->
  results committed to figures/out/<name>/ (concept.webp, model.glb, log.txt). Then `git pull`.
- concept_only=true first; show owner the concept; after approval set false and push again (reuses the concept).
- Free ZeroGPU quota ≈ ONE TRELLIS run per day per account. A cron retry was blocked by the safety system,
  so re-push (touch a job file) the next day for queued jobs. Owner budget is $0 (no HF PRO).
- Status 2026-11-23: concepts done for beer_belly_man, hoodie_skeleton, old_fisherman, dragon_statue (owner approved all 4).
  model.glb done: beer_belly_man. Others queued (quota).
- Cleanup: `NAME=<name> HEIGHT=120 python3 system/figure_post.py` -> calls system/solidify.py (voxel flood fill, PITCH 0.5;
  0.35 runs out of RAM) -> solid watertight STL + renders renders/fig_<name>_color.png and _grey.png.
  Known issue: voxel solid loses fine detail (stair-steps). Next step planned: union of Blender voxel-remesh shell (0.25 mm,
  keeps detail) with the eroded voxel core (manifold3d) so it is solid AND detailed.
- Cults3D: tick "made with AI" (honest). No copyrighted characters (no Yoda/Superman/club logos).
- After figures: articulated (flexi) dragon = AI-sculpted head/wings/tail + proven barrel-joint chain (models/flexi).
- Use agents: design-critic (quality), mech-qa (print), listing-writer (marketing/price) before uploading.

- 2026-11-23 11:00: beer_belly_man uploaded (5.99 EUR). Cleanup that worked: figure_post.py (Blender voxel shell 0.25 mm + eroded voxel core, manifold union) -> fast_simplification to ~160k tris -> pymeshfix repair -> zip STL (<3.8 MB for Chrome upload) + 3MF. Render with system/fig_render.py (color = AI texture as paint suggestion, grey = real print file).

- 2026-11-23 12:25 OWNER RULE: only FREE systems, no paid credits. Tripo API key is in secret TRIPO_API_KEY but the account has 0 credits (no free API credits any more) and Tripo free outputs are NOT licensed for commercial use -> do not use Tripo. Free sources: Hugging Face TRELLIS (MIT, ~1 run/day, HF_TOKEN secret) and Hunyuan 3D web (20/day, email login, owner logs in on his PC). Jobs now use engine=trellis. Do not create extra accounts to get around limits.

- 2026-11-23 12:45: Flexi Dragon v2 (models/flexi/dragon2.py, plate scales + spikes, validated) uploaded step 1 on Cults3D; Chrome disconnected before the price step -> finish: Cults3D > Designs (creations/mine) > draft 'Flexi Dragon with Wings...' > set price 2.99 EUR, Publish. Files: upload/flexi_dragon_stl.zip, renders/flexi_dragon_v2*.png.

- 2026-11-23 13:20: Dragon Egg Box uploaded (models/dragonegg/egg.py). Bundles active: Sci-Fi Complete, Fantasy Complete (Cults3D bundles: add designs one checkbox at a time with ~2.5 s pauses, reload to verify, then click ETKINLEŞTIR/Activate).


## STATUS SNAPSHOT 2026-11-23 14:00 (weekly limit almost used; continue from another Claude account)
### Live on Cults3D (rmznsvrn / Savranne Studio), all with "made with AI" ticked
Sci-Fi Outpost Vol.1 4.99 | Vol.2 4.99 | Sci-Fi dice tower 4.99 | Bases 3.99 | Deck box 2.99 | Medieval village 4.99 |
Graveyard 4.99 | Dungeon 4.99 | Camp 4.99 | Objective markers 1.99 | Fantasy watchtower dice tower 4.99 | Crypt dice tower 3.99 |
Beer Belly Man figure 5.99 | Flexi Dragon v2 2.99 | Gridfinity Workshop Pack 3.99 | Dragon Egg Box 3.99 | Gridfinity paint holder FREE.
Bundles active (-30%): Sci-Fi Complete (5), Fantasy Complete (6).
### Upload recipe (Claude in Chrome on owner's PC, Cults3D form)
1. navigate https://cults3d.com/en/creations/new, run JS to set creation_name / creation_description / creation_details /
   creation_flat_keywords, tomselect setValue for creation_category_id (31 Game, 23 Art, 30 Home, 27 Tool),
   creation_sub_category_ids (98 RPG, 91 board games, 99 toys, 96 mechanical toys, 40 people, 43 sculptures, 61 home decor,
   106 tool holders), creation_meta_tags (no_support, print_in_place, articulated, functional_part); click creation_made_with_ai.
2. find the two hidden file inputs (first = models, second = images); file_upload zip (<3.8 MB per call) and jpgs.
3. wait, click the last button[type=submit] (Next). 4. On /price/edit set creation_download_price (EUR) and click input[name=commit].
Upload packs live in upload/ (gitignored, rebuild with zip -j from the stl folders).
### Queued / next
- AI figures (FREE ONLY): concepts approved for dragon_statue, hoodie_skeleton, old_fisherman. Each day push a change to a
  figures/jobs/*.json (e.g. bump a "try" field) -> GitHub Action runs TRELLIS with HF_TOKEN -> figures/out/<name>/model.glb.
  Then: python3 system/figure_post.py (NAME, HEIGHT=120) -> decimate+pymeshfix to ~140k tris -> zip STL + 3MF ->
  system/fig_render.py renders -> upload (5.99 EUR). Owner wants the realistic dragon first (static), then an articulated
  version using its head/wings on the barrel-joint chain.
- Owner should sign up (Google) at printables.com, makerworld.com, thangs.com -> upload the same products there
  (tag as AI). NOT MyMiniFactory/Thingiverse (they ban AI). Hunyuan 3D web (3d.hunyuan.tencent.com, email login) = extra free
  figure source once owner logs in on his PC.
- More code-made products: keep quality high (design-critic agent before upload). Ideas not done yet: sci-fi Vol.3
  (pipes/tanks/ruins), medieval Vol.2 (market stalls, walls), more Gridfinity (tool-specific), flexi gecko/axolotl/shark
  (validated, need the dragon2-style detail pass before upload).
### Owner preferences
Turkish, short messages, copy-paste lines for anything he types, no paid services, publish allowed ("üret koy"),
show only polished images, never type his passwords/keys, tokens only via GitHub secrets.

## UPDATE 2026-11-23 17:50
- The other account's retry (commit 2e5386f, 13:58) failed: HF ZeroGPU free quota was 0 for the day ("exceeded your ZeroGPU runs limit").
- Cause found: figure_job.py tried all 3 jobs in one run, so the daily quota was split / wasted. Fixed:
  only ONE 3D attempt per run, jobs sorted by "priority" (dragon_statue = 1, others default 9).
- Tomorrow (2026-11-24, after ~10:00 TR): bump figures/jobs/dragon_statue.json (e.g. add/raise "try") and push.
  Only the dragon runs. When model.glb appears, follow the beer-man cleanup recipe (system/figure_post.py), render, design-critic, upload ~5.99 €.
  Next days: give hoodie_skeleton priority 2, old_fisherman priority 3 (or just leave default; one per day in name order).

## UPDATE 2026-11-23 21:35
- Kaggle: owner DELETED the Kaggle account (job sat in "queued" > 75 min, no output). kaggle3d workflow disabled. Do not use Kaggle.
- 3D sources now: Hugging Face TRELLIS (1/day, figure.yml) + Hunyuan 3D web (3d.hunyuan.tencent.com, owner logs in on his PC,
  Claude drives it via Claude in Chrome with figures/out/<name>/concept.webp as input image).
- Next code product: Flexi Gecko detail pass (dragon2-style), owner approved 2026-11-23 21:33.

## UPDATE 2026-11-23 23:00 (this account)
- Hunyuan 3D GLOBAL works: hy3d.tencent.ai (email login, owner's account; 5 free generations/day shown, "limited-time").
  Chinese site 3d.hunyuan.tencent.com needs an application (applied, pending) - not needed.
  The model viewer freezes the owner's PC Chrome. Download WITHOUT opening the viewer: on hy3d.tencent.ai run page JS:
  POST /api/3d/creations/list body {} -> creations[].result[0].urlResult.glb -> create <a href=url> and click (native download).
  Owner then attaches the .glb to chat. (Do not print the signed URL; it is redacted by the tool anyway.)
- dragon_statue: model.glb from Hunyuan (94 MB, not committed) -> figure_post.py (needs libigl, shapely, rtree, pymeshfix)
  -> decimate 160k + pymeshfix -> figures/out/dragon_statue/dragon_statue_print.stl (1 body, watertight, 146x74x120 mm,
  99.4% of surface >= 1.0 mm thick). upload/dragon_statue_stl.zip (3.8 MB), dragon_statue_3mf.zip, jpgs.
  New grey multi-view renderer: system/fig_views.py (front/back/side/top/scale with coin). fig_render.py hung 28 min on the
  94 MB GLB - avoid it for big GLBs; figure_post.py colour render works.
  Status: waiting owner approval to upload (5.99 EUR, made with AI, supports needed under wings).
- Flexi Gecko v3 (models/flexi/gecko3.py): joints validated (full sweep +/-35, min gap 0.345). design-critic: FIX FIRST
  (pimple-like bumps, boxy links, weak head/eye, abrupt tail tip). Not shown to owner yet.

## UPDATE 2026-11-24 01:50
- Dragon: draft on Cults3D account **aisaasavran** (NOT the Savranne store rmznsvrn) - Chrome got logged in with Google as aisaasavran
  after the Cloudflare check. Not published. Waiting owner: publish there, or log into rmznsvrn and re-upload (upload/dragon_statue.zip + dragon_statue_1..5.jpg ready, listing text in this session; 5.99 EUR, made with AI, cat 23 / sub 43).
- Gecko v3: 4 critic rounds (scales -> pointed plates, wedge head, sunk eyes, chamfered jaw, scaled tail tip). Joints OK (min gap 0.345). Preview sent to owner, waiting approval.
- HF ZeroGPU still 0 quota at 22:40 UTC. Owner's PC Chrome was asleep at 01:35 local -> Hunyuan not run.
- NEW DIRECTION (owner 2026-11-24 01:43): car parts/accessories line. Research notes:
  * Material: PLA softens ~55-65 C; cabin air 47-60 C, dashboard 69-80 C -> listings must say PETG (shaded) / ASA (sun-exposed).
  * eBay: car trim is a top 3D-printed category, but single-vehicle parts sell slowly (<10/month even for best). -> prefer
    families that fit many cars (parametric by make/model table) over one exact OEM part.
  * Exact OEM replacement parts need the physical part or official dimensions - we cannot measure; do not sell fit we cannot verify.
  * No brand logos/badges; "compatible with <model>" text only. No safety-critical parts (airbag paths, seat belts, brakes).
  * TR market leaders 2026: Renault Clio (1st 9 months), Togg T10X (monthly leader), VW T-Roc, Renault Megane Sedan/Boreal/Duster, Toyota Corolla.
- 2026-11-24 02:40 Vent Buddy line started (owner approved idea; "target car brands/models whose owners buy most, worldwide").
  models/vent/ventbuddy.py: gecko figure (39x33x10 mm, flat back, blind pocket) + flat clips S (gap 1.4, slats ~0.8-2.2 mm)
  and L (gap 2.8, ~2.2-4 mm); slats are typically 1-5 mm. render_vent.py (hero on vent, plate). Critic round 2 fixes done
  (wedge face, side eyes, crest, spots, curled tail, flat toe pads, hidden clip). Not sliced yet. Waiting owner approval.
  Plan next: dragon/cat buddies; then model-family parts for high-accessory-spend owners (Tesla Model 3/Y, Jeep Wrangler,
  Ford Bronco, pickups) - only parts whose dimensions are published or parametric.
- 2026-11-24 03:10 Vent Buddy series: gecko, cat, dragon (critic fixes applied: cat eyes recessed, dragon longer snout,
  bat-wing scallops, top hands removed). Upload packs in upload/ventbuddy_<char>.zip + _N.jpg (upload/ is gitignored -
  rebuild with the loop in this session if missing). Listings: models/vent/LISTINGS.md (1.99 EUR each, Flexi Gecko v3 2.99).
  Owner approved uploading all of them (2026-11-24 02:11, "price as you like"). Morning upload task set for 10:00.
- Headrest post sizes found: 10, 11, 12, 12.7, 13.8/14, 16 mm (Ford 10/12/12.7, Toyota 12/13.88, Honda 10/12.7, GM 10-14).
  Headrest hook design needs care: print orientation vs load (hook bending across layers) - design two-part or flat hook.
- 2026-11-24 09:35 Dragon statue PUBLISHED on Cults3D account aisaasavran (5.99 EUR):
  https://cults3d.com/en/3d-model/art/rock-perch-dragon-statue-120-mm-winged-dragon-on-rock-collectible-figure
  Flexi Gecko v3 upload started (form filled, files NOT attached) when Chrome extension disconnected. Redo from /creations/new.
  Note: on this account the "made with AI" checkbox comes pre-ticked - untick it for code-made models. Listing data: /home/claude/listings.json (session) / models/vent/LISTINGS.md.
- 2026-11-24 09:45 PUBLISHED on aisaasavran: Flexi Gecko v3 (2.99), Vent Buddy Gecko/Cat/Dragon (1.99 each, Home>Home Decor 30/61, AI box unticked).
  URLs: /en/3d-model/game/flexi-gecko-v3-detailed-print-in-place-articulated-lizard-no-supports,
  /en/3d-model/home/vent-buddy-gecko-peeking-car-air-vent-clip-figure-no-supports-2-clip-sizes,
  /en/3d-model/home/vent-buddy-cat-cute-peeking-kitty-car-air-vent-clip-no-supports-2-clip-size,
  /en/3d-model/home/vent-buddy-dragon-baby-dragon-car-air-vent-clip-figure-no-supports-2-clip-s
- 2026-11-24 09:45 ShiftBot T-01 restart (owner: "finish it, publish at a high price"; T-01/T-02 so far = Blender concept renders only,
  NO printable files). Step 1 done: system/joints.py
  * hinge(c): knuckle hinge, axis X, teardrop holes, child pin through outer knuckles. Validated c=0.20..0.40:
    0-180 deg sweep in 5 deg steps -> overlap 0, min gap = c (0.196/0.246/0.296/0.346/0.396), child never below bed.
  * hinge(c, detent=True): ridge on child face, notches at 0/90/180 (clearance c), groove 0.12 mm shallower than the
    ridge -> designed 0.11 mm3 interference between poses (click/friction), 0 at poses; printed-pose gap = c.
  * test_card(): 5 hinges 0.20-0.40 with dot index -> system/out/hinge_test_card.stl (free product later).
  * render: renders/joints_hinge_card.png (internal, not for owner).
  Next: ball joint (shoulders/hips), then system/skeleton.py (head->chest, arms->sides, legs->rear), then shell.
  Design rule: chest/head must NOT read as a red truck-leader robot (no windows-on-chest, no face-plate/antenna look).
- 2026-11-24 10:05 system/joints.py ball_joint(c): support-free (ball clipped by 45 deg cone below, cavity roof = 45 deg cone),
  swing slot in YZ plane. Validated c=0.25/0.30/0.35: 1 body each, printed gap = c, captured (lift c+0.6 collides),
  swing -15..90 deg no collision, side tilt free to 15 deg (collides at 20), twist free 360.
- T-01 TRANSFORMATION SCHEME (decided 2026-11-24, simple + robust, all hinge axes along X = parallel to the bed):
  * Vehicle mode = robot lying FACE UP, straight. Car front/hood/windshield/cab = robot chest+abdomen; pickup bed = robot
    thighs/legs (side by side); robot back = flat chassis (prints on the bed). Wheels: front pair on the torso back/sides at
    shoulder level, rear pair on the outer calves; wheels recessed so the chassis is flat (wheels flush).
  * PRINT POSE = vehicle mode (chassis flat on bed).
  * Head: click hinge at the torso top edge, low (near the chassis), folded 180 deg into a pocket open to the bed and to
    the top edge -> head prints lying in the pocket; flips up 180 deg for robot mode.
  * Feet: click hinges at the ankles, folded 90 deg up = tailgate / rear bumper in vehicle mode; unfold to stand.
  * Shoulders: ball_joint (swing slot forward), arms lie along the torso sides = car sides in vehicle mode.
  * Elbows, knees: click hinges 0/90; hips: click hinges (sit / pose). Robot stands by tipping the body upright.
  * Look rules: original pickup-truck cues (not a famous robot): no chest windows, no face-plate+antennae; crimson/gold.
  Next step: system/skeleton.py block-out of these parts with the joints, full-sweep validation, then shell detail.
- 2026-11-24 10:40 system/skeleton.py T-01 block-out WORKS: torso, head, 2x upper arm/forearm, 2x thigh/shin+foot.
  Joint type = fork/tongue knuckle (link ends concentric with the axis, links 2R=18 deep at limb joints, axes at z=9),
  bands next to each axis cleared on both sides; thick bodies (torso 26) cleared outside the slab in fold directions.
  Head is built in robot pose, jointed, then folded 180 into a pocket (pocket longer than the head-corner sweep radius).
  Validation (STEP=5, each joint swept alone vs ALL other parts): all 9 joints 0 overlap; printed gaps 0.295 everywhere;
  every part 1 body. Ranges: head 0..180, shoulders -90..90, elbows -90..0, hips -90..30, knees 0..90.
  NOT yet: combined poses (e.g. bent knee + hip), click detents on these joints, shell detail, wheels, stability check,
  slicer test. Render (internal): renders/t01_skeleton_blockout.png. Pitfall found: Python `a + b ^ c` = `(a + b) ^ c`.
- 2026-11-24 11:05 system/shell_t01.py shell pass 1 (hood+raked windshield+A-pillars, grille/headlights, head = hood scoop +
  bed-side face engraving, door panels+handles on arms, bed rails on thighs, tailgate+tail lights on feet, 4 wheels).
  Additions are clipped by joint keep-out cylinders (R+c+0.8). Hip range now -85..30 (rail). Full STEP=5 validation:
  all 9 joints 0 overlap, printed gaps 0.295, every part 1 body. renders/t01_shell1.png (internal).
  HONEST STATUS: mechanically sound but still looks like a block toy. Needed for a premium (12-15 EUR) listing:
  real truck proportions (rear narrower than the front now: arms+front wheels +-37.8 vs legs+rear wheels +-25.5),
  cover the open fork slots with armour plates that sit outside the keep-outs, a designed chest (robot front = vehicle
  top: hood/windshield must read as an original chest), face detail, robot-mode silhouette (shoulders/feet), bevels,
  click detents on hips/knees so it stands, combined-pose check, MuJoCo/centre-of-mass stability, OrcaSlicer test,
  then design-critic + mech-qa before showing the owner.
- 2026-11-24 11:50 T-01 pass 2: legs wider (LEG_X 3.5..22.8), rear wheels 7 mm wide, front wheels 3 mm (track closer),
  knee cover plates on thighs. HEAD MOVED to a back-half pocket (axis z=6.6, head 12.4 deep): chest/hood are now
  continuous (no hole in robot chest); head swings out through the robot's back. Bands are now direction-aware
  (one-way joints only clear their fold side). Full STEP=5 validation again 0 overlap / 0.295 gaps / 1 body each,
  non-jointed neighbours all >= 0.6 mm apart. Renders: renders/t01_shell2_vehicle.png, t01_shell2_robot.png (internal).
  Still blocky; next: chest design (windshield recesses read as two "eyes" - decide: embrace as an original chest face or
  remove), armour over hip/shoulder forks, bevels (do in Blender export with keep-out mask), proportions of the cab.
- Hunyuan: hoodie_skeleton concept REJECTED by Hunyuan ("Detection failed", skull). old_fisherman generated OK (1 free
  generation left today); GLB download started via JS anchor at 11:38 - waiting for owner to attach it.
- 2026-11-24 12:35 T-01 pass 3: pickup bed (leg tops hollowed to floor z=11 with 2.4 mm outer walls + rails, ribs),
  tailgate = feet lowered to 20.5, single shallow windshield glass recess. BUG FIXED: fold sense must flip when the
  child lies at +Y of the axis (head) - it was notching the hood. Hips limited to -40..30 so the cab rear stays solid
  (thick-body clearance only applied for folds > 45 deg). Full STEP=5 validation: 0 overlap, gaps 0.295, 1 body each.
  Renders t01_shell2_vehicle/robot.png updated (internal). Reads more like a pickup now; robot mode still blocky.
- 2026-11-24 13:50 T-01 pass 4 (design-critic WIP list applied in part): helmet head (rounded, visor slot, crest, cheek
  guards, 6 mm neck), fists with knuckle grooves on forearms, wheels 24 mm dia (front 4 mm wide, rear 6 mm), thigh
  outer side plates between joints, solid shins with tonneau panel line, arms moved out (ARM_X 25.4..34.4) to clear
  plates. Full validation: 0 overlap, gaps 0.295, 1 body each, non-joint neighbours >= 0.6 mm.
  Critic items still TODO: raked windshield wedge + dark side windows on torso sides, half-round fender arches with 2 mm
  lip, cut torso "skirt" ~40% into two hip plates, knee caps + fake pistons, sloped toes + heel spur, 0.8 mm chamfers,
  pauldrons over shoulder wheels. Critic WIP score: silhouette 3, detail 3, readability 3, originality 7.
- 2026-11-24 14:20 T-01 pass 5: front wheels moved onto the UPPER ARMS (y=111, outer face) -> shoulder wheels at the
  shoulder line in robot mode, front axle in vehicle mode; cab side windows (0.6 mm recess above the arms); sloped toe
  chamfer on feet. Fender arches tried (fused to tyres read as solid blobs) -> removed. Validation: 0 overlap, 0.295,
  1 body each, neighbours >= 0.6. Remaining: torso skirt split into hip plates, knee caps/pistons, chest detail,
  chamfers, detents, stability + slicer, critic round.
- 2026-11-24 14:55 Old Fisherman PUBLISHED on aisaasavran (4.99 EUR, Art>Sculptures 23/43, made with AI ticked):
  /en/3d-model/art/old-fisherman-with-fish-120-mm-bearded-sailor-character-figure-angler-gift
  Pipeline: Hunyuan GLB (82 MB, owner attached) -> figure_post.py (6 min, 1 body, watertight) -> decimate 140k +
  pymeshfix -> 99.3% of surface >= 1.0 mm -> fig_views.py (5 grey views) + figure_post colour render.

## 2026-11-24 — Hoodie Skeleton yayında
- TRELLIS.2 GLB (ince kapalı yüzey, kapak açık) → figure_post.py 28 parça / 6.7 cm³ veriyordu (renderda siyah delikler).
- Yeni: `system/solid_shell.py` (R=10, pitch 0.3): voxel kabuk + çekirdek = erode(fill(dilate(kabuk,R)),R+2) → tek gövde, su geçirmez, 65.7 cm³. Sonra 120k üçgen + pymeshfix.
- Yayın: https://cults3d.com/en/3d-model/art/hoodie-skeleton-figure-120-mm-spooky-cute-streetwear-skull-statue — 4.99 €, AI işaretli, Art > Sculptures & Busts + People.
- TRELLIS çıktıları için önce solid_shell.py kullan.

## 2026-12-01 — Flexi Axolotl yayında
- aisaasavran, 2.99 EUR, Game > Toys, AI kutusu işaretsiz: https://cults3d.com/en/3d-model/game/flexi-axolotl-cute-print-in-place-articulated-toy-no-supports-no-assembly
- Bekleyen: Flexi Shark (görünüş zayıf, iyileştirilmeden yüklenmeyecek). T-01 sahibin isteğiyle beklemede.

## 2026-12-01 — SHIFTBOTS FABRİKASI (sahibin kararı: premium + "nesne seç → dönüşen robot" sistemi)
Sahip kararları: araç tipleri = pickup (T-01), spor araba, tank, jet, iş makinesi. Sipariş sohbetten
("tank, yeşil, 15 cm"). Cults3D'ye yüklemeden önce görseller sahibe gösterilir. Fiziksel baskı yok → her şey kanıt C.
- `system/factory.py` YENİ: `python3 system/factory.py pickup --name t01 [--scale 1.0] [--clear 0.25 0.30]`
  → system/out/factory/<ad>/<ad>_c025.stl, _c030.stl, report.json. Kontroller: tek tek eklem taraması, birleşik pozlar
  (robot_stand, action_arms, action_legs, all_min, all_max), baskı aralığı = c (±0.02), tek gövde, yatağın altına inmeme,
  robot modunda ayakta durma (kütle merkezi ayak tabanı içinde, pay > 1 mm). Hata → exit 1, STL yazılmaz.
- Ölçek hilesi: c/s aralıkla kurulur, s ile büyütülür → basılan aralık her boyda c. 0.8–1.6 arası geçti (gap 0.293–0.295).
- `skeleton.configure(**oranlar)` (TW, T_Y0, T_Y1, T_Z, HEAD_W, LEG_X, KNEE_Y, ARM_IN, ARM_W, SH_DROP, ELB_DROP):
  aile oranları. configure() = T-01. Spor/tank/uzun bacak oranları çıplak iskelette geçti (dress yok).
- BULUNAN HATA (düzeltildi): T-01 arka stop lambası camı tabandan 0.3 mm taşıyordu → robot modunda lambaların
  üstünde durup devriliyordu (pay -7.2 mm). Cam taban hizasına alındı → pay +10.1 mm. T-01 STL'si henüz satılmadı.
- Hız (ölçüldü): tam T-01 kontrolü STEP=5 iki aralık ≈ 4.5 s (4 çekirdek).
### Sıradaki adımlar (sırayla)
1. T-01 premium görünüm: kalça plakaları, diz pistonları, göğüs detayı, pahlar; render (Blender) fabrikaya bağlanacak
   (`--render`): araç kahraman, robot kahraman, dönüşüm adımları, renk sayfası. design-critic → sahibe göster.
2. Klik kilit (joints.py detent) iskelet eklemlerine; robot modunda çökmemesi için.
3. Fabrikaya dilimleyici (OrcaSlicer CLI: süre + gram) ve ilan metni (listing-writer) adımı.
4. Aile: spor araba (en kolay) → tank → iş makinesi → jet (kanat menteşesi gerekir).
- 2026-12-01 öğle (limit doldu, yarım): factory.py'ye kenar yuvarlama eklendi (round_edges, ROUND=0.6; ROUND=0 hızlı deneme),
  iki aralık GEÇTİ (pay 9.87 mm, ~5.5 dk). Yeni system/factory_render.py (gerçek baskı geometrisi, siyah lastik/krom jant).
  shell_t01: WHEELS + ZONES (cam, far, ızgara, stop, vizör) eklendi — ZONES renderı HENÜZ DENENMEDİ.
  Sıradaki: `python3 system/factory_render.py pickup --name t01` ile bak; robot modu hâlâ kutu gibi → kalça plakası,
  diz pistonu, göğüs detayı, büyük kafa; design-critic; sahibe yalnız cilalı sonuç.
- 2026-12-01 16:20: ZONES renderı ÇALIŞIYOR (cam, kızıl stop/far, camgöbeği vizör ışığı, altın şerit). Pass 6: kaputta yükseltilmiş
  altın şeritler + yan havalandırma yarıkları. Tam fabrika (yuvarlamalı) iki aralık GEÇTİ, pay 9.87 mm.
  design-critic: 4/10, FAIL. Doğru tespitler: kafa çok küçük (~12 mm, hedef 18–20 mm, kanat/sırt yüzgeci), robot
  "kırmızı tuğla", gri = astar gibi (daha koyu gunmetal saten), araç görseli çok uzak (kadraj %25 → %60–70; factory_render
  araç kamerası: L*1.25,-2.3,1.15 çok uzak), robot göğsü: köşe pahları 3–4 mm, bel 6 mm/yan daralt, omuz pedleri 22x18 15° V,
  diz zırhı 14x10, ayak 30 mm + topuk. Ön cam bandı tek başına düşük risk; paket bütünü 80'ler kırmızı mini-araba robotuna
  benziyor → camı V yap veya 3 mm orta omurga, füme-amber renk. (Kritik "kasa/stop yok" dedi: yanlış, var ama görünmüyor.)
  Sıradaki: kafa büyütme (skeleton build içinde, cep boyu da büyür) en büyük etki; sonra omuz pedi + göğüs pahı.

## >>> YENİ HESAP BURADAN BAŞLAR (2026-12-03) <<<
- Durum: T-01 premium işi sahibin isteğiyle DURAKLATILDI ("uzun sürecekse durdur"). Sahip "T-01'e devam" derse başla.
- Kurulum: `pip install --break-system-packages manifold3d trimesh scipy bpy`
- Hızlı kontrol (~3 s): `ROUND=0 python3 system/factory.py pickup --name t01q --step 15 --clear 0.30`
- Tam kontrol + STL (~5 dk): `python3 system/factory.py pickup --name t01`
- Görsel (~1 dk hızlı / ~4 dk tam): `ROUND=0 python3 system/factory_render.py pickup --name t01 --res 700 --spp 32`
- İlk iş: kafayı büyüt (skeleton.build içindeki helmet + torso cebi), araç kamerasını yaklaştır, sonra design-critic listesi (yukarıda).
- Kurallar: sahibe yalnız cilalı görsel; Cults3D'ye yükleme sahibin onayıyla; PR kontroller geçince kendin birleştir (CLAUDE.md).
- Tahmin: satılabilir seviye için 2–3 tasarım turu.
- 2026-12-08 ADIM 1 BİTTİ (pass 7): kafa büyütüldü (HEAD_W 16→20, HEAD_Z 6.2→7.2, boy ×1.2, eksen z 7.6, cep T_Y1-38).
  Kafa menteşesi kafa kalınlığına göre (R=HEAD_Z), açıklık -21..21, orta dil = kafa genişliği (mid_frac=HEAD_W/42).
  Hata dersleri: (1) R=6 kalınca 40°'de gövdeye çarptı; (2) orta dil kafadan geniş olunca cep duvarına girdi.
  Vizör boya bölgesi artık S.VISOR'dan hesaplanıyor. Araç kamerası yaklaştırıldı (L*0.78,-1.4,0.62).
  Tam kontrol iki aralık GEÇTİ, pay 9.85 mm. Sıradaki ADIM 2: omuz pedleri (V gövde) + göğüs köşe pahları + bel daraltma.
  Sahip kuralı (12-08): her adım bitince sahipten "devam" onayı al.
- 2026-12-08 ADIM 2 BİTTİ (pass 8): omuz pedleri (gövdeye bağlı, y >= SH+9+c+0.7, dış ucu ARM_X[1]-0.3'te biter: omuz
  tekerleği -90°'de pedin üstünden geçiyor — pedi tekerleğe uzatma, 51 mm³ çarpışma çıktı) + tavan/kaput yan kenar pahları 2.6 mm.
  Bel daraltma YAPILAMADI: kalça menteşeleri gövde kenarına kadar (x 3.5..22.8) uzanıyor; ancak bacak oranı değişirse.
  Etki: araçta ön çamurluk köşeleri iyi; robotta pedler küçük görünüyor (tekerlek kısıtı). Tam kontrol GEÇTİ.
  Sıradaki ADIM 3: robot alt gövde (bacak çentikli etek) + gri uyluk/ön kol: diz zırhı 14x10, koyu gunmetal saten, ayak/topuk.

- 2026-12-08 ARAŞTIRMA (kod yok): research/2026-12-08_transforming_robots_market_and_engineering.md — pazar + mühendislik.
  İki kritik risk bulundu (test edilmedi): uzuv menteşeleri tablaya değiyor (fil ayağı kaynatabilir, kılavuz ≥2 mm),
  kafa cebi tavanı ~22 mm köprü (sarkma). Önerilen sıra o dosyanın sonunda. Sahip onayı beklenir.

## 2026-12-12 — T-01 TAMAMLANDI + FABRİKA TAMAMLANDI (bu hesap, sahibin isteği: "t01'i tamamla, fabrikayı geliştir tamamla")
Tek komut: `python3 system/factory.py pickup --name t01 --render` (≈10 dk kontrol + ≈15–25 dk render).
Çıktılar `models/t01/` içine kopyalandı (STL + 3MF, 0.25/0.30/0.35 mm), görseller `renders/t01_*`.
Yeni (hepsi kanıt C = simülasyon; fiziksel baskı yok):
- Dönen tekerlekler: 4 tekerlek ayrı gövde, ana parçadaki aks + krom göbek kapağı ile tutsak (aralık c her yerde,
  delikler damla/teardrop, tekerlek iç alt kenarı fil ayağı payıyla pahlı). Araç masada gövdesiyle durur; tekerlekler
  elle/itmeyle döner (tam serbest yuvarlanma için gövdenin tabladan kalkması gerekir — baskıda imkânsız, not edildi).
- Klik eklemler (skeleton.detents): dilin -X yüzünde U-yarıkla serbest kalan 1 mm esnek dil + küre tümsek (0.20 mm
  giriş), çatalda çentikler (tümsek + c) — kafa 0/180, omuz -90/0/90, dirsek -90/-45/0, kalça -30/0/30, diz 0/45/90.
  Kontrol: çentiklerde çakışma 0 ve boşluk ≥ c, aralarda yalnız tasarlanan ≈0.08 mm³. Kuvvet tahmini D sınıfı.
- Baskı riski kontrolleri (system/printcheck.py): ilk katman (fil ayağı 0.15 mm) ve "başka parçanın 1.2 mm üstünde
  geniş tavan" (sarkıp kaynama). Bulunan ve düzeltilen: kafa cebi tavanı (20 mm köprü → 45° sırt + çatı, açıklık
  hesaplı), uyluk diz plakası (8 mm sarkma → kaldırıldı, diz zırhı kaval üstüne alındı).
- Görünüş turu 9: kabin 30 mm (T_Z), bölünmüş ön cam, tavan ışık barı (4 LED), ızgara + far bandı kafa menteşesinin
  üstünde, krom tampon çubukları, kasık plakası, kasa duvarları 23 mm, ayak 23 mm, kafa 23 mm geniş, altın diz zırhı,
  koyu yumruk/burun. Kalça aralığı -30..30 (kasa duvarı -40'ta gövdeye değiyordu).
- Fabrika: 3MF yazıcı (bağımlılıksız), PrusaSlicer CLI dilimleme (`apt-get install prusa-slicer`, system/slice.py),
  ilan metni (system/listing.py → LISTING.md), render seti (factory_render.render_set: robot, araç ön/arka, 4 dönüşüm
  adımı, 5 renk), hızlı önizleme (system/preview.py), GitHub Actions kontrolü (.github/workflows/factory.yml).
- Ders: CrossSection çokgeni saat yönündeyse alanı 0 olur (sessizce boş kesim) → alan > 0 kontrol et.
- Ders: düz yüzlerde köşe noktası seyrek → yükseklik profili için silüeti (project) sıkça örnekle.
Açık kalanlar: aile modelleri (spor araba, tank, jet, iş makinesi) iskelet oranlarıyla hazır ama kabukları yok;
fiziksel test baskısı (menteşe kartı + T-01) sahipte; Cults3D yüklemesi sahibin görsel onayıyla.
- Eleştirmen turları (bağımsız ajan, design-critic ölçütü): 1. tur 5–6, 2. tur 6–7, 3. tur siluet 6, detay 6, malzeme 7,
  okunurluk 6, özgünlük 5, kompozisyon 7 → FAIL (geçme şartı hepsi ≥ 8). Boya/kamera ile varılabilecek tavan bu.
  Kalan sorunlar YAPISAL (iskelet düzeyi): (1) robot oranları — kabin gövde büyük, kollar kısa blok, kafa küçük ve
  arkada; (2) araç — gövdeye gömülü çamurluk yok, kasa açık/iki yarım, kafa menteşesi ön tampon "silindiri" gibi;
  (3) bel/diz menteşe yığınları robotta açıkta. ÖNERİ (T-01 v2 iskeleti): kafa göğüs içine dikey cebe (menteşe öne
  değil yukarı), kollar 2 parça + omuz ekseni daha dışarı (ARM_IN↑), bacaklar araç genişliğinde (LEG_X 3.5..30) ve
  kasa kapağı bacak üstünde tek plaka, çamurluk kemerleri gövdede (tekerlek gövde yanına gömülü). Bu yeni bir aile
  oranı + yeni dress() demek; fabrika kontrolleri aynen kullanılır.
- Bu yüzden Cults3D'ye yükleme ÖNERİLMEDİ (karar sahibin): mekanik dosyalar hazır ve doğrulanmış (kanıt C).

## 2026-12-13 — T-03 "RIDGEBACK" (premium, yeni iskelet oranları) + PREMIUM RENDER SİSTEMİ (bu hesap)
Sahip isteği (12-12 gece): "her şeyiyle mükemmel, premium ayrıntılı, görseli/dönüşümü gerçek gibi; 10'da 9.5 alacak şekilde".
Dal: `t03-premium`. T-01 dosyalarına/Cults3D T-01 ilanına dokunulmadı (T-01 hacimleri birebir aynı, kontrol edildi).
- Aile `ridgeback` → `system/shell_t03.py` (PROPORTIONS + head_builder + dress). Hızlı kontrol:
  `ROUND=0 python3 system/factory.py ridgeback --name t03q --step 15 --clear 0.30 --no-export` (~5 s)
- skeleton.configure yeni anahtarlar (varsayılanlar = T-01, geriye uyumlu): HEAD_Z/HEAD_AZ/HEAD_KY/FOOT_Z, HEAD_BUILDER
  (aile kafa geometrisi), HEAD_DZ (kafa menteşeden öne taşabilir), HEAD_JX/HEAD_MID (kafa menteşe genişliği/dil), HEAD_R,
  WHEEL_R, POCKET_Y, GABLE_A, RANGES (eklem aralığı: sh/el/hip/kn). factory.clamp_pose pozları aralığa kırpar.
- T-03 kararları: omuz yalnız 0..90 (geri) — ön çamurluk (üst kolda, tekerleğin önü/üstü) ancak böyle torsoya çarpmıyor;
  dirsek -90..0 için çamurluk ELB+9+c+2.6'dan başlar. Kalça 0..30 (bel plakası önde). Ön tekerlek merkezi SH-11 (daha
  yakını omuz çatalına girer: aks + göbek kapağı payı). Kafa: kafes kask (2 rib + çapraz bar), sarmal vizör, gri çene;
  antene/yüz ızgarası YOK (Optimus benzerliği eleştirisi). Kafa menteşe dili (HEAD_MID 29.4) kafadan geniş olmalı:
  yoksa cep kesimi (knuck kutusu) çatal yüzünü siliyor ve klik tümseği hiç değmiyor (max_click_interference 0 → bozuk).
- Render: `system/render_pro.py` (+ `system/decals.py`). Parça boyası üçgen sınıfı; baskı-pozu koordinatları mesh
  özniteliği ("rest", "rnorm") → şerit ve çıkartmalar her pozda parçaya yapışık (kapı yazısı, kasa, bagaj kapağı, lastik
  yanak yazısı UV projeksiyonu). Metalik pul + vernik boya, AO panel çizgisi, kenar aşınmalı gunmetal, Weighted Normal.
  `ROUND=0.6 python3 system/render_pro.py ridgeback --name t03 --res 1000 --spp 72 --only robot,vehicle,rear,terrain,steps,anim`
  Çıktı system/out/pro/t03/. Arazi çekimi (toprak, taş, gün batımı güneşi) = "gerçek gibi" görsel.
- Eleştirmen (bağımsız ajan) T-03 tur 1: 5.6/10 (kafa Optimus'a benziyor, araç okunurluğu 4, tekerlek küçük).
- Eleştirmen turları (bağımsız ajan, her tur aynı ölçüt): 5.6 → 5.8 → 6.3 → 6.3 (tur 4). Tur 2–4 eklenenler: kafes kask +
  dar vizör + asimetrik şnorkel (yüz ızgarası/anten yok), tekerlek R 17 + beadlock halka + 10 cıvata, ön çamurluk tekerleğe
  ortalandı (WY = SH-11; daha önü aks/göbek kapağını omuz çatalına sokar), dirsek -60..0 (çamurluk için), kabin yüksek
  (T_Z 39, kaput 28), ön camda koruma ızgarası (göğüste "cam" izlenimini kırmak için), kaput ortasında metal sırt omurgası
  ("Ridgeback" imzası, V amblem kaldırıldı), arka aks y=21 (arka çıkıntı kısaldı), ön kol +6 mm, gövde rengi yumruk,
  bel plakası uzadı (kalça menteşelerini önden örter), kasa havuzu + nervürler, alt kenarda koyu marşpiyel bandı (yerden
  yükseklik izlenimi; shader, "rest z < 4.6"). Varsayılan renk "sand" (çöl kumu + siyah şerit + turuncu ince şerit).
  Adım sayfası: hareket eden parça turuncu boyalı + kavisli ok (render_pro.steps_sheet).
- PLATO: 6.3'te durdu. Eleştirmenlerin üç turdur aynı dediği şey YAPISAL: (1) araç modunda gerçek kabin hacmi yok (tavan =
  robot karnı, kabin ancak gövde kalınlığı kadar yükselebiliyor; daha da yükseltmek robotta "göbek" yapar), (2) tekerlekler
  gövde dışında, çamurluklar kol/baldır üzerinde ince kanat gibi (tam kemer, omuz ileri dönüşü ve dirsek bükülmesiyle
  çakışıyor), (3) göğüste ön cam = G1 Transformers kalıbı (araç üstü = robot önü düzeninin doğal sonucu).
  9+ için gereken (eleştirmen tahmini 8.3–8.6 tavan): katlanır kabin kabuğu (ek paralel menteşe: robot sırtından/omuzdan
  kalkan tavan + direkler), çamurluk kemerleri gövdeye bağlı ve tekerleğin içine girdiği bir düzen, ellerin ön kol
  cebine katlanması (ek menteşe). Bu, yeni bir dönüşüm şeması = birkaç günlük iş; sahibin kararı.
- Lastik yanağı yazısı: boolean'ın uzun yelpaze üçgenleri UV'yi bozuyordu (yanak açık renk halka) → 0.03 tur üstü
  açısal açıklıklı üçgenlerde yazı kapalı (pratikte yazı yok). Düzgün yazı için yanak yüzeyi ince dilimlenmeli.

## 2026-12-13 (öğleden sonra) — T-04 "SIROCCO" (yeni şema denemesi: çöl yarış buggy'si)
Sahip T-03'ü onaylamadı ("9.5 alacak bir tasarım yap"). Dal `t04-buggy` (t03-premium üstüne). Aile `sirocco` → `system/shell_t04.py`.
- 6 yaklaşım kıyaslandı (katlanır kabin-sırt çantası, açık tekerlekli buggy, 6x6 rover, Y eksenli yan panel/çamurluk,
  ters düzen, palet). Seçilen: buggy — pickup'ın üç yapısal engelini araç tipini değiştirerek kaldırır (kabin yok, ön cam yok,
  dış tekerlek = gerçek buggy). Torso = güç çekirdeği modülü + roll-cage + LED bar; üst kol = A-kol + amortisör;
  ön kol = yan pod + nerf ray; uyluklar = boxer motor (kanatlı silindirler, hava filtresi), baldır = susturucu + egzoz.
- Kontroller (hızlı, 0.30): GEÇTİ, denge payı 11.6 mm, her parça tek gövde, tavan riski yok.
- Eleştirmen: tur 1 = 6.4, tur 2 = 6.2 (bel + geniş lastik + açık fon sonrası). PLATO, T-03 ile aynı bant (6.2–6.4).
- İki bağımsız eleştirmen aynı tavanı söyledi: bu yöntemle ~8.6–8.9. 9.5'i engelleyen: (1) tek parça print-in-place
  (0.3 mm boşluk, desteksiz çıkıntı yok → kutu formlar, açıkta menteşeler), (2) ilkel şekillerden kodla modelleme
  (elle hard-surface sculpt değil), (3) G1 formülü (omuz/baldır tekerleği + kaput göğüs). 9+ için önerilen: hibrit şema
  (print-in-place çekirdek + birkaç takılır zırh parçası) ve/veya elle modelleme. Bu sahibin kararı.
- Bilinen kusur: arka tekerlek içinde gri üçgen görünüyor (rear render) — boolean artığı, düzeltilmedi.
- Not: T-01/T-03 kafası katlı halde z=0.4–0.5'ten başlıyor (yatağa 0.5 mm boşlukla) — ilk katmanlar yatağa sarkar, başka
  parçaya kaynamaz; zararsız ama ileride HEAD_DZ ile z_min = 0 yapılmalı.
- Hibrit tur (aynı gün, sahibin "en yüksek puan hangisiyse, 9 da olur" kararı sonrası): factory'ye takılır zırh desteği
  (shell.ARMOR → tüm süpürme/poz/denge kontrollerinde var, baskı kontrolleri yalnız çekirdekte; render_pro zırhı
  parçaya birleştiriyor). T-04 zırhları: ön çamurluk = omuzluk (torso), arka çamurluk = baldır koruması, diz ve ayak kapağı;
  yeni kafa (gözlük + solunum maskesi + atkı), 3 ton malzeme (gunmetal FRAME, açık jant). Kontroller GEÇTİ.
  Eleştirmen: 5.4 (bu eleştirmen daha sert; 3 eleştirmen 5.4–6.4 arası, ölçüm oynaklığı ±0.5–1).
  Ortak engel: araç modunda robot bacakları (arka aksın arkasında iki kutu) görünüyor, kaput=göğüs + omuz tekerleği G1
  formülü, ilkel formlar. Eleştirmen tavanı 7.8–8.9. 9 için: bacakların şasi altına katlandığı yeni yerleşim + çok
  parçalı zırh + gerçek yüzey modelleme (Blender subdivision) gerekir — çok günlük iş, garantisi yok.
  Zırh parçalarının pim/yuva bağlantısı ve ayrı STL dışa aktarımı henüz yazılmadı.

## 2026-12-13 akşam — T-05 "Sirocco Mk2" (önce araç, sonra robot; hibrit + SDF) — SAHİBİN İSTEĞİYLE DURAKLATILDI
Araştırma sonucu: Hasbro önce aracı tasarlar, robotu ondan türetir; biz tersini yapıyorduk (robot iskeleti → araç), bu yüzden
araç modunda robot görünüyordu. En çok indirilen baskı-yerinde dönüşenler basit/kutu gibi (Mocodroid truck ~5.4k indirme);
eleştirmen Hasbro seviyesini ölçüt alıyor. Sabit ölçüt + aynı anda 2 eleştirmen ortalaması gürültüyü azaltıyor (T-05a: 5.8/5.8).
- Aile `sirocco2` → `system/shell_t05.py`: T-04 çekirdeği (shell_t04.CORE_ONLY) + SDF ile modellenmiş tek parça buggy gövdesi
  (manifold3d `Manifold.level_set`, yumuşak birleşim = fileto, kıvrık çamurluk dudağı), panel ek yerlerinden parçalara bölünür
  (regions(): torso kaput/güverte/ön çamurluk, ön kol yan pod, uyluk motor güvertesi, baldır arka güverte+kuyruk+arka çamurluk).
  SDF sonucu out/sdf_cache'de önbellekli (SDF_VERSION değişince yeniden hesap, ~2 dk). Zırh = gövde ^ bölge - tüm çekirdek -
  keep-out - teker boşluğu - diğer parçalara 0.35 mm (6 yönlü öteleme) → auto_clear(): her eklemi süpür, çarpışan çiftte
  hareket eden parçayı (±yarım adım) zırhtan oy. İlk "her açıda tüm birleşimi oy" sürümü 15 GB belleği aştı; HEDEFLİ sürüm 2 dk.
- T-05a hızlı kontrol GEÇTİ (0.30, adım 15, denge 10.8 mm). Render out/pro/t05a. Eleştirmen 5.8 (2 eleştirmen, aynı puan).
  En zayıf: arka (iki bacak bloğu + orta boşluk), alçak şasi, öndeki kalın tambur, ortada çift şerit (Bumblebee), ince ayak.
- T-05b düzeltmeleri KODA YAZILDI ama HİÇ ÇALIŞTIRILMADI (kontrol yarıda durduruldu): teker R 17→19 (WR5), kabuk alt kenarı
  z 7 (yerden yükseklik izlenimi), sağ kuyruk paneli orta ek yerini kapatır (x -0.8'e kadar), arka çamurluk y≥5 (tabanda plaka
  kalmasın), ayak burnu kapağı, ön bash-bar + 2 lamba, güverte LED bar + sensör kubbesi, roll-cage kaldırıldı, torso panel
  çizgileri; render_pro FAMILY_STYLES: asimetrik turuncu ralli bloğu, alt kısım koyu iki ton, sirocco2'de kuyruk yazısı yok.
  SIRADAKİ: `ROUND=0 python3 system/factory.py sirocco2 --name t05q --step 15 --clear 0.30 --no-export` → hataları düzelt
  (özellikle R19 teker ile kol/bacak çarpışması, bash-bar'ın kafa hareket yolunda oyulup oyulmadığı) → render → 2 eleştirmen.
- Zırh pim/yuva bağlantısı ve ayrı STL dışa aktarımı hâlâ yazılmadı.
