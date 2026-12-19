# Общий промпт для Gemini (версия 2, с 2026-12-12)

Заменяет прежний стиль. Старые кадры не используются, все картинки делаем заново.
Рабочие файлы: стиль 1 — `reference/original.mp4` (сёрфер), стиль 2 — `reference/example2/example2.mp4` (Швейцария), кадры из него лежат в `reference/example2/frames/`.

## Что такое наш стиль (общее у обоих видео-примеров)
| Что | Как выглядит |
|---|---|
| Формат | Вертикальный 9:16, без рамок, сканлайнов и интерфейса игры |
| Люди | Низкополигональные: простые угловатые фигуры, «кубические» кисти и ботинки, волосы цельными кусками, простые лица без мелкой мимики |
| Текстуры на людях и вещах | Размытые, низкого разрешения, рисунок ткани упрощён |
| Снег | Гладкий, простая заливка, мягкие голубые тени |
| Даль | **Чёткая и подробная**, как нарисованный фон в игре: видны хребты, сёла, озеро, подъёмники, ели. Без тумана и без размытия |
| Свет | Тёплое солнце, контраст, длинные тени, лёгкое свечение (bloom) вокруг ярких мест |
| Цвет | Насыщенный, тёплый, небо синее или золотое на закате |
| Картинка целиком | Чистая, как захват с консоли. Размыты только текстуры на близких предметах, даль всегда резкая |

## Чего в нашем стиле НЕТ (поэтому из файла `PS2_style_prompts.md` это не берём)
- формат 4:3, сканлайны и CRT-эффект: в обоих примерах кадр 9:16 и чистый;
- туман, скрывающий даль: в примерах даль, наоборот, самая чёткая часть кадра;
- низкий fps и шум в монтаже: в примерах плавное видео 24–25 к/с;
- мой фильтр мыла и SDXL: размывают даль и ломают детали, больше не используем.

## Структура промпта (каждый кадр)
1. **Роли картинок**: что взять из каждой прикреплённой картинки.
2. **СТИЛЬ**: блок ниже, без изменений.
3. **ГЕРОЙ**: из листа персонажа.
4. **КАДР**: камера, действие, место, время суток.
5. **ЛОГИКА**: реквизит, количество предметов, размеры, свет и тени.
6. **ИСКЛЮЧЕНИЯ**: без текста, логотипов и лишних людей.

## Атрибуты стиля (разбор крупным планом, 2026-12-12)
| Элемент | Как в примерах | Частая ошибка Gemini |
|---|---|---|
| Модели людей | Мало полигонов видно только по угловатому силуэту: плечи, локти, колени, кисти как «варежки» с простыми пальцами. Затенение **гладкое** | Рисует «low-poly арт» с видимыми плоскими треугольниками-гранями (так вышел наш прошлый лист) |
| Текстуры | Нарисованные от руки, низкого разрешения, со «встроенным» светом и складками, слегка размытые. Дерево и снег — повторяющаяся текстура | Чёткая реальная ткань со швами или однотонная заливка |
| Лицо | Простое, нарисованное текстурой, без пор, слегка блестит, мимики почти нет | Фотореалистичная кожа или мультяшное лицо |
| Волосы | Несколько цельных прядей-«лент» с рваными полупрозрачными концами | Настоящие волосы или гладкая «каска» |
| Одежда | Крупные цветовые блоки и простые полосы-аппликации, мешковатые прямые формы | Современная облегающая экипировка с мелкими деталями |
| Предметы и постройки | Коробки и цилиндры с небольшой фаской, обтянутые текстурой. Круглое (термос, колёса, стволы) — призмы из 6–8 граней, грани видны по контуру и по свету | Гладкие цилиндры как в современной графике |
| Снег | Гладкий, ровная заливка с лёгкой текстурой, голубые/сиреневые тени | Блестящие кристаллы, реальная фактура |
| Даль | Подробный нарисованный фон (matte painting): скалы, хребты, сёла, озеро, подъёмники. **Детальнее переднего плана**, резкий до горизонта, лишь лёгкая голубизна | Туман, дымка, размытие, боке |
| Свет | Низкое тёплое солнце (утро/вечер) или жёсткое дневное; длинные тени; тёплые блики и холодные тени; лёгкое свечение у ярких мест | Ровный студийный свет без теней |
| Цвет | Насыщенный, тёплые оранжевые света, синее небо | Бледная пастель |
| Кадр | Как в кат-сцене: камера на уровне глаз или за героем, без размытия глубины | «Фотографичные» ракурсы, боке |

