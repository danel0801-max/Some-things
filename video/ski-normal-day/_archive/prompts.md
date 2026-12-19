# Промпты по планам: Gemini (кадр) → Claude (SDXL + мыло) → Kling (видео)

## Шаг 0. Листы реквизита и машины (делать до кадров)
Новый чат Gemini, прикрепить `keyframes/character_sheet.png` как образец стиля. Готовые листы сохранить как `keyframes/props_gemini.png` и `keyframes/car_gemini.png`. Claude прогонит их через SDXL и фильтр, проверит и сохранит как `keyframes/props_sheet.png` и `keyframes/car_sheet.png`.

**Реквизит:**
```
Image 1 is the style reference: match its exact rendering, the same game-like look, soft blurry low-resolution textures, the same plain light grey background and the same light from the upper left. Do not draw the character. Create a wide 16:9 prop reference sheet of his equipment, items laid out side by side with clear space between them, all at true relative scale:
1. A pair of red skis with white stripes and grey bindings, about 170 cm long, standing upright side by side.
2. Two straight black ski poles, about 125 cm long, with black handles, wrist straps and small round baskets near the tips, standing upright.
3. A bright red steel thermos about 30 cm tall with its red cup-lid screwed on. Next to it the same thermos with the lid removed, the lid placed beside it as a cup, steam rising from the open neck.
4. The same slim flat dark-grey ski backpack as on the character in image 1, shown from the front and from the side to show it is only about 10 cm thick, orange chest strap.
5. A sandwich wrapped in aluminium foil and a plain chocolate bar in a plain brown wrapper.
No logos, no text, no labels anywhere.
```
**Проверка:** лыжи примерно по нос взрослому (170 см), палки по грудь, термос и крышка одного красного цвета, рюкзак сбоку тонкий, надписей нет.

**Машина:**
```
Image 1 is the style reference: match its exact rendering, the same game-like look, soft blurry low-resolution textures, the same plain light grey background and the same light from the upper left. Do not draw the character. Create a wide 16:9 vehicle reference sheet with three views of the same car side by side: front three-quarter view, side view, rear view. The car: an old boxy white 1990s four-door SUV with black plastic bumpers, round headlights, slightly dirty with road salt along the lower doors, a black roof rack with a ski carrier on it holding a pair of red skis with white stripes, ski tips toward the rear of the car. No logos, no badges, no text, no license plate numbers.
```
**Проверка:** во всех трёх видах одна и та же машина; лыжи на крыше носками назад; значков и номеров нет.

---

## Как работать с каждым планом
1. **Gemini, новый чат на каждый план.** Прикрепить по порядку:
   - картинка 1 — кадр-основа `reference/base/NN_base.png`;
   - картинка 2 — `keyframes/character_sheet.png`;
   - картинка 3 — `keyframes/props_sheet.png` (реквизит: лыжи, палки, термос, рюкзак);
   - картинка 4 — `keyframes/car_sheet.png` (только для планов 4–7).
2. Вставить **общее начало** и сразу за ним **промпт плана**, одним сообщением.
3. Сохранить результат как `keyframes/NN_gemini.png` и написать Claude: «план NN готов». Claude прогонит его через SDXL и фильтр, проверит по пунктам и вернёт `keyframes/NN.png`.
4. **Kling:** Video Generation → Kling 4.0 Flash → **Keyframes** → стартовый кадр `keyframes/NN.png` → промпт Kling из этого файла → 720p, 5 с, без звука.
5. Готовый клип: `clips/NN_v1.mp4`, Claude разберёт его по кадрам.

**Порядок:** шаг 0 (реквизит и машина) → план 5 (главный по физике) → 4, 6, 7 → остальные по порядку.

---

