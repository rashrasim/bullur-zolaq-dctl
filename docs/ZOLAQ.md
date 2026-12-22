# ZOLAQ: anamorfik lens simulyasiyası

Anamorfik lensin optikasını modelləşdirən orijinal DCTL plugin. Presetlər ümumi lens xarakterləridir, konkret marka və ya modelin ölçülmüş profili deyil.

![Presetlər](images/zolaq.png)

Sol yuxarıda orijinal kadr, sonra soldan sağa 00-dan 15-ə qədər presetlər.

## Lens necə modelləşdirilib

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
| 55-100 ms | 130-180 ms | 0.55-0.65 s |

Çoxxətli streak (11, 12, 13 presetləri) daha yavaşdır: Standard 270-520 ms, Final 0.9-1.5 s.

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

Effektlərin gücü (məsələn, mumps və breathing əmsalları) bədii seçimdir, konkret lensdən ölçülməyib.
