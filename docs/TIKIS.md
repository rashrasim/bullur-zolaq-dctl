# TİKİŞ: görünməyən birləşmə

Kadra əlavə olunan obyekti (adam, lövhə, ekran, səma, əşya) səhnənin bir hissəsi kimi göstərir. Yaxşı işləyəndə heç kim onu görmür.

![Tikişdən əvvəl, sonra və əlavə olunan işıq](images/tikis.jpg)

Soldan sağa: adi yapışdırma, TİKİŞ, əlavə olunan işıq (4 dəfə gücləndirilib). Aşağıda eyni kənarın yaxından görünüşü. Kadr sintetikdir.

## Nə edir

| Problem | Nə edir | Parametr |
|---|---|---|
| Kənarda köhnə fonun rəngi qalıb | Kənarı obyektin öz rəngi ilə əvəz edir | Edge Color Fix, Edge Shrink, Edge Softness |
| Arxadakı pəncərə obyektə təsir etmir | Fonun işığını lens kimi obyektin kənarına yayır | Light Wrap, Light Reach |
| Parlaq obyekt ətrafını işıqlandırmır | Eyni işığı əks istiqamətdə verir | Light On Background |
| Obyekt kadrdan kəskindir | Yalnız obyekti yumşaldır | Match Softness px |
| Uzaqdakı obyekt çox tünddür | Fonun havasını onun qarşısına qoyur | Air In Front |
| Obyekt havada qalıb | Yumşaq kölgə salır | Shadow, X, Y, Softness |
| Obyektdə qren yoxdur | Fonun **öz qrenini** götürüb obyektə köçürür | Grain Match, Grain Patch |

Rəngi uyğunlaşdırmır, bu, Color səhifəsinin işidir.

## Tez başlanğıc

### Fusion səhifəsi: iki şəkil

1. Shift+Space → **TIKIS Join**.
2. Əsas girişə **fonu**, ikinci girişə (**Insert**) kəsilmiş obyekti qoşun.
3. **Look** seçib **Load Look** basın.
4. **Insert Colors:** Fusion-da adətən **Premultiplied**. Kənarda qara xətt görünürsə, o birini sınayın.

### Color səhifəsi: bir şəkil və maska

1. Obyekt artıq kadrın içindədirsə, onu Magic Mask və ya keyer ilə seçin.
2. Maskanı növbəti node-un alfa girişinə qoşun və həmin node-a **DCTL → Tikis** presetini atın.
3. Maska tərsdirsə, **Invert Mask** işarələyin.

### Qren

1. **View → Mask And Grain Patch** seçin. Narıncı çərçivə qrenin götürüldüyü yerdir.
2. Onu fonda **hamar** yerə qoyun: divar, göy, bulanıq fon. Fusion-da viewer-dəki xaçı (**Grain Patch**) sürükləyin.
3. **Grain Match**-i 1-ə qoyun. **View → Grain x8** ilə yoxlayın: obyekt və fon eyni görünməlidir.

Presetlərin çoxunda qren 0-dır, çünki düzgün yer hər kadrda başqadır.

## Presetlər

| Preset | Nə vaxt |
|---|---|
| 00 Natural Join | Başlanğıc nöqtəsi |
| 01 Bright Window Behind | Obyektin arxasında pəncərə və ya parlaq göy |
| 02 Night Street | Gecə, parlaq lampalar |
| 03 Haze Between | Çənli, tüstülü kadr |
| 04 Hair And Fine Edges | Saç, xəz, nazik detallar |
| 05 Hard Object | Avtomobil, əşya, düz kənar |
| 06 Far Away Insert | Uzaqdakı obyekt |
| 07 Screen Replacement | Telefon, televizor, monitor |
| 08 Sky Replacement | Səma dəyişmək |
| 09 Standing On Ground | Yerə kölgə salan obyekt |
| 10 Sign On Wall | Divara lövhə, afişa |
| 11 Grain Only | Yalnız qren |

## Yoxlama görünüşləri

**View** siyahısı səhvi tapmaq üçündür:

- **Plain Join:** plugin olmasa necə görünərdi.
- **Added Light:** əlavə olunan işıq, 4 dəfə güclü.
- **Grain x8:** qreni böyüdür.
- **Blacks x16:** qaraları açır. Obyektin qarası fondan tünddürsə, dərhal bilinir.

## Sürət (RTX 3050, bir kadr)

| | Draft | Standard | Final |
|---|---|---|---|
| 1920×1080 | 10–60 ms | 27–90 ms | 50–450 ms |
| 2160×3840 | | 430–450 ms | |

Yalnız qren: 1 ms. Resolve-dan kənarda ölçülüb.

## Yoxlanıb

- Eyni şəkildən kəsilmiş parça yerinə qoyulanda şəkil dəyişmir.
- İşığın yayılması düsturdan ən çoxu 0.0007 fərqlənir.
- Kənar istənilən qədər sürüşür: 1 px üçün 0.99 px, 3 px üçün 2.84 px.
- Köçürülən qrenin gücü, ölçüsü və rəngi fonunku ilə uyğundur, kafel görünmür.
- 32 ekstremal ayarda xarab piksel yoxdur.
- Fuse və DCTL eyni şəkli verir.

## Məhdudiyyətlər

- Obyekti özü tapmır, maska lazımdır. Color səhifəsində maska alfadan oxunur, bunun üçün Resolve 19.1 və yeni versiya lazımdır.
- Hərəkəti izləmir: əvvəl Tracker, sonra TİKİŞ.
- İşığın istiqamətini dəyişmir. Obyekt soldan, səhnə sağdan işıqlanıbsa, TİKİŞ kömək etmir.
- Kölgə yastıdır, yerin formasını bilmir.
- Güclü sıxılmış videoda qren bloklarla gəlir, köçürülən qren də belə olacaq.
- Resolve-un içində, AMD, Intel və Mac-da hələ yoxlanmayıb.

Düsturlar və ölçmələr: [ARASDIRMA.md](ARASDIRMA.md#5-tikiş-görünməyən-birləşmə).
