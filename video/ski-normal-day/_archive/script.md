# «Обычный день лыжника» — сценарий для Kling

Референс: `reference/original.mp4` («Most normal day as an Australian surfer»), листы кадров `reference/sheet_*.jpg`.

## Решения по ролику
- Юмора нет. Город и страну не называем. Природа обычная: снежные горы, склоны и долины в заснеженных ёлках, глубокий снег.
- Животные только на дальнем плане, мелкие, как часть пейзажа: волк (план 9), лиса (план 11), лось (план 12). Они спокойно смотрят на героя и не подходят.
- Машина не из РФ: старый квадратный японский внедорожник 90-х. На крыше багажник с креплениями для лыж, в них лыжи.
- Перекус: чай из **красного термоса** и бутерброд в фольге с шоколадкой. Термос лежит в **маленьком плоском лыжном рюкзаке**, рюкзак на герое во всех планах на улице.
- Вечеринки нет. Финал: закат, герой стоит спиной к камере и смотрит на него.
- Музыка: «Sweet Reminder» (LOVI), накладываешь сам.

## 1. Разбор оригинала

**Стиль.** Графика игр эпохи PS2 (начало 2000-х): низкополигональные модели, простые текстуры, «пластиковая» кожа, запечённый свет, сочные цвета. Формат 9:16, 40 секунд.

**Темп.** 16 планов, в среднем около 2,3 с на план.
- 0–8,3 с: тихое вступление.
- С 8,3 с (машина трогается) вступает основная часть песни.
- С этого места каждая склейка приходится на удар (расхождение ±0,1 с).
- Темп я оценил примерно в 123 удара в минуту: один план длится около 4 долей. Сверь с метками битов в CapCut.

**Структура оригинала:** утро → сборы → дорога (вступает музыка) → вид на место → перекус → выход к споту → экшн общим планом → пик (труба волны) → пауза с едой → взгляд на спот → экшн 2 → прыжок → закат → финал на закате.

## 2. Реквизит и логика (сверять в каждом плане)

| Что | Как выглядит | Где находится |
|---|---|---|
| Рюкзак | Маленький плоский лыжный, тёмно-серый, оранжевые лямки, нагрудная стяжка | С 3 по 16 план: на спине. В плане 11 снят и лежит рядом на снегу |
| Термос | Ярко-красный, крышка служит кружкой | В плане 3 кладётся в рюкзак. В плане 11 достаётся, после этого убран обратно. В остальных планах его не видно |
| Бутерброд и шоколадка | Бутерброд в фольге, плитка шоколада | В плане 3 кладутся в рюкзак, в плане 11 съедаются |
| Лыжи | Красные, с белыми полосами | Планы 1–3: стоят в доме. 4–6: в креплениях на крыше, **носки назад**. С плана 7 на ногах или воткнуты в снег |
| Ботинки | Белые лыжные | Планы 1–2: сохнут у печки. С плана 7 на ногах (обувается у машины) |
| Шлем и маска | Белый шлем, оранжевая зеркальная маска | В езде маска на глазах. В паузах (11, 12, 16) поднята на шлем. За рулём шлема нет |
| Перчатки | Тёмные | Надеты на улице. В плане 11 сняты и лежат на рюкзаке |
| Палки | Две, чёрные | Всегда ровно две |
| Животные | Волк, лиса, лось. Мелкие, не больше 1/15 высоты кадра | Только в планах 9, 11, 12, на опушке или в долине, далеко за героем. Голова повёрнута к герою, за зверем тянутся следы в снегу |
| Время суток | — | Рассвет (1–4) → день (5–14) → закат (15–16). Солнце в пределах одного времени суток с одной стороны |

## 3. Как делаем на Kling Standard

**Бюджет.** 660 кредитов в месяц.
- **Kling (нужно движение):** планы 3, 5, 8, 9, 10, 11, 13, 14, 15. Всего 9 клипов по 5 с.
- **Картинка + плавный наезд в CapCut:** планы 1, 2, 4, 6, 7, 12, 16 (в оригинале они почти статичны). Это бесплатно.
- **Режим:** image-to-video, 5 с, без звука, Standard / 720p. Цену проверь в интерфейсе перед запуском.
- **Расчёт:** при ~20–40 кредитах за клип это 180–360 кредитов, остаток на переделки.
- Из каждого клипа берём лучшие 2–3 с.

