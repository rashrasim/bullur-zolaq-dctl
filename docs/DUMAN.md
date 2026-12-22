# DUMAN 3: həcmli hava, işıq və tüstü

Kadrın içinə həcmli hava qoyur. Duman insanın **arxasından** başlayır, məsafə ilə qalınlaşır, rəngini kadrın öz işığından götürür. Kadrdakı lampalar dumanda parıldayır, qabaqdakı adam isə işığı kəsir və dumanda kölgə salır.

![DUMAN 3 görünüşləri](images/duman3.jpg)

Hər sıranın solunda orijinal test səhnəsi, sonra görünüşlər. Səhnələr kompüterdə qurulub, real çəkiliş deyil.

DUMAN 3 sıfırdan yazılıb. İşıqlı dumanın necə görünməli olduğunu öyrənmək üçün Greyscale Labs-ın [Nano X](https://greyscalelabs.com/nano) plugininin açıq səhifəsini və təlimatını oxuduq. Kod, görünüşlər və ad bizimdir.

## Tez başlanğıc

Fuse Resolve-un **Edit** və **Fusion** səhifələrində işləyir.

1. **Edit:** Effects → Fusion Effects → **DUMAN 3** effektini klipə atın. **Fusion:** Shift+Space → `DUMAN 3`.
2. **Look** siyahısından görünüş seçib **Load Look** basın.
3. **Output → Colour Space** klipin rəng fəzası ilə eyni olmalıdır. Səhv seçilsə, qalan hər şey səhv görünəcək.
4. Dərinliyi verin. Bu, ən vacib addımdır, aşağıda izah olunub.
   Edit səhifəsində xaçları görmək üçün viewer-in aşağı sol küncündəki menyudan **Fusion Overlay** seçin.
5. **Haze → Density** ilə havanı artırın, **Clear Distance** ilə qabaqdakı adamı təmiz saxlayın.

## Dərinlik: üç yol

| Yol | Nə vaxt | Necə |
|---|---|---|
| **Adamı əl ilə göstərmək** | Tez nəticə, bir adam qabaqda | **DUMAN 3** effekti, **Depth** səhifəsi: **Subject** xaçını adamın başına qoyun, **Head Size** ilə başın hündürlüyünü verin. Tracker qoşmaq olar. Qabaqda heç kim yoxdursa, Head Size = 0 |
| **AI dərinlik** | Çox adam, otaq, mürəkkəb kadr | **DUMAN 3 AI Depth** effekti. İçində Resolve Studio-nun Depth Map node-u var |
| **Öz xəritəniz** | Fusion səhifəsində | İstənilən dərinlik xəritəsini **Depth** girişinə qoşun və ya alfa kanalında verin |

**AI variantından əvvəl layihəni yadda saxlayın.** Depth Map yavaşdır və 8 GB kartda böyük kadrda Resolve-u bağlaya bilər.

Nəyin nə qədər uzaqda sayıldığını görmək üçün **Output → View → Depth** seçin: ağ yaxın, qara uzaqdır.

## Görünüşlər

| Görünüş | Nə üçün |
|---|---|
| Clean Depth | Hamar, yüngül hava. Başlanğıc nöqtəsi |
| Room Haze | Otaqda hazer |
| Night Street | Gecə küçə, lampaların ətrafında parıltı |
| Morning Forest | Səhər meşəsi, ağacların arasından şüalar |
| Window Shafts | Pəncərədən düşən şüalar və toz |
| Stage Beam | Səhnə projektoru |
| Backlight | Arxadan lampa, insanın kölgəsi dumanda |
| Smoke Machine | Tüstü maşını |
| Cigarette | Nazik, burulan siqaret tüstüsü |
| Ground Fog | Yerə yatan duman |
| Thick Fog | Qalın duman |
| Golden Dust | Qızılı işıq, uçan toz |
| Barely There | Güclə görünən hava |

Görünüş yükləyəndə **Depth** və **Output** ayarlarınız dəyişmir.

## Səhifələr

- **Haze:** sıxlıq, haradan başladığı, havanın növü (mist, haze, smoke, dust) və rəngi. **Colour → From Scene** ən təbii nəticəni verir. **Fog on the Ground** dumanı yerə yatırır, bunun üçün **Horizon**-u kadrın üfüqünə qoyun.
- **Lights:** kadrdakı lampaların dumandakı parıltısı. **View → Light Sources** hansı işıqların tapıldığını göstərir. Ağ köynək lampa sayılırsa, **Ignore Near Lights** artırın.
- **Smoke:** tüstünün forması və hərəkəti. Tüstü 3D-dir, yaxın və uzaq qatlar fərqli sürətlə keçir. Kamera hərəkət edirsə, **Anchor**-a tracker qoşun ki, tüstü səhnədə qalsın.
- **Rays:** kadrın parlaq yerlərindən çıxan şüalar. **Source** nöqtəsini pəncərənin və ya günəşin olduğu tərəfə, lazım gəlsə kadrdan kənara qoyun.
- **Lamp:** çəkilişdə olmayan lampa. **Position** və **Distance** onu səhnənin içinə qoyur, **Shadows** qabaqdakı adamların kölgəsini verir, **Light on Scene** adamı və divarı da işıqlandırır.
- **Depth:** məsafələr, kənarların dəqiqliyi, titrəyən xəritəni sakitləşdirmək (**Calm Flicker**).
- **Output:** rəng fəzası, mərhələləri göstərən görünüşlər, qren, toz, keyfiyyət. **Air to Alpha** havanın miqdarını alfa kanalına yazır.

## Sürət

RTX 3050, bir kadr, dərinlik xəritəsi verilib. Resolve-dan kənarda ölçülüb, AI Depth Map-in öz vaxtı daxil deyil.

| Kadr | Draft | Standard | Final |
|---|---|---|---|
| 1920×1080 | 17–18 ms | 34–37 ms | 91–107 ms |
| 3840×2160 | 34–39 ms | 49–56 ms | 105–125 ms |

**Quality → Auto** işləyərkən Standard, renderdə Final seçir.

## Nə etmir

- **Kameranın 3D hərəkətini bərpa etmir.** Tüstünü səhnəyə bağlamaq üçün tracker və **Dolly** animasiyası lazımdır.
- **Dərinliksiz möcüzə yoxdur.** Əl ilə göstəriləndə yalnız bir adam ayrılır, onun forması baş və çiyin kimi qəbul edilir. Əl, saç və əşyalar üçün AI dərinlik daha dəqiqdir.
- **Color səhifəsində işləmir.** Orada köhnə DUMAN-ın DCTL presetləri var: [DUMAN_DCTL.md](DUMAN_DCTL.md).
- **Resolve-un içində hələ yoxlanmayıb.** Testlər Fuse-un öz kodunu Resolve-dan kənarda, NVIDIA kartda işlədir. AMD, Intel və Mac yoxlanmayıb.

## Köhnə DUMAN

Əvvəlki **DUMAN Atmosphere** effekti və 25 Color preseti dəyişməyib, köhnə layihələr açılır. Buz halqası, göy qurşağı və metrlə görünüş məsafəsi yalnız ondadır: [DUMAN_DCTL.md](DUMAN_DCTL.md).

Mühərrik necə qurulub və necə ölçülüb: [ARASDIRMA.md](ARASDIRMA.md#duman-3-sıfırdan-qurulan-mühərrik).
