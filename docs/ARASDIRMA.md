# Şüşə, silindr və duman: üç kino effektinin fizikası

BÜLLUR, ZOLAQ və DUMAN pluginlərinin arxasındakı araşdırma: nəyi oxuduq, nəyi özümüz çıxardıq, nəyi ölçdük.

*Dekabr 2026*

## Qısaca

Bu məqalə üç suala cavab axtarır:

1. Lensin qarşısında tutulan şüşə niyə səhnədəki şüşə obyektindən tamam başqa görünür?
2. Anamorfik lensi anamorfik edən nədir və bunu rəqəmsal görüntüdə necə qurmaq olar?
3. Dumanda işıq şüaları necə yaranır və onları adi video üzərində necə hesablamaq olar?

Hər modelin nəticəsi GPU-da ölçülüb. Ən maraqlı rəqəmlər bunlardır:

| Ölçdüyümüz | Nəticə | Nəzəriyyə |
|---|---|---|
| 2x anamorfik bokeh-in hündürlüyü eninə nisbətən | 5%-dən az fərqlə 2.0 | 2.0 |
| Dumandan keçən işıq, 20 m, sıxlıq 0.6 | 0.2058 | 0.2058 |
| Dumandakı lampanın parıltısı, məsafə 2 dəfə artanda | 1.99 dəfə zəif | təxminən 2 |
| Buz halqasının qırmızı kənarı | 21.84° | 21.5°-dən bir az çöldə |
| Göy qurşağının qırmızı və mavi zolağı | 42.30° və 40.59° | təxminən 42° və 40° |

## Mənbələrə nə qədər güvənmək olar

Araşdırma məqaləsində ən vacib şey hansı iddianın haradan gəldiyidir. Mətndə dörd işarə var:

- **[O]** səhifə açılıb oxunub.
- **[X]** yalnız axtarış nəticəsinin xülasəsi görülüb, mənbənin özü açılmayıb.
- **[H]** mənbədən deyil, həndəsədən və ya optikadan özümüz çıxarmışıq.
- **[S]** bədii seçimdir. Yaxşı göründüyü üçün belədir, heç bir lensdən ölçülməyib.

Bunun səbəbi var. Anamorfik lenslər haqqında oxuduğumuz məqalələrin çoxu effekti təsvir edir, amma ölçü vermir. Streak-də neçə xətt olduğu, ghost-ların harada yarandığı, mumps-ın neçə faiz olduğu açdığımız səhifələrin heç birində yox idi. Bu boşluqları mənbəyə istinad edirmiş kimi göstərmək yanlış olardı.

---

## 1. BÜLLUR: lensin qarşısındakı şüşə

### Problem

İlk versiya şüşəni səhnədə 3D obyekt kimi göstərirdi: kənarı, qalınlığı, əksləri görünürdü. Kinoda operatorun lensə söykədiyi prizma isə belə görünmür. Kənarı heç vaxt kəskin olmur, şəkil sadəcə dartılır, təkrarlanır və yumşaq qarışır.

### Səbəb: diafraqmanın eni [H]

Kamera bir nöqtədən baxmır. İşıq diafraqmanın bütün sahəsindən keçir. Şüşə lensə çox yaxındırsa, diafraqmanın hər nöqtəsi eyni pikselə şüşənin **başqa yerindən** baxır. Şüşənin forması kadrda görünmür, onun əvəzinə bir neçə müxtəlif sınma üst-üstə düşür.

Model belədir:

1. Nazik şüşə lensdən `D` məsafədədir.
2. Hər piksel üçün diafraqmada çoxlu nöqtə seçilir.
3. Hər nöqtədən çıxan şüa şüşəni öz yerində kəsir və oradakı səth mailliyi `G` ilə bucağını dəyişir:

$$\Delta\theta \approx (n-1)\,G$$

Bu, nazik prizmanın klassik kiçik bucaq düsturudur.

### Ölçmə

| Yoxlama | Nəticə |
|---|---|
| Filtrin təmiz mərkəzi | orijinalla bit-bit eyni |
| Ağ kadr ağ qalır | ən böyük səhv 1.2 × 10⁻⁷ |
| Filtr yaxınlaşanda keçid yumşalır | yumşaqlıq göstəricisi 10-dan 75-ə çıxır |
| Diafraqma açılanda keçid yumşalır | yumşaqlıq göstəricisi 3-dən 29-a çıxır |