**Порядок работы:**
1. **Лист персонажа и реквизита.** Герой спереди, сбоку и со спины, **обязательно с рюкзаком**. Отдельно на одной картинке: красный термос, рюкзак, лыжи. Подключаем оба листа ко всем генерациям (Elements / референс).
2. **Ключевые кадры** для всех 16 планов. Сверяем каждый с таблицей реквизита выше.
3. **Анимация в Kling** по стартовому кадру. Для плана 10 дополнительно задаём конечный кадр.
4. **Монтаж в CapCut:** склейки по меткам битов, по таблице времени ниже.

**Общий стиль (в каждый промпт):**
> recreate the exact graphics of the reference image: the same dated mid-2000s video game engine look, in-game screenshot, low-poly models with angular hands, jaw and shoulders, low-resolution photo-based textures stretched over flat surfaces, hair made of flat semi-transparent texture strips with jagged edges, shiny skin with simple specular highlights, hard direct sunlight with simple hard-edged shadows, flat ambient light, saturated colors, slightly soft blurry texture filtering, looks like a 2006 console game, vertical 9:16

**Персонаж (в каждый промпт, где он виден):**
> young man about 25, slim athletic build, fair pale skin with no tan, slightly rosy cheeks, brown eyes, clean-shaven, short dark brown almost black hair with a short fringe, plain matte white ski helmet with grey ear pads and thin black chin strap, no visor, orange mirrored goggles with black frame and plain black strap, 90s color-block ski jacket: red shoulders, hood and upper chest, one wide orange zigzag band across the chest, navy lower part, sleeves red to the elbow and navy below, black center zipper, baggy navy ski pants, white ski boots with four black buckles, plain solid black ski gloves, slim flat dark-grey 15-liter ski backpack close to the upper back with dark-grey shoulder straps and one thin orange chest strap, no side pockets, no hip belt, red skis with white stripes, two straight black ski poles

Вне дома (планы 1–2) из описания убираем рюкзак, шлем, перчатки и лыжи.

**Природа (в планы на улице):**
> classic snowy mountains, slopes and valleys covered with snow-laden fir and spruce trees, deep snow, sharp white peaks

**Негативный промпт:**
> realistic photo, morphing skis, merged skis, crossed skis, extra limbs, extra poles, extra fingers, missing backpack, text, logo, watermark, flicker

**Подпись** (по желанию, как в оригинале): `Most normal day as a skier`. Видна с 0 до 10,5 с, накладывается в CapCut.

## 4. Сценарий по планам

Формат: время · способ · камера · действие · промпт · **проверка логики и физики**.

### 1 · 0,0–1,8 · картинка + наезд
- **Камера:** статика, общий план, в монтаже наезд около 5%.
- **Действие:** спит в деревянном доме, рассвет, на стене висят лыжи.
- **Промпт:** `cozy wooden cabin bedroom at sunrise, the character sleeping on a bed under a wool blanket, frosted window with warm light stripes across him, red skis with white stripes leaning on the wall`
- **Проверка:** полосы света идут от окна под одним углом, иней только на стекле.

### 2 · 1,8–3,7 · картинка + наезд
- **Камера:** на уровне пола, статика.
- **Действие:** ноги в шерстяных носках идут по деревянному полу мимо лыжных ботинок, которые сохнут у печки.
- **Промпт:** `floor-level shot, feet in thick wool socks walking across a wooden floor, white ski boots drying next to a small iron stove, warm morning light`
- **Проверка:**
  - Одна нога на полу, другая в шаге.
  - Тени ног в ту же сторону, что и тени ботинок.

### 3 · 3,7–6,5 · Kling
- **Камера:** статика, средний план, стол у окна.
- **Действие:** кладёт в маленький плоский рюкзак красный термос, бутерброд в фольге и шоколадку, застёгивает молнию.
- **Промпт:** `medium shot at a wooden table by the window, the character packs a bright red thermos, a foil-wrapped sandwich and a chocolate bar into a small flat dark-grey ski backpack, then zips it closed`
- **Проверка:**
  - Предметы влезают в рюкзак, рюкзак после этого остаётся плоским и не раздувается.
  - Термос один и не меняет цвет.
  - После застёгивания на столе ничего не остаётся.

