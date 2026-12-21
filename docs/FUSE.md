# Fuse versiyaları: tam idarəetmə paneli

BÜLLUR və ZOLAQ Fusion **Fuse** kimi də gəlir. Optik kod DCTL versiyası ilə eynidir, nəticə də piksel-piksel eynidir. Fərq idarəetmədədir.

| | DCTL | Fuse |
|---|---|---|
| Harada işləyir | Color səhifəsi | Fusion səhifəsi və Edit səhifəsi |
| Panel | Uzun slider siyahısı | Tablar, açılıb-yığılan bölmələr |
| Şüşəni / fokusu yerləşdirmək | Rəqəmlə | Viewer-də siçanla sürükləyərək |
| Presetlər | Hər biri ayrıca fayl | Açılan siyahı və **Load Look** düyməsi |
| Animasiya | Hazır animasiya rejimləri | Hazır rejimlər və istənilən parametrə keyframe |
| İkinci giriş | Yoxdur | BÜLLUR: ətraf mühit klipi. ZOLAQ: dərinlik xəritəsi |
| Keyfiyyət | Əl ilə | **Auto**: viewer-də Standard, renderdə Final |

## Harada tapmaq olar

- **Edit səhifəsi:** Effects → Fusion Effects → **BULLUR Glass** və ya **ZOLAQ Anamorphic**. Klipin üzərinə atın, Inspector-da tablar görünəcək.
- **Fusion səhifəsi:** Shift+Space (Select Tool) → `BULLUR` və ya `ZOLAQ` yazın. Və ya: Add Tool → Fuses → BULLUR / ZOLAQ.

Viewer-də vidjetləri görmək üçün aləti seçin. Edit səhifəsində isə viewer-in aşağı sol küncündəki menyudan **Fusion Overlay** seçin.

## BÜLLUR: viewer-də idarə

- **Xaç (Glass Center):** şüşəni sürükləyin.
- **Kvadrat (Size on Screen):** künclərindən çəkərək ölçünü dəyişin. Ölçü ekranda gördüyünüz kimi qalır, **Glass Distance** dəyişsə də.
- **Fırlanma xətti (Roll):** şüşəni öz oxu ətrafında fırladın.
- **Environment girişi:** ikinci klipi Fusion səhifəsində yaşıl girişə qoşun və ya Edit səhifəsində kompozisiyaya əlavə edin. Şüşə kadrdan kənara və ya kameranın arxasına baxanda bu klipi görür, səthdəki əkslər də ondan gəlir. **Light** tabında "Use Environment Input" ilə söndürmək olar.

Tablar: **Glass** (forma, yerləşdirmə), **Optics** (material, kamera lensi, səth, örtük, parıltı), **Light** (əkslər, kadrdan kənar, mist), **Motion**, **Output**.

## ZOLAQ: viewer-də idarə

- **Dairə (Focus Center):** kəskin sahənin mərkəzini sürükləyin.
- **Kvadrat (Focus Size):** kəskin sahənin ölçüsü.
- **Depth girişi:** dərinlik xəritəsini (ağ yaxın, qara uzaq) ikinci girişə qoşun və **Defocus Area → Depth Map** seçin. "Depth From → Alpha of Main Input" seçilsə, əsas klipin alfa kanalından oxuyur.

Tablar: **Lens**, **Focus**, **Flare**, **Output**.

## Presetlər

Yuxarıdakı **Look** siyahısından birini seçib **Load Look** düyməsini basın. Bütün parametrlər presetə görə dəyişir. Hansısa parametrdə keyframe varsa, cari kadrda yeni keyframe yazılır. Input Gamma, View, Mix, Frame Mask və Quality presetlə dəyişmir.

Ekran ölçüləri presetlərdə 16:9 kadra görə hesablanıb. Başqa nisbətdə şüşə və fokus sahəsi bir az fərqli ölçüdə görünə bilər. Kvadratla düzəltmək kifayətdir.

## Necə yoxlanılıb

- **Kernel:** Fusion-un GPU interfeysini təqlid edən mühitdə CUDA ilə kompilyasiya olunub. Hər presetdə nəticə DCTL ilə bit-bit eynidir, Fusion-un aşağıdan yuxarı sətir sırası da nəzərə alınıb.
- **Lua hissəsi:** Resolve-un öz LuaJIT-ində (`fuscript.exe`), Fusion API-sini təqlid edən stub-larla işlədilib. Panel qurulur, **Load Look** hər preset üçün GPU-ya DCTL ilə eyni ədədləri ötürür, ikinci giriş ölçüyə uyğunlaşdırılır.
- **Edit şablonları:** oxunur və hər girişi Fuse-dakı mövcud bir idarəetmə elementinə qoşulur.

**Resolve-un içində sınaqdan keçməyib.** İlk açılışda Fusion səhifəsində Console pəncərəsinə (Workspace → Console) baxın. Xəta varsa, mətni göndərin.

## Sürət

Fuse DCTL ilə eyni GPU kodunu işlədir, ona görə sürət də təxminən eynidir. Fusion səhifəsində işləyərkən **Quality → Auto** saxlayın.