## Блок СТИЛЬ (вставлять без изменений)
```
STYLE: a frame from a PlayStation 2 era 3D game cutscene, around 2004, vertical 9:16. People are low-polygon game models: the low polygon count shows only in angular silhouettes (blocky shoulders, elbows and knees, mitten-like hands with simple fingers, chunky boots), the shading on them is smooth, not faceted triangles. Hand-painted low-resolution textures with baked-in light and painted folds, slightly blurry; simple faces painted onto the head with little detail and a slight shine; hair made of a few textured strands with jagged semi-transparent ends. Clothes in big color blocks with simple stripes, baggy straight shapes. Buildings and objects are simple boxes and cylinders with small bevels covered in repeating textures; round objects (thermos, cups, wheels, poles, tree trunks) are low-poly prisms with only 6 to 8 sides: their outlines are polygonal with straight edges and each flat side catches the light with its own shade. Snow is smooth with simple shading and soft blue-violet shadows. The far background is a detailed painted matte backdrop, more detailed than the foreground: rock faces, ridges, forests, villages and lifts are sharp and readable all the way to the horizon, only a light bluish tint with distance, no fog, no haze, no blur; the blurriness is only in the textures of near objects. Warm sunlight with strong contrast, long shadows, warm highlights and cool shadows, a soft bloom glow on bright areas. Saturated colors. Clean console capture, no film grain. Not photorealistic, not modern CGI, not cartoon, not anime, not stylized faceted low-poly art, no realistic skin pores, no depth-of-field blur, no bokeh.
```

## Блок ИСКЛЮЧЕНИЯ (в конце каждого промпта)
```
No text, no subtitles, no captions, no HUD, no logos or brand names, no watermarks, no extra people unless described.
```

## Шаблон промпта кадра
```
Image 1 is the STYLE reference: copy only its graphics, rendering, light and colors, not its content. Image 2 is the CHARACTER sheet: the man must look exactly like this in face, hair, clothes and gear. Image 3 is the PROP sheet: skis, poles, thermos, backpack and helmet must look exactly like there.

[блок СТИЛЬ]

SHOT: [камера: где стоит, куда смотрит, насколько близко]. [Что делает герой, поза]. [Где это: передний план, средний, дальний]. [Время суток и откуда солнце].

LOGIC: [сколько каких предметов, где каждый, что надето, размеры относительно друг друга, куда падают тени].

[блок ИСКЛЮЧЕНИЯ]
```

## Какие картинки прикладывать как СТИЛЬ (картинка 1)
| Тип плана | Файл |
|---|---|
| Спуск, вид сзади, склон | `reference/example2/frames/style_9.0s.png` |
| Терраса, отдых, люди за столом | `reference/example2/frames/style_3.0s.png` |
| Вид на долину с балкона | `reference/example2/frames/style_10.5s.png` |
| Езда по снегу, техника | `reference/example2/frames/style_14.5s.png` |
| Вечер, огонь, ужин | `reference/example2/frames/style_18.0s.png` |
| Дом, машина, крупные планы | кадры сёрфера: `reference/base/NN_base.png` |

## Правила работы с Gemini (из опыта этого проекта)
- Одна картинка-стиль и один лист героя на кадр. Больше 4 картинок Gemini начинает путать.
- Писать, что есть, а не чего нет: «единственный рюкзак — на спине» работает лучше, чем «без второго рюкзака».
- Размеры задавать числами и сравнением: «ели 15 м, человек 1,8 м, лес ближе к камере».
- Исправления — одной фразой в том же чате, по одной-две правки за раз.
- Закладывать 2–3 генерации на кадр.
- Kling: Keyframes, 4.0 Flash, 720p, 5 с, без звука, 30 кредитов. Запреты пишутся в основной промпт, поля для негатива нет.


## Шаг 0. Лист персонажа заново (новый стиль, костюм как у лыжника из примера 2)
Костюм взят у лыжника, который едет спиной к камере (`reference/example2/frames/style_8.2s.png`, 8–9 с):
- свободная кирпично-красная куртка до бедра, тёмный воротник, на спине две светло-серые полосы-«галочки» от верха плеч наискосок к лопаткам;
- тёмная вязаная шапка с тёмно-бирюзовой полосой по краю (шлема нет);
- мешковатые штаны цвета тёмного графита, широкие прямые штанины;
- чёрные перчатки, тёмно-серые ботинки с белыми застёжками, красно-оранжевые лыжи, тонкие чёрные палки с кольцами.
Оставлено из нашего сценария (у лыжника в примере этого не видно): оранжевая маска (поднята на шапку, на спуске на глазах) и тонкий тёмно-серый рюкзак, в нём термос.

