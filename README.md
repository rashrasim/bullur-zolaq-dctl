# BÜLLUR, ZOLAQ, DUMAN, SINMA və TİKİŞ

DaVinci Resolve Studio üçün beş orijinal plugin. Hər biri iki formada gəlir:

- **DCTL:** Color səhifəsi üçün. SINMA-da isə Edit səhifəsində keçid.
- **Fuse:** Fusion və Edit səhifələri üçün. Tablı panel, viewer-də siçanla sürükləmə, bir düymə ilə yüklənən presetlər və ikinci giriş var. Təfərrüat: [docs/FUSE.md](docs/FUSE.md).

Hər iki forma eyni GPU kodunu işlədir və eyni nəticəni verir. DUMAN 3 və ZOLAQ 3 istisnadır: onlar yalnız Fuse-dur, çünki bir neçə GPU mərhələsi istəyir. Əlavə proqram lazım deyil.

| Plugin | Nə edir | Təlimat |
|---|---|---|
| **BÜLLUR** | Kameranın qarşısındakı şüşəni raytracing ilə simulyasiya edir: lens filtri və ya 3D obyekt kimi prizma, kaleydoskop, yivli şüşə, brilyant, yağış damlası, çat. 41 preset | [docs/BULLUR.md](docs/BULLUR.md) |
| **ZOLAQ 3** | Yeni, sıfırdan qurulub. Məsafəni bilən anamorfik lens: millimetr, T-stop və metrlə fokus, fokusun keçməsi, oval bokeh, nazik xətlər. 14 görünüş, Edit və Fusion | [docs/ZOLAQ.md](docs/ZOLAQ.md) |
| **ZOLAQ 2** | Color səhifəsi üçün anamorfik lens: streak, ghost, barrel, mumps, breathing, patentdən hesablanmış lens. 21 preset | [docs/ZOLAQ_DCTL.md](docs/ZOLAQ_DCTL.md) |
| **DUMAN 3** | Yeni, sıfırdan qurulub. Dərinliyə görə həcmli hava, tüstü, şüalar və kölgə salan lampa. Qabaqdakı adam təmiz qalır. 13 görünüş, Edit və Fusion | [docs/DUMAN.md](docs/DUMAN.md) |
| **DUMAN 2** | Color səhifəsi üçün atmosferik işıq: çən, günəş şüaları, projektor, buz halqası, göy qurşağı. 25 preset | [docs/DUMAN_DCTL.md](docs/DUMAN_DCTL.md) |
| **SINMA** | Prizma keçidləri: bir tərəfi kəskin qalan çəkilmə, kadrdan keçən şüşə, rəng-rəng kəsim. 12 preset | [docs/SINMA.md](docs/SINMA.md) |
| **TİKİŞ** | Görünməyən birləşmə: kadra əlavə olunan obyektin kənarını, işığını, havasını və qrenini səhnəyə uyğunlaşdırır. 12 preset | [docs/TIKIS.md](docs/TIKIS.md) |

**Araşdırma məqaləsi:** [Şüşə, silindr, duman, prizma və tikiş: beş kino effektinin fizikası](docs/ARASDIRMA.md). Düsturlar, hesablama sistemi, ölçmələr, mənbələr və kodu davam etdirmək üçün yol.

## Yeniliklər (dekabr 2026)

### ZOLAQ 3: sıfırdan

Əvvəlki ZOLAQ kadrda nəyin harada olduğunu bilmirdi. Yenisi real lens kimi fokuslanır:

- **Fokus xaçladır.** Xaçı adama qoyun, qalan hər şey məsafəsinə görə bulanır. İkinci xaçla fokusu başqa adama keçirmək olar.
- **Rəqəmlər realdır.** Bulanıqlığın ölçüsü lensin millimetrindən, T-stop-dan və metrlə məsafədən hesablanır, düsturdan fərqi 2%-dən azdır.
- **Çəkilişdəki işıqlar da oval olur.** Gecə şəhərin dairəvi işıqları ellipsə çevrilir, pəncərə və üz toxunulmaz qalır.
- **Hər lampadan bir nazik xətt.** Yaş asfalt, köynək və göy artıq zolaq salmır.

4K-da Standard keyfiyyət RTX 3050-də bir kadra 61–63 ms, Final təxminən 0.15 saniyə çəkir (Resolve-dan kənarda, AI dərinliyin vaxtı daxil deyil).

