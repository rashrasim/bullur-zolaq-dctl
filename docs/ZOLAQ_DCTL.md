# ZOLAQ: anamorfik lens simulyasiyası

> Edit və Fusion səhifəsində işləyirsinizsə, yeni [ZOLAQ 3](ZOLAQ.md) daha uyğundur: məsafəni bilir, çəkilişdəki dairəvi işıqları oval edir və daha sürətlidir. Bu səhifə Color səhifəsinin DCTL presetləri və əvvəlki **ZOLAQ Anamorphic** effekti haqqındadır.

Anamorfik lensin optikasını modelləşdirən orijinal DCTL plugin. İki model var: **Original** (presetlər 00–15) ümumi lens xarakterləridir, **Traced Lens** (16–20) iki patent lensinin şüa-şüa hesabından çıxıb. Heç biri konkret markanın ölçülmüş profili deyil.

![Presetlər](images/zolaq.png)

Sol yuxarıda orijinal kadr, sonra soldan sağa 00-dan 15-ə qədər presetlər.

## Traced Lens: hesablanmış lens

![Traced Lens presetləri](images/zolaq2.jpg)

Sol yuxarıda orijinal kadr, sonra 16-dan 20-yə qədər presetlər.

**Lens Model → Traced Lens** seçiləndə nə dəyişir:

- **Streak** bir xətt deyil, altı parçadır. Lampa sağa gedəndə bəzi parçalar sola gedir.
- **Sensor Reflection:** kadrın əks hündürlüyündə ikinci, zəif xətt.
- **Coating → Real Coating Layer** və **Coating nm:** streak-in rəngini örtük verir. 450–500 nm narıncı-qırmızı, 550 nm bənövşəyi, 600 və yuxarısı mavi.
- **Breathing:** fokus yaxınlaşanda en hündürlükdən çox dəyişir. Original rejimdə tərsinədir.
- **Mumps:** 1 m-də üz 13% enlənir.
- **Ghost və künc yumşaqlığı** enlidir. Fokusdan kənar bokeh isə hündür qalır.
- **Barrel X / Y:** klassik lens üçün 0.27 / 0.17, müasir üçün 0.36 / 0.30.

Köhnə 16 preset bu yenilikdən dəyişməyib, bit-bit eynidir.

## Original model necə qurulub

| Real lensdə | Pluginda |
|---|---|
| Üfüqi fokus məsafəsi şaqulidən sıxılma əmsalı qədər qısadır | Bokeh eni hündürlüyündən Squeeze Ratio dəfə kiçikdir |
| Silindrlər öndədirsə, giriş göz bəbəyi ovaldır; arxadadırsa, dairəvidir | Cylinder Position |
| İki ox fərqli məsafədə fokuslanır | Astigmatism yalnız bokeh-in enini dəyişir |
| Yaxın fokusda sıxılma azalır, mərkəzdə üz enlənir | Mumps, Focus Distance m ilə birlikdə |
| Fokus çəkiləndə şaquli ox daha çox "nəfəs alır" | Breathing: şaquli dəyişmə üfüqidən squeeze² dəfə böyükdür |
| Silindr sensora nisbətən əyilibsə, kadr sürüşür | Cylinder Misalignment |
| Parlaq işıq silindrdən üfüqi yayılır, rəngini örtük verir | Streak, Coating |
| Linzalararası əkslər mərkəzə görə güzgülənir | Oval Ghosts |
| İki silindr arasındakı əks yalnız üfüqi güzgülənir, işığın sətrində qalır | Cylinder Ghosts |
| Bir işıq bir neçə paralel xətt verə bilir | Streak Lines, Line Spacing |
| Streak-in özəyi ağdır, quyruğu örtüyün rəngindədir və ya rənglərə ayrılır | White Core, Streak Rainbow |
| Fokus səthi düz deyil, əyridir | Field Curvature |
| Bokeh-in haşiyəsi rənglənir, içində incə halqalar olur | Bokeh Edge Color, Bokeh Texture |
| Kadrdan kənardakı lampa da flare verir | Extra Lamp, Lamp X, Lamp Y |

## Presetlər

