# PS2-стиль: промпты и правила для генерации

Контекст: делаем ролики с визуалом игр PlayStation 2 (2001–2004). Схема: картинка-первый кадр (Gemini / Nano Banana) → анимация (Gemini Omni или Kling) → монтаж (CapCut / DaVinci).
Промпты держим на английском — модели понимают их лучше.

## 1. Фото → персонаж PS2 (загрузить фото + промпт)

```
Use the uploaded photo as reference. Transform this person into a PlayStation 2 in-engine 3D cutscene character, 2001–2004 sixth-gen console graphics. Coarse low-poly mesh, blocky chunky hair, low-res blurry textures, Gouraud shading, soft bloom, slight dithering, aliased jagged edges, 480i CRT look. Same person, consistent facial features. Simple background. No text, no subtitles, no logos.
```

## 2. Сцена «скриншот из игры»

```
PS2-era 3D game screenshot style. Third-person view of [SUBJECT + ACTION] on a wet city street at night. Low-poly character, warped low-res textures, repeating textures, exaggerated reflections, blurred neon, soft fog, heavy bloom, jagged edges, CRT scanlines, 4:3.
```

## 3. Кат-сцена (первый кадр для видео)

```
PlayStation 2 story cutscene, RenderWare engine style, 2003. [SCENE DESCRIPTION]. Low-poly models, blocky hair, low-res textures, baked flat lighting, bloom, fog hiding the distance, slight aliasing, 480p, 4:3. No modern CGI, no realistic skin.
```

## 4. Анимация кадра (image-to-video: Gemini Omni / Kling)

Структура видео-промпта: длительность и стартовая поза → действие → фон/свет/UI → сохранение персонажа + правила PS2-графики → правила камеры.

```
5-second PS2-era 3D game cutscene starting from the reference image. [ACTION, e.g. the character turns and walks toward the camera]. Keep the same character and low-poly PS2 graphics throughout, low-res textures, bloom. Fixed cinematic camera, no cuts, no photorealism, no morphing.
```

## Словарь, который даёт PS2-вид

- Геометрия: low-poly, coarse mesh, blocky hair, simple background geometry (персонаж PS2 ≈ 3 000–5 000 полигонов)
- Текстуры: low-res textures, warped / repeating textures
- Артефакты: jagged edges / aliasing, dithering, banding
- Свет: heavy or soft bloom, fog, baked / Gouraud lighting, neon or fluorescent tint
- Экран: 480i/480p, 4:3, CRT scanlines
- UI (по желанию): health bar, minimap in corner, dialogue box, objective text

## Если выходит слишком современно

- Убрать «красивые» слова: детальная кожа, чистые края, фото-термины (85mm, bokeh), перегруженный фон
- Добавлять ограничения, а не детали: low-res, aliasing, scanlines
- Nano Banana любит вставлять лишние субтитры/HUD → писать «no text, no subtitles, no logos», если UI не нужен
- Лицо «уплывает» → исходное фото анфас по пояс, без резкого бокового света, не 4K RAW
- Менять по одному параметру за раз (bloom / scanlines / HUD)
- Закладывать 2–3 генерации на кадр

## Монтаж

4:3, разрешение вниз до 480p, лёгкий шум/CRT, низкий fps, HUD/субтитры кат-сцены, звуки меню PS2. Звук лучше добавлять в монтаже, а не генерировать — экономит кредиты.

## Бюджет (ориентир)

- Kling 3.0, 720p без звука: 30 кредитов за 5 с (со звуком 45); старые модели ~15 за 5 с. Брак не возвращается.
- MakeViral: Seedance 2.5 за 5 с — 29 кредитов в 480p, 63 в 720p; шаблоны 26–579 кредитов; пакет 100 кредитов = $9.99; брак возвращается.
- Плюс 30–50 % на переделки.