## Общее начало (вставлять перед каждым промптом плана)
```
Edit image 1. Keep its exact rendering: the same dated 2006 console game graphics, blurry low-resolution textures, lighting style, colors, softness, camera angle and framing. Image 2 is the character reference: whenever the man appears, use exactly this character: fair skin, brown eyes, short dark brown hair, plain white ski helmet with orange goggles, red ski jacket with one wide orange zigzag band across the chest and navy lower half, sleeves red to the elbow and navy below, navy ski pants, white ski boots, plain black gloves, slim flat dark-grey backpack with an orange chest strap. Image 3 is the prop reference: skis, poles, thermos, backpack and food must look exactly like there. Image 4, if attached, is the car reference. Remove all text, captions, logos and brand marks. Change only the content described below, nothing else:
```

---

## План 1 · 0,0–1,8 · спит, рассвет · картинка + наезд в CapCut
**Gemini:**
```
1. Replace the surfer with the same young man sleeping in the same pose on the bed, wearing a plain grey long-sleeve thermal top and navy sleep pants, short dark brown hair on the pillow, a plain wool blanket.
2. The room becomes a cozy wooden cabin bedroom at sunrise: warm light stripes from the window fall across him, frost on the window glass, snowy fir trees outside the window.
3. Replace the surfboard on the wall with a pair of red skis with white stripes leaning against the wall. Replace the posters with plain framed mountain pictures, remove all packages with labels.
```
**Проверка:** полосы света идут от окна под одним углом, иней только на стекле, лыжи красные, их две.

## План 2 · 1,8–3,7 · ноги в носках, ботинки у печки · картинка + наезд
**Gemini:**
```
1. Replace the bare feet with the same feet in thick grey wool socks, walking across the wooden floor, one foot on the floor and one mid-step.
2. Replace the spider with a pair of white ski boots with black buckles standing on the floor next to a small black iron stove with a warm glow, drying.
3. Keep the warm morning light stripes on the floor.
```
**Проверка:** у каждой ступни своя тень в ту же сторону, что у ботинок; ботинок ровно два, белые.

## План 3 · 3,7–6,5 · кладёт термос в рюкзак · Kling
**Gemini:**
```
1. Replace the surfer with the same young man without helmet, short dark brown hair visible, wearing a plain grey long-sleeve thermal top, standing at the wooden table in the same pose.
2. Replace the folded towel and the spider with the slim flat dark-grey backpack lying open on the table, a bright red steel thermos with its cup-lid on top, a sandwich wrapped in aluminium foil and a plain chocolate bar in a plain brown wrapper next to it. His hand is reaching for the thermos.
3. Replace the surfboards on the rack with a few old skis in other colors (blue, yellow, black, none of them red) standing in a wooden rack. Remove the spider on the wall.
```
**Kling:**
```
the camera stays still, the man picks up the red thermos with one hand and puts it into the open backpack, then puts the foil sandwich and the chocolate bar in and zips the backpack closed, the backpack stays slim and flat, the thermos stays red and keeps its shape, the room and light do not change, keep the exact look, colors and softness of the first frame
```
**Проверка:** термос один, красный, не меняет размер; после застёгивания на столе ничего не осталось; рюкзак не раздулся.

## План 4 · 6,5–8,5 · лыжи в креплении на крыше · картинка + наезд (картинка 4 = машина)
**Gemini:**
```
1. The view is along the roof of the car from image 4, seen from its rear: a black roof rack with a ski carrier, and the pair of red skis with white stripes clamped in the carrier, running from the bottom of the frame to the top, ski tips toward the rear of the car (closest to the camera).
2. Replace the arm with a hand in a plain black glove pressing the carrier clamp closed; the red jacket sleeve is visible at the wrist.
3. The background is a snowy yard with fir trees in morning light.
```
**Проверка:** лыжи лежат в креплении носками **назад** (к камере), их две, крепление стоит на поперечинах.

## План 5 · 8,5–10,5 · машина едет · Kling ⚠ главный план по физике (картинка 4 = машина)
**Gemini:**
```
1. Replace the white pickup with the SUV from image 4, with the pair of red skis in the roof ski carrier, in the same position and angle.
2. The driver is the same young man without helmet, short dark brown hair, plain dark sunglasses without logos, red jacket.
3. Replace the red dirt road with a snowy road through a snow-covered fir forest, snow dust kicked up behind the wheels; replace the ocean and buildings with snowy mountains and fir trees.
```
**Kling:**
```
low tracking shot moving alongside the car at exactly the car's speed, the SUV drives forward on the snowy road, the wheels roll forward at a speed matching the car's motion, the tire tread is motion-blurred, trees and the roadside pass backwards, the near roadside faster than the distant forest, snow dust flies up and backwards from behind the wheels, the skis on the roof stay fixed in the carrier, the car's shadow moves with it, keep the exact look, colors and softness of the first frame
```
**Проверка:** колёса вращаются вперёд в темп движения; фон уходит назад; снег летит из-под колёс назад; лыжи неподвижны, их две.

