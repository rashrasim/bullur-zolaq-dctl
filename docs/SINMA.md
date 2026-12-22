# SINMA: prizma keçidləri

Kəsimin üstündən şüşə keçir. Üç rejim var:

- **Pull (çəkilmə):** kadrın bir tərəfi kəskin qalır, o biri tərəfi zolaq-zolaq çəkilir. Yeni kadr əks tərəfdən yığılır. Ortada 2 kadr neqativ ola bilər.
- **Glass Edge (til):** şüşə çubuq kadrdan keçir. Qarşısında köhnə, arxasında yeni kadr var, şüşənin içində isə ikisi yerini dəyişir.
- **Spectrum (spektr):** hər rəng növbəti kadra öz vaxtında keçir. Üzün ətrafı daha təmiz qalır.

## Üç cür qoymaq olar

| Forma | Harada | Nə görür |
|---|---|---|
| **Fusion keçidi** | Edit → Effects → Video Transitions → Fusion Transitions → **SINMA Prism** | İki klipi də. Tam panel və viewer-də nöqtələr |
| **DCTL keçidi** | Edit → Effects → Video Transitions → ResolveFX Color → **DCTL**, siyahıdan `Sinma` | İki klipi də. Sadə panel |
| **Adjustment Clip** | Edit → Effects → Fusion Effects → **SINMA Prism**, kəsimin üstündəki Adjustment Clip-ə | Altındakı kadrı |

**Adjustment Clip üsulu.** Klipi elə qoyun ki, kəsim tam ortasında olsun: 8 kadrlıq klipdə 4 kadr əvvəl, 4 kadr sonra. Uzunluğu effekt özü tapır.

Bu üsulda effekt yalnız altındakı kadrı görür. Ona görə **Pull** tam işləyir, **Glass Edge** və **Spectrum** isə yalnız şüşə və rəng verir, iki kadrı qarışdırmır.

**Keçid üsulu.** Hər iki klipin kəsimdən kənarda ehtiyat kadrı olmalıdır.

## Başlamaq üçün

1. Look siyahısından preset seçin və **Load Look** basın. DCTL-də preset ayrıca fayldır.
2. **Sharp Point Before / After** nöqtələrini üzlərin üstünə qoyun. Orası kəskin qalır.
3. **Direction** ilə istiqaməti hərəkətə uyğunlaşdırın: 0 sağa, 90 yuxarı, 180 sola.
4. DCTL-də **Length In Frames** rəqəmini keçidin real uzunluğuna bərabər edin, neqativin neçə kadr çəkəcəyi bundan asılıdır. Fusion keçidi və Adjustment Clip bunu özü tapır.

## Presetlər

| Preset | Rejim | Uzunluq (25 fps) | Nə vaxt |
|---|---|---|---|
| 00 Signature | Pull + neqativ | 8 | Başlanğıc nöqtəsi |
| 01 Quick Hit | Pull | 4 | Sürətli montaj |
| 02 Vertical Drop | Pull, aşağı | 8 | Yaxın plana keçid |
| 03 Long Breath | Pull, yumşaq | 20 | Yavaş hissə |
| 04 Light Tails | Pull, işıq quyruğu | 10 | Gecə, səhnə |
| 05 Glass Passes | Glass Edge | 12 | Məkan dəyişməsi |
| 06 Thin Edge | Glass Edge, dar | 8 | Eyni məkanda plan dəyişməsi |
| 07 Two Glasses | Glass Edge, 2 şüşə | 16 | Nəqərata giriş |
| 08 Color Cut | Spectrum | 10 | Xatirə, xəyal |
| 09 Spectrum Breath | Spectrum, yumşaq | 24 | Fasilə |
| 10 Title Entry | Pull + neqativ | 6 | Başlıq, şəffaf fon |
| 11 Clean Pull | Pull, rəngsiz | 6 | Ağ-qara iş |

## Parametrlər

**Hamısında:** Strength, Direction, Timing (Hit, Soft, Burst At Cut), Rainbow, Quality, Input Gamma.

**Pull:** Pull Length, Edge Softness, Bands, Band Contrast, Band Hardness, Highlight Pull, Return Side, Variation.

**Glass Edge:** Glass Width, Bend, Edge Softness, Edge Light, Count (1–3).

**Spectrum:** Color Delay, Color Spread, Clear Area Size.

**Vuruş:** Negative Frames, Position, Mix və Exposure Kick. Neqativ hər keçiddə yalnız bir dəfə gəlir.

## Necə işləyir

Hesablama xətti işıqda gedir. `p` keçidin yeridir: 0 başlanğıc, 0.5 kəsim, 1 son. Hit rejimində güc əyrisi:

$$s(p) = (1 - |2p-1|)^{1.15}$$

**Pull.** `u` lövbərdən hərəkət istiqamətində, `v` ona perpendikulyar məsafədir. Çəkilmənin uzunluğu:

$$d(u,v) = s \cdot L \cdot \text{smoothstep}(u) \cdot \text{zolaq}(v)$$

Kəskin tərəfdə `d = 0` olur və piksel dəyişmədən qaytarılır.

**Glass Edge.** Lens diafraqmasının hər nöqtəsi şüşəyə bir az başqa yerdən baxır. Tilin yumşaqlığı buradan gəlir. Çubuğun qabaq üzü yeni kadrı vaxtından əvvəl, arxa üzü köhnə kadrı gec göstərir.

**Spectrum.** Hər dalğa uzunluğunun öz kəsim vaxtı var. Rəng çəkiləri normallaşdırılır, ona görə boz kadr boz qalır.

Bu, sərbəst bədii modeldir. Real prizmanın dəqiq ölçüsü deyil.

## Yoxlanıb

Resolve-dan kənarda, RTX 3050-də:

- Başlanğıcda köhnə, sonda yeni kadr bit-bit eynidir. Kəskin tərəfdə bir piksel də dəyişmir.
- 12 presetin hamısında boz kadr boz qalır.
- Kəsimdən başqa heç yerdə sıçrayış yoxdur.
- Neqativ istənilən kadr sayı qədər çəkir. Resolve irəliləyişi necə saydığından asılı olaraq, DCTL-də bir kadr fərq ola bilər.
- Ekstremal ayarlarda və 10 qammada xarab piksel yoxdur.
- DCTL və Fuse eyni şəkli verir.

| Bir kadr, Standard / Final | Pull | Glass Edge | Spectrum |
|---|---|---|---|
| 1920×1080 | 12 / 38 ms | 6 / 23 ms | 22 / 74 ms |
| 2160×3840 | 44 / 143 ms | 34 / 121 ms | 77 / 299 ms |

**Hələ yoxlanmayıb:** Resolve-un içində işləməsi, AMD, Intel və Mac.
