# ZOLAQ 2: real anamorfik lensə doğru

Araşdırma, hesablama və plan. 22 dekabr 2026.

> **Qurulub.** Plan `Lens Model → Traced Lens` rejimi və 16–20 presetləri kimi yerinə yetirilib. İki character əvəzinə bir rejim var, klassik və müasir lens presetlərlə seçilir. Köhnə 16 preset bit-bit eynidir. Aşağıdakı "indi" sözü plandan **əvvəlki** vəziyyəti göstərir.
>
> Məqsədlərə görə nəticə: breathing və mumps 0.01% (məqsəd 1%), distorsiya klassik lensdə 0.28%, müasirdə 0.44% (məqsəd 0.3%, müasirdə **tutulmayıb**). Bokeh ölçüsünün səhvi prototipdə 17% idi (məqsəd 15%, **tutulmayıb**), son kodda təkrar ölçülməyib. Ghost-un eni 1.36 (hesabda 1.6–1.8).

## Qısaca

İki real anamorfik lensin patentdəki şüşə cədvəllərini götürüb hər lensi şüa-şüa hesabladım. Sonra eyni şeyi ZOLAQ-da ölçdüm. ZOLAQ mərkəzdə düzgündür, amma altı yerdə real lensdən fərqlənir. Bunların dördündə istiqamət tərsdir.

Düzəlişləri kodun surətində sınadım:

| | İndi | Sonra |
|---|---|---|
| Bokeh ölçüsünün real klassik lensdən orta fərqi | 26% | 17% |
| Bir kadrın vaxtı, 2160×3840, Standard / Final | 521 / 2469 ms | 528 / 2495 ms |

## Real lenslər

