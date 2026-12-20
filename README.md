# BÜLLUR və ZOLAQ

DaVinci Resolve Studio üçün iki orijinal DCTL plugin. GPU-da işləyir, əlavə proqram tələb etmir.

| Plugin | Nə edir | Təlimat |
|---|---|---|
| **BÜLLUR** | Kameranın qarşısındakı şüşəni raytracing ilə simulyasiya edir: diopter, prizma, kaleydoskop, brilyant, yağış damlası, çat. 21 preset | [docs/BULLUR.md](docs/BULLUR.md) |
| **ZOLAQ** | Anamorfik lensi simulyasiya edir: oval bokeh, streak, barrel, mumps, breathing. 11 preset | [docs/ZOLAQ.md](docs/ZOLAQ.md) |

![BÜLLUR](docs/images/bullur.png)
![ZOLAQ](docs/images/zolaq.png)

## Quraşdırma (Windows)

1. Bu səhifədə **Code → Download ZIP** seçin və arxivi açın.
2. `install.bat` faylını iki dəfə klikləyin.
3. DaVinci Resolve-u yenidən açın.

**macOS və ya əl ilə:** `Bullur` və `Zolaq` qovluqlarını Resolve-un LUT qovluğuna kopyalayın. Onu Project Settings → Color Management → **Open LUT Folder** ilə açmaq olar.

## İstifadə

1. **Color** səhifəsində **Effects → ResolveFX Color → DCTL** effektini node-a atın.
2. **DCTL List**-dən `Bullur` və ya `Zolaq` presetini seçin.
3. **Input Gamma**-nı görüntüyə uyğun qoyun.
4. İşləyərkən **Quality → Draft** və ya **Standard**, renderdən əvvəl **Final Render** seçin.

## Tələblər

- DaVinci Resolve **Studio** (DCTL effekti pulsuz versiyada yoxdur).
- NVIDIA CUDA ilə RTX 3050-də yoxlanılıb. AMD, Intel və Mac-da sınaqdan keçməyib.

## Tərtibatçılar üçün

`src/*.template.dctl` optik modeldir, `src/build.py` və `src/build_zolaq.py` presetləri yaradır. Testlər Python 3 və quraşdırılmış Resolve tələb edir:

```
python src/build.py
python src/build_zolaq.py
python src/test_bullur.py optics
python src/test_zolaq.py lens
```

## Silmək

LUT qovluğundakı `Bullur` və `Zolaq` qovluqlarını silin.
