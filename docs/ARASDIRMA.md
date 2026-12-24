# Şüşə, silindr, duman, prizma və tikiş: beş kino effektinin fizikası

BÜLLUR, ZOLAQ, DUMAN, SINMA və TİKİŞ pluginlərinin arxasındakı araşdırma: nəyi oxuduq, nəyi özümüz çıxardıq, nəyi ölçdük, necə hesabladıq. Məqalə elə yazılıb ki, başqası da bu işi təkrar edə və davam etdirə bilsin.

*Dekabr 2026*

## Qısaca

Bu məqalə altı suala cavab axtarır:

1. Lensin qarşısında tutulan şüşə niyə səhnədəki şüşə obyektindən tamam başqa görünür?
2. Anamorfik lensi anamorfik edən nədir? Patentdəki real lensi şüa-şüa hesablasaq, nə çıxır?
3. Dumanda işıq şüaları necə yaranır? Damcının ölçüsü nəyi dəyişir?
4. İki kadrı prizma ilə necə birləşdirmək olar?
5. Kadra əlavə olunan obyekt niyə "yapışdırılmış" görünür və tikişi necə gizlətmək olar?
6. Bütün bunları şəkli dəyişmədən necə sürətləndirmək olar?

| Bölmə | Mövzu |
|---|---|
| [Hesablama sistemi](#hesablama-sistemi) | Bir kernel, iki plugin növü, avtomatik testlər |
| [1. BÜLLUR](#1-büllur-lensin-qarşısındakı-şüşə) | Lensin qarşısındakı şüşə |
| [2. ZOLAQ](#2-zolaq-anamorfik-lens) | Anamorfik lens, patentdən hesablama, [məsafəni bilən ZOLAQ 3](#zolaq-3-məsafəni-bilən-lens) |
| [3. DUMAN](#3-duman-atmosferdə-işıq) | Atmosferdə işıq, real damcılar, [sıfırdan qurulan DUMAN 3](#duman-3-sıfırdan-qurulan-mühərrik) |
| [4. SINMA](#4-sinma-prizma-keçidi) | Prizma keçidi |
| [5. TİKİŞ](#5-tikiş-görünməyən-birləşmə) | Görünməyən birləşmə |
| [6. Sürət](#6-sürət-şəkli-dəyişmədən) | Şəkli dəyişmədən sürətləndirmə |
| [7. Nə qurmağa dəyər](#7-nə-qurmağa-dəyər-ai-və-görünməz-vfx) | AI və görünməz VFX araşdırması |
| [8. Öz plugininiz üçün](#8-öz-plugininiz-üçün) | Kodu necə götürüb davam etdirmək |

Hər modelin nəticəsi GPU-da ölçülüb. Ən maraqlı rəqəmlər bunlardır:

| Ölçdüyümüz | Nəticə | Nəzəriyyə |
|---|---|---|
| 2x anamorfik bokeh-in hündürlüyü eninə nisbətən | 5%-dən az fərqlə 2.0 | 2.0 |
| Dumandan keçən işıq, 20 m, sıxlıq 0.6 | 0.2058 | 0.2058 |
| Dumandakı lampanın parıltısı, məsafə 2 dəfə artanda | 1.99 dəfə zəif | təxminən 2 |
| Buz halqasının qırmızı kənarı | 21.84° | 21.5°-dən bir az çöldə |
| Göy qurşağının qırmızı və mavi zolağı | 42.30° və 40.59° | təxminən 42° və 40° |
| Patentdəki lensin fokus məsafələri, bizim şüa hesabı | 42.48 və 21.48 mm | patentdə 42.47 və 21.47 mm |
| Dumanda görünüş məsafəsində qalan kontrast | 2.01% | 2% |
| 1.2 µm damcının işığı səpməsi: tipik səhv | 12% (köhnə düstur 200–500%) | 0 |
| Obyektə köçürülən qrenin gücü, fona nisbətən | 1.00 | 1.00 |

## Mənbələrə nə qədər güvənmək olar

Araşdırma məqaləsində ən vacib şey hansı iddianın haradan gəldiyidir. Mətndə dörd işarə var:

- **[O]** səhifə açılıb oxunub.
- **[X]** yalnız axtarış nəticəsinin xülasəsi görülüb, mənbənin özü açılmayıb.
- **[H]** mənbədən deyil, həndəsədən və ya optikadan özümüz çıxarmışıq.
- **[S]** bədii seçimdir. Yaxşı göründüyü üçün belədir, heç bir lensdən ölçülməyib.

Bunun səbəbi var. Anamorfik lenslər haqqında oxuduğumuz məqalələrin çoxu effekti təsvir edir, amma ölçü vermir. Streak-də neçə xətt olduğu, ghost-ların harada yarandığı, mumps-ın neçə faiz olduğu açdığımız səhifələrin heç birində yox idi. Bu boşluqları mənbəyə istinad edirmiş kimi göstərmək yanlış olardı.

---

## Hesablama sistemi

### Bir kernel, iki plugin növü

Hər pluginin fizikası bir faylda yazılıb: `src/<ad>.template.dctl`. Resolve-da eyni kod iki yerdə lazımdır, amma hər yer onu başqa şəkildə istəyir:

```
<ad>.template.dctl ──► build_<ad>.py ──► hər preset üçün ayrı .dctl      (Color səhifəsi)
        │
        └────────────► build_fuse.py ──► <Ad>.fuse: eyni kernel + panel  (Fusion səhifəsi)
                              └────────► .setting: Edit səhifəsi effektləri və keçidlər
```

- **DCTL** hər preseti ayrıca fayl istəyir, çünki Color səhifəsində DCTL-in preset siyahısı yoxdur.
- **Fuse** Lua dilində paneldir. Builder DCTL-dəki `DEFINE_UI_PARAMS` sətirlərini oxuyur və eyni düymələri Lua-da qurur. Yəni parametr bir dəfə yazılır.
- Resolve DCTL-in `transform` imzasını **mətn kimi** oxuyur və orada makro qəbul etmir. Bunu "wrong number of arguments" səhvindən öyrəndik. `dctl_expand.py` makroları əvvəlcədən açır və imzanı yoxlayır.

### İşığın hesabı harada aparılır

Hər plugin eyni ardıcıllıqla işləyir:

1. Piksel **xətti işığa** çevrilir (10 qamma: Rec709, sRGB, Linear, DaVinci Intermediate, ACEScct, LogC3, LogC4, S-Log3, V-Log, Log3G10).
2. Bütün optika xətti işıqda hesablanır. Bulanıqlıq, işıq toplanması və qarışma yalnız orada düzgündür.
3. Nəticə eyni qammaya qaytarılır. Heç nə dəyişməyibsə, giriş pikseli olduğu kimi verilir.

### Təsadüfi nöqtələr

Hər effekt çoxlu nöqtənin ortasını götürür. Naxış görünməsin deyə nöqtələr qızıl bucaqla (2.39996 radian) spiral üzrə düzülür və spiral hər pikseldə başqa bucaqla fırladılır. **Quality** yalnız nöqtələrin sayını dəyişir: Draft işləmək, Final render üçündür. Testlər Standard ilə Final-ın eyni işığı verdiyini yoxlayır.

### Resolve olmadan yoxlamaq

`src/harness.py` kerneli Resolve-suz işlədir: DCTL-i CUDA dilinə çevirir, NVIDIA-nın NVRTC kitabxanası ilə kompilyasiya edir və GPU-da işə salır. Buna görə hər düstur **rəqəmlə** yoxlanır:

- **Fizika:** nəticə düsturla və ya ayrıca Python hesabı ilə müqayisə olunur.
- **Neytrallıq:** ağ kadr ağ qalır, söndürülmüş effekt kadrı dəyişmir.
- **Möhkəmlik:** bütün slayderlər ən böyük və ən kiçik qiymətdə, 10 qammada. Bir dənə də NaN piksel olmamalıdır.
- **Reqressiya:** köhnə presetlər yeni versiyada piksel-piksel eyni qalır (`test_regress.py`).
- **Fuse:** kernel Fusion-un GPU interfeysini təqlid edən mühitdə, Lua hissəsi isə Resolve-un öz `fuscript.exe`-sində işlədilir.

Bu yoxlama Resolve-un özünü əvəz etmir. Resolve-un içindəki davranış ayrıca baxılmalıdır.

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

### ZOLAQ 2: patentdən şüa-şüa

Yuxarıdakı model məntiqlə qurulmuşdu, real lensdən ölçülməmişdi. İkinci mərhələdə iki lensin patentdəki şüşə cədvəlini götürüb hər şüanı səthdən-səthə hesabladıq (`src/lens_lab/optics.py`): bükülmə Snell qanunu ilə, silindrlər ayrıca iki oxda, hər rəng üçün şüşənin öz sınma əmsalı ilə.

| Lens | Mənbə | Quruluş | Patent / bizim hesab |
|---|---|---|---|
| Müasir | [[O] US 2014/0300973 A1](https://patents.google.com/patent/US20140300973A1/en) | silindrlər ortada, f/2.4 | 42.47 və 21.47 mm / 42.48 və 21.48 mm |
| Klassik | [[O] US 6310731 B1](https://patents.google.com/patent/US6310731B1/en) | silindrlər öndə, f/2 | 60.6 və 31.5 mm / 60.55 və 31.49 mm |

Köhnə model mərkəzdə düzgün çıxdı, amma altı yerdə real lensdən ayrılırdı **[H]**:

| | Köhnə model | Hesablanmış lens |
|---|---|---|
| Streak | bir xətt, lampanın üstündə ən parlaq | altı parça, ən parlağı kadrın **o biri** tərəfində (lampanın yerinin −0.98 misli) |
| Sensorun əksi | yox | əks hündürlükdə ikinci xətt |
| Dairəvi səthlərin ghost-u | hündür | **enli**, 1.6–1.8 dəfə |
| Künc yumşaqlığı | hündür | enli |
| Breathing | hündürlük çox dəyişir | **en** çox dəyişir: 1 m-də +14.8% və +5.9% |
| Mumps, 1 m-də | 10% | 13.4% |

![Streak: hesablanmış lens, köhnə və yeni model](images/zolaq_real_streak.jpg)

Yuxarıda patent lensinin şüa hesabı, ortada köhnə model, aşağıda yeni modelin sınaq versiyası.

![Bokeh: hesablanmış lenslər, köhnə və yeni model](images/zolaq_real_bokeh.jpg)

Kadrın altı yerində fokusdan kənar nöqtə: arxa və ön plan. "Sonra" sınaq versiyasıdır.

Yeni `Lens Model → Traced Lens` rejimi bunları düsturlarla verir. `p` yaxınlığın gücüdür (1/metr), `b` və `m` slayderlər, `S` sıxılma əmsalı:

$$\text{hündürlük: } 1 + \frac{0.061\,b\,p}{1+0.04\,p} \qquad \text{en əlavəsi: } 1 + \frac{0.1765\,m\,(S-1)\,p}{1+0.21\,p}$$

Distorsiya `x, y` kadrın yarısına bölünmüş koordinatlarla:

$$\delta_x = k_x\,(0.93x^2 + 0.374y^2 + 0.26x^4 + 0.106x^2y^2 + 0.986y^4)$$

$$\delta_y = k_y\,(0.93x^2 + 0.263y^2 + 0.247x^4 + 0.158x^2y^2 + 0.385y^4)$$

Əmsalları `distort.py` və `breathe.py` hər iki lensə birlikdə uyğunlaşdırıb.

**Örtüyün rəngi.** Streak iki əksdən gəlir, ona görə rəngi örtüyün əksetmə əyrisinin **kvadratıdır**. Bir qat MgF₂ (n = 1.38), şüşə n = 1.7 üçün (`coat.py`):

| Örtük hansı dalğaya hesablanıb | Streak-in rəngi (R, G, B) | Örtüksüz şüşəyə nisbətən güc |
|---|---|---|
| 450 nm | 1.00, 0.35, 0.06: narıncı | 1/23 |
| 500 nm | 1.00, 0.27, 0.24: qırmızı | 1/62 |
| 550 nm | 0.31, 0.14, 1.00: bənövşəyi | 1/60 |
| 600 nm | 0.04, 0.09, 1.00: mavi | 1/17 |
| 700 nm | 0.03, 0.18, 1.00: mavi | 1/3 |

Məşhur mavi streak-in izahı bizim hesabda budur: örtük qırmızı tərəfə çəkilibsə, mavini pis söndürür.

**Yoxlama nəticəsi:**

| | Nəticə |
|---|---|
| Breathing və mumps, hesablanmış lensə nisbətən | 0.01% fərq |
| Distorsiya, 1920 piksellik kadrda altı nöqtə | ən çoxu 1.2 piksel |
| Distorsiya düsturunun bütün kadrda ən böyük səhvi | müasir 0.44%, klassik 0.28% (əvvəl 1.22% və 0.59%) |
| İkinci xəttin gücü | birincinin 0.36 misli |
| Ghost-un eni hündürlüyünə nisbətən | 1.36 (hesabda 1.6–1.8) |
| Köhnə 16 preset | bit-bit eyni |

Planda distorsiya üçün 0.3% məqsəd qoymuşduq. Müasir lensdə 0.44% alındı, yəni məqsəd tam tutulmayıb. Ghost-lar da hesabdakından az enlidir. Streak-in ümumi gücü və ikinci xəttin gücü **[S]**-dir: lampanın real parlaqlığı videoda yazılmır.

Tam müqayisə: [ZOLAQ_PLAN.md](ZOLAQ_PLAN.md).

### ZOLAQ 3: məsafəni bilən lens

ZOLAQ 2-nin həndəsəsi patentdən hesablanmışdı, amma o da DUMAN 2 kimi kadrda nəyin harada olduğunu bilmirdi. Bulanıqlıq oval bir sahə ilə verilirdi, çəkilişdəki dairəvi işıqlar dairəvi qalırdı, xətlər isə iri lampalarda enli zolağa çevrilirdi. ZOLAQ 3 DUMAN 3-ün mühərriki üzərində qurulub: kadr əvvəl rəng və məsafədən ibarət kiçik səhnəyə çevrilir, sonra lens ona baxır.

**Bulanıqlığın ölçüsü.** Nazik linza düsturu **[H]**: fokus məsafəsi `f`, diafraqma `N`, fokus `z_f` metrdə olanda `z` metrdəki nöqtə sensorda bu diametrdə ləkə verir:

$$c = \frac{f^2}{N}\left|\frac{1}{z_f} - \frac{1}{z}\right|$$

Kadrın uzun tərəfi 36 mm sayılır. Ön silindrli lensdə ləkənin eni hündürlüyündən sıxılma əmsalı qədər kiçikdir. Dərinlik xəritəsi `1/z` ilə xətti olduğu üçün düstur birbaşa xəritənin üzərində işləyir.

**Kim kimin üstünə yayılır.** Hər nöqtə öz ləkəsi ilə yayılır. Kəskin adamın ləkəsi kiçikdir, ona görə arxa plana axmır. Qabaqdakı bulanıq əşya ayrıca qatdır və kəskin yerin üstünü öz kənarı ilə örtür.

**Dairədən ovala.** Çəkilişdə artıq bulanıq olan işıq diskdir. Diskin hər sütununu öz ortasından `S` dəfə uzatsaq, dəqiq ellips alınır **[H]**. Bunun üçün diski tanımaq lazımdır. Dairənin içindən keçən bütün vətərlərdə iki parçanın hasili eynidir (kəsişən vətərlər teoremi). Dörd istiqamətdə hasil bərabərdirsə, işıq diskdir. Pəncərə, yaş asfalt və üz bu yoxlamadan keçmir.

**Bir lampa, bir xətt.** Silindrlər arasında işıq şaquli istiqamətdə fokusda qalır, ona görə xətt lampa nə qədər iri olsa da nazikdir. Hər sütunda lampanın yuxarı və aşağı kənarı ölçülür, enerji onun ortasındakı sətrə yığılır. Ortaya ən yaxın iki sətir payı bölüşür, yoxsa hərəkət edən lampada xətt titrəyir. Göy zolağı kimi hündür işığın ortası yoxdur, o, xətt vermir.

| Ölçmə | Nəticə |
|---|---|
| Ləkənin hündürlüyü düstura görə, 4 lens (50–100 mm, T1.4–T2, fokus 1.5–8 m) | 0.7–1.8% fərq |
| Hündürlük / en, sıxılma 2.0, 1.5, 1.33 | 1.96–1.97, 1.48, 1.33 |
| Lampanın işığı bulanandan sonra | ən çox 0.1% fərq |
| 56 piksellik dairəvi işıq | 56 × 112 piksel oval |
| Xəttin qalınlığı, 8, 18 və 40 piksellik lampa | hamısında eyni |
| Hərəkət edən lampada xəttin gücünün dəyişməsi | 4% (düzəlişdən əvvəl 30%) |
| Fokusda olan adamın orta dəyişməsi | 0.0001 |
| 12 təsadüfi əyilmədə qara kənar | yoxdur |
| 4K, Standard / Final, RTX 3050 | 61–63 / 145–156 ms (ZOLAQ 2-də şaquli 4K Final təxminən 2.5 s) |

**Səhvlərimiz.** İlk versiya dairəni sıxırdı: kənarları dişli çıxırdı, fon isə dartılırdı. Uzatmaq hər ikisini həll etdi. İkinci səhv lampanı mütləq parlaqlıqla tanımaq idi: yaş asfalt və köynək də lampa sayılırdı. İndi işıq öz ətrafından seçilməlidir. Üçüncüsü əl ilə göstərilən adam idi: təxmini dərinlik bədən boyu yumşaq dəyişirdi və üzün yarısı bulanırdı. Duman üçün bu görünmürdü, lens üçün isə bütün adam bir məsafədə olmalıdır.

**Seçim olan hissələr [S]:** xəttin, ghost-ların və parıltının ümumi gücü, bokeh haşiyəsinin rəngi, tutulmuş işıqların bərpa əmsalı.

Ortaq mühərrik `src/engine/` qovluğundadır: `record.lua` əsl Fuse-u işlədir və hansı keçidlərin çağırıldığını yazır, `run.py` onları GPU-da oynadır.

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

### DUMAN 2: real damcılar

ZOLAQ-dakı kimi burada da köhnə modeli real fizika ilə tutuşdurduq. Etalon **Mie hesabıdır**: dairəvi su damcısının işığı necə səpdiyinin Maksvell tənliklərindən çıxan dəqiq həlli (`src/air_lab/mie.py`). Nəticə köhnə düsturun xeyrinə olmadı: səpələnmə bucaq üzrə tipik olaraq **3–6 dəfə** səhv idi.

**Səpələnmənin yeni düsturu.** Mie hesabı hər piksel üçün çox ağırdır. NVIDIA tədqiqatçıları 2023-də onu iki hissə ilə əvəz etməyi təklif edib: iti Henyey-Greenstein zirvəsi və Draine funksiyası. [[O] Jendersie və d'Eon](https://research.nvidia.com/labs/rtr/approximate-mie/publications/approximate-mie.pdf)

$$p(\theta) = (1-w)\,p_{HG}(\theta; g) + w\,p_{HG}(\theta; g_D)\,\frac{1+\alpha\cos^2\theta}{1+\alpha\,(1+2g_D^2)/3}$$

Dörd parametri (`g, g_D, α, w`) 12 damcı ölçüsü üçün öz Mie hesabımıza uyğunlaşdırdıq (0.3–50 µm, `knots.json`). Aradakı ölçülər interpolyasiya olunur.

| Damcı | Yeni düsturun tipik səhvi | Köhnə düstur |
|---|---|---|
| 0.4 µm (tüstü) | 34% | 200–500% |
| 1.2 µm (hazer) | 12% | 200–500% |
| 10 µm (duman) | 40% | 200–500% |

Hazer mayesinin damcısının təxminən 1 µm olması **[H]**-dır, oxunmuş mənbə ilə təsdiqləyə bilmədik.

**Sıxlıq əvəzinə görünüş məsafəsi.** "Sıxlıq 0.6" heç nə demir, "200 metr görünür" isə deyir. Koschmieder qanununa görə görünüş məsafəsi `V` kontrastın 2%-ə düşdüyü yerdir:

$$\sigma = \frac{3.912}{V}$$

Kerneldə ölçülən kontrast: 2.01%.

**Rəng.** Xırda damcı mavini daha çox kəsir, iri damcı bütün rəngləri eyni kəsir. Testdə tüstünün arxasındakı ağ işığın qırmızı/mavi nisbəti 3.78, 1.2 µm-də 0.66, dumanda 0.99 çıxdı. Ona görə siqaret tüstüsü rəngli, duman isə neytral görünür.

**Təkrar səpələnmə.** Qalın dumanda işıq bir dəfə yox, dəfələrlə səpələnir. Bunun nə qədər vacib olduğunu Monte Karlo ilə hesabladıq (`multiple.py`): hər işıq zərrəciyi 24 səpələnməyə qədər izlənir. Kernel bunu edə bilməz, ona görə iki əlavə "oktava" işlədir: eyni səpələnmə, amma zəif və daha yumru.

$$L = L_1 + 0.187\,L(0.661\,g) + 0.035\,L(0.437\,g)$$

Yumrulaşdırma `g, g_D` və `α`-nın hər üçünə vurulur. Uyğunlaşdırma maraqlı bir şey göstərdi: əlavə oktavaların yolda sönməsi sıfır çıxdı. Hər tərəfdən gələn işıq pəncərənin naxışını da demək olar ki, tanımır.

| Optik qalınlıq | Yalnız birinci səpələnmə | Üç oktava |
|---|---|---|
| 0.25 | 1.6–1.9 dəfə səhv | 1.2–1.4 dəfə |
| 0.7 | 3.0–3.4 dəfə | 1.25 dəfə |
| 1.5 | 8–9 dəfə | 1.4 dəfə |
| 3.0 | 32–35 dəfə | 1.3 dəfə |

Bu düzəliş lampa ətrafındakı sonsuz bərabər dumana uyğunlaşdırılıb. Günəş işığına və forması olan dumana tətbiqi təxminidir.

Köhnə 20 presetin hamısı bit-bit eyni qalıb, sürət də dəyişməyib. Yeni rejim: `Air Model → Real Droplets`, presetlər 20–24.

### DUMAN 3: sıfırdan qurulan mühərrik

DUMAN 2-nin fizikası düzgün idi, görüntüsü isə peşəkar deyildi. Səbəbi düsturda yox, **quruluşda** idi: bir kernel kadrın üstünə hava qoyurdu, kadrın içində nəyin harada olduğunu bilmirdi. Duman insanın üzünə düşürdü, rəngi kadrdan gəlmirdi, tüstü düz naxış kimi görünürdü.

Yaxşı nəticənin nədən ibarət olduğunu görmək üçün Greyscale Labs-ın Nano X plugininin açıq sənədlərini oxuduq [[O] səhifə](https://greyscalelabs.com/nano), [[O] təlimat](https://download.greyscalelabs.com/nano/Nano%20-%20Reference%20Guide.pdf), [[O] buraxılış qeydləri](https://greyscalelabs.com/nano-release-notes). Çıxardığımız nəticə: hava dərinliyə görə olmalı, rəngini səhnədən almalı, işığı isə qabaqdakı obyekt kəsməlidir. Kodunu görməmişik, aşağıdakı hesab özümüzündür.

**Mərhələlər.** DCTL bir keçidlidir, Fuse isə bir neçə GPU keçidini ardıcıl işlədə bilir. DUMAN 3 kadrı kiçik 3D səhnəyə çevirir:

| Mərhələ | Nə edir |
|---|---|
| Prep | Kadrı xətti işığa çevirir, hər pikselə məsafə verir |
| Guess, Spread, Join | Xəritə yoxdursa: adamın yeri əl ilə göstərilir, kənarı kadrın rəngləri tapır |
| Refine, Steady | Məsafənin kənarını şəklin kənarına oturdur, titrəməni sakitləşdirir |
| Seed, Pyramid | Kadrın lampalarını və havanın rəngini tapır, hər ölçüdə bulanıq surətini saxlayır |
| Rays | Şüalar: 3 keçid × 8 nöqtə = 512 nöqtəyə bərabər, küysüz |
| March | Həcm: tüstü, sönmə, parıltı, lampa və kölgələr, addım-addım |
| Clean, Final | Küyü təmizləyir, tam ölçüyə qaytarır, qreni və tozu qoyur |

**Məsafə.** AI xəritəsi məsafəni yox, onun tərsini verir **[H]**. Ona görə xəritənin qiyməti `d` (1 = yaxın) belə çevrilir:

$$z = \frac{1}{1 + d\,(1/z_{\min} - 1)}$$

**Tüstü.** Küy özü yalnız ləkə verir. Tüstüyə oxşaması üçün nöqtə əvvəlcə burulan axınla sürüşdürülür. İki küyün meyllərinin vektor hasili `∇a × ∇b` heç yerdə sıxılmayan axındır, real maye kimi burulur **[H]**. Nazik pərdələr küyün sıfırdan keçdiyi yerlərdir: `exp(−(2.6n)²)`. Hansı ölçünün nə qədər olması seçimdir **[S]**.

**Lampanın parıltısı.** Lampadan `z_l` məsafədəki hava onun önündə işıqlanır. Hava lampadan uzaqlaşdıqca işıq kadrda daha geniş yayılır. Ona görə hər addım piramidanın başqa pilləsini oxuyur. Bir kadr üçün bütün işıqlar eyni qiymətə başa gəlir.

**Parlaq göy.** İlk versiyada gündüz göyü dərhal ağarırdı: ümumi işıq və parıltı bir-birinin üstünə gəlirdi, halbuki ümumi işığın içində parıltı da var. İndi ikisi `√(a² + g²)` ilə birləşir **[S]**. Bərabər göydə dumandan çıxan işıq dumana girənə yaxın olur.

| Ölçmə | Nəticə |
|---|---|
| Koschmieder qanunu, 4 məsafə | fərq 0.1%-dən az |
| Bərabər göyün parlaqlığı dumandan sonra | 1.12 dəfə |
| Qabaqdakı adamın orta dəyişməsi / arxa planın | 0.0008 / 0.155 (otaq), 0.0002 / 0.202 (küçə) |
| Əl ilə göstərilən adam, xəritəsiz | 0.0002, göy 0.26 |
| Loq fəzaları və xətti eyni işığı verir | siqnalda fərq 0.001-dən az |
| Dərinlikdə küy, Calm Flicker ilə | 0.0213-dən 0.0111-ə |
| 60 təsadüfi panel, qüsurlu piksellər | sonsuz və ya boş qiymət yoxdur |
| 4K, Standard, RTX 3050 | 49–56 ms (DUMAN 2: 668 ms) |

**Səhvlərimiz.** Dərinliyi kəskinlikdən və parlaqlıqdan təxmin etməyə iki dəfə cəhd etdik. Real kadrlarda ikisi də uduzdu: saç və eynək dumanda qalırdı. Onu atıb yerinə bir xaç qoyduq, istifadəçi adamı özü göstərir. İkinci dərs testdən gəldi: "heç nə sıçramır" testi iki dəfə yalandan qırmızı yandı, çünki hamar hərəkəti də sıçrayış sayırdı. İndi test eyni ölçməni kadrın səkkizdə birində təkrarlayır. Hərəkət onda kiçilir, sıçrayış isə olduğu kimi qalardı.

Test mühiti: `src/engine/record.lua` əsl Fuse-u işlədir və hansı keçidlərin çağırıldığını yazır, `run.py` həmin keçidləri GPU-da oynadır. Beləcə Lua hissəsi ilə kernellər birlikdə yoxlanılır.

---

## 4. SINMA: prizma keçidi

SINMA iki kadrı şüşə ilə birləşdirir. Bu, sərbəst bədii modeldir, real prizmanın ölçüsü deyil **[S]**. Amma üç qaydası var və hər üçü testlə qorunur:

1. **Uclar təmizdir.** Keçidin birinci kadrı köhnə, sonuncusu yeni kadrla bit-bit eynidir.
2. **Göz bir yerdə qalır.** Çəkilmə rejimində seçilmiş nöqtənin tərəfi kəskindir, orada bir piksel də yerini dəyişmir.
3. **Boz boz qalır.** Rənglərə ayrılma çəkiləri normallaşdırılır, ona görə keçid kadra rəng vermir.

Gücün zaman əyrisi (`p` = 0 başlanğıc, 0.5 kəsim, 1 son):

$$s(p) = (1 - |2p-1|)^{1.15}$$

**Pull**-da nöqtələr hərəkət istiqamətində, zolaq-zolaq fərqli uzunluqda çəkilir. **Glass Edge**-də hər piksel diafraqmanın çox nöqtəsindən şüşə çubuğa baxır, tilin yumşaqlığı BÜLLUR-dakı kimi buradan gəlir. **Spectrum**-da hər dalğa uzunluğunun öz kəsim vaxtı var. Təfərrüat: [SINMA.md](SINMA.md).

---

## 5. TİKİŞ: görünməyən birləşmə

### Problem

Ən yaxşı VFX odur ki, tamaşaçı onun olduğunu bilmir: dəyişdirilmiş ekran, lövhə, səma, kadra əlavə olunmuş adam. Belə obyekt düzgün rəngdə olsa da, çox vaxt "yapışdırılmış" görünür. Oxuduğumuz bələdçilər eyni səbəbləri sadalayır: kənar, işıq, kəskinlik, hava, qren. **[X]** [Vitrina](https://vitrina.ai/blog/advanced-compositing-techniques-seamless-vfx-integration/), [Rebelway](https://www.rebelway.net/compositing-vfx-nuke)

Hər biri üçün ayrıca alət var: Nuke və Silhouette-də LightWrap node-u **[X]** ([Nuke](https://learn.foundry.com/NUKE/content/reference_guide/draw_nodes/lightwrap.html), [Silhouette](https://borisfx.com/documentation/silhouette-2027.0/Silhouette-2027/Nodes-Light%20Wrap.html)), Fusion-da isə bir neçə node-dan qurulan üsullar. Resolve-da hamısını bir yerdə edən node tapmadıq. TİKİŞ bunu edir.

### Əsas prinsip

> Eyni şəkildən kəsilmiş parça yerinə qoyulanda **heç nə dəyişməməlidir.**

Adi light wrap bu sınaqdan keçmir: o, fonun bulanıq surətini kənara əlavə edir, fon obyektlə eyni parlaqlıqda olsa da. TİKİŞ yalnız **fərqi** əlavə edir **[H]**:

$$W = 0.3\,k\,A\,\max\big(0,\; G_{\text{fon}} - F\,a_{\text{fon}}\big)$$

`G_fon` ətrafdan gələn fon işığı, `a_fon` ətrafda fonun payı, `F` obyektin öz işığı, `A` onun maskasıdır. Fon obyektdən parlaq deyilsə, nəticə sıfırdır.

### İşığın yayılması

Light wrap əslində lensin işığı yaymasıdır (veiling glare). Yayılma mərkəzdə güclü, uzaqda isə uzun quyruqludur, ona görə Gauss bulanıqlığı ona oxşamır. İşlətdiyimiz funksiya **[S]**, real lens üçün ölçülmüş yayılmalarla eyni ailədəndir **[X]** ([Stanford](https://formaurbis.stanford.edu/papers/glare_removal/glare_removal.pdf)):

$$h(r) \propto \left(1 + \frac{r^2}{s^2}\right)^{-3/2}, \qquad s = \frac{\text{Light Reach}}{\sqrt3}$$

`s` elə seçilib ki, işığın yarısı **Light Reach** məsafəsinin içinə düşür. Nöqtələr birbaşa bu funksiyadan çəkilir, hər biri eyni miqdarda işıq daşıyır:

$$r = s\,\sqrt{\frac{1}{v^2} - 1}, \qquad v \in (0.083,\,1]$$

### Qren

Süni küy real kameranın qreninə oxşamır: onun ölçüsü, rəngi və kanallar arasındakı əlaqəsi var. Mixing Light də fonun öz qrenini götürməyi məsləhət görür. **[X]** [Mixing Light](https://mixinglight.com/color-grading-tutorials/regraining-comps-resolve-ultra-noise-reduction-tool)

1. İstifadəçi fonda hamar bir yer göstərir (divar, göy).
2. Hər piksel ətrafındakı 12 nöqtənin ortası ilə müqayisə olunur. Fərq qrendir.
3. Bu parça obyektin üstünə qarışdırılmış, çevrilmiş kafellərlə düzülür, hər kadrda yenidən.
4. İki kafel qatı bir-birinə keçir. Çəkilər `1/√(w₁² + w₂²)` ilə bölünür ki, keçid yerində qren zəifləməsin.
5. Qren orta tonlarda güclü, qara və ağda zəif olur **[S]**.

### Ölçmə

| Yoxlama | Nəticə |
|---|---|
| Eyni şəkildən parça, işıq adi gücdən bir neçə dəfə çox | ən böyük dəyişmə 0.005 |
| Düz rəngli kadr, bütün ayarlar açıq | 7 × 10⁻⁷ |
| Hər şey sönülü | tam eyni |
| Kənardan 5, 20, 60, 120, 250 px məsafədə işıq | düsturdan ən çoxu 0.0007 fərq |
| Kənarın sürüşməsi, istənilən −1 / +1 / +3 px | −0.98 / +0.99 / +2.84 px |
| Köhnə yaşıl fonun haşiyəsi | 0.094-dən 0.022-yə düşür |
| Qrenin gücü, ölçüsü, rəng əlaqəsi | 1.00; 0.46 və 0.50; 0.41 və 0.40 |
| Fuse və DCTL | eyni |

**Səhvimiz.** Qrendə iki kafel qatının ikisi də sıfır olan nöqtələr var idi və orada tək-tək rəngli piksellər yanırdı. Statistik testlərin hamısı keçirdi, qüsuru yalnız **şəklə baxanda** gördük. Ona görə testə yeni yoxlama əlavə etdik: ən böyük qren pikseli gücün neçə mislidir. Düzəlişdən əvvəl 40.9, sonra 4.3, fonun özündə 4.6.

### Nə etmir

TİKİŞ rəngi uyğunlaşdırmır, bu, Color səhifəsinin işidir. Obyekti kadrdan özü ayırmır, hərəkəti izləmir, işığın istiqamətini dəyişmir. Maska Magic Mask-dan, keyer-dən və ya hazır alfa kanalından gəlməlidir.

---

## 6. Sürət: şəkli dəyişmədən

Qayda sərt idi: köhnə presetlərin bir pikseli də dəyişməməlidir. Buna görə "az nöqtə götür" tipli yollar bağlı idi. Qalan yol eyni işi iki dəfə görməməkdir.

| Üsul | Harada | Niyə nəticə eynidir |
|---|---|---|
| **Qaranlıq nöqtəni çevirmədən atmaq.** Streak yalnız həddən parlaq yerdən gəlir. Hədd bir dəfə kadrın öz qammasına çevrilir və xam piksellə müqayisə olunur | ZOLAQ, DUMAN | həddin altındakı piksel onsuz da sıfır verirdi |
| **Birinci səthi bir dəfə hesablamaq.** Şüşəyə girən şüa bütün rənglər üçün eynidir, ayrılma içəridə başlayır | BÜLLUR | eyni ədəd əvvəl hər rəng üçün təkrar hesablanırdı |
| **Düz səth üçün qısa düstur.** Müstəvi ilə kəsişmə kvadrat tənlik istəmir | BÜLLUR | eyni kök |
| **Küyün ortaq hissəsi.** Kubun 8 küncündə hash-in təkrarlanan vurmaları bir dəfə edilir | DUMAN | tam ədəd hesabıdır, yuvarlaqlaşdırma yoxdur |

2160×3840, Standard, RTX 3050, Resolve-dan kənarda, GPU başqa iş görmür:

| | Əvvəl | İndi | |
|---|---|---|---|
| ZOLAQ 00 Anamorphic 2x | 534 ms | 277 ms | 1.9 dəfə |
| ZOLAQ 12 Headlight Lines | 2098 ms | 708 ms | 3.0 dəfə |
| BÜLLUR 00 Glass | 382 ms | 256 ms | 1.5 dəfə |
| BÜLLUR 11 Brilliant | 3675 ms | 2886 ms | 1.3 dəfə |
| DUMAN 00 Morning Haze | 665 ms | 668 ms | dəyişməyib |
| Ölçülən presetlərin cəmi: ZOLAQ (6) / BÜLLUR (11) / DUMAN (6) | 5.9 / 12.7 / 3.6 s | 2.5 / 9.6 / 3.6 s | 2.4 / 1.3 / 1.0 dəfə |

**Eynilik.** ZOLAQ-ın köhnə 16, DUMAN-ın köhnə 20 presetində fərq tam sıfırdır. BÜLLUR-un 41 presetindən 8-də ən çoxu 0.016 fərq çıxır. Brilliant-da 2 milyon pikseldən 37-si bir 10-bit pillədən çox dəyişir. Səbəb kompilyatordur: kod qısalanda vurma və toplamanı başqa cür birləşdirir. Bu birləşdirmə söndürüləndə (`-fmad=false`) 41 presetin hamısı bit-bit eynidir, yəni riyaziyyat dəyişməyib.

**Həll olunmayan.** 4K-da ən ağır BÜLLUR presetləri (Brilliant, Hammered Glass, Liquid Dream) hələ kadra 1.3–2.9 saniyə istəyir. Bunları real vaxta çatdırmaq üçün şəkli dəyişmək lazımdır. Praktik yol: işləyərkən Draft və ya Timeline Proxy, renderdə Final.

---

## 7. Nə qurmağa dəyər: AI və görünməz VFX

### Resolve-da artıq var

Yeni plugin seçməzdən əvvəl Resolve 21 Studio-ya baxdıq: AI dərinlik xəritəsi, CineFocus, Magic Mask, Relight, böyütmə və itiləşdirmə alətləri oradadır. **[X]** [RedShark](https://www.redsharknews.com/davinci-resolve-21-nab-2026-photo-page-ai-tools), [Larry Jordan](https://larryjordan.com/articles/two-killer-new-features-in-davinci-resolve-21-studio-ai-depth-map-and-ai-cinefocus/), [CG Channel](https://www.cgchannel.com/2026/06/blackmagic-design-releases-davinci-resolve-21-0/) Bunları təkrar qurmağın mənası yoxdur. Dərinlik xəritəsini isə ZOLAQ və DUMAN ikinci girişdə qəbul edir.

### Müqayisə

| Variant | Boş yer varmı | Nə lazımdır | Qərar |
|---|---|---|---|
| Obyekti kadra tikmək (işıq, kənar, hava, qren) | bəli, bir node-da tapmadıq | heç nə, DCTL və Fuse kifayətdir | **quruldu: TİKİŞ** |
| Obyektin tonunu kadra uyğunlaşdıran AI | bəli | model + ONNX Runtime + OFX plugin | ən maraqlı AI variantı |
| Dərinlik xəritəsi | yox, Studio-da var | | qurmuruq |
| Fon ayırma | yox, Magic Mask var | | qurmuruq |
| Titrəməni silmək | qismən: adi titrəmə üçün Studio-da var, zolaqlı titrəmə üçün açıq kodlu alət tapmadıq | kadrlararası giriş, OFX | gələcək üçün |

### Ən uyğun AI: rəng yox, slayder verən şəbəkə

Harmonizer (ECCV 2022) şəkli özü çəkmir. Şəbəkə kiçildilmiş kadra baxır və **adi filtrlərin qiymətlərini** təxmin edir: parlaqlıq, kontrast, istilik və s. **[X]** [arXiv 2207.01322](https://arxiv.org/abs/2207.01322v2) Bunun üç üstünlüyü var:

- istifadəçi nəticəni slayderlə düzəldə bilir;
- şəbəkə kiçik şəkildə işləyir, 4K-da ayrıntı itmir;
- müəlliflər 1080p-də 56 kadr/saniyə bildirir (biz ölçməmişik).

Qurmaq üçün model, [ONNX Runtime](https://learn.microsoft.com/en-us/windows/ai/directml/dml-get-started) və OFX SDK yüklənməlidir. DCTL və Fuse neyron şəbəkə işlətmir. Modelin lisenziyasını təsdiqləyə bilmədik, bu, ilk yoxlanmalı şeydir.

**Açıq kodlu nümunələr [X]:** [AI-Depth-Pro](https://github.com/AlhasDev/AI-Depth-Pro) (MIT), [DavinciMask](https://github.com/HyperLinked53/DavinciMask), [rife-ofx](https://github.com/gyom03/rife-ofx), [CorridorKey-Runtime](https://github.com/alexandremendoncaalvaro/CorridorKey-Runtime). **Model lisenziyasına diqqət:** [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)-nin yalnız Small variantı Apache-2.0-dır, böyükləri kommersiya üçün bağlıdır (CC-BY-NC).

---

## 8. Öz plugininiz üçün

Kodu davam etdirmək istəyən üçün işlək yol:

1. **Etalonu tapın.** Patent cədvəli, Maksvell tənliyi, ölçülmüş əyri. Etalon yoxdursa, bunu açıq yazın (**[S]**).
2. **Etalonu ayrıca, yavaş kodla hesablayın** (`lens_lab`, `air_lab`). O, kernelə girmir, yalnız düzgün cavabı verir.
3. **Kernelin ödəyə biləcəyi qısa düsturu ona uyğunlaşdırın** və səhvi rəqəmlə yazın.
4. **Köhnə görünüşü saxlayın.** Yeni fizika ayrıca rejimdir, əvvəlki layihələr dəyişmir.
5. **Test yazın, sonra şəklə baxın.** İkisi bir-birini əvəz etmir: TİKİŞ-dəki tək piksel xətasını göz, ZOLAQ-dakı breathing səhvini rəqəm tapdı.

| Fayl | Nə üçündür |
|---|---|
| `src/*.template.dctl` | Hər pluginin fizikası |
| `src/build*.py` | Presetlər və yığma |
| `src/ui_extras.py` | Panel, kömək mətnləri, düymələr |
| `src/dctl_expand.py` | Resolve üçün imzanın yoxlanması |
| `src/harness.py` | Resolve-suz GPU mühiti |
| `src/test_*.py` | Ölçmələr |
| `src/lens_lab/` | Lens şüa hesabı, örtük, uyğunlaşdırma |
| `src/air_lab/` | Mie, Monte Karlo, uyğunlaşdırma |
| `src/engine/` | DUMAN 3 və ZOLAQ 3-ün ortaq mühərriki: dərinlik kernelləri, Fuse yığan, test səhnələri, ortaq testlər |
| `src/duman3/`, `src/zolaq3/` | Hər pluginin öz kernelləri, paneli və testləri |

**DCTL tələləri, vaxtımızı alanlar:**

- `transform` imzasında makro olmaz.
- Alfa kanalı üçün `DEFINE_DCTL_ALPHA_MODE_STRAIGHT` və dörd teksturalı imza lazımdır.
- `_powf`-u başqa düsturla əvəz etmək şəkli dəyişir, sürət üçün buna dəyməz.
- Fusion sətirləri aşağıdan yuxarı sayır, DCTL yuxarıdan aşağı.
- Bir növ UI elementindən 64-dən çox qoymayın: həddin bu olduğunu düşünürük, rəsmi təsdiqini oxumamışıq.

---

## Nəyi bilmirik

- Pluginlər **Resolve-un içində** hələ sistemli yoxlanmayıb: ölçmələrin hamısı ondan kənardadır.
- ZOLAQ-ın Traced Lens rejimi iki patent lensindən çıxıb, biri proyeksiya obyektividir. Konkret marka (Cooke, Panavision) ölçülməyib. Original rejimin əmsalları isə bədii seçimdir.
- ZOLAQ 3-də fokusun dəqiqliyi dərinlik xəritəsindən asılıdır, metrlər isə istifadəçinin verdiyi ən yaxın və ən uzaq məsafədən çıxır. Xəttin, ghost-ların və parıltının gücü seçimdir.
- ZOLAQ bütün kadrı bir əmsalla dartır. Real lensdə üz və arxa plan fərqli enlənir, bunun üçün hər qatı ayrıca dartmaq lazımdır.
- Silindr ghost-larının real lensdə streak üzərində düzülməsi yalnız hesablamadır.
- DUMAN-ın Original rejimi tək səpələnməni hesablayır. Real Droplets rejimi təkrar səpələnməni üç oktava ilə verir, tipik səhvi 1.2–1.4 dəfədir. Damcılar təmiz su sayılır: toz və his başqa cür səpir.
- DUMAN 3-də sıxlıq metrlə deyil, tüstünün forması və parıltının gücü isə seçimdir. AI dərinlikli effektin Resolve-un içində düzgün qoşulması yoxlanmayıb.
- TİKİŞ-də yayılmanın forması və qrenin tona görə dəyişməsi seçimdir, konkret kameradan ölçülməyib.
- Dərinlik xəritəsi olmayanda səhnənin məsafəsi təxmin edilir. Tünd obyekt yaxın sayılır və bu, bəzən səhvdir.
- Animal Logic-in anamorfik flare işini ([PDF](https://animallogic.com/wp-content/uploads/2023/06/Physical-Based-Lens-Flare-Rendering.pdf)) fayl böyük olduğu üçün oxuya bilmədik. Hullin və başqalarının [lens flare işi](https://resources.mpi-inf.mpg.de/lensflareRendering/pdf/flare.pdf) də yalnız xülasədən tanışdır. Növbəti addım bu ikisini oxumaqdır.
- Ölçmələr Resolve-dan kənarda, NVIDIA RTX 3050-də aparılıb. AMD, Intel və Mac yoxlanmayıb.

## Ölçmələri təkrarlamaq

Resolve və Python 3 quraşdırılmış Windows kompüterində:

```
python src/test_filter.py physics
python src/test_zolaq.py lens
python src/test_zolaq.py extras
python src/test_zolaq.py traced
python src/test_duman.py physics
python src/test_duman.py real
python src/duman3/test_duman3.py physics spaces scene motion
python src/duman3/test_duman3.py timing
python src/zolaq3/test_zolaq3.py physics spaces scene motion
python src/zolaq3/test_zolaq3.py timing
python src/test_tikis.py join
python src/test_tikis.py light
python src/test_tikis.py grain
python src/test_sinma.py ends neutral
python src/test_regress.py KÖHNƏ_QOVLUQ YENİ_QOVLUQ 0
```

Etalon hesablar (yalnız Python, numpy və Pillow, Resolve lazım deyil):

```
python src/lens_lab/optics.py      patent lensləri, fokus məsafələri
python src/lens_lab/distort.py     distorsiya düsturunun uyğunlaşdırılması
python src/lens_lab/breathe.py     breathing və mumps
python src/lens_lab/coat.py        örtüyün rəngi
python src/air_lab/multiple.py src/air_lab/knots.json 1.2,12 mc.json     Monte Karlo
python src/air_lab/octaves.py src/air_lab/knots.json mc.json             oktavalar
```

## Mənbələr

**Oxunub**

- [ASC: Practical Optics 3, Introduction to Anamorphic](https://theasc.com/blog/the-film-book/practical-optics-3-introduction-to-anamorphic)
- [RED: Anamorphic Lenses](https://www.red.com/red-101/anamorphic-lenses)
- [No Film School: Why Do Anamorphic Bokeh Balls Look Like That?](https://nofilmschool.com/anamorphic-bokeh-balls)
- [Fstoppers: Why Anamorphic Lenses Feel More "Cinematic"](https://fstoppers.com/gear/why-anamorphic-lenses-feel-more-cinematic-900538)
- [Wikipedia: Anamorphic format](https://en.wikipedia.org/wiki/Anamorphic_format)
- [NVIDIA GPU Gems 3, fəsil 13](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process) (düsturların bir hissəsi şəkil olduğu üçün oxunmayıb)

- [US 2014/0300973 A1: müasir anamorfik lens](https://patents.google.com/patent/US20140300973A1/en), cədvəl 1
- [US 6310731 B1: silindrləri öndə olan lens](https://patents.google.com/patent/US6310731B1/en), nümunə 1
- Greyscale Labs, Nano X: [səhifə](https://greyscalelabs.com/nano), [təlimat](https://download.greyscalelabs.com/nano/Nano%20-%20Reference%20Guide.pdf), [buraxılış qeydləri](https://greyscalelabs.com/nano-release-notes)
- [Jendersie və d'Eon: An Approximate Mie Scattering Function for Fog and Cloud Rendering, 2023](https://research.nvidia.com/labs/rtr/approximate-mie/publications/approximate-mie.pdf)

**Yalnız axtarış xülasəsi**

- [Harmonizer, ECCV 2022](https://arxiv.org/abs/2207.01322v2)
- [Nuke: LightWrap](https://learn.foundry.com/NUKE/content/reference_guide/draw_nodes/lightwrap.html), [Silhouette: Light Wrap](https://borisfx.com/documentation/silhouette-2027.0/Silhouette-2027/Nodes-Light%20Wrap.html)
- [Mixing Light: Resolve/Fusion-da light wrap](https://mixinglight.com/color-grading-tutorials/advanced-chroma-keying-light-wrap-edges-davinci-resolve-fusion/), [fonun öz qreni ilə regrain](https://mixinglight.com/color-grading-tutorials/regraining-comps-resolve-ultra-noise-reduction-tool)
- [Stanford: lens parıltısının ölçülməsi](https://formaurbis.stanford.edu/papers/glare_removal/glare_removal.pdf)
- [VFX Voice: Invisible Effects](https://vfxvoice.com/invisible-effects-the-essential-craft-of-how-not-to-draw-attention/), [Foundry: Art of Invisible VFX](https://foundry.com/insights/film-tv/art-of-invisible-vfx), [Vitrina](https://vitrina.ai/blog/advanced-compositing-techniques-seamless-vfx-integration/), [Rebelway](https://www.rebelway.net/compositing-vfx-nuke)
- [DaVinci Resolve 21: RedShark](https://www.redsharknews.com/davinci-resolve-21-nab-2026-photo-page-ai-tools), [Newsshooter](https://www.newsshooter.com/2026/06/02/davinci-resolve-21-final-release/), [CG Channel](https://www.cgchannel.com/2026/06/blackmagic-design-releases-davinci-resolve-21-0/), [Larry Jordan](https://larryjordan.com/articles/two-killer-new-features-in-davinci-resolve-21-studio-ai-depth-map-and-ai-cinefocus/)
- Titrəmə: [BurstDeflicker](https://arxiv.org/html/2510.09996v1), [Flicker Free 3.0](https://provideocoalition.com/digital-anarchy-launches-flicker-free-3-0)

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
