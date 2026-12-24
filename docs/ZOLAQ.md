# ZOLAQ 3: məsafəni bilən anamorfik lens

Kadrı real lenslə çəkilmiş kimi göstərir. Fokus məsafəsini, diafraqmanı və lensin millimetrini siz verirsiniz, bulanıqlığın ölçüsünü isə düstur hesablayır. Fokusda olan adam kəskin qalır, arxa plan oval bokeh-ə çevrilir, hər lampadan nazik bir xətt keçir.

![ZOLAQ 3 görünüşləri](images/zolaq3.jpg)

Solda orijinal test səhnələri, sağda görünüşlər. Səhnələr kompüterdə qurulub, real çəkiliş deyil.

## Tez başlanğıc

Fuse Resolve-un **Edit** və **Fusion** səhifələrində işləyir.

1. **Edit:** Effects → Fusion Effects → **ZOLAQ 3** effektini klipə atın. **Fusion:** Shift+Space → `ZOLAQ 3`.
2. **Look** siyahısından görünüş seçib **Load Look** basın.
3. **Output → Colour Space** klipin rəng fəzası ilə eyni olmalıdır. Səhv seçilsə, qalan hər şey səhv görünəcək.
4. Dərinliyi verin (aşağıda).
5. **Focus → Focus Point** xaçını kəskin qalmalı olan yerə qoyun. Edit səhifəsində xaçları görmək üçün viewer-in aşağı sol küncündəki menyudan **Fusion Overlay** seçin.
6. **Lens → T-Stop** ilə fonu yumşaldın: T1.4 çox, T8 az.

## Dərinlik: üç yol

| Yol | Nə vaxt | Necə |
|---|---|---|
| **Adamı əl ilə göstərmək** | Bir adam qabaqda | **ZOLAQ 3** effekti, **Depth** səhifəsi: **Subject** xaçını adamın başına qoyun, **Head Size** ilə başın hündürlüyünü verin. Adamın məsafəsi başın ölçüsündən hesablanır |
| **AI dərinlik** | Çox adam, otaq, fokusun bir adamdan digərinə keçməsi | **ZOLAQ 3 AI Depth** effekti. İçində Resolve Studio-nun Depth Map node-u var |
| **Öz xəritəniz** | Fusion səhifəsində | Dərinlik xəritəsini **Depth** girişinə qoşun və ya alfa kanalında verin |

**AI variantından əvvəl layihəni yadda saxlayın.** Depth Map yavaşdır və 8 GB kartda böyük kadrda Resolve-u bağlaya bilər.

Xəritə ilə işləyəndə **Nearest Thing** və **Farthest Thing** səhnənin ən yaxın və ən uzaq yerini metrlə bildirir: otaq üçün 1.5 və 6, küçə üçün 2 və 60.

**Output → View → Focus** nəyin fokusda olduğunu göstərir: yaşıl kəskindir, narıncı arxada, mavi qabaqda bulanır.

## Fokusun keçməsi

1. **Focus Point** xaçını birinci adama, **Second Point** xaçını ikinciyə qoyun.
2. **Focus Pull** sürgüsünü 0-dan 1-ə animasiya edin.

Bunun üçün AI dərinlik və ya öz xəritəniz lazımdır. Xaçlara tracker qoşmaq olar.

## Çəkilişdə artıq bulanıq olan işıqlar

Gecə şəhər kadrında arxadakı işıqlar adətən yumru dairələrdir. **Bokeh → Oval Existing Lights** onları tapıb ovala çevirir. Yalnız həqiqi dairələr uzanır: pəncərə, üz və yaş asfalt olduğu kimi qalır. Hazır görünüş: **Oval City Lights**.

Dərinlik xəritəsi olmayanda adamın lap yanındakı işıqlar dairəvi qala bilər.

## Görünüşlər