### DUMAN 3: sıfırdan

Əvvəlki DUMAN kadrın üstünə çəkilmiş pərdə kimi görünürdü. Yenisi kadrı kiçik 3D səhnəyə çevirir:

- **Duman məsafəyə görədir.** Qabaqdakı adam təmiz qalır, arxa plan havada itir.
- **Rəng kadrdan gəlir.** Hava səhnənin öz işığını götürür, lampalar dumanda məsafəsinə görə parıldayır.
- **Tüstü 3D-dir.** Burulur, axır, linzaya yaxın olanda fokusdan çıxır.
- **İşığı insan kəsir.** Şüalar və əlavə lampa dumanda kölgə verir.
- **Dərinlik üç yolla:** adamı bir xaçla göstərmək, Resolve Studio-nun AI Depth Map-i (hazır effekt) və ya öz xəritəniz.

4K-da Standard keyfiyyət RTX 3050-də bir kadra 49–56 ms çəkir (Resolve-dan kənarda, AI dərinliyin vaxtı daxil deyil).

### TİKİŞ: görünməyən birləşmə

Ekran, lövhə, səma və ya adam dəyişəndə tikişi gizlədir. Fonun işığını obyektin kənarına yayır, köhnə fonun haşiyəsini silir, fonun öz qrenini obyektə köçürür. Eyni şəkildən kəsilmiş parça yerinə qoyulanda heç nə dəyişmir, yəni plugin artıq iş görmür.

### ZOLAQ 2 və DUMAN 2: hesablanmış fizika

- **ZOLAQ → Traced Lens:** iki real lensin patentdəki şüşələrindən şüa-şüa hesablanıb. Streak parçalıdır, sensorun əksi ikinci xətt verir, rəngi örtük təyin edir.
- **DUMAN → Real Droplets:** sıxlıq əvəzinə görünüş məsafəsi (metr) və damcı ölçüsü. Tüstü, hazer və duman bir-birindən fərqlənir.

Köhnə presetlərin görünüşü dəyişməyib.

### Sürət

Şəkil dəyişmədən: ZOLAQ 1.9–3 dəfə, BÜLLUR təxminən 1.3 dəfə sürətlidir. DUMAN eyni qalıb.

### SINMA: prizma keçidləri

Kəsimin üstündən şüşə keçir. Üç rejim var:

- **Pull:** üz kəskin qalır, kadrın qalanı zolaq-zolaq çəkilir, ortada 2 kadr neqativ gəlir.
- **Glass Edge:** şüşə çubuq kadrdan keçir, arxasında artıq növbəti kadrdır.
- **Spectrum:** qırmızı işıq artıq yeni kadrı göstərir, mavi hələ köhnəni.

Həm keçid kimi, həm də kəsimin üstündəki Adjustment Clip-də işləmək üçün qurulub.

### DUMAN 2: atmosferik işıq (Color səhifəsi)

Kadrın qarşısına həcmli hava qoyur və işığın bu havada necə yayıldığını hesablayır. 20 preset var:

- **Şüalar:** meşə, pəncərə, jalüz, buludlar, köhnə dam, fırlanan ventilyator.
- **Lampalar:** dumanda küçə lampası, səhnə projektoru, kinozal proyektoru, neon.
- **Hava:** səhər çəni, yerə yaxın duman, qalın duman, qızılı toz, ay işığı, su altı.
- **Göy:** buz halqası, ikiqat göy qurşağı, lampa ətrafında rəngli tac.

Bir preset də dərinliyi alfa kanalından oxuyur.

Bu versiya insanı özü tanımır, ona görə duman onun üstünə də düşür. Bunu DUMAN 3 həll edir.

### ZOLAQ 2: daha dəqiq anamorfik model (Color səhifəsi)

- 1-dən 7-yə qədər paralel streak xətti, ağ özək və göy qurşağı rəngli quyruq.
- Silindrlər arasında yaranan ghost-lar və kadrdan kənardakı lampa.
- Əyri fokus sahəsi, bokeh-də halqalar və rəngli haşiyə.
- 5 yeni preset: Rainbow Streak, Headlight Lines, Off Frame Lamp, Curved Field, Textured Ovals. Köhnə 11 presetin görünüşü dəyişməyib.

