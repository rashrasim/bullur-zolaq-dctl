# Fuse versiyaları: tam idarəetmə paneli

> **DUMAN 3** və **ZOLAQ 3** ayrıca pluginlərdir və yalnız Fuse kimi var: [DUMAN.md](DUMAN.md), [ZOLAQ.md](ZOLAQ.md). Bu səhifədə "DUMAN" və "ZOLAQ" əvvəlki versiyalardır ([DUMAN_DCTL.md](DUMAN_DCTL.md), [ZOLAQ_DCTL.md](ZOLAQ_DCTL.md)).

BÜLLUR, ZOLAQ, DUMAN, SINMA və TİKİŞ Fusion **Fuse** kimi də gəlir. İkisinin təlimatı ayrıcadır: [SINMA.md](SINMA.md) keçiddir, [TIKIS.md](TIKIS.md) isə iki şəkli birləşdirir. Optik kod DCTL versiyası ilə eynidir, nəticə də piksel-piksel eynidir. Fərq idarəetmədədir.

| | DCTL | Fuse |
|---|---|---|
| Harada işləyir | Color səhifəsi | Fusion səhifəsi və Edit səhifəsi |
| Panel | Uzun slider siyahısı | Tablar, açılıb-yığılan bölmələr |
| Şüşəni / fokusu yerləşdirmək | Rəqəmlə | Viewer-də siçanla sürükləyərək |
| Presetlər | Hər biri ayrıca fayl | Açılan siyahı və **Load Look** düyməsi |
| Animasiya | Hazır animasiya rejimləri | Hazır rejimlər, istənilən parametrə keyframe, hərəkət faylı (CSV) |
| İkinci giriş | Yoxdur | BÜLLUR: ətraf mühit klipi. ZOLAQ və DUMAN: dərinlik xəritəsi. TİKİŞ: kəsilmiş obyekt |
| Keyfiyyət | Əl ilə | **Auto**: viewer-də Standard, renderdə Final |

## Panel

- **Başlıq və tablar:** hər tabın başında bir sətirlik izah var.
- **Ağıllı görünmə:** yalnız işə yarayan parametrlər görünür. Məsələn, Facet Count yalnız üzlü formalarda çıxır. Light Angle yalnız işıq yanılıbsa, massiv ayarları yalnız bir neçə şüşə olanda, Strength IOR yalnız Custom IOR materialında, hərəkət faylı ayarları isə yalnız fayl seçiləndə görünür. ZOLAQ-da fokus və dərinlik ayarları seçilmiş rejimə görə dəyişir.
- **Düymələr:** qısa seçimlər açılan siyahı yox, yan-yana düymələrdir: Layout, Beyond Frame, View, Quality, Cylinder Position, Coating, Defocus Area.
- **Kömək:** siçanı istənilən parametrin üzərinə gətirin, Resolve-un status sətrində Azərbaycanca izahı görünəcək.
- **Surprise Me:** hər basışda təsadüfi, amma məntiqli bir görünüş qurur. Forma, material, massiv, naxış, örtük və işıq dəyişir. Bəyəndiyiniz görünüşü keyframe ilə saxlaya bilərsiniz.
- **Reset Placement:** BÜLLUR-da şüşəni mərkəzə qaytarır və əyilməni sıfırlayır, ZOLAQ-da fokus sahəsini, DUMAN-da işığı mərkəzə qaytarır.

Edit səhifəsindəki effektlərdə bütün idarəetmə elementləri görünür, ağıllı gizlətmə yalnız Fusion səhifəsində işləyir.

## Harada tapmaq olar

- **Edit səhifəsi:** Effects → Fusion Effects → **BULLUR Glass**, **ZOLAQ 3**, **ZOLAQ 3 AI Depth**, **ZOLAQ Anamorphic**, **DUMAN 3**, **DUMAN 3 AI Depth** və ya **DUMAN Atmosphere**. Klipin üzərinə atın, Inspector-da tablar görünəcək.
- **Fusion səhifəsi:** Shift+Space (Select Tool) → `BULLUR`, `ZOLAQ 3`, `ZOLAQ`, `DUMAN 3`, `DUMAN`, `SINMA` və ya `TIKIS` yazın. Və ya: Add Tool → Fuses.
- **TİKİŞ** yalnız Fusion və Color səhifəsindədir, çünki Edit effekti ikinci şəkli qəbul etmir.

Viewer-də vidjetləri görmək üçün aləti seçin. Edit səhifəsində isə viewer-in aşağı sol küncündəki menyudan **Fusion Overlay** seçin.

Fuse-lar `AppData\Roaming\Blackmagic Design\DaVinci Resolve\Support\Fusion` qovluğuna quraşdırılır. Resolve onları yalnız yenidən açılanda görür.

## BÜLLUR: viewer-də idarə

- **Xaç (Glass Center):** şüşəni sürükləyin.
- **Kvadrat (Size on Screen):** künclərindən çəkərək ölçünü dəyişin. Ölçü ekranda gördüyünüz kimi qalır, **Glass Distance** dəyişsə də.
- **Fırlanma xətti (Roll):** şüşəni öz oxu ətrafında fırladın.
- **Environment girişi:** ikinci klipi Fusion səhifəsində yaşıl girişə qoşun və ya Edit səhifəsində kompozisiyaya əlavə edin. Şüşə kadrdan kənara və ya kameranın arxasına baxanda bu klipi görür, səthdəki əkslər də ondan gəlir. **Light** tabında "Use Environment Input" ilə söndürmək olar.