Прикрепить по порядку:
1. `reference/example2/frames/style_10.5s.png` — стиль моделей людей (крупно);
2. `reference/example2/frames/style_3.0s.png` — стиль горнолыжной одежды, снега и света;
3. `reference/example2/frames/style_8.2s.png` — дизайн костюма (лыжник спиной).

**Промпт шага 0:**
```
Image 1 and image 2 are the STYLE references: copy only their graphics, rendering, light and colors, not their content. Image 3 is the OUTFIT reference: the main skier seen from behind wears exactly the outfit our character must wear; copy his jacket, stripes, hat, pants, gloves and boots.

STYLE: a frame from a PlayStation 2 era 3D game cutscene, around 2004. People are low-polygon game models: the low polygon count shows only in angular silhouettes (blocky shoulders, elbows and knees, mitten-like hands with simple fingers, chunky boots), the shading on them is smooth, not faceted triangles. Hand-painted low-resolution textures with baked-in light and painted folds, slightly blurry; simple faces painted onto the head with little detail and a slight shine; hair made of a few textured strands with jagged semi-transparent ends. Clothes in big color blocks with simple stripes, baggy straight shapes. Warm sunlight with strong contrast, warm highlights and cool shadows, a soft bloom glow on bright areas. Saturated colors. Clean console capture, no film grain. Not photorealistic, not modern CGI, not cartoon, not anime, not stylized faceted low-poly art, no realistic skin pores, no depth-of-field blur.

SHEET: a wide 16:9 character reference sheet of one game character, four panels side by side at the same scale, all lit by the same warm sun from the upper right with short shadows on the snow:
1. Front view, full body, standing straight, arms relaxed slightly away from the body.
2. Left side view in exact profile facing left, full body.
3. Back view, full body, matching image 3.
4. Head-and-shoulders close-up from the front without the hat, to show the face and hair.
Background in every panel: plain smooth snow ground and a clean blue sky, nothing else.

CHARACTER (identical in every panel):
- Young man about 25, average height, slim athletic build.
- Fair pale skin, slightly rosy cheeks, brown eyes, straight dark eyebrows, clean-shaven, calm face.
- Short dark brown, almost black hair, a short fringe; in panels 1-3 only a little hair shows at the temples and neck under the hat.
- Panels 1-3: a dark charcoal knit beanie with a dark teal band around its lower edge. Orange mirrored ski goggles with a black frame and a plain black strap, pushed up onto the front of the beanie. Panel 4: no beanie, the goggles hang around his neck.
- Loose boxy brick-red ski jacket, hip length, dark collar, black zipper down the middle: on the back two light grey chevron stripes run diagonally from the top of each shoulder down toward the shoulder blades, exactly like in image 3; the same light grey stripes show on the top of the shoulders in the front and side views. Black cuffs.
- Baggy charcoal-black ski pants with wide straight legs covering the top of the boots. Dark grey ski boots with white buckles. Plain solid black ski gloves.
- Slim flat dark-grey ski backpack, about 15 liters, close to the upper back, no side pockets, no hip belt; two dark-grey shoulder straps joined across the chest by one thin dark-grey chest strap with a black buckle. Front view: both straps and the chest strap visible. Side view: the backpack is a thin flat shape. Back view: the backpack covers the middle of the back, the grey shoulder stripes stay visible above and beside it.
- Hands empty.

No text, no labels, no subtitles, no logos or brand names, no watermarks, no other people.
```
**Проверка листа:**
- [ ] Модели как в примерах: угловатый силуэт, гладкое затенение, без треугольных граней.
- [ ] Текстуры нарисованные, слегка размытые; лицо простое, без пор; волосы прядями.
- [ ] Костюм как у лыжника из примера: красная куртка с серыми «галочками» на спине, тёмная шапка с бирюзовой полосой, графитовые штаны, тёмные ботинки с белыми застёжками.
- [ ] Маска на шапке (в панели 4 на шее), рюкзак тонкий, серые полосы не закрыты рюкзаком полностью.
- [ ] Свет тёплый, тени есть, фон — снег и небо; во всех 4 панелях один человек.