### 4 · 6,5–8,5 · картинка + наезд
- **Камера:** крупно, крыша машины.
- **Действие:** рука в перчатке защёлкивает лыжи в креплении багажника. Около 8,3 с вступает музыка.
- **Промпт:** `close-up of a gloved hand locking a pair of red skis into a ski carrier clamp on the roof rack of an old boxy 90s Japanese SUV, ski tips pointing to the rear of the car, snowy yard, morning light`
- **Проверка:**
  - Лыжи зажаты в креплении, скользящими поверхностями друг к другу, **носками назад**.
  - Крепление стоит на поперечинах багажника.

### 5 · 8,5–10,5 · Kling ⚠ главный план для проверки физики
- **Камера:** низко сбоку спереди, едет параллельно машине.
- **Действие:** внедорожник едет по заснеженной лесной дороге, лыжи на крыше, из-под колёс летит снежная пыль. Герой за рулём в тёмных очках, шлема нет.
- **Промпт:** `low tracking shot moving alongside an old boxy 90s Japanese SUV driving fast on a snowy road through a fir forest, red skis locked in the roof ski carrier, the character driving with sunglasses, snow dust kicked up behind the rear wheels, camera keeps the same speed as the car`
- **Проверка:**
  - Колёса крутятся вперёд в такт скорости машины, рисунок шины смазан.
  - Деревья проносятся назад, ближняя обочина быстрее дальнего леса.
  - Снег летит из-под колёс назад и вверх.
  - Лыжи на крыше неподвижны, носками назад.
  - Тень едет вместе с машиной.

### 6 · 10,5–12,8 · картинка + наезд
- **Камера:** статика, общий план.
- **Действие:** машина стоит на заснеженной парковке у подножия, лыжи на крыше, за ней склон и подъёмник.
- **Промпт:** `wide static shot, the old boxy SUV parked at a snowy parking lot at the base of a ski slope, red skis on the roof carrier, chairlift line climbing a mountain covered with snowy fir trees, deep blue sky`
- **Проверка:**
  - За машиной следы шин.
  - Машина стоит ровно на земле, колёса чуть утоплены в снег.

### 7 · 12,8–15,1 · картинка + наезд
- **Камера:** статика, средний план.
- **Действие:** сидит в открытом багажнике, застёгивает лыжные ботинки. Рюкзак на спине, шлем рядом. Лыжи уже сняты с крыши и воткнуты в снег у машины.
- **Промпт:** `medium shot, the character sitting in the open trunk of the SUV buckling his white ski boots, small flat backpack on his back, helmet next to him, red skis stuck upright in the snow beside the car, empty ski carrier on the roof`
- **Проверка:**
  - Крепление на крыше пустое: лыжи переехали в снег, а не раздвоились.
  - Застёжки ботинок на внешней стороне.

### 8 · 15,1–16,8 · Kling
- **Камера:** сзади-сбоку, едет вместе с креслом.
- **Действие:** едет на кресельном подъёмнике, рюкзак на спине, лыжи на ногах.
- **Промпт:** `tracking shot from behind and slightly to the side, the character riding a chairlift up a snowy mountain slope, small flat backpack on his back, skis on his boots hanging down, cable running straight uphill, snow-covered fir trees passing below`
- **Проверка:**
  - Трос натянут прямо, кресло висит вертикально.
  - Лыжи пристёгнуты к ботинкам.
  - Деревья внизу уходят назад медленно, со скоростью подъёмника.

### 9 · 16,8–19,0 · Kling
- **Камера:** широкий план, как с дрона, лёгкое панорамирование за героем.
- **Действие:** спускается по огромному склону с пухляком длинными дугами. Далеко внизу, у кромки ельника, стоит серый волк и медленно поворачивает голову вслед лыжнику.
- **Промпт:** `wide drone shot, the character skiing down a huge untouched powder slope above a snowy fir forest in long smooth turns, white powder spray trailing behind him, a clean track line left in the snow, bright blue sky, far in the background a small grey wolf stands still at the edge of the snowy fir forest and slowly turns its head to watch the skier pass`
- **Негатив к этому плану:** `wolf in foreground, wolf running, wolf approaching, wolf pack`
- **Проверка:**
  - Волк один, маленький, у края леса. Он не растёт, не подходит ближе и стоит на месте, двигается только голова.
  - Голова волка поворачивается в ту же сторону, куда едет лыжник.
  - За волком из леса тянется ровная строчка следов (волк ставит лапы след в след), а не следы из ниоткуда.
  - След идёт по его траектории и не пропадает.
  - Снег летит наружу от дуги.
  - Корпус наклонён внутрь поворота.
  - Скорость ровная.