Tablar: **Glass** (forma, yerləşdirmə, massiv), **Optics** (material, kamera lensi, səth, örtük, parıltı), **Light** (əkslər, kadrdan kənar, mist), **Motion**, **Output**.

## BÜLLUR: hərəkət faylı

**Motion** tabındakı **Motion File** bölməsi şüşəni əl ilə tutulmuş kimi hərəkət etdirir. Hərəkəti bir CSV faylından götürür.

- **Fayl formatı:** hər sətirdə `zaman, rx, ry, rz` (istəyə görə `, x, y` da). Vergül, nöqtəli vergül, tab və ya boşluqla ayrıla bilər. Başlıq sətirləri özü keçilir.
- **Zaman sütunu:** saniyə, millisaniyə və ya nanosaniyə ola bilər, ölçü vahidi addım ölçüsündən avtomatik tanınır.
- **File Holds → Angles in degrees:** rx, ry, rz dərəcə ilə bucaqlardır: əyilmə, dönmə və fırlanma.
- **File Holds → Gyroscope rate in rad/s:** telefonun giroskop jurnalı. Sürət bucağa çevrilir, yavaş sürüşmə çıxarılır, yalnız titrəmə qalır.
- **x, y:** kadr hündürlüyünün payı ilə yerdəyişmə.
- **Motion Amount, Start Offset, Loop Motion:** gücü, başlanğıc anı və təkrarlanmanı idarə edir.

`motion/` qovluğunda iki orijinal nümunə var: `handheld_walk.csv` (gəzinti zamanı əldə tutulmuş şüşə, bucaqlar) və `gyro_example.csv` (giroskop formatı).

## ZOLAQ 2: viewer-də idarə

- **Dairə (Focus Center):** kəskin sahənin mərkəzini sürükləyin.
- **Kvadrat (Focus Size):** kəskin sahənin ölçüsü.
- **Depth girişi:** dərinlik xəritəsini (ağ yaxın, qara uzaq) ikinci girişə qoşun və **Defocus Area → Depth Map** seçin. "Depth From → Alpha of Main Input" seçilsə, əsas klipin alfa kanalından oxuyur.

- **Dairə (Lamp Position):** Extra Lamp yandırılanda lampanı sürükləyin, kadrdan kənara da çıxara bilərsiniz.

Tablar: **Lens**, **Focus**, **Flare**, **Output**.

## DUMAN 2: viewer-də idarə

- **Dairə (Light Position):** günəşi, lampanı və ya projektoru sürükləyin. Kadrdan kənarda da işləyir.
- **Xaç (Beam Aims At):** şüanın baxdığı yer. Light Type → Beam seçiləndə görünür.
- **Depth girişi:** dərinlik xəritəsini ikinci girişə qoşun və **Scene → Scene Depth → Map** seçin.

Tablar: **Light**, **Air**, **Particles**, **Scene**, **Output**. Təfərrüat: [DUMAN_DCTL.md](DUMAN_DCTL.md).

## TİKİŞ: viewer-də idarə

- **Xaç (Grain Patch):** qrenin götürüldüyü yer. Fonda hamar yerə qoyun.
- **Insert girişi:** kəsilmiş obyekt. Əsas giriş fondur.

Təfərrüat: [TIKIS.md](TIKIS.md).

## Presetlər

Yuxarıdakı **Look** siyahısından birini seçib **Load Look** düyməsini basın. Bütün parametrlər presetə görə dəyişir. Hansısa parametrdə keyframe varsa, cari kadrda yeni keyframe yazılır. Input Gamma, View, Mix, Frame Mask və Quality presetlə dəyişmir.

Ekran ölçüləri presetlərdə 16:9 kadra görə hesablanıb. Başqa nisbətdə şüşə və fokus sahəsi bir az fərqli ölçüdə görünə bilər. Kvadratla düzəltmək kifayətdir.

## Necə yoxlanılıb

- **Kernel:** Fusion-un GPU interfeysini təqlid edən mühitdə CUDA ilə kompilyasiya olunub. Hər plugindən seçilmiş 8–9 presetdə nəticə DCTL ilə eynidir (ən böyük fərq 1.4 × 10⁻⁶), Fusion-un aşağıdan yuxarı sətir sırası da nəzərə alınıb.
- **Lua hissəsi:** Resolve-un öz LuaJIT-ində (`fuscript.exe`), Fusion API-sini təqlid edən stub-larla işlədilib. Panel qurulur, **Load Look** hər preset üçün GPU-ya DCTL ilə eyni ədədləri ötürür, ikinci giriş ölçüyə uyğunlaşdırılır.
- **Edit şablonları:** oxunur və hər girişi Fuse-dakı mövcud bir idarəetmə elementinə qoşulur.

**Resolve-un içində sınaqdan keçməyib.** İlk açılışda Fusion səhifəsində Console pəncərəsinə (Workspace → Console) baxın. Xəta varsa, mətni göndərin.

## Sürət

Fuse DCTL ilə eyni GPU kodunu işlədir, ona görə sürət də təxminən eynidir. Fusion səhifəsində işləyərkən **Quality → Auto** saxlayın.

High və Final keyfiyyətdə BÜLLUR hər piksel üçün nəticə sabitləşəndə nümunə götürməni dayandırır. Bu, renderi 1.2–1.9 dəfə sürətləndirir. Fərq iki adi render arasındakı təsadüfi fərqdən kiçikdir.