| Fayl | Xarakter |
|---|---|
| 00 Anamorphic 2x | Balanslı başlanğıc nöqtəsi |
| 01 Clean 1.5x | Təmiz, müasir |
| 02 Vintage Blue | Yumşaq kənarlar, mavi streak |
| 03 Vintage Amber | İsti streak və parıltı |
| 04 Night Streak | Gecə işıqları üçün uzun streak |
| 05 Wide Barrel | Geniş bucaq, silindrik perspektiv |
| 06 Oval Bokeh Portrait | Üz kəskin, fon oval bokeh |
| 07 Full Defocus | Bütün kadr fokusdan kənar |
| 08 Close Focus Mumps | Yaxın plan, güclü mumps |
| 09 Rear Zoom | Arxa silindr, dairəvi bokeh |
| 10 Depth From Alpha | Dərinliyi alfa kanalından oxuyur |
| 11 Rainbow Streak | Rənglərə ayrılan üç xətt, ağ özək |
| 12 Headlight Lines | Maşın faraları üçün yeddi nazik xətt |
| 13 Off Frame Lamp | Kadrdan kənar lampanın streak və ghost-ları |
| 14 Curved Field | Əyri fokus sahəsi, kənarda güclü ovallar |
| 15 Textured Ovals | Halqalı və rəngli haşiyəli oval bokeh |
| 16 Traced Night | Gecə işıqları, klassik lens, mavi parçalı streak |
| 17 Traced Close Up | Yaxın plan: mumps və breathing hesablanmış lensdəki kimi |
| 18 Traced Clean Modern | Təmiz müasir lens, demək olar ki, mumps-sız |
| 19 Traced Against Light | Kadrdakı lampa, iki xətt, enli ghost-lar |
| 20 Traced Uncoated | Örtüksüz şüşə: güclü, lampanın öz rəngində streak |

## Vacib parametrlər

- **Input Gamma**: node-a gələn görüntüyə uyğun seçin, əks halda parlaq nöqtələr yanlış işlənir.
- **Squeeze Ratio**: 1.33, 1.5, 1.8, 2.0 real lenslərdə ən çox rast gəlinən dəyərlərdir.
- **Focus Distance m**: Mumps və Breathing ona bağlıdır. Fokus çəkilişini təqlid etmək üçün ona keyframe qoyun.
- **Defocus Area**: Outside Focus Oval seçin, Focus X/Y və Focus Size ilə kəskin sahəni yerləşdirin. View → Focus Map onu göstərir.
- **Flare Threshold**: streak çoxdursa artırın, yoxdursa azaldın. View → Flare Only yalnız flare-i göstərir.
- **Frame Mask**: 2.39, 2.55, 2.66 və digər nisbətlər üçün qara zolaqlar.

## Sürət (RTX 3050, 1920x1080, bir kadr)

| Draft | Standard | Final Render |
|---|---|---|
| 25-50 ms | 60-100 ms | 0.24-0.41 s |

Ən yavaş preset 12 Headlight Lines-dır: Standard 162 ms, Final 0.51 s. 2160×3840-da Standard 260-710 ms. Dekabr 2026-da kod şəkli dəyişmədən 1.9-3 dəfə sürətləndirilib.

Resolve-dan kənarda ölçülüb. Resolve GPU-nu eyni vaxtda istifadə edəndə daha yavaş ola bilər.

## Məhdudiyyətlər

- Adi kadrda dərinlik məlumatı yoxdur. Ona görə fon bulanıqlığı kadr üzrə, oval sahə ilə və ya alfa kanalı ilə verilir, obyekti özü tanımır.
- Çəkilişdə artıq dairəvi alınmış bokeh tam oval olmur, yalnız əlavə bulanıqlıq ovaldır.
- Depth From Alpha Resolve 19.1 və yeni versiya tələb edir, alfa kanalında dərinlik xəritəsi olmalıdır.
- Görüntünün desqueeze edilmiş (normal nisbətli) olduğu qəbul edilir.
- Yalnız NVIDIA CUDA ilə yoxlanılıb.

## Araşdırma mənbələri

- [Jon Maxwell, Film and Digital Times 61: anamorfik sahə dərinliyi](https://cookeoptics.com/wp-content/uploads/2021/11/61FDTimes2.0-300m-june2014-pg24.pdf)
- [Anamorphic format, Wikipedia: mumps, flare, silindrik perspektiv](https://en.wikipedia.org/wiki/Anamorphic_format)
- [ASC Shot Craft: The Entrance Pupil of the Lens](https://theasc.com/articles/shot-craft-the-entrance-pupil-of-the-lens)
- [Panavision: Disproportionate Breathing](https://www.panavision.com/highlights/highlights-detail/the-five-pillars-of-anamorphic-disproportionate-breathing)

Modelin izahı, düsturlar və ölçmələr: [ARASDIRMA.md](ARASDIRMA.md).

Original rejimdə effektlərin gücü (məsələn, mumps və breathing əmsalları) bədii seçimdir. Traced Lens-də həndəsə patent lensindən hesablanıb, streak-in ümumi parlaqlığı isə yenə seçimdir. Müqayisə: [ZOLAQ_PLAN.md](ZOLAQ_PLAN.md).