| | Mənbə | Quruluş | Yoxlama: patent / bizim hesab |
|---|---|---|---|
| **Müasir** | [US 2014/0300973 A1](https://patents.google.com/patent/US20140300973A1/en), cədvəl 1 | 14 şüşə, silindrlər ortada, f/2.4 | 42.47 və 21.47 mm / 42.48 və 21.48 mm |
| **Klassik** | [US 6310731 B1](https://patents.google.com/patent/US6310731B1/en) (Schneider), nümunə 1 | silindrlər öndə, f/2 | 60.6 və 31.5 mm / 60.55 və 31.49 mm |

Müasir lensin künc işıqlılığı da uyğun gəlir: patentdə 45.1%, bizdə 44.3%.

Klassik lens əslində proyeksiya obyektividir. Onu götürdüm, çünki silindrlərin öndə olduğu quruluşun tam cədvəli açıqdır.

## Altı fərq

### 1. Streak bir xətt deyil

İki silindr arasında əks olunan işıq şaquli istiqamətdə fokusda qalır, üfüqi istiqamətdə yayılır. Nəticə 2160 piksel hündürlükdə 0.6–5.7 piksel qalınlığında xətdir.

- Xətt bir neçə **parçadan** ibarətdir. Lampa sağa gedəndə bəzi parçalar sola gedir, biri isə yerində qalır.
- Ən parlaq qısa parça lampanın yanında deyil, kadrın o biri tərəfindədir: yeri lampanın yerinin −0.98 mislidir.
- ZOLAQ-da isə xətt həmişə lampanın üstündə ən parlaqdır və iki tərəfə simmetrik sönür.

![Streak: hesablanmış lens, köhnə və yeni model](images/zolaq_real_streak.jpg)

Yuxarıda patent lensinin şüa hesabı, ortada köhnə model, aşağıda yeni modelin sınaq versiyası.

### 2. İkinci xətt

Sensordan qayıdan işıq silindrlərdən əks olunur və **kadrın əks hündürlüyündə** ikinci xətt verir. Lampa 0.30-dadırsa, xətt −0.30-dadır. ZOLAQ-da bu yoxdur. Gücü sensorun örtüyündən asılıdır, mən 5% əks olunma götürdüm.

### 3. Ghost-lar enli olmalıdır

Dairəvi səthlərin ghost-u sensorda dairəyə yaxındır, desqueeze onu **enli** edir. Hesabda eni hündürlüyündən 1.6–1.8 dəfə çoxdur. ZOLAQ onları hündür çəkir.

### 4. Kənar yumşaqlığı enli olmalıdır

- Əşya fokusdan kənardadırsa, ləkə **hündürdür** (2:1). ZOLAQ bunu düz edir.
- Lensin öz xətasıdırsa (əyri fokus sahəsi, kənar yumşaqlığı), ləkə **enlidir** (1:2). ZOLAQ bunu da hündür edir.

Buna görə real lensdə bokeh kadr boyu forma dəyişir: hündürlük/en nisbəti arxa planda mərkəzdə 1.57, yuxarıda 0.90, küncdə 0.78-dir. Ön planda sağ kənarda isə 8.8-ə çatır, yəni işıq nazik iynə olur. ZOLAQ-da nisbət hər yerdə 1.6–2.3 arasındadır.

![Bokeh: hesablanmış lenslər, köhnə və yeni model](images/zolaq_real_bokeh.jpg)

Kadrın altı yerində fokusdan kənar nöqtə: arxa və ön plan. "Sonra" sınaq versiyasıdır.

### 5. Breathing tərsdir

ZOLAQ-da fokus yaxınlaşanda hündürlük endən 4 dəfə çox dəyişir. Real lenslərdə **en daha çox dəyişir**:

| Arxa planın ölçüsü | En | Hündürlük |
|---|---|---|
| Klassik, sonsuzluqdan 1 m-ə | +14.8% | +5.9% |
| Müasir, sonsuzluqdan 0.74 m-ə | −7.2% | −4.0% |
| ZOLAQ indi, 1 m, Breathing 1 | +1.1% | +4.5% |

### 6. Mumps məsafədən belə asılıdır

Klassik lensdə hər iki istiqaməti kəskin saxlamaq üçün silindrlər sürüşür və sıxılma azalır. Üz enlənir:

| Fokus | 10 m | 5 m | 3 m | 2 m | 1.5 m | 1 m |
|---|---|---|---|---|---|---|
| Real klassik | 1.6% | 3.1% | 5.1% | 7.4% | 9.5% | 13.4% |
| ZOLAQ indi (Mumps 1) | 1.0% | 2.0% | 3.3% | 5.0% | 6.7% | 10.0% |

Müasir lens bunu demək olar ki, aradan qaldırır: 0.74 m-də üz 1.9% **nazik** çıxır.

Kənarda nazik üz mumps-dan yox, distorsiyadan gəlir: ən kənardakı üzün en/hündürlük nisbəti mərkəzdəkinin 0.77–0.81 mislidir. ZOLAQ bunu iki dəfə sayır.

### Kiçik fərqlər

- **Distorsiya:** ZOLAQ-ın düsturu real lensə ən çoxu 1.5% səhvlə oturur, bu, enli kadrın kənarında 38 pikselə qədərdir. Yeni düsturla 0.1%, təxminən 3 piksel.
- **Bokeh halqası:** arxa və ön planda tərs olmalıdır. Hesabda haşiyə/mərkəz parlaqlığı arxada 0.65–0.74, öndə 1.46–1.57-dir. ZOLAQ ikisində də eyni halqanı çəkir.
- **İşıq kəsilməsi:** göz bəbəyini həm ön, həm arxa şüşə kəsir. ZOLAQ bir tərəfdən kəsir.
- **Örtüyün rəngi:** streak-in rəngi örtüyün hansı dalğaya hesablandığından gəlir. 450–500 nm qırmızı-narıncı, 550 nm bənövşəyi, 600–700 nm mavi, örtüksüz şüşə lampanın öz rəngi. Örtüksüz şüşədə əks olunma örtüklüdən 3–62 dəfə güclüdür.

## Plan

Hər mərhələnin sonunda plugin işlək qalır.

**1. Lens Character seçimi.** Üç variant: Original, Real Classic, Real Modern. Köhnə 16 preset **Original**-da qalır və bit-bit eyni nəticə verir. Hazır layihələrinizdə heç nə dəyişmir.

**2. Həndəsə.** Yeni distorsiya düsturu, breathing və mumps cədvəldəki əyrilərlə.

**3. Bokeh.** Əşyanın bulanıqlığı ilə lensin öz xətası ayrı hesablanır. İki tərəfli kəsilmə, ön və arxa planda tərs halqa.

**4. Streak.** Parçalı quruluş, `Sensor Reflection` (ikinci xətt) və `Coating nm`. Sınaqda bu, yalnız əl ilə qoyulan lampada var. Kadrdakı real işıqlara tətbiq etmək ən çətin hissədir və Standard rejimi yavaşlada bilər.

**5. Ghost və parıltı.** Enli forma, yerləri hesablanmış cütlərdən.

**6. Presetlər və Fuse.** 4–5 yeni preset: gecə klassik, yaxın plan klassik, təmiz müasir, qarşı işıq, örtüksüz şüşə. Fuse paneli, təlimat, installer.

**7. Yoxlama.** Hər iki lensin rəqəmləri testə çevrilir. Məqsəd: distorsiya səhvi 0.3%-dən, breathing və mumps səhvi 1%-dən, bokeh ölçüsünün səhvi 15%-dən az.

## Nəyi bilmirik

- İki lens bütün anamorfiklər demək deyil. Konkret markanın (Cooke, Panavision) ölçüsü tapılmadı.
- Klassik patent lensinin şüşə diametrləri yazılmayıb, onları f/2-yə görə özüm hesabladım. Künclərdəki kəsilmə buna görə təxminidir.
- Klassik lensin yaxına necə fokuslandığı da yazılmayıb. İki istiqamətin ikisi də kəskin qalsın deyə silindrlərin və əsas lensin sürüşdüyünü götürdüm.
- Streak-in parlaqlığı lampanın real gücündən asılıdır. Videoda bu məlumat yoxdur, ona görə güc ayarı bədii qalır.
- Lampanın ətrafındakı parıltı hesablanmayıb. Enli olması həndəsədən çıxan nəticədir.
- Şaquli 9:16 kadr real lensdə enli kadrın ortasından kəsikdir, orada distorsiya demək olar ki, görünmür. ZOLAQ effekti kadrınızın öz kənarlarına yayır. Bunu belə saxlamağı təklif edirəm.
- Resolve-un içində heç nə yoxlanmayıb.

## Oxunmayan mənbələr

- Kawase, SIGGRAPH 2015, anamorfik effektlər: slaydların ünvanı işləmir (404).
- 3DEqualizer-in anamorfik distorsiya modelinin düsturları tapılmadı. Yalnız parametrlərin adı [Epic-in sənədində](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnamorphicDistortionParameters) var.
- [FlareSim](https://github.com/petermercell/flaresim_nuke) (Nuke, MIT lisenziyası) da streak-i silindrlərin əksindən hesablayır. Kodunu oxumamışam və işlətməmişəm.

## Hesablamanı təkrarlamaq

Kod `src/lens_lab` qovluğundadır:

```
python src/lens_lab/optics.py            fokus məsafələri, patentlə yoxlama
python src/lens_lab/measure.py           distorsiya, breathing, mumps, itilik
python src/lens_lab/bokeh.py <qovluq> B  bokeh
python src/lens_lab/streak.py <qovluq> B 0.4   streak parçaları
```
