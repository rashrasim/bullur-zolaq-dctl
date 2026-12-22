# BÜLLUR, ZOLAQ, DUMAN və SINMA

DaVinci Resolve Studio üçün dörd orijinal plugin. Hər biri iki formada gəlir:

- **DCTL:** Color səhifəsi üçün. SINMA-da isə Edit səhifəsində keçid.
- **Fuse:** Fusion və Edit səhifələri üçün. Tablı panel, viewer-də siçanla sürükləmə, bir düymə ilə yüklənən presetlər və ikinci giriş var. Təfərrüat: [docs/FUSE.md](docs/FUSE.md).

Hər iki forma eyni GPU kodunu işlədir və eyni nəticəni verir. Əlavə proqram lazım deyil.

| Plugin | Nə edir | Təlimat |
|---|---|---|
| **BÜLLUR** | Kameranın qarşısındakı şüşəni raytracing ilə simulyasiya edir: lens filtri və ya 3D obyekt kimi prizma, kaleydoskop, yivli şüşə, brilyant, yağış damlası, çat. 41 preset | [docs/BULLUR.md](docs/BULLUR.md) |
| **ZOLAQ** | Anamorfik lensi simulyasiya edir: oval bokeh, streak, ghost, barrel, mumps, breathing, kadrdan kənar lampa. 16 preset | [docs/ZOLAQ.md](docs/ZOLAQ.md) |
| **DUMAN** | Atmosferik işıq: çən, tüstü, günəş şüaları, projektor, toz, buz halqası, göy qurşağı. 20 preset | [docs/DUMAN.md](docs/DUMAN.md) |
| **SINMA** | Prizma keçidləri: bir tərəfi kəskin qalan çəkilmə, kadrdan keçən şüşə, rəng-rəng kəsim. 12 preset | [docs/SINMA.md](docs/SINMA.md) |

**Araşdırma məqaləsi:** [Şüşə, silindr və duman: üç kino effektinin fizikası](docs/ARASDIRMA.md). Düsturlar, ölçmələr və mənbələr.

## Yeniliklər (dekabr 2026)

### SINMA: prizma keçidləri

Kəsimin üstündən şüşə keçir. Üç rejim var:

- **Pull:** üz kəskin qalır, kadrın qalanı zolaq-zolaq çəkilir, ortada 2 kadr neqativ gəlir.
- **Glass Edge:** şüşə çubuq kadrdan keçir, arxasında artıq növbəti kadrdır.
- **Spectrum:** qırmızı işıq artıq yeni kadrı göstərir, mavi hələ köhnəni.

Həm keçid kimi, həm də kəsimin üstündəki Adjustment Clip-də işləmək üçün qurulub.

### DUMAN: atmosferik işıq

Kadrın qarşısına həcmli hava qoyur və işığın bu havada necə yayıldığını hesablayır. 20 preset var:

- **Şüalar:** meşə, pəncərə, jalüz, buludlar, köhnə dam, fırlanan ventilyator.
- **Lampalar:** dumanda küçə lampası, səhnə projektoru, kinozal proyektoru, neon.
- **Hava:** səhər çəni, yerə yaxın duman, qalın duman, qızılı toz, ay işığı, su altı.
- **Göy:** buz halqası, ikiqat göy qurşağı, lampa ətrafında rəngli tac.

Bir preset də dərinliyi alfa kanalından oxuyur.

Plugin insanı özü tanımır, ona görə duman onun üstünə də düşür. Bunun qarşısını almaq üçün dərinlik xəritəsini ikinci girişə qoşun.

### ZOLAQ: daha dəqiq anamorfik model

- 1-dən 7-yə qədər paralel streak xətti, ağ özək və göy qurşağı rəngli quyruq.
- Silindrlər arasında yaranan ghost-lar və kadrdan kənardakı lampa.
- Əyri fokus sahəsi, bokeh-də halqalar və rəngli haşiyə.
- 5 yeni preset: Rainbow Streak, Headlight Lines, Off Frame Lamp, Curved Field, Textured Ovals. Köhnə 11 presetin görünüşü dəyişməyib.

Çoxxətli streak presetləri yavaşdır: RTX 3050-də, HD-də Final keyfiyyətdə bir kadr 0.9–1.5 saniyə çəkir.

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

