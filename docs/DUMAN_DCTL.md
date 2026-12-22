# DUMAN 2: Color səhifəsi üçün atmosferik işıq

> Edit və Fusion səhifəsində işləyirsinizsə, yeni [DUMAN 3](DUMAN.md) daha uyğundur: insanı təmiz saxlayır və daha sürətlidir. Bu səhifə Color səhifəsinin DCTL presetləri və əvvəlki **DUMAN Atmosphere** effekti haqqındadır.

Çəkilmiş kadrın qarşısına real həcmli hava qoyur: çən, tüstü, günəş şüaları, proyektor işığı, toz, buz halqası və göy qurşağı. İşıq kameradan çıxan hər şüa boyunca addım-addım toplanır, ona görə şüalar perspektivdə düzgün açılır.

![Gündüz presetləri](images/duman.png)

Sol yuxarıda orijinal test kadrı, sonra soldan sağa 00-dan 19-a qədər presetlər. Gecə kadrında bir neçəsi:

![Gecə presetləri](images/duman_night.png)

## Real Droplets: real damcılar

![Real Droplets presetləri](images/duman2.jpg)

Sol yuxarıda orijinal kadr, sonra 20-dən 24-ə qədər presetlər.

**Air Model → Real Droplets** seçiləndə havanın sıxlığını yox, iki aydın kəmiyyəti verirsiniz:

- **Visibility m:** nə qədər uzağı görmək olar. 60 m qalın duman, 200 m duman, 1000 m və yuxarı yüngül çən.
- **Particle Size um:** damcının ölçüsü. 0.4 tüstü (rəngli, mavi çalarlı), 1.2 hazer, 10 duman (neytral, işığın ətrafında sıx parıltı).
- **Multiple Scatter:** işığın dumanda dəfələrlə səpələnməsi. 1 fiziki qiymətdir, 0 söndürür.

İşığın bucaq üzrə səpələnməsi su damcısının dəqiq hesabına (Mie) uyğunlaşdırılıb. Köhnə 20 preset **Original**-da qalıb və dəyişməyib.

## Tez başlanğıc

1. **Edit:** Effects → Fusion Effects → **DUMAN Atmosphere** effektini klipə atın.
2. **Look** siyahısından preset seçib **Load Look** basın.
3. **Input Gamma**-nı klipə uyğun qoyun.
4. İşığın dairəsini viewer-də sürükləyin. Kadrdan kənara da çıxara bilərsiniz.
5. **Haze Density** ilə havanı, **Light Intensity** ilə şüanı tənzimləyin.

Color səhifəsində eyni presetlər DCTL siyahısının `Duman` qovluğundadır.

## Presetlər

| Preset | Nə üçün |
|---|---|
| 00 Morning Haze | Yumşaq səhər çəni, başlanğıc nöqtəsi |
| 01 Tall Windows | Hündür pəncərələrdən düşən işıq, toz |
| 02 Forest Rays | Yarpaqların arasından şüalar |
| 03 Broken Clouds | Buludlardan enən geniş şüalar |
| 04 Noir Blinds | Jalüz və siqaret tüstüsü |
| 05 Street Lamp Fog | Dumanda sarı küçə lampası |
| 06 Stage Beam | Səhnə projektoru |
| 07 Film Projector | Kinozal proyektoru, titrəyən şüalar |
| 08 Ground Mist | Yerə yaxın sürünən duman |
| 09 Golden Dust | Qızılı saat, uçan toz |
| 10 Moonlight | Mavi ay işığı |
| 11 Thick Fog | Qalın duman |
| 12 Neon Haze | Kadrdakı lampaların dumanda parıltısı |
| 13 Deep Water | Su altında işıq |
| 14 Ice Halo | Günəşin ətrafında 22° buz halqası |
| 15 Rainbow Mist | İkiqat göy qurşağı |
| 16 Lamp Corona | Rəngli damla tacı |
| 17 Turning Fan | Fırlanan ventilyatorun arxasında işıq |
| 18 Old Barn | Köhnə damın deşiklərindən şüalar |
| 19 Depth From Alpha | Dərinliyi alfa kanalından oxuyur |
| 20 Real Hazer Windows | Hazer işləyən otaq, pəncərədən işıq |
| 21 Real Street Fog | Dumanda küçə lampası, 60 m görünüş |
| 22 Real Smoke Beam | Tüstüdə projektor |
| 23 Real Morning Mist | Səhər çəni, 260 m görünüş |
| 24 Real Backlight Haze | Arxadan işıq, yarpaqların arasından |

## Vacib parametrlər

- **Light Type:** Sun şüaları paralel, Lamp nöqtə işığı, Beam konus verir. Beam üçün **Beam Aims At** xaçını hədəfə qoyun.
- **Light Passes Through:** işığı nə kəsir. **Opening Size** ölçünü, **Opening Motion** yarpaqların yellənməsini və ya fanın sürətini verir.
- **Picture Shafts:** kadrın öz parlaq yerlərindən çıxan şüalar. Ağac və insan onları kəsir.
- **Follow Brightest Area:** işıq kadrın ən parlaq yerini özü izləyir. Kadrda bir neçə bərabər işıq varsa, söndürüb dairəni əl ilə qoyun.
- **Scene Depth:** ən yaxşı nəticə dərinlik xəritəsi ilədir. Studio-nun **Depth Map** effektinin çıxışını ikinci girişə qoşun və **Map** seçin. Xəritə yoxdursa, qapalı məkanda **Flat**, açıq havada **Estimate** və ya **Ground** işlədin.
- **Forward Scatter:** böyük dəyər işığı günəşin ətrafında toplayır.
- **Camera Lens mm:** göy qurşağı və halqalar real bucaqlardadır, ona görə lensi düzgün yazın.
- **Highlight Rolloff:** log görüntüdə azaldın.

## Sürət (RTX 3050, 1920x1080, bir kadr)

| Draft | Standard | Final Render |
|---|---|---|
| 50-70 ms | 85-150 ms | 0.32-0.41 s |

Resolve-dan kənarda ölçülüb.

## Məhdudiyyətlər

- Dərinlik xəritəsi olmadan duman insanın qarşısına da düşür: plugin obyekti tanımır.
- Şüalar səhnədəki əşyaların üzərinə işıq salmır, yalnız havanı işıqlandırır.
- Kadrdan kənardakı parlaq yer Picture Shafts yaratmır. Bunun üçün **Light Passes Through** işlədin.
- Fuse Resolve-un içində hələ sınaqdan keçməyib, yalnız ondan kənar testlərdən keçib.
- Yalnız NVIDIA CUDA ilə yoxlanılıb.

Fizikası, düsturlar və ölçmələr: [ARASDIRMA.md](ARASDIRMA.md).