## План 6 · 10,5–12,8 · машина въезжает на поляну · картинка + наезд (картинка 4 = машина, картинка 5 = готовый `keyframes/07.png`)
Это та же поляна, что на кадре 7, но камера смотрит в обратную сторону: на кадре 7 видна долина перед машиной, здесь видна другая сторона поляны со склоном и подъёмником. Поэтому солнце здесь слева (на кадре 7 справа). В плане 8 герой идёт к этому же подъёмнику.
**Промпт** (вместо общего начала используется этот полный текст):
```
Edit image 1. Keep its exact rendering: the same dated 2006 console game graphics, blurry low-resolution textures, lighting style, colors, softness, camera angle and framing. Image 2 is the character reference, image 3 is the prop reference, image 4 is the car reference. Image 5 shows the same snowy clearing a moment later, seen from behind the car and looking the opposite way. Remove all text, captions, logos and brand marks. Change only the content described below, nothing else:
1. Replace the car with the same SUV from image 4, in the same position at the bottom left, with the pair of red skis still clamped in the roof carrier, ski tips toward the front of the car. The car is driving into the open snowy clearing, fresh tire tracks in the snow behind it.
2. Replace the bay, beach and ocean with the other side of the same clearing: a ski slope covered in snowy fir trees with a chairlift line and its chairs going up the slope, the same style of distant white peaks, the same deep blue sky as in image 5. Bright midday sun from the left with hard shadows falling to the right.
```
**Проверка:** лыжи на крыше; следы шин позади; виден склон с подъёмником; пики и небо как на кадре 7; тени падают вправо.

## План 7 · 12,8–15,1 · обувается в багажнике · картинка + наезд (картинка 4 = машина)
**Gemini:**
```
1. Replace the surfer with the same young man sitting in the open rear of the SUV from image 4 (tailgate open), wearing the full outfit and the backpack, buckling his white ski boots with his hands, no helmet on yet: the white helmet with the orange goggles lies next to him, short dark brown hair visible.
2. Replace the biscuits and thermos with nothing; remove the kangaroo.
3. Behind him the pair of red skis stands upright stuck in the snow next to the car, and the roof carrier is empty. Replace the beach and sea with the snowy parking area, fir trees and mountains.
```
**Проверка:** крепление на крыше **пустое** (лыжи «переехали» в снег, а не раздвоились); шлем лежит рядом; рюкзак на спине; животных нет.

## План 8 · 15,1–16,8 · идёт к подъёмнику · Kling (картинка 4 = готовый `keyframes/07.png`)
Изменение сценария: вместо езды на кресле герой идёт к подъёмнику с лыжами на плече. Так ближе к кадру оригинала, а значит, стиль сохранится лучше. Кресельный подъёмник при этом виден впереди.
**Gemini:**
```
1. Replace the surfer with the same young man seen from behind, walking in white ski boots, white helmet on, goggles pushed up on the helmet, backpack on his back, carrying the pair of red skis clipped together on his right shoulder with the tips pointing forward and slightly down, two black ski poles in his left hand.
2. Replace the sand dune path with a packed snow path between snowy fir trees leading away from the snowy clearing of image 4 (the finished `keyframes/07.png`), with boot prints in the snow behind him; the distant white peaks and deep blue sky are the same as in image 4; ahead, on a fir-covered slope, a chairlift station and the chairlift going up the mountain.
```
**Kling:**
```
the camera follows behind him at walking speed, he walks forward in stiff ski boots with short steps, the skis stay on his right shoulder and keep their length, the poles stay in his left hand, his boots leave prints in the snow behind him, the chairlift chairs move slowly up the cable in the distance, keep the exact look, colors and softness of the first frame
```
**Проверка:** лыж две, носками вперёд; шаги короткие (в горнолыжных ботинках не шагают широко); следы остаются позади.

