# BÜLLUR, ZOLAQ və DUMAN

DaVinci Resolve Studio üçün üç orijinal plugin. Hər biri iki formada gəlir:

- **DCTL:** Color səhifəsi üçün.
- **Fuse:** Fusion və Edit səhifələri üçün. Tablı panel, viewer-də siçanla sürükləmə, bir düymə ilə yüklənən presetlər və ikinci giriş var. Təfərrüat: [docs/FUSE.md](docs/FUSE.md).

Hər iki forma eyni GPU kodunu işlədir və eyni nəticəni verir. Əlavə proqram lazım deyil.

| Plugin | Nə edir | Təlimat |
|---|---|---|
| **BÜLLUR** | Kameranın qarşısındakı şüşəni raytracing ilə simulyasiya edir: lens filtri və ya 3D obyekt kimi prizma, kaleydoskop, yivli şüşə, brilyant, yağış damlası, çat. 41 preset | [docs/BULLUR.md](docs/BULLUR.md) |
| **ZOLAQ** | Anamorfik lensi simulyasiya edir: oval bokeh, streak, ghost, barrel, mumps, breathing, kadrdan kənar lampa. 16 preset | [docs/ZOLAQ.md](docs/ZOLAQ.md) |
| **DUMAN** | Atmosferik işıq: çən, tüstü, günəş şüaları, projektor, toz, buz halqası, göy qurşağı. 20 preset | [docs/DUMAN.md](docs/DUMAN.md) |

**Araşdırma məqaləsi:** [Şüşə, silindr və duman: üç kino effektinin fizikası](docs/ARASDIRMA.md). Düsturlar, ölçmələr və mənbələr.



## Quraşdırma (Windows)

1. Bu səhifədə **Code → Download ZIP** seçin və arxivi açın.
2. `install.bat` faylını iki dəfə klikləyin.
3. DaVinci Resolve-u yenidən açın.

Quraşdırma faylı üç yerə köçürür: `Support\LUT` (DCTL), `Support\Fusion\Fuses` (Fuse) və `Support\Fusion\Templates\Edit\Effects` (Edit effektləri).

**macOS və ya əl ilə:**

- `Bullur`, `Zolaq` və `Duman` qovluqlarını LUT qovluğuna kopyalayın (Project Settings → Color Management → **Open LUT Folder**).
- `Fuses/*.fuse` fayllarını Fusion-un `Fuses` qovluğuna kopyalayın.
- `Templates/Edit/Effects/*.setting` fayllarını Fusion-un `Templates/Edit/Effects` qovluğuna kopyalayın.

## İstifadə

**Edit və Fusion səhifəsi:** Effects → Fusion Effects → **BULLUR Glass**, **ZOLAQ Anamorphic** və ya **DUMAN Atmosphere**. Fusion səhifəsində isə Add Tool → Fuses. Bax: [docs/FUSE.md](docs/FUSE.md).

**Color səhifəsi:**

1. **Color** səhifəsində **Effects → ResolveFX Color → DCTL** effektini node-a atın.
2. **DCTL List**-dən `Bullur`, `Zolaq` və ya `Duman` presetini seçin.
3. **Input Gamma**-nı görüntüyə uyğun qoyun.
4. İşləyərkən **Quality → Draft** və ya **Standard**, renderdən əvvəl **Final Render** seçin.

## Tələblər

- DaVinci Resolve **Studio** (DCTL effekti pulsuz versiyada yoxdur).
- NVIDIA CUDA ilə RTX 3050-də yoxlanılıb. AMD, Intel və Mac-da sınaqdan keçməyib.

## Tərtibatçılar üçün

`src/*.template.dctl` optik modeldir. `src/build.py`, `src/build_zolaq.py` və `src/build_duman.py` DCTL presetlərini, `src/build_fuse.py` isə Fuse-ları və Edit şablonlarını yaradır. Testlər Python 3 və quraşdırılmış Resolve tələb edir:

```
python src/build.py
python src/build_zolaq.py
python src/build_duman.py
python src/build_fuse.py
python src/test_bullur.py optics
python src/test_zolaq.py lens
python src/test_duman.py physics
python src/test_fuse.py gpu Bullur
python src/test_fuse.py lua Zolaq
```

## Silmək

LUT qovluğundakı `Bullur`, `Zolaq` və `Duman` qovluqlarını, `Fusion\Fuses` içindəki `Bullur.fuse`, `Zolaq.fuse` və `Duman.fuse` fayllarını və `Fusion\Templates\Edit\Effects` içindəki `BULLUR Glass.setting`, `ZOLAQ Anamorphic.setting` və `DUMAN Atmosphere.setting` fayllarını silin.