### 10 · 19,0–22,2 · Kling (стартовый и конечный кадр) — ПИК
- **Камера:** близко перед лыжником, едет назад вместе с ним.
- **Действие:** облако пухляка накрывает героя по грудь, сзади солнце, он выныривает на свет.
- **Конечный кадр:** то же, облако позади, лицо на свету.
- **Промпт:** `close front tracking shot moving backwards with the skier, deep powder snow explodes over his chest and shoulders in a glowing white cloud, sun backlighting the snow crystals, small backpack straps visible, he crouches low and bursts out of the cloud into bright light`
- **Проверка:**
  - Снег летит от лыж вверх и медленно оседает.
  - Палок две.
  - Лямки рюкзака видны и на стартовом, и на конечном кадре.

### 11 · 22,2–27,3 · Kling (самый длинный план, спокойная пауза)
- **Камера:** статика, средний план, сбоку.
- **Действие:** сидит на снегу на краю склона над заснеженным ельником. Лыжи воткнуты рядом, рюкзак снят и открыт, перчатки лежат на нём. Наливает чай из красного термоса в крышку-кружку, пьёт, рядом бутерброд в развёрнутой фольге. **Над кружкой и горлышком термоса густой пар, при выдохе изо рта идёт пар.** Кружка в кадре на фоне тёмных елей, чтобы белый пар был хорошо виден.
- **Промпт:** `static side medium shot, the character sitting on the snow at the edge of a slope above a valley of snow-covered fir forest, skis stuck upright beside him, small backpack open next to him with gloves on top, he pours hot tea from a bright red thermos into its cup-lid, thick white steam rising from the cup and from the open thermos neck, clearly visible against the dark green fir trees behind, the steam drifts gently sideways in the light wind, he blows on the tea and drinks, his breath visible as vapor in the frosty air, a foil-wrapped sandwich on his knee, goggles pushed up on the helmet, far below on an open snowfield a small red fox trots slowly, stops and looks up toward him`
- **Негатив к этому плану:** `fox in foreground, fox close to the character`
- **Проверка:**
  - Лиса маленькая, далеко внизу. Она бежит в одну сторону, останавливается и поднимает голову к герою.
  - За лисой остаётся строчка следов.
  - Лиса не телепортируется и не раздваивается.
  - Кружка — это крышка того же термоса: у термоса нет крышки, пока он пьёт.
  - Струя чая льётся вниз, над кружкой поднимается пар.
  - Пар есть весь план, от налива до последнего глотка, а не только в первую секунду. Сразу после налива он гуще.
  - Пар идёт вверх и сносится ветром в ту же сторону, что и снежная пыль в кадре.
  - Из открытого горлышка термоса тоже идёт пар, пока крышка снята.
  - На выдохе изо рта виден пар, ведь на улице мороз.
  - Пар должен быть уже на ключевом кадре: если его нет на картинке, Kling его скорее всего не добавит.
  - Руки без перчаток.
  - Маска поднята.

### 12 · 27,3–29,1 · картинка + наезд
- **Камера:** через плечо.
- **Действие:** стоит на гребне, рюкзак снова на спине, смотрит на долину.
- **Промпт:** `over-the-shoulder shot, the character standing on a snowy ridge with small flat backpack on his back, goggles pushed up on the helmet, looking over a vast valley of snowy fir forest and white mountain peaks, wind blowing light snow off the ridge, a tiny moose standing in a clearing among fir trees far down in the valley, looking up at him`
- **Проверка:**
  - Лось крошечный, на поляне в долине, по масштабу соразмерен деревьям рядом: заметно ниже окружающих елей.
  - Рюкзак на спине, термоса не видно.
  - Снег сдувает в одну сторону.
  - Тень лежит от солнца.

### 13 · 29,1–31,5 · Kling
- **Камера:** низко сзади, близко, едет за ним (как FPV).
- **Действие:** резкий поворот на канте, веер снега.
- **Промпт:** `low close follow shot from behind, the character with small flat backpack carves a sharp high-speed turn, skis on edge cutting a deep trench, a fan of snow spray thrown outward from the ski tails`
- **Проверка:**
  - Обе лыжи на канте, параллельно.
  - Веер идёт наружу от поворота.
  - Тело в дуге, колени согнуты.
  - Рюкзак плотно сидит на спине и не болтается.

