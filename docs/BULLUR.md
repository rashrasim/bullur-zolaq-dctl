# BÜLLUR: DaVinci Resolve Studio üçün optik şüşə simulyasiyası

Kameranın qarşısına qoyulan şüşəni (diopter, prizma, kaleydoskop, kristal kürə) GPU-da raytracing ilə simulyasiya edən orijinal DCTL plugin.

## Quraşdırma

1. `install.bat` faylını iki dəfə klikləyin.
2. DaVinci Resolve-u yenidən açın.
3. **Color** səhifəsi → **Effects** → **ResolveFX Color → DCTL** effektini node-un üzərinə atın.
4. **DCTL List** siyahısından `Bullur` qovluğundakı presetlərdən birini seçin.
5. **Input Gamma**-nı node-a gələn görüntüyə uyğun seçin (Rec709, DaVinci Intermediate, S-Log3, LogC və s.).

LUT menyusundan deyil, məhz **DCTL effekti** kimi əlavə edin. Əks halda slider-lər görünmür və animasiya işləmir.

## Presetlər

| Fayl | Effekt |
|---|---|
| 00 Glass | Dəyirmi diopter, başlanğıc nöqtəsi |
| 01 Split Diopter | Kadrın yarısında böyüdücü şüşə |
| 02 Halo Cone | Mərkəzi deşik konus, halqavari əks |
| 03 Kaleido | 6 üzlü kaleydoskop, təkrarlanan obyekt |
| 04 Linear Ghost | Yan-yana təkrarlar |
| 05 Prism Bar | Üçbucaq prizma, rəng ayrılması |
| 06 Crystal Ball | Kristal kürə, tərs səhnə |
| 07 Streak Ring | Radial uzanan halqa |
| 08 Ribbed Pane | Yivli şüşə |
| 09 Liquid Dream | Dalğalı, yumşaq şüşə |
| 10 Anamorphic Streak | Üfüqi sıxılma və uzanma |
| 11 Brilliant | Brilyant kəsimli almaz, rəngli parıltı |
| 12 Crystal Rod | Altıüzlü kristal çubuq, daxili əkslər |
| 13 Glass Cube | Şüşə kub |
| 14 Glass Tube | İçi boş şüşə boru |
| 15 Rain Window | Axan yağış damlaları olan pəncərə |
| 16 Cracked Glass | Çatlamış şüşə, parçalanmış kadr |
| 17 Hammered Glass | Döymə naxışlı şüşə |
| 18 Fresnel Lens | Konsentrik halqalar |
| 19 Iridescent | İnterferensiya örtüklü çoxüzlü şüşə |
| 20 Dream Mist | Yumşaq halqa və mist parıltısı |
| 21 Prism Row | Dörd prizma yan-yana |
| 22 Crystal Ring | Altı kristal kürə halqa şəklində |
| 23 Floating Shards | Havada səpələnmiş şüşə parçaları |
| 24 Double Diopter | İki diopter yan-yana |

Hər presetdə bütün parametrlər açıqdır və dəyişdirilə bilər.

## Əsas parametrlər

| Parametr | Nə edir |
|---|---|
| Glass Shape, Size, Thickness, Curvature | Şüşənin forması. Mənfi Curvature lens formalarını çökük edir |
| Facet Count, Facet Core, Center Hole | Üzlərin sayı, mərkəzi düz sahə, ortadakı deşik |
| Position, Glass Distance, Tilt, Roll | Şüşənin 3D mövqeyi |
| Glass Count, Array Layout | 1-dən 6-ya qədər şüşə: xətt, halqa və ya dağınıq düzülüş |
| Array Spacing, Array Angle, Roll Step | Nüsxələr arası məsafə, xəttin istiqaməti, hər nüsxənin əlavə fırlanması |
| Array Depth, Array Randomness | Nüsxələri dərinlik üzrə düzür, mövqe və bucağa təsadüfi fərq verir |
| Glass Material | Real materiallar: BK7, SF11, kvars, akril, su, sapfir, almaz. Custom IOR seçilməyibsə, Strength IOR işləmir |
| Strength IOR | Sınma gücü (adi şüşə 1.5, almaz 2.4) |
| Chromatic Aberration | Rənglərin ayrılması. Real materialda 0.1 fiziki miqdardır, artığı bədii gücləndirmədir |
| F Stop | Kiçik rəqəm yumşaq, böyük rəqəm kəskin kənar |
| Aperture Blades, Anamorphic Bokeh | Diafraqma ləçəklərinin sayı (0-2 dairəvi), oval bokeh |
| Focus Shift | 0: fokus səhnədə, 1: fokus şüşədə |
| Frost, Smudges | Buzlu şüşə, səthdə ləkələr |
| Surface Pattern | Yivli, dalğalı, yağış damlası, çat, döymə, Fresnel halqaları. Pattern Motion onları hərəkət etdirir |
| Iridescent Coating, Coating Thickness nm | Nazik təbəqə interferensiyası. Qalınlıq rəngi dəyişir |
| Internal Ghosts | Şüşənin içində əks olunan ikinci görüntü. 1.0 fiziki miqdardır |
| Highlight Boost, Highlight Threshold | Şüşədən keçən parlaq nöqtələri gücləndirir |
| Beyond Frame | Şüşə kadrdan kənara baxanda: güzgü, təkrar, uzatma, qara |
| Reflection Source, Light ... | Səthdəki əkslər və virtual işıq |
| Animation | Əl titrəməsi, fırlanma, yellənmə, sürüşmə, çevrilmə |
| Motion Blur | Yalnız Animation işləyəndə. 0.5 = 180 dərəcə obtürator |
| Mist Diffusion, Mist Radius | Bütün kadra yumşaq parıltı (mist filtri) |
| View | Placement Guide yerləşdirmə üçün, Glass Mask şüşənin maskası |