| Görünüş | Nə üçün |
|---|---|
| Classic 2x | Balanslı başlanğıc nöqtəsi |
| Clean Modern 1.8x | Təmiz, müasir lens |
| Night Street | Gecə küçə, uzun xətlər |
| Portrait T1.3 | Üz kəskin, fon tam bulanıq |
| Oval City Lights | Çəkilişdəki dairəvi işıqlar oval olur |
| Vintage Blue / Vintage Amber | Köhnə şüşə: yumşaq künclər, parıltı, mavi və ya isti xətt |
| Traced Lens | Patentdən hesablanmış lens: xətt parçalardan ibarətdir, sensorun əksi ikinci xətt verir |
| Uncoated Glass | Örtüksüz şüşə: lampanın öz rəngində xətt, çoxlu ghost |
| Against the Light | Kadra əl ilə qoyulmuş lampa |
| Wide and Bent | Geniş bucaq, əyilmiş xətlər |
| Rainbow Lines | Üç paralel xətt, göy qurşağı quyruğu |
| Rear Zoom | Arxa silindr: bokeh dairəvi qalır |
| Barely There | Güclə görünən anamorfik xarakter |

Görünüş yükləyəndə fokus, lensin millimetri, dərinlik və çıxış ayarlarınız dəyişmir.

## Səhifələr

- **Lens:** millimetr, T-stop, sıxılma, kadrın əyilməsi, breathing, mumps, künclərin yumşaqlığı.
- **Focus:** nöqtə və ya metrlə fokus, fokusun keçməsi, bulanıqlığın gücü.
- **Bokeh:** ovalların forması: gözə bənzər kəsilmə, parlaq haşiyə, halqalar, diafraqma ləçəkləri.
- **Streak:** hansı işıqların xətt verdiyi, xəttin uzunluğu, nazikliyi, rəngi. **View → Lamps** tapılan lampaları göstərir. Köynək və ya göy lampa sayılırsa, **Largest Lamp** azaldın və ya **Ignore Near Lights** artırın.
- **Flare:** ghost, parıltı, qaranlıqları açan səpələnmiş işıq və əl ilə qoyulan lampa.
- **Depth:** məsafələr, kənarların dəqiqliyi, titrəyən xəritəni sakitləşdirmək.
- **Output:** rəng fəzası, mərhələləri göstərən görünüşlər, kinokadr maskası, keyfiyyət.

## Sürət

RTX 3050, bir kadr, dərinlik xəritəsi verilib. Resolve-dan kənarda ölçülüb, AI Depth Map-in öz vaxtı daxil deyil.

| Kadr | Draft | Standard | Final |
|---|---|---|---|
| 1920×1080 | 20–22 ms | 38–40 ms | 101–108 ms |
| 3840×2160 | 42–43 ms | 61–63 ms | 145–156 ms |

Xəritə olmayanda Final-a təxminən 20 ms əlavə olunur. **Quality → Auto** işləyərkən Standard, renderdə Final seçir.

## Nə etmir

- **Çəkilişdə artıq bulanıq olan yeri kəskinləşdirmir.** Fokusu yalnız kəskin görünən yerə qoymaq olar.
- **Əl ilə göstəriləndə yalnız bir adamı ayırır**, onu baş və çiyin forması kimi qəbul edir. Profildən və ya əl uzadanda AI dərinlik daha dəqiqdir.
- **Üst-üstə düşən dairəvi işıqların** kənarı bir az qeyri-düzgün ola bilər.
- **Color səhifəsində işləmir.** Orada köhnə ZOLAQ-ın DCTL presetləri var: [ZOLAQ_DCTL.md](ZOLAQ_DCTL.md).
- **Resolve-un içində hələ yoxlanmayıb.** Testlər Fuse-un öz kodunu Resolve-dan kənarda, NVIDIA kartda işlədir. AMD, Intel və Mac yoxlanmayıb.

## Köhnə ZOLAQ

Əvvəlki **ZOLAQ Anamorphic** effekti və 21 Color preseti dəyişməyib, köhnə layihələr açılır: [ZOLAQ_DCTL.md](ZOLAQ_DCTL.md).

Mühərrik necə qurulub və necə ölçülüb: [ARASDIRMA.md](ARASDIRMA.md#zolaq-3-məsafəni-bilən-lens).