### 14 · 31,5–34,1 · Kling
- **Камера:** снизу, ведёт за прыжком.
- **Действие:** прямой прыжок с карниза, без вращений.
- **Промпт:** `low angle shot following the jump, the character launches straight off a snow cornice into deep blue sky, skis parallel, arms spread, small backpack on his back, a trail of snow falling from the skis, slight slow motion`
- **Проверка:**
  - Полёт по дуге.
  - Снег с лыж падает вниз.
  - Лыжи не меняют длину.
  - Носки лыж приподняты к приземлению.

### 15 · 34,1–37,0 · Kling — ЗАКАТ НА СКЛОНЕ
- **Камера:** сбоку, едет параллельно, солнце за героем.
- **Действие:** спокойно спускается длинными дугами на фоне розово-оранжевого заката.
- **Промпт:** `side tracking shot at sunset, the character skiing down a slope in slow wide turns, low orange sun behind him, pink alpenglow on the white peaks, long blue shadows on the snow, snow spray glowing orange in the backlight`
- **Проверка:**
  - Солнце позади: герой полусилуэтом, по краям контровой свет.
  - Тени длинные и направлены к камере.
  - Снежная пыль светится только против солнца.

### 16 · 37,0–40,4 · картинка + наезд (финал)
- **Камера:** статика, со спины, очень медленный наезд.
- **Действие:** стоит на краю склона спиной к камере, лыжи на ногах, палки опущены, смотрит на закат над ельником и горами.
- **Промпт:** `back view of the character standing still at the edge of a ski slope with skis on, poles resting in the snow, small flat backpack on his back, goggles pushed up on the helmet, watching a huge orange sunset over snowy fir forest and white mountain peaks`
- **Проверка:**
  - Солнце с той же стороны и на той же высоте, что и в плане 15.
  - Тень героя падает к камере.
  - Рюкзак на месте.

## 5. Финальная проверка
- [ ] Персонаж одинаковый во всех 16 планах.
- [ ] Реквизит по таблице раздела 2: рюкзак, термос, лыжи, маска, перчатки.
- [ ] Время суток по порядку, солнце не прыгает.
- [ ] Направление езды не меняется между планами 9, 13, 14 и 15.
- [ ] Лыжи, палки и пальцы целые: смотреть покадрово.
- [ ] Склейки на долях песни, музыка вступает на 8,3 с.
- [ ] Животные только в планах 9, 11 и 12, мелкие, на дальнем плане, со следами, смотрят на героя.
- [ ] Нет логотипов и надписей, кроме подписи.

## 6. Шаг 0: листы персонажа и реквизита (делать первыми)

**Персонаж: три отдельные картинки вместо листа** (каждая 9:16, в одной сцене, при жёстком солнце). Лист на сером фоне Kling всегда рисует как современный студийный рендер.

Референс стиля: `reference/style/clean_face_13.4s.png` (лицо и волосы) и `reference/style/clean_28.2s.png` (свет и небо). Брать **только** кадры с пометкой `clean_`: в кадрах `text_brand_` есть надписи и логотипы.

Общая часть для всех трёх:
> recreate the exact graphics of the reference image: the same dated mid-2000s video game engine look, in-game screenshot, low-poly models with angular hands, jaw and shoulders, low-resolution photo-based textures stretched over flat surfaces, hair made of flat semi-transparent texture strips with jagged edges, shiny skin with simple specular highlights, hard direct sunlight with simple hard-edged shadows, flat ambient light, saturated colors, slightly soft blurry texture filtering, looks like a 2006 console game, vertical 9:16, full body shot of a young man about 25 standing on packed snow at a ski resort parking lot in bright midday sun, snowy fir trees and white mountain peaks behind, deep blue sky. young man about 25, fair pale skin with no tan, slightly rosy cheeks from the cold, short neat dark brown hair in a classic everyday haircut, brown eyes, 90s retro color-block ski jacket: solid red shoulders and hood, one wide orange zigzag band across the chest, solid navy lower half and sleeves below the elbow, baggy navy ski pants, white ski boots with four black buckles, tiny slim flat dark-grey ski backpack only 5 cm thick, like a hydration pack, sitting high between the shoulder blades, two orange shoulder straps joined by a single thin chest strap, nothing at the waist, holding a white helmet with orange mirrored goggles by its strap in his right hand, black gloves