Axırıncı iki sətir modelin əsas iddiasını təsdiqləyir: "sehrli" görünüş şüşənin naxışından yox, onun lensə yaxınlığından və açıq diafraqmadan gəlir. Praktik nəticə çəkiliş üçün də keçərlidir: prizma ilə işləyəndə diafraqmanı açın.

---

## 2. ZOLAQ: anamorfik lens

### Mənbələr nə deyir

- Anamorfik lensin iki oxu fərqli işləyir, fokusdan kənar nöqtə buna görə şaquli ovaldır. Effekt silindr elementinin diafraqmadan **öndə** olmasını tələb edir. [[O] No Film School](https://nofilmschool.com/anamorphic-bokeh-balls)
- Arxa anamorfik zoom-da bokeh sferik lensə yaxındır. [[O] ASC, Practical Optics 3](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic), [[O] RED](https://www.red.com/red-101/anamorphic-lenses)
- 50 mm 2x anamorfik lens üfüqi baxış bucağına görə təxminən 25 mm, şaquli bucağa və sahə dərinliyinə görə 50 mm sferik lens kimidir. [[O] Wikipedia](https://en.wikipedia.org/wiki/Anamorphic_format) ASC-nin testində 50 mm anamorfik 27 mm sferiklə uyğun gəlib. [[O] ASC](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic)
- Sıxılma kadr boyu bərabər deyil. Mərkəzdəki üz enli, kənardakı nazik görünür (mumps). [[O] Wikipedia](https://en.wikipedia.org/wiki/Anamorphic_format)
- Flare uzun, əsasən üfüqi xətdir, çox vaxt mavidir. [[O] Wikipedia](https://en.wikipedia.org/wiki/Anamorphic_format) ASC testində anamorfiklər sferiklərdən "daha çox xətt" verib. [[O] ASC](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic)

### Oval bokeh və astiqmatizm [H]

Öndəki silindr giriş göz bəbəyini üfüqi istiqamətdə `S` dəfə daraldır. Desqueeze-dən sonra bulanıqlıq diski belə olur:

$$r_y = D, \qquad r_x = \frac{D}{S} + A$$

`D` defokus, `S` sıxılma əmsalı, `A` isə astiqmatizmdir, yəni iki oxun fərqli məsafədə fokuslanması. Diqqət edin ki, `A` yalnız enə təsir edir. Buna görə fokus keçəndə oval əvvəlcə nazik xəttə, sonra dairəyə çevrilə bilir. ASC-nin testində də eyni müşahidə var: fokus dəyişəndə eyni obyekt ovaldan dairəyə keçə bilir. **[O]**

### Yeni hissələr

Araşdırma köhnə modeldə beş boşluq göstərdi.

**Paralel streak xətləri.** Əvvəl hər işıq bir xətt verirdi. İndi 1-dən 7-yə qədər xətt var. Xətlərin olması ASC-dən gəlir, yan xətlərin zəifləmə sürəti isə **[S]**.

**Streak-in quruluşu.** İşığın yanında ağ özək, uzaqda örtüyün rəngi, istəsəniz rənglərə ayrılan quyruq. Parlaqlıq məsafə `d` ilə belə azalır **[S]**:

$$I(d) = \frac{1}{1 + 6d + 30d^2}$$

**Silindr ghost-ları [H].** Bu, araşdırmanın ən maraqlı nəticəsidir. İki dairəvi səth arasında əks olunan işıq kadrın mərkəzinə görə **hər iki oxda** güzgülənir. Silindrik səthin isə yalnız bir istiqamətdə gücü var. İki silindr arasında əks olunan işıq üfüqi güzgülənir, amma öz sətrində qalır:

$$\text{dairəvi: } (x, y) \to \left(\tfrac{x}{k}, \tfrac{y}{k}\right) \qquad \text{silindrik: } (x, y) \to \left(\tfrac{x}{k}, y\right)$$

Yəni anamorfik lensdə bəzi ghost-lar streak-in **üstündə** düzülməlidir. Oxuduğumuz səhifələrdə bunun təsdiqini də, təkzibini də tapmadıq. Real lenslə yoxlamağa dəyər.

**Əyri fokus sahəsi və rəngli bokeh haşiyəsi.** Fokus səthi düz deyilsə, mərkəz kəskin olanda kənar bulanır. Sferik aberrasiya rəngdən asılıdırsa, arxa plandakı bokeh-in haşiyəsi yaşıl, ön plandakının bənövşəyi olur. Bunlar ümumi optika biliyidir, mənbə ilə yoxlanmayıb, gücü **[S]**.

**Kadrdan kənar lampa.** Streak və ghost nöqtə işığı üçün düsturla hesablanır, ona görə heç bir dən yaranmır.

### Ölçmə

| Yoxlama | Nəticə |
|---|---|
| 1.33x, 1.5x, 2x bokeh-in nisbəti | nəzəri qiymətdən 5%-dən az fərq |
| Astiqmatizm eni dəyişir, hündürlüyü yox | hündürlük fərqi 3%-dən az |
| 5 streak xətti ayrıca görünür, ən parlağı lampadan keçir | bəli |
| Silindr ghost-u lampanın sətrində qalır | gözlənən yer (1196, 400), ölçülən (1195, 400) |
| Arxa plan bokeh-inin yaşıl/qırmızı nisbəti | mərkəzdə 0.40, haşiyədə 2.60 |
| Kadrdan kənar lampa: Draft və Final fərqi | 0 |
| Köhnə 11 preset dəyişməyib | bit-bit eyni |

---

## 3. DUMAN: atmosferdə işıq

### İşıq şüası nədir

Şüanı görmürük. Şüanın yolundakı dumanı və ya tozu görürük: hər damcı işığın bir hissəsini kameraya tərəf səpir. İki proses eyni vaxtda gedir:

1. Səhnədən gələn işıq udulur və kənara səpələnir. Uzaqlar solur.
2. Lampadan gələn işıq kameraya tərəf səpələnir. Hava parlayır.

NVIDIA-nın materialı bu ikisini belə birləşdirir: udulma və səpələnmə birlikdə "extinction" adlanır. **[X]** [GDC 2016](https://developer.download.nvidia.com/gameworks/events/GDC2016/Fast%20Flexible%20Physically-Based%20Volumetric%20Light%20Scattering%20-%20Notes.pdf)

### Tənlik

Kameradan `s` məsafəsinə qədər keçən işıq (Beer-Lambert qanunu):

$$T(s) = \exp\left(-\int_0^s \sigma(t)\,dt\right)$$

Kameraya çatan ümumi işıq:

$$L = L_{\text{səhnə}}\,T(s) + \int_0^s T(t)\,\sigma(t)\,\Big[\,p(\theta)\,V(t)\,E(t) + L_{\text{mühit}}\Big]\,dt$$

- `σ` dumanın həmin nöqtədəki sıxlığıdır.
- `p(θ)` işığın hansı bucağa nə qədər səpələndiyini göstərir.
- `V` işığın oraya çatıb-çatmadığını göstərir. **Bütün şüalar buradan yaranır.**

Axırıncı fikir vacibdir. Şüa ayrıca effekt deyil. Pəncərə çərçivəsi, yarpaq və ya bulud işığın bir hissəsini kəsir, qalan hissə dumanda şüa kimi görünür. Wronski də eyni şeyi deyir: səpələnmə hesabına kölgə əlavə edəndə şüalar demək olar ki, pulsuz gəlir. **[X]** [SIGGRAPH 2014](https://www.advances.realtimerendering.com/s2014/wronski/bwronski_volumetric_fog_siggraph2014.pdf)

### Səpələnmənin bucağı

Henyey-Greenstein funksiyası (1941):

$$p(\theta) = \frac{1}{4\pi}\,\frac{1-g^2}{\left(1+g^2-2g\cos\theta\right)^{3/2}}$$

`g` irəli səpələnmənin gücüdür. Bir icmalda təxmini qiymətlər belədir: aerozol 0.2–0.7, çən 0.7–0.8, duman 0.85–0.9. **[X]** [arXiv 1403.2977](https://arxiv.org/pdf/1403.2977)

Praktik mənası operatorlara tanışdır: tüstünü **arxadan** işıqlandırın. Testdə günəş kadrın sol kənarında idi: `g = 0.8` olanda oradakı duman sağ kənardakından 11 dəfə, `g = 0` olanda isə eyni parlaqlıqda çıxdı.

Tək HG funksiyası geri səpələnməni göstərə bilmir, buna görə çox vaxt ikinci, arxaya baxan hissə əlavə olunur. **[X]** [arXiv 2304.04829](https://arxiv.org/pdf/2304.04829) DUMAN da belə edir: 82% irəli, 18% zəif geri. Bu paylar **[S]**.

### Addımları harada atmalı

İnteqral addım-addım hesablanır. Lampanın yanında işıq `1/r²` ilə artır, bərabər addımlar orada dən verir. Kulla və Fajardo (2012) addımları lampadan **bərabər bucaqlarla** görünən nöqtələrə qoymağı təklif edib. **[X]** [Eurographics](https://diglib.eg.org/handle/10.1111/v31i4pp1519-1528)

$$t = t_0 + D\,\tan\big(\text{mix}(\theta_a, \theta_b, \xi)\big)$$

DUMAN bunu bərabər addımlarla qarışdırır. Fikrin sahə işıqlarına (area light) aid variantı üçün ABŞ patenti var: [US9262860](https://patents.google.com/patent/US9262860). Biz yalnız nöqtə işığı üçün işlədirik, amma kodu kommersiya məhsuluna qoymaq istəyən bunu ayrıca yoxlamalıdır.

Hər addımın içində duman bərabər sayılır və inteqral dəqiq həll olunur:

$$\Delta L = T\,L_{\text{işıq}}\left(1 - e^{-\sigma\,\Delta t}\right)$$

Bunun gözəl nəticəsi var: duman səhnə ilə eyni parlaqlıqda işıqlansa, tamamilə yox olmalıdır. Bu yoxlamada ən böyük səhv 0.002 oldu.

### Kadrın özündən çıxan şüalar

Videoda 3D səhnə yoxdur. GPU Gems 3-ün həlli sadədir: hər pikseldən işığa tərəf xətt çəkilir və bu xətt üzərində nə qədər parlaq, açıq yer olduğu sayılır. **[O]** [GPU Gems 3, fəsil 13](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process)

Həmin fəsil zəif yerləri də sadalayır:

| Problem (GPU Gems 3) | DUMAN-da |
|---|---|
| Şüalar yaxındakı obyektin üstünə düşür | dərinlik xəritəsi qoşulanda yalnız uzaq yerlər işıq verir |
| Kadrın kənarında titrəmə | kadrdan kənar hesaba alınmır; tam aradan qalxmayıb |
| Obyektin teksturası zolaq yaradır | parlaqlıq həddi və yumşaqlıq ayarı |
| Az nümunədə naxış görünür | hər piksel fərqli yerdən başlayır |

### Göydəki halqalar

Bu effektlər real bucaqlarda durur, ona görə onları inandırıcı edən kameranın lensidir. 22° halqa 20 mm lensdə kadra sığır, 85 mm-də sığmır.

- **Buz halqası.** Altıüzlü buz kristalları işığı ən azı 21.54° (qırmızı) və 22.37° (mavi) əyir. Daxili kənar buna görə kəskin və qırmızıdır. **[X]** [Wikipedia](https://en.wikipedia.org/wiki/22%C2%B0_halo), [HyperPhysics](https://hyperphysics.gsu.edu/hbase/atmos/halo22.html)
- **Göy qurşağı.** Günəşin əksinə olan nöqtədən qırmızı təxminən 42°, bənövşəyi 40°. İkinci qurşaq 50–53°-dədir və rəngləri tərsinədir. Aralarındakı göy daha tünddür. **[X]** [St Andrews](https://www.st-andrews.ac.uk/~bds2/optics/rainbow), [Physics World](https://physicsworld.com/a/the-subtlety-of-rainbows/)
- **Damla tacı.** Kiçik su damlalarında difraksiya. Birinci qaranlıq halqa `sin θ = 1.22 λ/d` ilə tapılır: damla kiçildikcə halqa böyüyür. Ümumi optika düsturudur, mənbə ilə yoxlanmayıb.

### Ölçmə

| Yoxlama | Nəticə |
|---|---|
| Keçən işıq, 0.3 sıxlıq, 20 m | 0.6735 (düstur 0.6735) |
| Keçən işıq, 0.6 sıxlıq, 40 m | 0.0423 (düstur 0.0424) |
| Şüa konusdan kənarı işıqlandırmır | 0 |
| Kadrdakı qaranlıq zolaq kölgə salır | açıq tərəf 0.172, kölgə 0.028 |
| Dərinlik xəritəsi | yaxın 0.079, uzaq 0.963 dumanlı |
| Külək və hərəkət 0 olanda | kadrlar arası yalnız 0.001 dən |
| 48 ekstremal ayar | heç birində xarab piksel yoxdur |

### Səhvimiz

İlk versiya kağız üzərində düzgün idi, ekranda isə günəşli presetlərin çoxu ağ ləkə idi. HG funksiyasının günəşə doğru zirvəsi `g = 0.8`-də orta qiymətdən 45 dəfə böyükdür və kadrı yandırırdı. Real kamerada operator ekspozisiyanı bağlayardı. Biz zirvəni məhdudlaşdırdıq və parlaq işığı ağa yumşaq keçirdik. Bu hissə fizika deyil, sensorun davranışını təqlid edən seçimdir **[S]**.

---

## Nəyi bilmirik

- Heç bir əmsal konkret lensdən ölçülməyib. Presetlər real modellərin profili deyil.
- Silindr ghost-larının real lensdə streak üzərində düzülməsi yalnız hesablamadır.
- DUMAN tək səpələnməni hesablayır. Çox qalın dumanda işıq dəfələrlə səpələnir, bu, yalnız yumşaltma ilə təqlid olunur.
- Dərinlik xəritəsi olmayanda səhnənin məsafəsi təxmin edilir. Tünd obyekt yaxın sayılır və bu, bəzən səhvdir.
- Animal Logic-in anamorfik flare işini ([PDF](https://animallogic.com/wp-content/uploads/2023/06/Physical-Based-Lens-Flare-Rendering.pdf)) fayl böyük olduğu üçün oxuya bilmədik. Hullin və başqalarının [lens flare işi](https://resources.mpi-inf.mpg.de/lensflareRendering/pdf/flare.pdf) də yalnız xülasədən tanışdır. Növbəti addım bu ikisini oxumaqdır.
- Ölçmələr Resolve-dan kənarda, NVIDIA RTX 3050-də aparılıb. AMD, Intel və Mac yoxlanmayıb.

## Ölçmələri təkrarlamaq

Resolve və Python 3 quraşdırılmış Windows kompüterində:

```
python src/test_filter.py physics
python src/test_zolaq.py lens
python src/test_zolaq.py extras
python src/test_duman.py physics
```

## Mənbələr

**Oxunub**

- [ASC: Practical Optics 3, Introduction to Anamorphic](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic)
- [RED: Anamorphic Lenses](https://www.red.com/red-101/anamorphic-lenses)
- [No Film School: Why Do Anamorphic Bokeh Balls Look Like That?](https://nofilmschool.com/anamorphic-bokeh-balls)
- [Fstoppers: Why Anamorphic Lenses Feel More "Cinematic"](https://fstoppers.com/gear/why-anamorphic-lenses-feel-more-cinematic-900538)
- [Wikipedia: Anamorphic format](https://en.wikipedia.org/wiki/Anamorphic_format)
- [NVIDIA GPU Gems 3, fəsil 13](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process) (düsturların bir hissəsi şəkil olduğu üçün oxunmayıb)

**Yalnız axtarış xülasəsi**

- [Wronski: Volumetric Fog, SIGGRAPH 2014](https://www.advances.realtimerendering.com/s2014/wronski/bwronski_volumetric_fog_siggraph2014.pdf)
- [NVIDIA: Volumetric Light Scattering, GDC 2016](https://developer.download.nvidia.com/gameworks/events/GDC2016/Fast%20Flexible%20Physically-Based%20Volumetric%20Light%20Scattering%20-%20Notes.pdf)
- [Kulla və Fajardo: Importance Sampling Techniques for Path Tracing in Participating Media](https://diglib.eg.org/handle/10.1111/v31i4pp1519-1528)
- [Atmosferdə səpələnmə və g qiymətləri, arXiv 1403.2977](https://arxiv.org/pdf/1403.2977)
- [Səpələnmə funksiyaları, arXiv 2304.04829](https://arxiv.org/pdf/2304.04829)
- [Wikipedia: 22° halo](https://en.wikipedia.org/wiki/22%C2%B0_halo)
- [HyperPhysics: The 22° Halo](https://hyperphysics.gsu.edu/hbase/atmos/halo22.html)
- [University of St Andrews: Rainbows](https://www.st-andrews.ac.uk/~bds2/optics/rainbow)
- [Physics World: The subtlety of rainbows](https://physicsworld.com/a/the-subtlety-of-rainbows/)
- [Hullin və başqaları: Physically-Based Real-Time Lens Flare Rendering](https://resources.mpi-inf.mpg.de/lensflareRendering/pdf/flare.pdf)