## Шаг 0, попытка 3 (новый чат, жёстче по детализации)
Причина: попытки 1–2 вышли «как игра 2015 года» (чистое лицо, чёткая ткань), а правки в том же чате Gemini не применил. Теперь эталон детализации — крупные вырезки людей из примера, а не целые кадры.
Прикрепить: 1 — `reference/example2/frames/detail_people_terrace.png`, 2 — `reference/example2/frames/detail_people_balcony.png`, 3 — `reference/example2/frames/style_8.2s.png`.
```
Image 1 and image 2 are close-ups of characters from an old 2004 console game. Our character must have EXACTLY the same low level of detail and the same rendering as these people: the same simple heads with flat painted faces, the same blurry low-resolution clothing textures, the same blocky hands and boots, the same baked lighting. Treat them as the strict quality target, not as a loose inspiration. Image 3 shows the outfit: the main skier seen from behind wears exactly the clothes our character must wear.

RENDERING RULES:
- The character is an in-game model from a 2004 console game, not a digital painting and not modern concept art.
- Textures are low resolution, about 128 pixels across the whole jacket, visibly blurry and smeared; folds are painted into the texture, there are no sharp seams or stitches.
- The head is a simple shape; the face is a flat, low-resolution painted texture: simple eyes, a simple nose and mouth, almost no shading detail, a slight plastic shine.
- Hands are mitten-like blocks with the fingers merged together and a separate thumb.
- Boots and gloves are chunky simple shapes.
- Smooth shading with angular silhouettes, no visible flat triangles.
- Even the head close-up in panel 4 shows the same low-detail game model, just zoomed in, with blurry texture pixels visible.

SHEET: a wide 16:9 character reference sheet, four panels side by side at the same scale, warm sun from the upper right, short shadows on the snow, background plain smooth snow ground and clean blue sky:
1. Front view, full body, standing straight, arms slightly away from the body.
2. Left side view in exact profile facing left, full body.
3. Back view, full body, like the skier in image 3.
4. Head-and-shoulders close-up from the front without the hat.

CHARACTER (identical in every panel):
- Young man about 25, slim, fair skin, brown eyes, dark eyebrows, clean-shaven; short dark brown almost black hair made of a few chunky strands with a short fringe (in panels 1-3 only a little hair shows under the hat).
- Panels 1-3: dark charcoal knit beanie with a dark teal band at its lower edge; orange ski goggles with a black frame and plain black strap pushed up onto the front of the beanie. Panel 4: no beanie, goggles hanging around the neck.
- Loose boxy brick-red ski jacket, hip length, dark collar, black zipper; two light grey chevron stripes on the back running from the top of each shoulder down toward the shoulder blades, like in image 3; the grey stripes also show on the top of the shoulders from the front. Black cuffs.
- Baggy charcoal-black ski pants with wide straight legs over the boots. Dark grey ski boots with white buckles. Plain black gloves.
- A thin flat dark-grey ski backpack close to the upper back: only two shoulder straps and one thin dark-grey chest strap; nothing around the waist. In the side view it is a thin flat shape.
- Hands empty.

No text, no labels, no logos, no watermarks, no other people.
```

## Шаг 0 — итог
Лист персонажа принят 2026-12-12: `keyframes/character_sheet.jpg` (попытка 3). Мелочи, которые оставили: застёжки ботинок серые, спереди на плечах нет серых полос, солнце на листе слева.

## Шаг 0.1. Лист реквизита (новый стиль)
Прикрепить: 1 — `reference/example2/frames/detail_props_skis.png` (как в игре выглядят лыжи и предметы), 2 — `keyframes/character_sheet.jpg` (тот же стиль, рюкзак и масштаб человека).
```
Image 1 shows how skis and objects look in an old 2004 console game: copy exactly this low level of detail and rendering. Image 2 is our character sheet: use the same rendering, and the backpack must look exactly like the one on his back.

RENDERING RULES: in-game objects from a 2004 console game, not a digital painting, not modern CGI, not a product render. Simple shapes with small bevels, smooth shading, no visible flat triangles. Low-resolution, visibly blurry painted textures; any graphics on the skis are blurry color shapes, never readable letters. Warm sun from the upper right, short shadows on the snow, background plain smooth snow ground and a clean blue sky.

SHEET: a wide 16:9 prop reference sheet, items standing or lying on the snow side by side with clear space between them, ALL AT TRUE REAL-WORLD SCALE relative to each other (a 1.8 m man would reach the skis' nose height):
1. A pair of skis, 170 cm long, standing upright side by side: red top sheet with black tips and tails, light grey edges, simple blurry white graphics, grey bindings.
2. Two thin straight black ski poles, 125 cm long (about three quarters of the skis' height), black grips, wrist straps, small round baskets near the tips.
3. A bright red steel thermos, 30 cm tall (about one sixth of the skis' height), with its red cup-lid screwed on. Next to it the same thermos with the lid removed, the red cup-lid standing beside it like a cup, light steam rising from the open neck.
4. The slim dark-grey backpack from image 2, about 45 cm tall (about a quarter of the skis' height), once from the front and once from the side to show it is thin.
5. A sandwich wrapped in aluminium foil, 14 cm long, and a plain chocolate bar in a plain brown wrapper, 15 cm long: both tiny next to the skis, about the size of the thermos lid.

No text, no letters, no labels, no logos or brand names, no watermarks, no people.
```
**Проверка:** стиль как у листа героя; размеры по отношению к лыжам (палки 3/4, рюкзак 1/4, термос 1/6, еда как крышка термоса); на лыжах нет читаемых букв; термос и крышка одного красного цвета; рюкзак как на герое.