## План 9 · 16,8–19,0 · общий план спуска, вдалеке волк · Kling
**Gemini:**
```
1. Replace the wave with a huge steep untouched powder snow slope filling the same area, above a snowy fir forest.
2. Replace the surfer with the same young man, small in the frame, skiing down the slope in a long turn, body leaning into the turn, a white powder spray thrown outward from the turn, a clean ski track behind him.
3. Far below at the edge of the fir forest, a tiny grey wolf stands still, looking toward the skier, with a line of paw prints leading out of the forest.
```
**Kling:**
```
wide shot, the camera pans slightly to follow the skier, he skis down the powder slope in long smooth turns at a steady speed, the snow spray flies outward from each turn, his track stays in the snow behind him exactly along his path, far below the tiny wolf stays in place and only turns its head to follow him, keep the exact look, colors and softness of the first frame
```
**Проверка:** волк маленький и стоит на месте; след лыжника не пропадает; корпус наклонён внутрь поворота.

## План 10 · 19,0–22,2 · «снежная стена в камеру», пик · Kling (свой кадр, без основы из оригинала)
Решение 2026-12-12: в оригинале здесь труба волны, но для лыж это другой сеттинг, поэтому кадр свой. Камера стоит низко у снега ниже лыжника. Он едет прямо на камеру и перед ней закладывает резкий поворот, шлейф летит наружу от дуги, то есть в камеру, и закрывает экран белым. Это переход к плану 11.
Прикрепить: картинка 1 — готовый `keyframes/09.png` (стиль и тот же склон), 2 — персонаж, 3 — реквизит.
**Gemini:**
```
Create a new vertical 9:16 image in exactly the same graphics style as image 1: the same dated 2006 console game look, blurry low-resolution textures, warm hard sunlight from the right, the same snow, sky and fir trees. It is the same powder slope as in image 1, a moment later. Image 2 is the character reference: use exactly this character, red jacket with the orange zigzag band and navy lower half, navy pants, white boots, black gloves, white helmet and the slim dark-grey backpack. Image 3 is the prop reference: the red skis and black poles must look exactly like there.
Camera: very low, almost on the snow surface, downhill from the skier, looking up the slope.
The skier comes down the slope straight toward the camera at high speed and is just starting a hard turn about five meters in front of the camera: the orange goggles are down over his eyes, a black pole in each hand, both red skis parallel and tilted on their edges, knees bent, body leaning into the turn. Powder snow starts to spray up from his skis and flies outward from the turn toward the camera. Fresh ski tracks lead from the top of the slope down to him. Snowy fir trees on both sides, deep blue sky, sunlight sparkling in the flying snow crystals. No text, no logos.
```
**Kling:**
```
low camera on the snow, the skier rushes toward the camera and carves a hard turn right in front of it, his skis stay parallel on their edges, a big wall of powder spray flies outward from the turn straight toward the camera and covers the whole frame in white at the end, the camera does not move, keep the exact look, colors and softness of the first frame
```
**Проверка:** маска на глазах; лыжи параллельны и на канте; шлейф летит от лыж наружу от дуги (в камеру), а не вверх столбом; следы ведут сверху к лыжнику; солнце справа.