В конце дописать одно из трёх:
- спереди: `, facing the camera, arms relaxed`
- сбоку: `, seen from his left side in exact profile, the backpack visible as a thin flat shape on his back, the helmet partly visible behind his right leg`
- со спины: `, seen from directly behind, the backpack fully visible between the shoulder blades, the helmet hanging from his right hand`

**Лист реквизита** (картинка 16:9):
> prop sheet, mid-2000s video game 3D props, low-poly, low-resolution photo-based textures, simple specular highlights, on plain light-grey background, neatly laid out: a bright red steel thermos with cup-lid, a tiny slim flat dark-grey ski backpack only 5 cm thick with orange straps, a pair of red skis with white stripes, two black ski poles, white ski boots, white helmet with orange mirrored goggles, foil-wrapped sandwich, chocolate bar

**Проверка:** графика как в оригинале (угловатые руки, размытые текстуры, жёсткие тени), волосы тёмные (референс может «перекрасить» в блондина), кожа светлая, без загара, волосы короткие тёмные, а не светлые и не длинные. Кроме того, во всех трёх ракурсах одна и та же одежда, рюкзак виден на виде сбоку и сзади, у термоса есть крышка-кружка, лыж ровно две.

## 7. Если стиль не переносится (проверено: v2 с референсом не сработал)
Генерация с нуля в Kling Image 4.0 со стилевым референсом даёт современный рендер. Поэтому ключевые кадры делаем **редактированием кадров оригинала**: берём кадр из `reference/style/clean_*.png` и просим заменить содержимое, сохранив графику.
1. Kling: режим редактирования картинки (Edit / Omni), исходник — кадр оригинала.
2. Если Kling не справится: Gemini (Nano Banana), бесплатно в приложении Gemini или в Google AI Studio. Он хорошо меняет содержимое и при этом сохраняет стиль картинки.
3. Первый удачный кадр с нашим героем становится исходником для следующих: каждый новый план редактируем уже из него. Так держится и стиль, и персонаж.
4. Видео в Kling делаем из этих кадров. Image-to-video сохраняет вид стартового кадра, так что стиль нужно добиться только на картинках.


## 8. Персонаж: финальная спецификация (Gemini, лист с 4 видами)
Эта спецификация главнее всех описаний героя выше. Генерация в Gemini, прикрепить `reference/style/clean_28.2s.png` как референс стиля.

```
Use the attached image ONLY as the reference for graphics style, not for the character or scene. Create a wide 16:9 character reference sheet.

STYLE (match the reference exactly): dated mid-2000s video game graphics, low-poly angular models, blurry low-resolution photo-based textures, shiny skin with simple specular highlights, hard directional light with hard-edged shadows, warm color grading, slightly soft upscaled look. It must look like a character model from a 2006 console game, not a modern render.

LAYOUT: plain light grey background, no scenery. Four panels side by side showing the same character at the same scale, one hard light from the upper left in every panel:
1. Front view, full body, standing straight, arms relaxed slightly away from the body.
2. Left side view in exact profile facing left, full body.
3. Back view, full body.
4. Head-and-shoulders close-up from the front WITHOUT the helmet, to show the face and hair.
In panels 1-3 the whole figure from the top of the helmet to the soles of the boots is visible, feet on the same line.

CHARACTER (identical in every panel):
- Body: young man about 25, average height, slim athletic build.
- Face: fair pale skin with no tan, slightly rosy cheeks from the cold, brown eyes, straight dark eyebrows, clean-shaven, calm neutral expression.
- Hair: short dark brown, almost black, classic everyday haircut, short on the sides, slightly longer on top, short fringe over the forehead.
- Helmet (panels 1-3): plain matte white ski helmet with small vents on top, grey ear pads, thin black chin strap buckled under the chin. No visor, no brim, no cap under the helmet.
- Goggles: orange mirrored lens, black frame, plain black strap around the helmet, pushed up onto the front of the helmet. In panel 4 the goggles hang around his neck.
- Jacket: 90s retro color-block ski jacket, hip length, high collar, hood folded down behind the neck. Shoulders, hood and upper chest solid red. One wide orange zigzag band across the chest from side to side. Everything below the band solid navy blue. Sleeves red from shoulder to elbow and navy from elbow to wrist. Black zipper down the center front, black elastic cuffs.
- Pants: baggy navy blue ski pants, the same navy as the jacket, covering the top of the boots.
- Boots: white ski boots, four black buckles on each boot.
- Gloves: plain solid black ski gloves with no white parts and no stripes.
- Backpack: slim flat dark-grey ski backpack, about 15 liters, thin and sitting close to the upper back, one zipper, no side pockets, no hip belt. Two dark-grey padded shoulder straps over the shoulders, joined across the chest by one thin orange chest strap with a black buckle. Front view: both straps and the chest strap visible. Side view: the backpack is a thin flat shape on the back. Back view: the backpack fully visible.
- Hands: empty, relaxed at his sides, no poles and no skis.

No logos, no brand marks, no text, no labels, no watermarks anywhere.
```