## Шаг 0.1 — итог
Лист реквизита принят 2026-12-12: `keyframes/props_sheet.jpg` (термос с ручкой, плоская крышка). На лыжах размытая белая графика похожа на буквы: в промптах планов писать «graphics on the skis are abstract stripes, no letters».

## Шаг 0.2. Лист машины (новый стиль)
Прикрепить: 1 — `reference/style/detail_old_car.png` (как в игре выглядит старая машина: текстура, колесо), 2 — `keyframes/v1_old/car_sheet.png` (только форма машины), 3 — `keyframes/props_sheet.jpg` (лыжи на крышу).
```
Image 1 shows how an old car looks in a 2004 console game: copy exactly this rendering, the low-resolution painted texture with dirt and wear, the simple tire and hubcap. Image 2 shows only the SHAPE of our car: copy its body shape, round headlights, black bumpers, roof rack and ski carrier, ignore its rendering. Image 3 shows our skis: the skis on the roof must look exactly like there.

RENDERING RULES: an in-game vehicle from a 2004 console game, not a modern render, not a product shot. Simple boxy body with small bevels and smooth shading; low-resolution, slightly blurry painted texture: off-white paint with grey road-salt dirt along the lower doors and a few small rust spots; windows are dark simple glass with a painted reflection. Wheels and tires are low-poly with polygonal outlines (about 12 sides), simple steel wheels. Warm sun from the upper right, short shadows on the snow, background plain smooth snow ground and a clean blue sky.

SHEET: a wide 16:9 vehicle reference sheet, the same car three times side by side at the same scale: front three-quarter view, side view (front to the left), rear view.
THE CAR: an old boxy white 1990s four-door SUV, about 4.8 m long, round headlights, black plastic bumpers, a black roof rack with a ski carrier; in the carrier the pair of skis from image 3, ski tips toward the front of the car. No badges, no logos, no letters on the car or the skis, blank license plates.

No text, no labels, no watermarks, no people.
```
**Проверка:** стиль как у машины из примера (текстура с грязью, простые колёса с гранями); форма как раньше; лыжи как на листе реквизита, носками вперёд; без значков и букв; во всех трёх видах одна машина.

## Шаг 0.2, попытка 2 (новый чат, без старого листа машины)
Причина: попытка 1 скопировала старый лист вместе с его чистой графикой (резкая грязь, идеально круглые колёса).
Прикрепить: 1 — `reference/style/detail_old_car.png`, 2 — `reference/example2/frames/detail_car.png`, 3 — `keyframes/props_sheet.jpg`.
```
Image 1 and image 2 are close-ups of cars from old 2004 console games. Our car must have EXACTLY the same low level of detail and the same rendering as these cars: the same blurry, smeared low-resolution painted textures, the same simplified wheels and tires, the same soft baked lighting. Treat them as the strict quality target, not as a loose inspiration; ignore the people and the brand of the car in image 2. Image 3 shows our skis: the skis on the roof must look exactly like there.

RENDERING RULES:
- An in-game vehicle from a 2004 console game, not a photo, not a modern render, not a product shot.
- Simple boxy body with small bevels and smooth shading; panel lines and door handles are only painted into the texture.
- Low-resolution texture, about 256 pixels across the whole car, visibly blurry and smeared: clean off-white paint with only a little grey road-salt dirt along the lower doors, no rust, no sharp scratches or crisp details.
- Windows are dark simple glass with a painted reflection.
- Wheels and tires are low-poly with polygonal outlines of about 12 sides; simple steel wheels painted as a texture.

SHEET: a wide 16:9 vehicle reference sheet, the same car three times side by side at the same scale, warm sun from the upper right, short shadows on the snow, background plain smooth snow ground and a clean blue sky: front three-quarter view, side view (front to the left), rear view.

THE CAR: an old boxy 1990s four-door off-road SUV, about 4.8 m long and 1.9 m tall: tall flat sides, an upright windshield, round headlights with orange turn signals below, a simple black grille, black plastic bumpers, a rear door with a vertical hinge, steel wheels. A black roof rack with a ski carrier; in the carrier the pair of skis from image 3, ski tips toward the front of the car. No badges, no logos, no letters on the car or the skis, blank license plates.

No text, no labels, no watermarks, no people.
```