## Sürət (RTX 3050, 1920x1080, bir kadr)

Resolve-dan kənarda, eyni GPU-da ölçülüb. 4K təxminən 4 dəfə yavaşdır.

| Preset | Draft | Standard | Final Render |
|---|---|---|---|
| 00 Glass | 7 ms | 17 ms | 0.12 s |
| F01 Fluted Glass | 21 ms | 18 ms | 0.08 s |
| 05 Prism Bar | 15 ms | 36 ms | 0.21 s |
| 01 Split Diopter | 22 ms | 57 ms | 0.42 s |
| 21 Prism Row | 56 ms | 135 ms | 0.92 s |
| 23 Floating Shards | 80 ms | 195 ms | 1.7 s |
| 11 Brilliant | 102 ms | 246 ms | 1.8 s |
| 09 Liquid Dream | 112 ms | 279 ms | 1.3 s |
| 17 Hammered Glass | 123 ms | 306 ms | 1.9 s |

Dekabr 2026-da kod şəkli dəyişmədən təxminən 1.3 dəfə sürətləndirilib. Necə: [ARASDIRMA.md](ARASDIRMA.md#6-sürət-şəkli-dəyişmədən).

İşləyərkən Draft və ya Standard, renderdən əvvəl **Final Render** seçin.

## Məhdudiyyətlər

- DCTL Studio versiyası tələb edir.
- DCTL viewer-də siçanla sürükləməyə imkan vermir. Yerləşdirmə slider-lərlədir.
- Xüsusi 3D model, HDRI və ya telefon hərəkəti idxalı yoxdur.
- Çat, damla, döymə və yiv səthin əyilməsi ilə hesablanır, ayrıca 3D həndəsə deyil.
- Keyframe ilə verilən hərəkətdə Motion Blur işləmir.
- Yalnız NVIDIA CUDA ilə yoxlanılıb. AMD və Mac-da sınaqdan keçməyib.

## Dəyişiklik etmək

Kod `src/bullur.template.dctl`, preset dəyərləri `src/build.py` içindədir. `python src/build.py` faylları yenidən yaradır, `python src/test_bullur.py` yoxlayır.

## Lens Filter rejimi (v3)

**Glass Type** iki rejimdən ibarətdir:
- **Lens Filter:** nazik şüşə lensin düz qarşısında tutulur. Diafraqmanın hər nöqtəsi filtrin başqa yerindən baxır, ona görə şüşənin kənarları kadrda görünmür. Şəkil dartılır, təkrarlanır və yumşaq qarışır.
- **Glass Object:** şüşə səhnədə 3D obyekt kimi durur. Köhnə 25 preset bu rejimdədir və dəyişməyib.

Filtr formaları (Filter Shape): Fluted Glass, Multi Image Strips, Honeycomb, Faceted Dome, Gem Facets, Radial Facets, Cone Halo, Spherical Ring, Ripple Rings, Ghost Ring, Stretch Bar, Half Ghost, Split Diopter, Water Beads, Melted Glass, Vaseline Edges.

| Parametr | Lens Filter rejimində |
|---|---|
| Filter Strength | sındırma gücü |
| Pattern Density | yiv, zolaq, üz və ya damla sayı |
| Irregularity | əl işi şüşə kimi təsadüfi fərq |
| Center Hole | ortada təmiz sahə |
| Glass Distance | filtrin lensdən məsafəsi: yaxın olduqca kənarlar daha yumşaq |
| F Stop, Focus Shift | açıq diafraqma daha yumşaq; Focus Shift 1 fokusu filtrin üzərinə gətirir |
| Center, Tilt, Roll | naxışın mərkəzi, filtrin əyilməsi, fırlanması |
| Pattern Motion | halqalar yayılır, damlalar axır, şüşə axır |

Material, Chromatic Aberration, Internal Ghosts, Highlight Boost, Frost, Reflections, Beyond Frame, Animation və Motion File hər iki rejimdə işləyir.

Presetlər: `Bullur F01` ... `Bullur F16`. Fuse-un Look siyahısında ilk onlar gəlir, yeni node Fluted Glass ilə açılır.