**Проверка листа (по пунктам):**
- [ ] Стиль как у игры 2006 года, а не современный рендер.
- [ ] Лицо, рост и одежда одинаковые во всех 4 панелях.
- [ ] Шлем белый, без козырька, ремешок под подбородком. Маска на шлеме, а в панели 4 на шее.
- [ ] Куртка: красный верх, одна оранжевая зигзаг-полоса, синий низ, рукава до локтя красные, ниже синие.
- [ ] Перчатки полностью чёрные. Ботинки белые, по 4 чёрные застёжки.
- [ ] Рюкзак тонкий: две лямки и оранжевая грудная стяжка спереди, сбоку плоский, нет пояса и боковых карманов.
- [ ] В руках ничего нет, логотипов и надписей нет.

## 9. «Мыло» как в оригинале — фильтр, а не промпт
Генераторы рисуют резко, поэтому мягкость оригинала добавляется фильтром `tools/ps2_look.py`. Он делает картинку как кадр игры, отрисованный в низком разрешении и растянутый: мягкие края, лёгкая пересветка-ореол, тёплые тона, контрастные «консольные» цвета.
- Применять к каждому ключевому кадру **перед** загрузкой в Kling:
  `~/.venvs/print3d/bin/python tools/ps2_look.py keyframes/12.png keyframes/12_ps2.png --width 1080`
- Настройки: `--scale` — чем меньше, тем мягче (по умолчанию 0.5); `--bloom` — ореол (0.25); `--warm` — тёплый тон и контраст (1.0).
- Пример до и после: `keyframes/_tests/ps2_look_compare.jpg`.
- Текстуры и жёсткий свет фильтр не добавит. Их задаём промптом и кадром-референсом из оригинала.

## 10. Конвейер для каждого кадра (утверждено)
1. **Gemini.** Генерация кадра. Прикрепить `keyframes/character_sheet.png` (кто в кадре) и подходящий `reference/style/clean_*.png` (стиль и свет), промпт плана из раздела 4. Формат 9:16.
2. **Claude.** Кадр кладётся в `keyframes/NN_gemini.png`, затем:
   - SDXL + PS1Redmond, сила 0.35, LoRA 0.9: `~/.venvs/sd/bin/python tools/sd_restyle.py keyframes/NN_gemini.png keyframes/_tests/sd --prompt "..." --strength 0.35 --lora 0.9`
   - фильтр мыла: `tools/ps2_look.py ... --scale 0.55` (0.4 слишком размывает даль; с плана 5)
   - проверка логики и реквизита по разделам 2 и 4.
3. **Kling.** Видео из готового кадра `keyframes/NN.png`.

Лист персонажа: `keyframes/character_sheet.png`, утверждён 2026-12-12 (Gemini → SDXL 0.35 → фильтр). Сила выше 0.35 ломает дизайн героя.

## 11. Изменения сценария при переходе на кадры-основы (2026-12-12)
Готовые промпты по всем планам лежат в `prompts.md`. Каждый кадр делается редактированием кадра оригинала из `reference/base/NN_base.png`.
- **План 8:** вместо езды на кресельном подъёмнике герой идёт к подъёмнику с лыжами на правом плече, подъёмник виден впереди. Так композиция совпадает с кадром оригинала (идёт со спины).
- **План 11:** ракурс спереди сидя, как в кадре оригинала, а не сбоку.
- **План 3:** в стойке стоят чужие лыжи других цветов, чтобы красных пар не стало две.
- **Видео:** Kling 4.0 Flash, режим Keyframes, 30 кредитов за клип. Поля для негатива нет, ограничения пишутся в основной промпт.