## Шаг 0.2, попытка 3 (всё учтено заранее)
Прикрепить: 1 — `reference/style/detail_old_car.png`, 2 — `reference/example2/frames/detail_car.png`, 3 — `reference/style/car_shape_blurred.png` (утверждённая форма, специально размыта мной, чтобы не перетянуть её чистую графику), 4 — `keyframes/props_sheet.jpg`.
```
You get four images. Take from each ONLY what is listed:
- Image 1 (old car from a 2004 console game): take only how the paint texture and the wheel are rendered: blurry, smeared, low resolution, soft baked light. Do NOT take its rust, its heavy dirt, its colors, its body shape or its background.
- Image 2 (car from a 2004 console game): take only the rendering level: simple shapes, soft blurry textures, simple painted reflections. Do NOT take its shape, black color, chrome wheels, grille, badge or the people.
- Image 3: this picture is intentionally blurred; take ONLY the shape, proportions and layout of our car and its three views. Do NOT make the result blurry like it.
- Image 4: take ONLY the skis (red top, black tips and tails, light grey edges, grey bindings). Do NOT add the poles, thermos, backpack or food.

RENDERING RULES:
- An in-game vehicle from a 2004 console game: simple boxy body with small bevels, smooth shading, panel lines and door handles only painted into the texture.
- Low-resolution texture, about 256 pixels across the whole car, visibly soft: clean off-white paint, a little soft grey road-salt dirt only along the lower doors, no rust, no scratches, no crisp details.
- Windows are dark simple glass with one soft painted sky reflection.
- Tires and steel wheels are simple low-poly shapes, the tire outline slightly polygonal; the wheel holes are painted, not modeled.
- The skis on the roof have abstract stripes only, no letters.
- Not a photo, not a modern render, not a product shot, no depth-of-field blur.

SHEET: a wide 16:9 vehicle reference sheet: the same car three times side by side at the same scale, all wheels standing on the same ground line: 1) front three-quarter view showing the front and the left side, 2) side view with the front to the left, 3) rear view. Warm sun from the upper right, short soft shadows falling to the left on the snow. Background: plain smooth snow ground with a simple repeating game texture and a clean blue sky, nothing else.

THE CAR (identical in all three views, exactly the shape of image 3): an old boxy 1990s four-door off-road SUV, about 4.8 m long and 1.9 m tall, tall flat sides, upright windshield, two ROUND headlights with orange turn signals below them, a simple black horizontal-slat grille, black plastic bumpers, black side trim strip, a single rear door with a vertical hinge and a spare-wheel-free flat back, steel wheels.
ROOF: a black roof rack with two crossbars and a ski carrier clamp on them. In the carrier lies ONE pair of the skis from image 4, side by side, flat, along the length of the car. Each ski has one pointed black tip curved up and one flat square black tail; the tips point toward the FRONT of the car, the tails toward the rear.

No badges, no logos, no letters anywhere, blank white license plates. No text, no labels, no watermarks, no people, no other objects.
```
**Что учтено заранее:** ржавчина/грязь/форма из картинки 1 не берутся; бренд, цвет, хром и люди из картинки 2 не берутся; форма из картинки 3 размыта мной, чтобы не перетянуть её чистую графику, и прямо сказано не размывать результат; из картинки 4 только лыжи; лыжи — одна пара, нос и пятка различимы, носки вперёд, без букв; круглые фары (утверждённая форма); солнце справа, тени влево, как в кадрах сцен; один уровень земли для трёх видов.

## Шаг 0.2 — итог
Лист машины принят 2026-12-12: `keyframes/car_sheet.jpg` (попытка 3). Форма утверждённая, с круглыми фарами. Не попало: графика чище примеров, лыжи загнуты с обоих концов. Направление носков лыж прописывать в промптах планов 4–7.