Ən ağır streak preseti RTX 3050-də, HD-də Final keyfiyyətdə bir kadra 0.5 saniyə çəkir.

## Araşdırma qısaca

**Lensin qarşısındakı şüşə.** İşıq diafraqmanın bütün enindən keçir. Şüşə lensə yaxın olanda diafraqmanın hər nöqtəsi onun başqa yerindən baxır, ona görə şüşənin kənarı görünmür, şəkil isə dartılır, təkrarlanır və yumşaq qarışır. Diafraqmanı açdıqca keçid yumşalır.

**Anamorfik lens.** Lensin iki oxu fərqli işləyir, bokeh buna görə şaquli ovaldır. Hesablamamıza görə iki silindr arasında əks olunan işıq yalnız üfüqi güzgülənir və işığın öz sətrində qalır. Bunu təsdiqləyən mənbə tapmadıq, real lenslə yoxlamağa dəyər.

**Duman və şüalar.** Şüa ayrıca effekt deyil. Pəncərə, yarpaq və ya bulud işığın bir hissəsini kəsir, qalan hissə dumanda şüa kimi görünür. Duman işığı əsasən irəli səpir, ona görə tüstünü arxadan işıqlandırmaq daha güclü görünür.

| Ölçdüyümüz | Nəticə | Nəzəriyyə |
|---|---|---|
| 2x bokeh-in hündürlüyü eninə nisbətən | 5%-dən az fərqlə 2.0 | 2.0 |
| Dumandan keçən işıq (20 m, sıxlıq 0.6) | 0.2058 | 0.2058 |
| Dumandakı lampanın parıltısı, məsafə 2 dəfə artanda | 1.99 dəfə zəif | təxminən 2 |
| Göy qurşağının qırmızı və mavi zolağı | 42.30° və 40.59° | təxminən 42° və 40° |

**Nəyə güvənmək olar.** Köhnə rejimlərdə effektlərin gücü bədii seçimdir. ZOLAQ-ın Traced Lens və DUMAN-ın Real Droplets rejimlərində həndəsə və səpələnmə hesablanıb, ümumi parlaqlıq isə yenə seçimdir. Məqalədə hər iddianın yanında onun haradan gəldiyi yazılıb: oxunmuş mənbə, yalnız axtarış xülasəsi, öz hesablamamız və ya bədii seçim.