## План 11 · 22,2–27,3 · перерыв с термосом, вдалеке лиса · Kling
Изменение сценария: ракурс как в кадре оригинала (спереди, сидя), а не сбоку.
**Gemini:**
```
1. Replace the surfer with the same young man sitting on the snow at the edge of a slope in the same pose, helmet on with the goggles pushed up, gloves off and lying on the open backpack next to him.
2. In his right hand the red cup-lid of the thermos full of hot tea with thick white steam rising, clearly visible against dark green fir trees behind; in his left hand a sandwich in unwrapped aluminium foil. The bright red thermos without its lid stands in the snow next to him, steam rising from its open neck.
3. Replace the cafe, fridge, table, signs and surfboards with snowy fir trees and a slope; the pair of red skis stands upright stuck in the snow behind him.
4. Far below on an open snowfield, a tiny red fox stands looking up toward him, with a line of paw prints behind it.
```
**Kling:**
```
the camera stays still, he blows on the hot tea and drinks from the red cup-lid, thick steam keeps rising from the cup and from the open thermos the whole time and drifts gently sideways, his breath shows as vapor in the cold air, he takes a bite of the sandwich, far below the tiny fox trots a few steps, stops and looks up, keep the exact look, colors and softness of the first frame
```
**Проверка:** у термоса нет крышки (она в руке как кружка); пар весь план; руки без перчаток; перчатки на рюкзаке; лиса маленькая, со следами.

## План 12 · готов ✅ (`keyframes/12.png`, клип `clips/12_v1.mp4`, брать 2,0–3,8 с)

## План 13 · 29,1–31,5 · резкий поворот, вид сзади · Kling
**Gemini:**
```
1. Replace the surfer with the same young man seen from behind and slightly above in the same position, goggles down, backpack on, both poles in hands, carving a sharp turn on red skis with white stripes, both skis on edge at the same angle, knees bent, body leaning into the turn.
2. Replace the wave with a groomed snow slope, a deep carved trench behind the skis and a fan of snow spray thrown outward from the ski tails; snowy fir trees and blue sky behind.
```
**Kling:**
```
low close follow shot behind the skier at his speed, he carves the sharp turn and comes out of it, both skis stay parallel on edge, the snow spray flies outward from the tails, the carved trench stays behind him, the backpack sits tight on his back, keep the exact look, colors and softness of the first frame
```
**Проверка:** лыжи параллельны, на канте под одним углом; веер наружу от поворота; рюкзак не болтается.

## План 14 · 31,5–34,1 · прыжок · Kling
**Gemini:**
```
1. Replace the surfer with the same young man in the air in the same position against the deep blue sky, goggles down, backpack on, skis parallel and level under him with tips slightly up, arms spread with a pole in each hand, no twisting.
2. Replace the wave and water spray with a snow cornice edge below and a trail of snow falling from his skis.
```
**Kling:**
```
low angle shot following the jump in slight slow motion, he flies in a smooth arc up and then down, skis stay parallel and keep their length, no rotation, snow falls downward from the skis, keep the exact look, colors and softness of the first frame
```
**Проверка:** нет вращения; снег падает вниз; лыжи не меняют длину.

## План 15 · 34,1–37,0 · ЗАКАТ, едет по склону · Kling
**Gemini:**
```
1. Replace the two people with the same young man alone, medium shot from the side, skiing slowly across a gentle snow slope from left to right, goggles down, poles in hands, body slightly leaning into a wide turn.
2. Keep the sunset sky and the low orange sun exactly as in image 1 but replace the sea, beach and palm trees with snowy mountain ridges with pink-orange alpenglow and snowy fir trees in silhouette; long blue shadows on the snow; his snow spray glows orange in the backlight.
```
**Kling:**
```
side tracking shot moving alongside the skier at his speed, he glides across the slope in a slow wide turn, the low sun stays in the same place behind him, long shadows stretch toward the camera, the snow spray glows orange in the backlight, keep the exact look, colors and softness of the first frame
```
**Проверка:** солнце позади (полусилуэт, контровый свет); тени к камере; солнце не прыгает.

## План 16 · 37,0–40,4 · смотрит на закат со спины · картинка + наезд
**Gemini:**
```
1. Replace the man with the same young man seen from behind in the same position, standing still with skis on, poles resting in the snow, helmet on with goggles pushed up, backpack on his back.
2. Remove all other people, the boombox, balls and cars.
3. Replace the beach and sea with the edge of a ski slope above a snowy valley with fir trees and white mountain peaks; keep the big low orange sun and the sunset sky exactly as in image 1; his shadow falls toward the camera.
```
**Проверка:** солнце на той же стороне и высоте, что в плане 15; людей нет; рюкзак на месте.