**Nəyə güvənmək olar.** Oxuduğumuz mənbələr streak və ghost üçün rəqəm vermirdi, ona görə effektlərin gücü bədii seçimdir, real lensdən ölçülməyib. Məqalədə hər iddianın yanında onun haradan gəldiyi yazılıb: oxunmuş mənbə, yalnız axtarış xülasəsi, öz hesablamamız və ya bədii seçim.

**Əsas mənbələr:** [ASC: Practical Optics 3](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic), [RED: Anamorphic Lenses](https://www.red.com/red-101/anamorphic-lenses), [No Film School: Anamorphic Bokeh](https://nofilmschool.com/anamorphic-bokeh-balls), [Wikipedia: Anamorphic format](https://en.wikipedia.org/wiki/Anamorphic_format), [NVIDIA GPU Gems 3, fəsil 13](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process). Tam siyahı və düsturlar: [docs/ARASDIRMA.md](docs/ARASDIRMA.md).

## Quraşdırma (Windows)

1. Bu səhifədə **Code → Download ZIP** seçin və arxivi açın.
2. `install.bat` faylını iki dəfə klikləyin.
3. DaVinci Resolve-u yenidən açın.

Quraşdırma faylı üç yerə köçürür: `Support\LUT` (DCTL), `Support\Fusion\Fuses` (Fuse) və `Support\Fusion\Templates\Edit` (Edit effektləri və keçidlər).

**macOS və ya əl ilə:**

- `Bullur`, `Zolaq`, `Duman` və `Sinma` qovluqlarını LUT qovluğuna kopyalayın (Project Settings → Color Management → **Open LUT Folder**).
- `Fuses/*.fuse` fayllarını Fusion-un `Fuses` qovluğuna kopyalayın.
- `Templates/Edit` içindəki `Effects` və `Transitions` fayllarını Fusion-un eyni adlı qovluqlarına kopyalayın.

## İstifadə

**Edit və Fusion səhifəsi:** Effects → Fusion Effects → **BULLUR Glass**, **ZOLAQ Anamorphic** və ya **DUMAN Atmosphere**. Fusion səhifəsində isə Add Tool → Fuses. Bax: [docs/FUSE.md](docs/FUSE.md).

**SINMA keçidi:** Edit səhifəsində Effects → Video Transitions → Fusion Transitions → **SINMA Prism**. Bax: [docs/SINMA.md](docs/SINMA.md).

**Color səhifəsi:**

1. **Color** səhifəsində **Effects → ResolveFX Color → DCTL** effektini node-a atın.
2. **DCTL List**-dən `Bullur`, `Zolaq` və ya `Duman` presetini seçin.
3. **Input Gamma**-nı görüntüyə uyğun qoyun.
4. İşləyərkən **Quality → Draft** və ya **Standard**, renderdən əvvəl **Final Render** seçin.

## Tələblər

- DaVinci Resolve **Studio** (DCTL effekti pulsuz versiyada yoxdur).
- NVIDIA CUDA ilə RTX 3050-də yoxlanılıb. AMD, Intel və Mac-da sınaqdan keçməyib.
- SINMA, DUMAN və ZOLAQ-ın yeni hissələri Resolve-dan kənar testlərdən keçib, Resolve-un içində hələ yoxlanmayıb.

## Tərtibatçılar üçün

`src/*.template.dctl` optik modeldir. `src/build.py`, `src/build_zolaq.py`, `src/build_duman.py` və `src/build_sinma.py` DCTL presetlərini, `src/build_fuse.py` isə Fuse-ları və Edit şablonlarını yaradır. Testlər Python 3 və quraşdırılmış Resolve tələb edir:

```
python src/build.py
python src/build_zolaq.py
python src/build_duman.py
python src/build_sinma.py
python src/build_fuse.py
python src/test_bullur.py optics
python src/test_zolaq.py lens
python src/test_duman.py physics
python src/test_sinma.py ends neutral motion
python src/test_fuse.py gpu Bullur
python src/test_fuse.py lua Zolaq
```

## Silmək

LUT qovluğundakı `Bullur`, `Zolaq`, `Duman` və `Sinma` qovluqlarını, `Fusion\Fuses` içindəki `Bullur.fuse`, `Zolaq.fuse`, `Duman.fuse` və `Sinma.fuse` fayllarını və `Fusion\Templates\Edit\Effects` içindəki `BULLUR Glass.setting`, `ZOLAQ Anamorphic.setting`, `DUMAN Atmosphere.setting` və `SINMA Prism.setting` fayllarını silin. `Fusion\Templates\Edit\Transitions` içindəki `SINMA Prism.setting` faylını da silin.