**Əsas mənbələr:** [ASC: Practical Optics 3](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic), [RED: Anamorphic Lenses](https://www.red.com/red-101/anamorphic-lenses), [No Film School: Anamorphic Bokeh](https://nofilmschool.com/anamorphic-bokeh-balls), [Wikipedia: Anamorphic format](https://en.wikipedia.org/wiki/Anamorphic_format), [NVIDIA GPU Gems 3, fəsil 13](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process). Tam siyahı və düsturlar: [docs/ARASDIRMA.md](docs/ARASDIRMA.md).

## Quraşdırma (Windows)

1. Bu səhifədə **Code → Download ZIP** seçin və arxivi açın.
2. `install.bat` faylını iki dəfə klikləyin.
3. DaVinci Resolve-u yenidən açın.

Quraşdırma faylı üç yerə köçürür: `Support\LUT` (DCTL), `Support\Fusion\Fuses` (Fuse) və `Support\Fusion\Templates\Edit` (Edit effektləri və keçidlər).

**macOS və ya əl ilə:**

- `Bullur`, `Zolaq`, `Duman`, `Sinma` və `Tikis` qovluqlarını LUT qovluğuna kopyalayın (Project Settings → Color Management → **Open LUT Folder**).
- `Fuses/*.fuse` fayllarını Fusion-un `Fuses` qovluğuna kopyalayın.
- `Templates/Edit` içindəki `Effects` və `Transitions` fayllarını Fusion-un eyni adlı qovluqlarına kopyalayın.

## İstifadə

**Edit və Fusion səhifəsi:** Effects → Fusion Effects → **BULLUR Glass**, **ZOLAQ 3**, **ZOLAQ 3 AI Depth**, **DUMAN 3**, **DUMAN 3 AI Depth** və ya əvvəlki **ZOLAQ Anamorphic** və **DUMAN Atmosphere**. Fusion səhifəsində isə Add Tool → Fuses. Bax: [docs/FUSE.md](docs/FUSE.md).

**SINMA keçidi:** Edit səhifəsində Effects → Video Transitions → Fusion Transitions → **SINMA Prism**. Bax: [docs/SINMA.md](docs/SINMA.md).

**ZOLAQ 3:** klipə atın, **Depth** səhifəsində **Subject** xaçını adamın başına, **Focus** səhifəsində **Focus Point** xaçını kəskin qalmalı yerə qoyun, **Output**-da rəng fəzasını seçin. AI variantından əvvəl layihəni yadda saxlayın. Bax: [docs/ZOLAQ.md](docs/ZOLAQ.md).

**DUMAN 3:** klipə atın, **Depth** səhifəsində **Subject** xaçını adamın başına qoyun, **Output**-da rəng fəzasını seçin. AI variantından əvvəl layihəni yadda saxlayın. Bax: [docs/DUMAN.md](docs/DUMAN.md).

**TİKİŞ:** Fusion səhifəsində Shift+Space → **TIKIS Join**. Əsas girişə fonu, ikinci girişə kəsilmiş obyekti qoşun. Bax: [docs/TIKIS.md](docs/TIKIS.md).

**Color səhifəsi:**

1. **Color** səhifəsində **Effects → ResolveFX Color → DCTL** effektini node-a atın.
2. **DCTL List**-dən `Bullur`, `Zolaq`, `Duman` və ya `Tikis` presetini seçin.
3. **Input Gamma**-nı görüntüyə uyğun qoyun.
4. İşləyərkən **Quality → Draft** və ya **Standard**, renderdən əvvəl **Final Render** seçin.

## Tələblər

- DaVinci Resolve **Studio** (DCTL effekti və AI Depth Map pulsuz versiyada yoxdur).
- NVIDIA CUDA ilə RTX 3050-də yoxlanılıb. AMD, Intel və Mac-da sınaqdan keçməyib.
- ZOLAQ 3, DUMAN 3, SINMA, DUMAN 2, TİKİŞ və ZOLAQ 2-nin yeni hissələri Resolve-dan kənar testlərdən keçib, Resolve-un içində hələ yoxlanmayıb.

## Tərtibatçılar üçün

`src/*.template.dctl` optik modeldir. `src/build.py`, `src/build_zolaq.py`, `src/build_duman.py`, `src/build_sinma.py` və `src/build_tikis.py` DCTL presetlərini, `src/build_fuse.py` isə Fuse-ları və Edit şablonlarını yaradır. DUMAN 3 və ZOLAQ 3 ayrıca `src/duman3` və `src/zolaq3` qovluqlarındadır, ortaq mühərrikləri isə `src/engine` qovluğundadır. Testlər Python 3 və quraşdırılmış Resolve tələb edir:

```
python src/build.py
python src/build_zolaq.py
python src/build_duman.py
python src/build_sinma.py
python src/build_tikis.py
python src/build_fuse.py
python src/duman3/build.py
python src/zolaq3/build.py
python src/test_bullur.py optics
python src/test_zolaq.py lens
python src/test_duman.py physics
python src/test_sinma.py ends neutral motion
python src/test_tikis.py join
python src/test_fuse.py gpu Bullur
python src/test_fuse.py lua Zolaq
python src/duman3/test_duman3.py
python src/zolaq3/test_zolaq3.py
```

## Silmək

LUT qovluğundakı `Bullur`, `Zolaq`, `Duman`, `Sinma` və `Tikis` qovluqlarını, `Fusion\Fuses` içindəki `Bullur.fuse`, `Zolaq.fuse`, `Zolaq3.fuse`, `Duman.fuse`, `Duman3.fuse`, `Sinma.fuse` və `Tikis.fuse` fayllarını və `Fusion\Templates\Edit\Effects` içindəki `BULLUR Glass.setting`, `ZOLAQ Anamorphic.setting`, `ZOLAQ 3.setting`, `ZOLAQ 3 AI Depth.setting`, `DUMAN Atmosphere.setting`, `DUMAN 3.setting`, `DUMAN 3 AI Depth.setting` və `SINMA Prism.setting` fayllarını silin. `Fusion\Templates\Edit\Transitions` içindəki `SINMA Prism.setting` faylını da silin.
