"""Build the JSON prompts for Gemini: one master style + series bible, plus one scene per plan.

Run:  ~/.venvs/print3d/bin/python -I json/build_prompts.py
Writes json/style_master.json and json/plan_NN.json (master + scene merged, ready to paste).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent

MASTER = {
    "style_name": "PS2-era everyday ski day in the Alps",
    "usage": "Paste the whole JSON into Gemini together with the attached images listed in 'reference_images'. Only 'reference_images' and 'scene' change from plan to plan.",

    "prompt_template": "Early 2000s PlayStation 2 video game cutscene screenshot, in-game 3D render, rendered exactly like the attached style frames from the original video and like the attached character and prop sheets: hand-painted game textures with painted cloth folds and slight wear, smooth painted shading on skin, hair as chunky painted strands, low-poly silhouettes, baked lighting with soft shadows and gentle bloom, a painted game backdrop in the distance, natural colors, game camera, vertical 9:16 frame",

    "medium": {
        "type": "in-game screenshot of a 3D video game cutscene",
        "era": "2002–2006, Sony PlayStation 2 / early Xbox generation",
        "main_style_reference": "the base frame (image 1) and any attached frames from the original video ARE the target rendering: copy their texture resolution, painted textures, wear, shading and lighting look exactly; only the content changes",
        "feel": "nostalgic, everyday ski day seen through old console graphics",
        "not": "not a photo, not modern AAA graphics, not a digital painting, not an illustration, not a picture postcard, not concept art, not a cartoon, not anime, not pixel art, not faceted low-poly art"
    },

    "characters": {
        "geometry": "low polygon count shown only in the silhouette: angular shoulders, elbows and knees, chunky boots; hands are simplified game hands exactly like on the character sheets, fingers together, smooth shading, the same skin tone as the face",
        "faces": "exactly the face from the character sheet: painted features on the texture, calm expression, smooth shading",
        "hair": "a few chunky painted strands, as on the character sheet",
        "clothing": "one texture per garment as on the sheets, folds and seams painted on, slight painted wear, matte fabric",
        "pose": "slightly stiff animation-frame poses",
        "skin": "smooth shading, no pores; skin tone exactly as on the character sheet (our hero has fair skin, not tanned, no blush)"
    },

    "props_and_architecture": {
        "geometry": "simple boxy meshes with small bevels, chunky wooden furniture",
        "round_objects": "small round objects (thermos, cups, candles, jars, poles, lamps, stovepipes) are low-poly prisms with 6 to 8 flat sides; car wheels have 12 sides",
        "textures": "low-resolution hand-painted textures like in the original video: wood logs and planks with painted grain and slight grime, snow, stone; graphics on the skis exactly as on the prop sheet",
        "materials": "mostly matte; glass uses fake reflections; metal is flat grey with a cheap specular highlight"
    },

    "environment": {
        "background": "a painted game backdrop like in the original video: readable snowy mountains, fir forests and a valley in simple painted textures; fir trees as simple textured game models or cards; never a fluffy picture-postcard illustration",
        "background_sharpness": "the distance stays readable to the horizon, no fog, no haze, no depth-of-field blur",
        "midground": "valley with a small alpine village, fir forests as simple game trees",
        "terrain": "smooth snow slopes with soft painted shading, ski tracks as texture decals, sparse tiny skier figures in the distance only when the scene asks for them"
    },

    "lighting": {
        "model": "baked pre-computed lighting with soft, slightly blurry shadows; no ray tracing; no ambient occlusion detail",
        "effects": "gentle bloom around the sun and bright snow, warm glow from windows and fire; no lens dirt",
        "contrast": "medium, shadows lifted, never crushed to black",
        "sun_side": "outdoors the sun is on the RIGHT side of the frame and shadows fall to the left, in every outdoor scene of the series unless the scene says otherwise"
    },

    "lighting_presets": {
        "sunrise_interior": "early morning: low warm golden sun shining through the window, sharp-edged warm light stripes on the bed, walls and floor, the rest of the room in soft cool shadow",
        "bright_alpine_day": "clear blue sky with a few thin clouds, crisp white snow, warm sunlight on the peaks",
        "golden_hour": "low sun near the horizon, orange-peach sky, pink alpenglow on snowy peaks, long warm shadows on the snow",
        "blue_hour_dusk": "deep indigo-violet sky, mountains in cool blue-lavender light, warm orange light from windows and fire"
    },

    "color_palette": {
        "snow_and_peaks": ["#BCB6BB", "#E8E4EC", "#8A808D"],
        "wood_and_stone": ["#472B22", "#825A44", "#3E2017"],
        "forest_and_valley": ["#435349", "#4B6154", "#717665"],
        "sky_day": ["#4F7FC8", "#8CB4E6"],
        "sky_sunset": ["#F09C52", "#D89D6B", "#CFA995"],
        "accents": "hero jacket brick red #B03A2E, ski red #C0241E, thermos bright red #D2261E",
        "grading": "natural, slightly muted colors like the original video, warm only where the sun hits, mild console-era color compression"
    },

    "camera": {
        "aspect_ratio": "9:16 vertical",
        "resolution_feel": "native ~640x480 upscaled to 720x1280: soft edges and slight aliasing on near objects, light texture blur; the distant backdrop stays sharp",
        "lens": "wide game FOV around 60–75°, no depth-of-field blur, no bokeh",
        "composition": "when editing a base image, keep its exact camera angle and framing"
    },

    "series_bible": {
        "hero": "one European man of about 25, slim, a long oval face, a defined jaw, even fair skin, brown eyes, straight dark eyebrows, clean-shaven, short very dark brown almost black hair with a fringe of chunky strands; home outfit: plain mid-grey long-sleeve top with a round neck and ribbed cuffs, dark navy pajama pants, grey wool socks with a white band; outdoor outfit: dark charcoal knit beanie with a dark teal band, orange ski goggles with black frame and plain black strap, loose boxy brick-red ski jacket with two light grey chevron stripes on the back from the top of each shoulder toward the shoulder blades, dark collar, black zipper, baggy charcoal-black ski pants, dark grey ski boots with light buckles, plain black gloves, thin flat dark-grey backpack with two shoulder straps and one dark-grey chest strap, nothing around the waist. Always exactly as on the character sheet.",
        "skis_and_poles": "one pair of skis, 170 cm: red top sheet, black pointed tips and black tails, light grey edges, grey bindings, the same white graphic as on the prop sheet; two thin straight black poles, 125 cm, black grips, wrist straps, small round baskets",
        "thermos": "one bright red steel thermos, 30 cm, straight-sided, flat-topped red cup-lid, small side handle; the cup-lid is used as the cup",
        "food": "a sandwich in aluminium foil and a plain chocolate bar in a plain brown wrapper",
        "car": "one old boxy off-white 1990s four-door SUV, round headlights with orange turn signals, black horizontal-slat grille, black bumpers and side trim, black roof rack with a ski carrier; ski tips toward the front of the car",
        "house": "a small alpine log chalet: walls of thick round natural-brown weathered pine logs, a plank ceiling with dark beams, plank floor with a wool rug, a small black cast-iron wood stove, small square double wooden windows with a cross-shaped frame, frost on the glass edges, snow on the outside window sill. It is ONE room seen from different sides, always built the same way: the same round natural-brown logs, the same plank floor, the same wood of the furniture, the same warm morning light from the one window. Layout of the bedroom: the bed stands with its headboard against the window wall, the window above and to the side of the headboard; on the wall to the left of the bed: the skis, two mountain pictures and the desk with the TV; on the wall opposite the bed: the black wood stove with its pipe, the boots drying near it, the gloves on a string above it, a firewood basket, hooks with the red jacket and the beanie, a small shelf with a kerosene lamp and a tin mug; a worn red and grey rug in the middle of the floor. The entrance hall of the same chalet: the same logs, plank floor, plank ceiling with dark beams and warm morning light; a sturdy wooden table; a wooden wall rack with several old skis of other colors (blue, yellow, black, never red); the front door, half open to a snowy bright morning",
        "landscape": "snowy alpine mountains with sharp white ridges, snow-covered fir forests, a valley with a small village; the same landscape all day",
        "ski_area_map": "One small ski area, always the same (map: map/resort_map.svg). The road from the valley, where the hero's chalet is about ten minutes away, ends at a flat snowy parking lot at the foot of the slope. North of the parking a trampled path between fir trees leads to the lower station of chairlift 1; west of the lower station stands a log cafe hut with a smoking chimney; east of it a small wooden ticket and rental hut; no signs with text anywhere. Chairlift 1 goes up the first slope to a middle station on a wide snowy shoulder of the mountain, with a small log hut. From the middle station chairlift 2 goes further up at an angle to the left, to the upper station just below the high rocky ridge. The main groomed piste winds down from the upper station in wide curves to the east, past the middle station and down to the lower station, with orange marker poles along its edges and a snow cornice near its top; a second narrow piste comes down through the forest on the far east. West of the lifts, below the ridge: a wide bowl of untouched powder snow. Rocky outcrops, forest glades, the forest thinning out higher up. Fir forest along both outer edges. Beyond the ridge to the north: a valley with fir forest, a clearing and peaks. The morning sun comes from the east, at midday from the south, the sunset is in the west."
    },

    "negative_prompt": "photorealistic, real photo, modern graphics, Unreal Engine 5, high-poly models, detailed skin pores, realistic hair strands, sharp 4K textures, ray tracing, global illumination, heavy depth of field, bokeh, fog or haze on the distant mountains, film grain, anime, cartoon, Pixar style, pixel art, digital painting, illustration, picture postcard, fluffy snow on every branch, frost arches on the glass, black outlines, comic, flat-shaded faceted triangles, blocky mannequin hands, fingernails, tanned skin, blush, stubble, distorted anatomy, extra fingers, extra limbs, extra skis, extra poles, captions, subtitles, watermark, UI elements, HUD, minimap",

    "consistency_rules": [
        "The rendering always matches the base frame and the style frames from the original video: same texture resolution, painted textures, wear and lighting look.",
        "Characters always look exactly like on the character sheets (face, hair, skin, clothes, hands).",
        "Use only one lighting preset per image.",
        "Same palette and grading across the whole series.",
        "Always vertical 9:16, always a game-screenshot look, no HUD, no captions, no readable text except the graphic on the skis.",
        "Hero, props, car and house always exactly as described below and as on the attached sheets; count every object.",
        "Outdoors the sun is on the right and shadows fall to the left, unless the scene says otherwise."
    ]
}

PLANS = {
    1: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition, AND keep its rendering: the same texture resolution, the same painted game textures with slight grime, the same shading, the same warm morning light stripes across the bed. Only the content changes.",
            "image_2": "HOME CHARACTER SHEET (our hero at home): take his face, hair, fair skin, hands and the plain grey long-sleeve top exactly. Do NOT take the standing pose, the sky and snow background or the multi-panel layout: in this scene he lies asleep in bed and the pants are under the blanket.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles, exactly as drawn. Do NOT add the backpack, thermos, cup, sandwich or chocolate, and do NOT take the snow background."
        },
        "scene": {
            "plan": "1 of 16, 0.0–1.8 s, waking up",
            "subject": "the hero from image 2, asleep in bed, eyes closed, in the same pose and position as the surfer in image 1",
            "action": "sleeping",
            "location": "bedroom of the hero's alpine log chalet",
            "time_of_day": "sunrise_interior",
            "edit_instructions": [
                "Turn the beach shack into the chalet bedroom, painted in the same game textures as the wood in image 1: the corrugated metal ceiling becomes a wooden plank ceiling with dark beams, the walls become natural-brown weathered round log walls, the louvered glass window becomes a small square wooden window with a cross-shaped frame and four panes. Nothing tropical remains.",
                "Replace the surfer with the hero from image 2: the same face, hair and fair skin, asleep with his eyes closed, the same pose and position as the surfer. He wears the plain grey long-sleeve top; his legs are under the blanket. His near arm lies on top of the blanket and his hand rests in the lower left exactly where the surfer's hand is, drawn like the hands on image 2, the same skin tone as his face.",
                "Replace the patterned blanket with a plain grey-blue wool blanket.",
                "The bed is a long sturdy wooden bed with a thick log frame and a tall wooden headboard against the log wall behind his head, standing on the plank floor; it continues past the bottom and left edges of the frame toward the camera.",
                "Replace the surfboard leaning on the wall with the pair of skis from image 3 standing upright side by side, black tips up, and the two poles leaning right next to them.",
                "Replace the posters with two framed pictures of snowy mountains. On the desk: the old TV stays; replace the packages and bottles with one small old radio, one remote control, one unlit octagonal white candle and two plain octagonal glass jars, all without labels.",
                "Outside the window: a game backdrop painted like the trees outside the window in image 1: a few snowy fir trees as simple game trees, a snowy slope and a mountain in soft painted texture, pale morning sky; thin frost only along the inside edges of the glass, a little snow on the outer sill.",
                "Remove the cobweb and the white caption text at the top of image 1 completely."
            ],
            "logic": [
                "Exactly one person, one pair of skis, two poles, two framed pictures, one TV, one radio, one remote, one candle, two jars.",
                "The bed stands on the floor; the mattress lies inside the wooden bed frame; the man lies fully on the mattress.",
                "His arm has normal length and comes from his shoulder; the whole hand is inside the frame.",
                "All light stripes and shadows come from the window at the same angle as in image 1.",
                "Frost only on the inside edges of the glass, snow only outside on the sill.",
                "No captions or labels anywhere."
            ]
        }
    },
    2: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle (a low camera on the floor under the bed), framing and composition, AND keep its rendering: the same texture resolution, the same painted game textures with slight grime on the floor planks, the same shading, the same warm morning light stripes across the floor and the same soft shadow under the bed. Only the content changes.",
            "image_2": "PLAN 1 FRAME (our accepted frame, the same house a few seconds earlier): take only the look of the house: the natural-brown log walls, the wood of the bed and floor, the warm morning light and its color. Do NOT take the man, the blanket, the skis, the TV, the desk or the window view.",
            "image_3": "HOME CHARACTER SHEET: take only the grey wool socks with the white band and the dark navy pajama pants, exactly as drawn there. Do NOT take the face, the top, the standing pose or the sky and snow background.",
            "image_4": "OUTDOOR CHARACTER SHEET: take only these clothes, exactly as drawn: the brick-red jacket with the two light grey chevrons on the back, the charcoal beanie with the dark teal band, the dark grey ski boots with light buckles, the plain black gloves. Do NOT take the man, the backpack, the goggles, the pants or the sky and snow background."
        },
        "scene": {
            "plan": "2 of 16, 1.8–3.7 s, getting up",
            "subject": "the hero's feet and lower legs walking across the bedroom floor, seen from under the bed",
            "action": "walking past the camera from left to right, the back foot pushing off with the heel lifted, the front foot flat on the floor, exactly like the feet in image 1",
            "location": "bedroom floor of the hero's alpine log chalet, seen from under the bed of plan 1",
            "time_of_day": "sunrise_interior",
            "edit_instructions": [
                "The dark board across the top of the frame stays: it is the underside of the same wooden bed as in image 2.",
                "Replace the bare feet and legs with the hero's feet in the grey wool socks with the white band from image 3 and the bottoms of the dark navy pajama pants from image 3, in the same positions and the same step as the feet in image 1, painted in the same game rendering as image 1.",
                "Remove the spider completely. In its place the floor planks continue with the warm light stripes and the soft shadow of the bed, like the rest of the floor in image 1.",
                "Turn the back wall into the natural-brown round log wall of image 2. Against it, between and behind the feet, stands a small black cast-iron wood stove with a short black stovepipe going up; a warm orange fire glows through the small glass window of its door.",
                "About half a meter to the right of the stove, the hero's pair of dark grey ski boots from image 4 stands upright side by side on the floor, buckles open, drying. Above the stove a thin string runs along the wall with his pair of plain black gloves from image 4 hanging on it to dry.",
                "On the left: a small wicker basket with firewood, a short stack of split logs and a black poker next to the stove; higher on the log wall, wooden hooks with the brick-red jacket from image 4 hanging with its back to the camera so the grey chevrons show, and the charcoal beanie with the teal band.",
                "On the right: a small wooden shelf on the log wall with an old kerosene lamp and a tin mug.",
                "A worn red and grey rug lies on the floor under the feet.",
                "Remove the door frame, the caption text and everything tropical.",
                "The interior is one whole, the same room as in image 2: we look from under the bed across the floor to the wall opposite the bed (not visible in image 2), built exactly the same way: the same round natural-brown logs, the same plank floor, the same wood, the same color of the morning light. The window is behind the camera, so the warm light stripes fall across the floor away from the camera. Everything stands on the floor or hangs on the wall where it belongs; nothing floats, nothing looks pasted in."
            ],
            "logic": [
                "Exactly two feet in two matching grey wool socks; exactly one pair of ski boots; exactly one pair of gloves; one jacket; one beanie.",
                "The boots stand half a meter away from the stove, never touching it.",
                "All light stripes come from the same direction as in image 1; the feet, the boots and the stove cast their shadows the same way.",
                "The fire glow adds a little warm light on the floor right in front of the stove.",
                "The stovepipe and the stove legs are low-poly prisms with 6 to 8 flat sides.",
                "Everything has the same game rendering as image 1: painted textures, not photographic wood, not realistic knitted socks.",
                "No captions or labels anywhere."
            ]
        }
    },
    3: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (the man standing on the left behind the table, looking down at it; the rack on the right; the bright doorway on the left), AND keep its rendering: the same texture resolution, the same painted game textures with slight grime, the same shading and the same warm low light from the doorway. Only the content changes.",
            "image_2": "PLAN 2 FRAME (our accepted frame, the same house a minute earlier): take only the look of the house: the natural-brown round logs, the plank floor and wood, the warm morning light and its color. Do NOT take the legs, the stove, the boots, the gloves, the jacket or the rug.",
            "image_3": "HOME CHARACTER SHEET: take the man exactly: his face, short very dark brown hair with the fringe, fair skin, hands and the plain mid-grey long-sleeve top with ribbed cuffs. Do NOT take the standing-on-snow pose, the sky and snow background or the multi-panel layout.",
            "image_4": "PROP SHEET: take only these four things, exactly as drawn: the dark grey backpack (front view, open), ONE closed bright red thermos with its cup-lid on, the sandwich in aluminium foil, the chocolate bar in the plain brown wrapper. Do NOT take the second thermos, the separate cup, the skis, the poles or the snow background."
        },
        "scene": {
            "plan": "3 of 16, 3.7–6.5 s, packing the backpack",
            "subject": "the hero from image 3 standing behind a wooden table in the entrance hall of his chalet, packing his backpack",
            "action": "looking down at the table, his right hand reaching for the red thermos, his left hand resting on the edge of the open backpack",
            "location": "entrance hall of the hero's alpine log chalet",
            "time_of_day": "sunrise_interior",
            "edit_instructions": [
                "Replace the surfer with the hero from image 3 in the same place and the same pose, looking down at the table: the same face, hair and fair skin, in the plain grey long-sleeve top. No hat.",
                "Replace the folded towel with the spider and the surfboard on the table with: the open dark grey backpack from image 4 lying flat on the table, its top open; next to it ONE closed red thermos, the sandwich in foil and the chocolate bar. His right hand reaches for the thermos.",
                "The table is a sturdy worn wooden table with the same painted wood as the floor in image 2.",
                "Replace the rack of surfboards on the right with a wooden wall rack holding several old skis standing upright side by side, in blue, yellow and black, none of them red, painted with simple stripes.",
                "Turn the room into the entrance hall of the same chalet as image 2: the corrugated metal ceiling becomes a wooden plank ceiling with dark beams, the walls become the same natural-brown round logs as in image 2, the corrugated metal panel becomes log wall.",
                "The bright doorway on the left becomes the chalet's wooden front door, half open; outside: bright snow and a few snowy fir trees in the morning sun, painted as a simple game backdrop. The warm low light comes in through the door from the left and falls across the table and the man.",
                "Remove both spiders, the fins, the surfboards and the caption text completely; nothing tropical remains."
            ],
            "logic": [
                "Exactly one person; exactly one backpack, one thermos, one sandwich, one chocolate bar on the table and nothing else.",
                "The thermos has its red cup-lid on and keeps the same size as on the prop sheet.",
                "The backpack is thin and flat, dark grey, the same as on the sheets.",
                "None of the skis in the rack is red.",
                "All light and shadows come from the open door on the left.",
                "The interior is one whole with image 2: the same logs, floor, wood and light; nothing floats, nothing looks pasted in.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions or labels anywhere."
            ]
        }
    },
    4: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a camera at the back of the vehicle looking forward along it; two long boards running from the bottom of the frame up toward the front; an arm reaching in from the left), AND keep its rendering: the same texture resolution, the same painted game textures with slight wear, the same shading. Only the content changes.",
            "image_2": "CAR SHEET: take the car exactly: the old boxy off-white 1990s SUV, its roof, the black roof rack with two crossbars and the black ski carrier on them, the color of the body. Show only ONE car, seen from behind its roof. Do NOT take the three-car layout or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and tails, the grey bindings and the white graphic, exactly as drawn. Do NOT take the poles, the backpack, the thermos or the food.",
            "image_4": "OUTDOOR CHARACTER SHEET: take only the plain black glove and the brick-red jacket sleeve with its dark cuff for the arm. Do NOT take the rest of the man, the backpack or the background."
        },
        "scene": {
            "plan": "4 of 16, 6.5–8.5 s, skis on the roof",
            "subject": "the hero's pair of red skis lying in the ski carrier on the roof of his SUV, seen from behind along the roof",
            "action": "the front clamp of the ski carrier is already closed and locked over the skis; the rear clamp, near the camera, is still open (its upper arm lifted up), and his gloved hand reaches toward it, about to press it down",
            "location": "the snowy yard in front of the hero's log chalet",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the pickup bed with the back part of the roof of the off-white SUV from image 2: the camera is just behind and slightly above the rear of the roof, looking forward along it toward the windshield and the hood.",
                "Replace the two upright surfboards with the pair of red skis from image 3 lying side by side flat in the black ski carrier on the two black crossbars of the roof rack: the tails are near the camera at the bottom of the frame and the black tips point forward toward the front of the car, running up the frame in perspective like the boards in image 1.",
                "The ski carrier has two clamps, one on each crossbar. The FRONT clamp (on the front crossbar, farther from the camera) is already CLOSED: its upper arm is pressed down flat over both skis. The REAR clamp (on the rear crossbar, near the camera) is still OPEN: its upper arm is lifted up at an angle above the skis, not touching them.",
                "Replace the tanned arm with the hero's arm in the brick-red jacket sleeve and the plain black glove from image 4, reaching in from the left in the same place; the gloved hand is just above the open upper arm of the rear clamp, about to press it down. The hand does not touch the front clamp.",
                "Replace the blue tarp and the rusty truck bed with the clean off-white roof of the SUV with a thin layer of fresh snow at its edges.",
                "Replace the sea and the beach at the top with a snowy yard: trampled snow, a few snow-covered fir trees as simple game trees, the corner of the same natural-brown log chalet on one side, a pale blue sky; painted as a simple game backdrop.",
                "Remove the fins and the caption text completely; nothing tropical remains."
            ],
            "logic": [
                "Exactly one car, exactly one pair of skis (two skis), no poles on the roof, exactly one arm and one glove.",
                "The ski tips point to the front of the car; the carrier sits on the two crossbars; the skis lie inside the carrier.",
                "Exactly one clamp is open (the rear one, next to the hand) and exactly one is closed (the front one). The difference between the open and the closed clamp is clearly visible.",
                "White daylight; the sun is on the right and all shadows fall to the left.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions or labels anywhere; the graphic on the skis as on the prop sheet."
            ]
        }
    },
    5: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a camera fixed low at the rear left corner of the car, looking forward along its left side; the rear wheel at the bottom left; the driver seen through the side window; the road curving ahead on the right; dust flying from the wheels), AND keep its rendering: the same texture resolution, painted game textures and shading. Only the content changes.",
            "image_2": "CAR SHEET: take the car exactly: the old boxy off-white 1990s SUV with round headlights, black bumpers, black side moldings, dark grey steel wheels, the black roof rack with the ski carrier. Show only ONE car. Do NOT take the three-car layout or the sky and snow background.",
            "image_3": "OUTDOOR CHARACTER SHEET: take the driver exactly: his face, short very dark brown hair, fair skin, the charcoal beanie with the dark teal band, the orange ski goggles pushed up on the beanie, the brick-red jacket. Do NOT take the standing pose, the backpack or the background.",
            "image_4": "PLAN 4 FRAME (our accepted frame, a minute earlier): take the roof rack exactly as it is now: the pair of red skis with black tips locked in the carrier, BOTH clamps closed. Do NOT take the camera angle, the hand or the yard."
        },
        "scene": {
            "plan": "5 of 16, 8.5–10.5 s, driving to the slopes",
            "subject": "the hero's off-white SUV with his skis on the roof driving along a snowy road through a fir forest, seen from a camera fixed at its rear left corner; the hero at the wheel",
            "action": "driving forward at a steady speed; snow dust flies back and up from the wheels",
            "location": "a snowy mountain road through a fir forest, mountains ahead",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the rusty white pickup with the off-white SUV from image 2 in the same place and at the same angle: the camera is fixed low at its rear left corner, close to the body, looking forward along its clean left side; the rear left wheel is at the bottom left. The car keeps the shape from image 2: a tall boxy body, a flat roof, upright side windows, black side moldings.",
                "The roof rack is exactly as in image 4: two black crossbars run ACROSS the roof from the left side to the right side; the pair of red skis lies LENGTHWISE along the roof, parallel to the sides of the car, crossing both crossbars at a right angle, held by both carrier clamps (both closed); the black ski tips point forward toward the windshield, in the direction of travel. From this camera the skis are seen as two long red lines running along the top of the car from the back to the front.",
                "Replace the surfer with the hero from image 3 sitting in the FRONT driver's seat on the left side of the car (left-hand drive). He is seen through the FRONT door window, the window right behind the side mirror: the same face and hair, the charcoal beanie with the teal band, the orange goggles pushed up on the beanie, the brick-red jacket, both gloved hands on the steering wheel, looking ahead at the road. The rear door window, nearer to the camera, shows only the empty back seat.",
                "Replace the red dirt road with a snowy mountain road of packed snow with tyre tracks, curving ahead to the right; fine snow dust flies back and up from the wheels instead of red dust.",
                "Replace the red earth, the bushes, the sea, the beach and the gas station with snow-covered fir forest along the road and snowy mountains ahead under a clear blue sky, painted as a simple game backdrop. A few wooden poles with wires may stay along the road; no signs with text.",
                "Remove the caption text completely; nothing tropical remains."
            ],
            "logic": [
                "Exactly one car, one driver, no passengers, one pair of skis on the roof, both clamps closed.",
                "The skis lie along the car, never across it; the ski tips point forward, in the direction of travel.",
                "The driver sits in the front seat behind the steering wheel, seen through the front door window; the steering wheel and the dashboard are in front of him.",
                "The snow dust flies backward, behind the wheels.",
                "White daylight; the sun is on the right and the shadow of the car falls to the left onto the snow next to the camera.",
                "The car is clean off-white, no rust.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs with text or labels anywhere."
            ]
        }
    },
    6: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (the front corner of the car with its hood and front wheel in the lower left; a wide view over the landscape filling the rest of the frame; a sky at the top), AND keep its rendering: the same texture resolution, painted game textures and shading. Only the content changes.",
            "image_2": "CAR SHEET: take the car exactly, especially the front: a tall boxy off-white 1990s SUV with a flat hood, round headlights, orange turn signals, a black horizontal-slat grille, a black front bumper, black side moldings, dark grey steel wheels, the black roof rack. Show only ONE car. Do NOT take the three-car layout or the sky and snow background.",
            "image_3": "PLAN 5 FRAME (our accepted frame, a minute earlier): take the same off-white color and the same skis on the roof (red, black tips, in the closed carrier), the same snow and the same white daylight. Do NOT take its camera angle, the road, the driver close-up or the power poles."
        },
        "scene": {
            "plan": "6 of 16, 10.5–12.8 s, arriving at the ski area",
            "subject": "the hero's SUV arriving at the snowy parking lot at the foot of the ski slope; the whole small ski area is seen ahead",
            "action": "the car rolls slowly onto the parking lot and is about to stop; fresh tyre tracks in the snow",
            "location": "the parking lot at the foot of the ski area; the camera stands next to the car's left front corner and looks north, up toward the slope",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the rusty white car with the front left corner of the off-white SUV from image 2, in the same place and at the same angle: the flat hood, the round headlight, the orange turn signal, the black bumper and the front left wheel in the lower left of the frame; the bottom edge of the windshield at the left edge. The car points the same way the camera looks, toward the slope. The black tips of the red skis on its roof stick out a little over the top of the windshield.",
                "Replace the sandy ground and the bushes in the foreground with the flat trampled snow of the parking lot, with fresh tyre tracks leading to the car's wheels.",
                "Replace the beach, the sea and the headland with the ski area seen from the parking lot, laid out like the ski area map described below: at the far edge of the parking, a trampled path leads between a few fir trees to the lower station of a chairlift in the middle of the view; to the left of the station a small log cafe hut with a smoking chimney, to the right a small wooden ticket hut, no signs with text; from the lower station the chairlift with its towers and small chairs runs straight up the slope to the upper station on the ridge.",
                "To the right of the chairlift: one groomed piste with orange marker poles along its edges and a few tiny skiers far away on it, as small as the swimmers in image 1. To the left of the chairlift: a wide smooth untouched powder slope without any tracks. Snow-covered fir forest along both outer edges. Above the ridge: snowy peaks under a clear blue sky.",
                "Paint all of it as one game backdrop, readable and detailed but not a picture postcard: simple game fir trees, smooth snow slopes, simple buildings.",
                "Remove the caption text completely; nothing tropical remains."
            ],
            "logic": [
                "Exactly one car (the hero's); no other cars on the parking lot.",
                "The ski tips on the roof point forward, the same way as the car.",
                "The tiny skiers are only on the groomed piste to the right of the lift; the untouched slope on the left has no tracks at all.",
                "The chairlift is one straight line of towers from the lower station to the upper station.",
                "White daylight; the sun is on the right (east) and all shadows fall to the left.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs with text or labels anywhere."
            ]
        }
    },
    7: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a man sitting at the open back of a vehicle, filling the middle of the frame, his raised knee in the lower left; the vehicle's back on the right; a view into the distance at the upper left), AND keep its rendering: the same texture resolution, painted game textures and shading. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: take the man exactly: his face, hair, fair skin, the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, the brick-red jacket with the grey chevrons on the back, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots with light buckles, the dark grey backpack with the chest strap. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles, exactly as drawn. Do NOT add the backpack from this sheet, the thermos, the cup, the sandwich or the chocolate.",
            "image_4": "PLAN 6 FRAME (our accepted frame, a minute earlier): take the same parking lot, the same ski area with the chairlift and the fir forest, the same white daylight. Do NOT take its camera angle.",
            "image_5": "CAR SHEET: the same off-white SUV from three sides; the view on the RIGHT shows its back: the one-piece tailgate hinged at the top, the black rear bumper, the tall amber-red tail lights, the off-white body with light dirt. Take the back of the car exactly from it, with the tailgate lifted up and open. Do NOT take the skis on the roof (the roof rack is empty in this frame), the grey sky or the empty snow field."
        },
        "scene": {
            "plan": "7 of 16, 12.8–15.1 s, putting on the boots",
            "subject": "the hero in his full ski outfit, sitting at the open back of his SUV and buckling his ski boot",
            "action": "the sole of his right boot stands flat on the black rear bumper; both gloved hands close the top buckle of that boot",
            "location": "the parking lot at the foot of the ski area; the car points east, its open back faces west; the camera looks east at the man, so the ski slope with the chairlift is on the left side of the frame",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the rusty pickup with the back of the off-white SUV from image 5 (its rear view on the right): its tailgate is lifted up and open above the man, he sits on the edge of the cargo floor, the black rear bumper below him.",
                "Replace the surfer with the hero from image 2 in the same place and the same sitting pose and size: the same face and hair, the charcoal beanie with the teal band and the orange goggles pushed up on it, the brick-red jacket, the wide charcoal-black ski pants, the dark grey ski boots, the black gloves, the backpack on his back with the chest strap closed. His right knee is raised: the whole sole of the right boot stands flat on the black rear bumper, with the bumper clearly visible under the sole (the boot is not floating in the air), and both gloved hands close its top buckle; he looks down at the boot.",
                "Remove the chocolate boxes, the thermos and the blue tarp; the cargo floor behind him is plain and dark grey.",
                "Replace the surfboard standing in the truck with the pair of red skis from image 3 stuck upright in the snow next to the car on the right, side by side, black tips up, with the two black poles stuck in the snow beside them.",
                "SIZE OF THE SKIS: full-size adult skis, 170 cm long. They stand closer to the camera than the man, so they look even bigger than him: their black tips go past the top edge of the frame, far above his beanie. The bindings are at about the height of the rear bumper.",
                "SIZE OF THE BINDINGS: adult ski bindings. The free space between the front piece and the rear piece of each binding is as long as the man's ski boot (about 31 cm): his boot would clearly fit into it.",
                "SIZE OF THE POLES: adult ski poles, 125 cm long, stuck in the snow next to the skis; their grips with wrist straps are at the height of his shoulders or higher, or cut off by the frame edge.",
                "Replace the kangaroo, the dunes and the sea with the snowy parking lot and, further away on the left, the ski slope from image 4 with the chairlift, the fir forest and the snowy mountains under a blue sky, painted as a simple game backdrop.",
                "The ground under the car is trampled snow with footprints and the car's tyre tracks.",
                "Remove the caption text; nothing tropical remains."
            ],
            "logic": [
                "Exactly one person; exactly one pair of skis (two skis), stuck in the snow, none on the roof; exactly two poles.",
                "Measure every object against the man: his boot is about 31 cm, the skis 170 cm, the poles 125 cm. Nothing looks like children's equipment.",
                "His right boot stands on the bumper with its whole sole; it does not float in the air.",
                "No thermos, no food, no chocolate anywhere: they are packed in the backpack.",
                "No animals in this frame.",
                "The goggles are pushed up on the beanie, not on his eyes.",
                "Both hands touch the boot buckle; the fingers are on the buckle, not floating in the air.",
                "White daylight; the sun is on the right, shadows fall to the left.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions or labels anywhere."
            ]
        }
    },
    8: {
        "reference_images": {
            "image_1": "BASE and MAIN STYLE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a low camera right behind a man who walks away from us along a narrow path, he fills the middle of the frame and about half of its height, the path runs ahead and slightly up between two banks, the view opens ahead), AND keep its rendering: the same texture resolution, painted game textures and shading. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: take the man exactly, especially his BACK VIEW: the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, the dark hair at the nape, the brick-red jacket with the grey chevrons on the back, the dark grey backpack, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots with light buckles. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles with wrist straps, exactly as drawn. Do NOT add the thermos, the cup, the sandwich, the chocolate or a second backpack.",
            "image_4": "PLAN 7 FRAME (our accepted frame, a minute earlier): the same man in the same outfit, the same red skis and black poles, the same white daylight, the same painted game rendering. Do NOT take its camera angle, the car or the parking lot.",
            "image_5": "PLAN 6 FRAME (our accepted frame): how the lower chairlift station, the chairlift with its chairs, the log cafe hut, the small ticket hut, the fir forest and the snowy mountains look. Do NOT take its camera angle or the car."
        },
        "scene": {
            "plan": "8 of 16, 15.1–16.8 s, walking to the chairlift",
            "subject": "the hero seen from behind, walking away from the camera along a trodden snow path towards the lower chairlift station, carrying his skis on his right shoulder",
            "action": "short heavy steps in ski boots; the skis rest on his right shoulder, his right hand holds them in front of the shoulder; his left hand holds both poles",
            "location": "the trodden path from the parking lot to the lower chairlift station; walking north: the log cafe is ahead on the left, the small ticket hut ahead on the right",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 seen from behind, in the same place, size and walking pose: the charcoal beanie with the teal band and the orange goggles pushed up on it, dark hair at the nape, the brick-red jacket with the grey chevrons on the back, the dark grey backpack on his back, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots.",
                "Replace the surfboard with the pair of red skis from image 3, clipped together base to base, lying on his right shoulder with the bindings on the shoulder: the black tips are in front of him and point forward and down, the tails stick up behind his shoulder. His right hand holds the skis in front of the shoulder.",
                "In his left hand he holds the two black poles from image 3 together by the grips, the poles hang down along his left leg, their tips just above the snow.",
                "SIZE OF THE SKIS: full-size adult skis, 170 cm long, about as long as he is tall; on his shoulder they stick out far in front of him and far behind him.",
                "SIZE OF THE BINDINGS: adult ski bindings; the free space between the front piece and the rear piece of each binding is as long as his ski boot (about 31 cm).",
                "SIZE OF THE POLES: adult ski poles, 125 cm long, from his hand down almost to the snow.",
                "Replace the sand path with a narrow path of trodden snow with boot prints, between banks of snow with young fir trees on both sides instead of the dunes and the dry grass.",
                "Replace the sea and the beach ahead with the ski area from image 5: ahead at the end of the path the lower chairlift station with the chairlift going up the slope, chairs on the cable, the log cafe hut ahead on the left and the small ticket hut ahead on the right, both without any signs; behind them the snowy slope, the fir forest and the snowy mountains under a blue sky, painted as a simple game backdrop.",
                "Remove the caption text; nothing tropical remains."
            ],
            "logic": [
                "Exactly one person; exactly one pair of skis (two skis) on his right shoulder; exactly two poles in his left hand.",
                "Measure every object against the man: his boot is about 31 cm, the skis 170 cm, the poles 125 cm. Nothing looks like children's equipment.",
                "The goggles are pushed up on the beanie; we see only the back of his head, not his face.",
                "His boots step on the trodden snow; behind him a line of his boot prints along the path.",
                "No thermos, no food anywhere: they are packed in the backpack. No animals in this frame.",
                "Soft even white daylight with soft shadows, like image 4; no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    9: {
        "reference_images": {
            "image_1": "PLAN 8 FRAME (our accepted frame) = MAIN STYLE: keep exactly its rendering (PlayStation 2 era game cutscene, painted low-resolution game textures, simple shading), its white daylight and blue sky, how its groomed piste with orange marker poles looks, and the hero seen from behind. Do NOT take its camera angle, the path, the buildings or the chairlift.",
            "image_2": "OUTDOOR CHARACTER SHEET: take the man exactly, especially his BACK VIEW: the charcoal beanie with the dark teal band, the brick-red jacket with the grey chevrons on the back, the dark grey backpack, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Here the orange goggles are pulled DOWN over his eyes (he is skiing): from behind we see their black strap around the beanie. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles, exactly as drawn. Do NOT add the thermos, the cup, the sandwich, the chocolate or a second backpack.",
            "image_4": "PLAN 6 FRAME (our accepted frame): how the snowy mountains, the rocky ridges and the fir forest of this ski area look. Do NOT take its camera angle, the car, the chairlifts or the buildings.",
            "image_5": "CAMERA AND STEEPNESS REFERENCE (a frame from another video): take ONLY its camera and its slope: the chase camera close behind the skier and a little above him, slightly tilted; the skier big, about half of the frame height, in the lower middle; the steep slope dropping away in front of him; beyond the edge of the slope, far below, the valley. Do NOT take its warm evening light, its colors, the town, the lake, the other skiers, the skier's clothes or the rendering."
        },
        "scene": {
            "plan": "9 of 16, 16.8–19.0 s, quick short turns down a steep groomed piste",
            "subject": "the hero seen from behind skiing down a STEEP groomed ski piste in quick short turns, a chase camera following him",
            "action": "rhythmic short-radius turns straight down the fall line: in this moment he is at the end of a short turn, both skis together and across the slope on their edges, legs angled to one side, his upper body quiet and facing down the slope, the downhill pole planted in the snow, a short spray of snow thrown out from under his skis",
            "location": "a steep groomed piste somewhere higher on the mountain, between fir trees",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "New composition, vertical 9:16: a chase camera behind the skier and a little above him, like the third-person camera of a ski video game and like image 5, slightly tilted; the camera looks down a STEEP slope: the piste drops away steeply in front of him and rolls over an edge; beyond the edge, far below, the lower part of the run with tiny skiers seen from above, the forest and the valley floor deep below; the mountains on the other side of the valley in the upper part of the frame.",
                "The piste looks like a real groomed ski run: smooth packed snow with fine parallel corduroy lines from the snow groomer, about 30 to 40 m wide, its edges marked on both sides by a line of orange marker poles like in image 1, fir trees along both sides beyond the poles; far down the run two or three tiny skiers.",
                "The hero from image 2 seen from behind in the lower middle of the frame, about half of the frame height, as big as the skier in image 5: the charcoal beanie with the black goggle strap around it (goggles on his eyes), the brick-red jacket with the grey chevrons on the back, the dark grey backpack, the black gloves holding the black poles, the wide charcoal-black ski pants, the dark grey ski boots on the red skis from image 3.",
                "Behind him, from the bottom edge of the frame up to his skis, ONE line of tracks only, his own, on the corduroy: a tight, even zigzag of many short S-turns in a narrow corridor straight down the slope, like a chain of short arcs. No other tracks near him.",
                "SIZE OF THE SKIS: full-size adult skis, 170 cm long, about as long as he is tall. SIZE OF THE POLES: adult poles, 125 cm long, held close to his body like in image 5, never sticking out sideways.",
                "Beyond the end of the run: a valley and the snowy mountains on the other side under a blue sky, painted as a simple game backdrop like image 4; the fir trees are big, 5 to 7 times taller than the skier at the same distance."
            ],
            "logic": [
                "Exactly one person in the foreground; exactly one pair of skis on his feet; exactly two poles in his hands. No animals.",
                "The slope is steep, about 25 to 30 degrees: clearly steeper than a beginner slope.",
                "Measure every object against the man: skis 170 cm, poles 125 cm, a fir tree 10 to 15 m, a marker pole about 1.5 m.",
                "His track is a chain of short turns, not one long arc; the snow spray comes from under his skis and flies outward from the turn.",
                "The goggles are on his eyes now, their strap around the beanie.",
                "Soft even white daylight like image 1, soft shadows, no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    "8a": {
        "reference_images": {
            "image_1": "PLAN 8 FRAME (our accepted frame, a minute earlier) = MAIN STYLE: keep exactly its rendering (PlayStation 2 era game cutscene, painted low-resolution game textures, simple shading), its soft white daylight, how the chairlift, the slope, the fir trees and the mountains look. Do NOT take its camera angle or the path.",
            "image_2": "OUTDOOR CHARACTER SHEET: our hero exactly: his face, dark hair, fair skin, the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, the brick-red jacket, the dark grey backpack, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Do NOT take the standing pose or the sky and snow background. The other two skiers must NOT look like him.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles for OUR HERO. Do NOT add the thermos, the cup, the sandwich, the chocolate or a second backpack.",
            "image_4": "PLAN 6 FRAME (our accepted frame): how this ski area looks from afar: the lower station, the chairlift line with its towers and chairs, the slope, the fir forest, the log cafe. Do NOT take its camera angle or the car."
        },
        "scene": {
            "plan": "8a of 16 (new shot between 8 and 9), riding up the chairlift with other skiers",
            "subject": "our hero rides up the chairlift on a four-seat chair together with two other skiers; he sits on the near end of the chair, turned towards them, chatting and laughing",
            "action": "our hero laughs, his head turned to his neighbour; the neighbour laughs too and tells something, gesturing with a gloved hand; the third skier smiles",
            "location": "on the chairlift going up the slope above the lower station",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "New composition, vertical 9:16: the camera hangs in the air in front of the chair and a little to the side, at a diagonal, on our hero's side: our hero on the near end of the chair is the closest and the biggest, the chair goes diagonally away into the frame. We see the three skiers from the front at an angle.",
                "A simple four-seat chairlift chair: a dark grey metal frame, a padded bench with a backrest, the safety bar lowered in front of them with a footrest, the hanger going up to the steel cable at the top of the frame. One seat at the far end is empty.",
                "Our hero from image 2 on the near end of the bench: the charcoal beanie with the teal band, the orange goggles pushed up on the beanie, the brick-red jacket, the backpack on his lap or by his side, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots with the red skis from image 3 on his feet resting on the footrest, his two black poles in one hand. He laughs, his face turned towards his neighbour.",
                "Next to him an adult man in a royal blue ski jacket, a white ski helmet with goggles pushed up on it, dark grey pants, his own black skis on the footrest and poles in his hand; he laughs and gestures with one gloved hand.",
                "Next to him an adult woman in a mint green ski jacket and a knitted light grey beanie with goggles pushed up on it, black pants, her own white skis on the footrest and poles in her hand; she smiles. Her face and hair are clearly different from our hero's.",
                "SIZE: every pair of skis is full-size adult, 160 to 175 cm, longer than the chair is deep, the tips sticking out far in front of the footrest; every pole is about 125 cm. The chair is wide enough for four adults.",
                "Below and behind the chair: the cable with more chairs going down the line to the lower station far below, the snowy slope with fir trees under the lift, the fir forest and the snowy mountains under a blue sky, painted as a simple game backdrop like image 4."
            ],
            "logic": [
                "Exactly three people on the chair and one empty seat; each person has exactly one pair of skis on his or her feet and two poles.",
                "Our hero looks exactly like image 2; the two others have different faces, hair and clothes.",
                "Nobody wears goggles over the eyes: all goggles are pushed up on the beanies or the helmet.",
                "The safety bar is down; the skis rest on the footrest and hang over the empty air.",
                "Measure every object against the people: skis 160 to 175 cm, poles 125 cm, a fir tree 10 to 15 m.",
                "Soft even white daylight like image 1, soft shadows, no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, numbers, labels or letters anywhere, also not on the chair or the clothes."
            ]
        }
    },
    10: {
        "reference_images": {
            "image_1": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE: keep exactly its rendering (PlayStation 2 era game cutscene, painted low-resolution game textures, simple shading), its soft white daylight, its painted groomed snow and fir trees. Do NOT take its camera angle, its slope, the valley, the lake or the town.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly, especially his FRONT VIEW: the charcoal beanie with the dark teal band, the brick-red jacket, the dark grey backpack straps with the chest strap, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Here the orange goggles are pulled DOWN over his eyes. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles, exactly as drawn. Do NOT add the thermos, the cup, the sandwich or the chocolate.",
            "image_4": "PLAN 8a FRAME (our accepted frame): how the hero's face looks in this rendering: fair skin, dark straight eyebrows, dark hair under the beanie. Do NOT take the chairlift, the other people or the camera angle."
        },
        "scene": {
            "plan": "10 of 16, 19.0–22.2 s, the snow wall into the camera (start frame)",
            "subject": "start frame: a camera lying on the snow at one side edge of a groomed piste, looking straight across the piste; far away, near the opposite edge, the hero starts skiing diagonally down across the piste towards the camera",
            "action": "far away at the opposite edge of the piste, a little uphill of the camera, the hero has just turned and now heads diagonally down across the piste straight towards the camera, knees bent, skis parallel, poles back",
            "location": "a wide groomed ski piste on the mountain",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "New composition, vertical 9:16. The camera LIES ON THE SNOW at the left side edge of the piste: the lens is only 10 to 20 cm above the snow. It looks horizontally STRAIGHT ACROSS the piste, at a right angle to the slope, towards the opposite edge 30 to 40 m away. It does NOT look up or down the slope.",
                "Because the camera looks across the slope: uphill is on the LEFT side of the frame and downhill is on the RIGHT side; the snow surface of the piste rises towards the left and falls towards the right.",
                "The bottom third of the frame: the groomed corduroy snow right in front of the lens, very close, big and slightly soft; the corduroy lines run from left to right across the frame (along the piste).",
                "In the distance, at the opposite edge of the piste: a line of orange marker poles and a wall of big fir trees, above them the snowy mountains and a strip of blue sky.",
                "The hero from image 2, FAR AWAY near the opposite edge, a little left of the middle of the frame (a little uphill of the camera), small: about 15 percent of the frame height. He faces the camera and comes diagonally down across the piste towards it: the orange goggles over his eyes, the charcoal beanie with the teal band, the brick-red jacket, the black gloves with the black poles, the wide charcoal-black ski pants, the red skis from image 3. Behind him, his track: one turn at the opposite edge where he started.",
                "SIZE: full-size adult skis, 170 cm long, about as long as he is tall; adult poles, 125 cm; a marker pole about 1.5 m; the fir trees 10 to 15 m."
            ],
            "logic": [
                "Exactly one person, exactly one pair of skis on his feet, exactly two poles in his hands. No animals.",
                "He is skiing, so the goggles are on his eyes.",
                "The camera lies on the snow at the side edge of the piste and looks straight across it; uphill on the left, downhill on the right; the skier is far away and small.",
                "Measure every object against the man: skis 170 cm, poles 125 cm, a marker pole about 1.5 m, a fir tree 10 to 15 m.",
                "Soft even white daylight like image 1, soft shadows, no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    11: {
        "reference_images": {
            "image_1": "BASE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a medium shot from the front and a little from the left: a man sitting, filling the middle and the right of the frame, biting into food held in his right hand at his mouth, a drink in his left hand at chest height; behind him on the right tall boards stand upright; a small table on the left), AND keep its kind of rendering. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly: his face, dark hair, fair skin, the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, the brick-red jacket, the wide charcoal-black ski pants, the dark grey ski boots, the dark grey backpack. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take the steel thermos, its cap used as a cup, the sandwich, the pair of red skis with black tips and the two black poles, exactly as drawn.",
            "image_4": "PLAN 8a FRAME (our accepted frame): how the hero's face looks in our rendering: fair skin, dark straight eyebrows, dark hair under the beanie. Do NOT take the chairlift, the other people or the camera angle.",
            "image_5": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE for the new content: its painted snow, fir trees, soft white daylight and PlayStation 2 game rendering. Do NOT take its camera angle, the skier pose, the valley or the town."
        },
        "scene": {
            "plan": "11 of 16, 22.2–25.3 s, the snack break",
            "subject": "the hero sitting at a wooden picnic table in the snow at the edge of the piste, having a sandwich and hot tea from his thermos; his skis stand behind him",
            "action": "he bites into the sandwich held in his bare right hand at his mouth; his bare left hand holds the thermos cap-cup with hot tea at chest height, thick steam rising from it",
            "location": "a rest spot with a picnic table at the edge of a piste, by the fir forest",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 in the same place, the same sitting pose and size: the charcoal beanie with the teal band and the orange goggles pushed up on it, the brick-red jacket, the wide charcoal-black ski pants, the dark grey ski boots in the snow. His hands are bare.",
                "Replace the burger in paper with the sandwich from image 3 in half-unwrapped aluminium foil, in his right hand at his mouth, he takes a bite.",
                "Replace the drink with the steel cap of the thermos used as a cup, full of hot tea, in his left hand at chest height; thick white steam rises from it.",
                "Replace the chair and the small table with a simple wooden picnic table with the benches attached to it (one piece: a table top and two long benches joined by the same wooden frame), weathered pale brown wood with snow on its corners. He sits on the bench with his back half to the table, like the surfer on the chair; the table top is next to him on the left.",
                "On the table top: the steel thermos from image 3 standing open without its cap, steam coming out of its neck; his black gloves; his dark grey backpack, open.",
                "Replace the surfboards standing behind him with the pair of red skis from image 3 and the two black poles stuck upright in the snow behind him on the right, clearly visible in the background.",
                "Replace the shop, the signs, the vending machine, the street and the truck with the snowy edge of a ski piste and dark fir trees behind; the steam is clearly visible against the dark trees; a bit of snowy mountain and blue sky at the top left.",
                "Remove all captions, signs, logos and letters; nothing of the street or the beach remains."
            ],
            "logic": [
                "Exactly one person; no animals.",
                "His hands are bare; the gloves lie on the table.",
                "The thermos has no cap on it: the cap is the cup in his hand; steam rises from the cup and from the open thermos.",
                "The goggles are pushed up on the beanie.",
                "Exactly one pair of skis and two poles, standing upright in the snow behind him; skis 170 cm, poles 125 cm, the thermos about 30 cm tall.",
                "The picnic table and its benches are one joined piece of furniture standing in the snow.",
                "Soft even white daylight like image 5, soft shadows, no warm light.",
                "Everything has the same game rendering as image 5: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    "11a": {
        "reference_images": {
            "image_1": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE: keep exactly its rendering (PlayStation 2 era game cutscene, painted low-resolution game textures, simple shading), its soft white daylight, its painted groomed snow and fir trees. Do NOT take its camera angle, the steep slope, the valley, the lake or the town.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly, his BACK VIEW: the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie (from behind we see their black strap around the beanie), dark hair at the nape, the brick-red jacket with the grey chevrons on the back, the dark grey backpack on his back, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the two black poles, exactly as drawn.",
            "image_4": "PLAN 8 FRAME (our accepted frame): how the hero looks from behind in our rendering: the jacket with the chevrons, the backpack, the beanie. Do NOT take the path, the buildings, the chairlift or the skis on the shoulder."
        },
        "scene": {
            "plan": "11a (new shot right after 11), 25.3–27.3 s, calm cruising through the forest",
            "subject": "the hero skiing calmly and slowly down a gentle narrow piste through a tall fir forest, seen from behind by a camera that follows him at the same distance",
            "action": "relaxed and calm: he stands almost upright, legs nearly straight, skis close together and parallel, arms straight down and a little out to the sides, the poles held loosely with their tips trailing just above the snow; he is starting a slow, wide, lazy turn, his body hardly leaning, his head up, looking ahead down the trail",
            "location": "a gentle narrow piste winding through a tall fir forest",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "New composition, vertical 9:16: a chase camera follows BEHIND the skier at the same distance, about 4 to 5 m behind him, at the height of his chest, looking down the trail; we see him from behind in FULL HEIGHT, from the beanie down to the skis and the snow, about half of the frame height, in the middle of the frame; the trail goes on ahead of him into the forest.",
                "The hero from image 2 seen from behind: the charcoal beanie with the teal band and the black goggle strap around it, the brick-red jacket with the grey chevrons on the back, the dark grey backpack on his back, the black gloves holding the black poles, the wide charcoal-black ski pants, the dark grey ski boots on the red skis from image 3.",
                "SIZE OF THE SKIS: full-size adult skis, 170 cm long, about as long as he is tall. SIZE OF THE POLES: adult poles, 125 cm long.",
                "The piste: a narrow gentle groomed trail, 8 to 10 m wide, smooth snow with soft corduroy lines and a few old ski tracks, winding away ahead of him; on both sides tall dark fir trees, 15 to 25 m high, much taller than him, their branches heavy with snow; soft long shadows of the trunks lie across the snow; a narrow strip of blue sky between the tree tops.",
                "Calm, quiet, peaceful mood: no other people, no snow spray, no speed."
            ],
            "logic": [
                "Exactly one person; exactly one pair of skis on his feet; exactly two poles in his hands. No animals.",
                "The slope is gentle: it is a calm forest trail, not a steep run.",
                "We see him from behind in full height; the camera follows him at the same distance.",
                "He wears his backpack again (after the snack break).",
                "Measure every object against the man: skis 170 cm, poles 125 cm, fir trees 15 to 25 m.",
                "Soft white daylight like image 1, soft shadows, no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    12: {
        "reference_images": {
            "image_1": "BASE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (an over-the-shoulder close shot: the man's head and shoulder big at the left edge of the frame, seen from behind and a little from the side, his face in three-quarter profile looking to the right into the distance; the wide view fills the rest of the frame on the right: a large open landscape below, a headland in the middle distance, the sky above). Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly: the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, dark hair, fair skin, the brick-red jacket with its collar, the dark grey backpack shoulder strap. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PLAN 8a FRAME (our accepted frame): how the hero's face looks in our rendering: fair skin, dark straight eyebrows, dark hair under the beanie. Do NOT take the chairlift, the other people or the camera angle.",
            "image_4": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE for the new content: its PlayStation 2 game rendering, painted snow, fir forest, jagged snowy peaks and soft white daylight. Do NOT take its camera angle, the skier pose, the lake or the town.",
            "image_5": "PLAN 11 FRAME (our accepted frame, a little earlier): the same outfit and the same day. Do NOT take the table, the food or the camera angle."
        },
        "scene": {
            "plan": "12 of 16, 27.3–29.1 s, on the ridge, the moose",
            "subject": "the hero standing on a high snowy ridge, seen over his shoulder, looking out over a wild valley; far below a tiny moose in a clearing looks up at him",
            "action": "he stands still and looks out to the right over the valley, calm; the wind blows fine snow off the crest of the ridge",
            "location": "the crest of a high ridge above a wild side valley",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 in the same place and size: his head and right shoulder big at the left edge of the frame, seen from behind and a little from the side, his face in three-quarter profile looking to the right (fair skin, dark straight eyebrows, as in image 3); the charcoal beanie with the teal band and the orange goggles pushed up on it; the brick-red jacket with its collar up; the dark grey backpack strap over his shoulder.",
                "Replace the sea, the waves and the beach with a wide wild valley seen from high above: a dense dark fir forest covering the valley floor and the slopes, a small snowy clearing in the forest, a frozen stream winding through it; on the other side of the valley a wall of jagged snowy peaks with rocky ridges, like image 4.",
                "Replace the headland with a rocky snowy spur of the mountain in the middle distance.",
                "At the bottom right, close to him, the snowy crest of the ridge he stands on; the wind blows a thin veil of fine snow off the crest to the right, glittering in the light.",
                "In the clearing far below: a tiny dark brown moose standing in the snow with its head raised towards the ridge. It is far away and very small, clearly smaller than the fir trees around the clearing.",
                "Replace the sunglasses look: no sunglasses, the orange ski goggles are pushed up on the beanie.",
                "Remove all captions; nothing of the sea or the beach remains."
            ],
            "logic": [
                "Exactly one person; exactly one moose, far away and tiny.",
                "The moose is smaller than the fir trees around it: a moose is about 2 m tall, a fir tree 15 to 25 m.",
                "The goggles are pushed up on the beanie; no sunglasses.",
                "The wind blows the snow from the crest in one direction only.",
                "Soft white daylight like image 4, soft shadows, no warm light.",
                "Everything has the same game rendering as image 4: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    13: {
        "reference_images": {
            "image_1": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE: keep exactly its rendering (PlayStation 2 era game cutscene, painted low-resolution game textures, simple shading), its groomed snow, fir trees, snowy mountains and soft white daylight. Do NOT take its camera angle, the skier, the valley, the lake or the town.",
            "image_2": "OUTDOOR CHARACTER SHEET: only the colors and materials of what the hero sees of himself: the sleeves of the brick-red jacket with their cuffs, the black gloves. Do NOT draw his face, his body or the sheet background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the white graphic, and the two black poles with their baskets, exactly as drawn.",
            "image_4": "PLAN 10 FRAME (our accepted frame): how a groomed piste with orange marker poles and a wall of fir trees looks in our rendering. Do NOT take its camera angle or the skier."
        },
        "scene": {
            "plan": "13 of 16, 29.1–31.5 s, first-person view down a steep piste",
            "subject": "a first-person point of view of the hero skiing fast down a steep groomed piste through the forest",
            "action": "he skis fast and starts a turn to the left: the horizon is slightly tilted, the ski tips point a little to the left, the left pole is about to touch the snow",
            "location": "a steep groomed piste winding down through a fir forest high on the mountain",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "New composition, vertical 9:16: FIRST-PERSON VIEW from the eyes of the skier, looking forward and down the slope, like a camera on his helmet.",
                "At the bottom of the frame his own skis seen from above: the front halves of the pair of red skis from image 3 with their black tips and white graphic, close together and parallel, pointing forward, the tips about 1 m ahead of his boots; the toes of his dark grey ski boots just visible at the bottom edge.",
                "At the lower left and lower right corners his own hands: the black gloves holding the black poles, the brick-red sleeves with their cuffs coming in from the edges of the frame; the pole shafts go down and forward, the baskets just above the snow.",
                "Ahead: the steep groomed piste with corduroy lines drops away in front of him and curves to the left between walls of tall fir trees; orange marker poles along both edges; far below, two tiny skiers on the piste; beyond the forest the snowy mountains and the blue sky.",
                "Strong motion blur at the left and right edges and on the snow near the skis from the speed; the far view stays sharp.",
                "The horizon is tilted a few degrees because he is leaning into the turn."
            ],
            "logic": [
                "We never see his face or his body, only his sleeves, gloves, poles, boot toes and skis, as he sees them himself.",
                "Exactly two skis, two hands, two poles. No animals.",
                "The skis are full-size adult skis; from his eyes we see about 1 m of each ski in front of the boots.",
                "Soft white daylight like image 1, soft shadows, no warm light.",
                "Everything has the same game rendering as image 1: painted textures, not photographic.",
                "No captions, signs, labels, numbers or letters anywhere."
            ]
        }
    },
    14: {
        "reference_images": {
            "image_1": "BASE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a low camera looking up; the rider high in the air in the middle of the frame against a deep blue sky that fills most of the frame; the lip he jumped from at the bottom right; spray flying up from the lip at the bottom left), AND keep its kind of rendering. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly: the charcoal beanie with the dark teal band, the orange goggles pulled DOWN over his eyes (he is skiing), the brick-red jacket with the grey chevrons, the dark grey backpack tight on his back, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PROP SHEET: take only the pair of red skis with black tips and the white graphic, and the two black poles, exactly as drawn.",
            "image_4": "PLAN 9 FRAME (our accepted frame) = MAIN STYLE for the new content: its PlayStation 2 game rendering, painted snow and soft white daylight. Do NOT take its camera angle, the slope, the valley, the lake or the town."
        },
        "scene": {
            "plan": "14 of 16, 31.5–34.1 s, the jump",
            "subject": "the hero flying high in the air off a snow cornice against a deep blue sky, seen from below",
            "action": "a clean straight jump without any rotation: skis parallel and close together, the tips slightly up, knees pulled up, arms spread out to the sides holding the poles, body upright and balanced; snow falls off his skis",
            "location": "a snow cornice on a ridge high on the mountain",
            "time_of_day": "bright_alpine_day",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 in the same place and size, high in the air in the middle of the frame, a little above the centre, about a third of the frame height, seen from below and a little from the side: the goggles over his eyes, the charcoal beanie, the brick-red jacket, the backpack tight on his back, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots.",
                "Replace the surfboard with the pair of red skis from image 3 on his feet, parallel and close together, horizontal with the tips slightly up; full-size adult skis, 170 cm long, about as long as he is tall. In his hands the two black poles from image 3, 125 cm long, arms spread out to the sides.",
                "Replace the wave lip at the bottom right with the edge of a snow cornice: a curved overhanging lip of packed snow with a soft rounded edge.",
                "Replace the water spray with a burst of fine powder snow flying up from the lip of the cornice at the bottom left, and a little snow falling off his skis.",
                "Keep the deep blue sky filling most of the frame; a few distant snowy peaks may show at the very bottom left.",
                "Remove all captions; nothing of the sea remains."
            ],
            "logic": [
                "Exactly one person, exactly one pair of skis on his feet, exactly two poles in his hands. No animals.",
                "A straight jump: no flip, no spin, no twist; the skis keep their full length and stay parallel.",
                "The goggles are on his eyes.",
                "Soft white daylight like image 4, a deep clear blue sky, no warm light.",
                "Everything has the same game rendering as image 4: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    15: {
        "reference_images": {
            "image_1": "BASE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (a man in the left foreground from the thighs up, turned towards a laughing woman on the right; a tree with branches framing the top; the low setting sun in the middle right above the horizon; a long board held upright at his side at the bottom left), AND keep its kind of rendering and its warm sunset light. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly: his face, dark hair, fair skin, the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, the brick-red jacket, the dark grey backpack straps, the black gloves, the wide charcoal-black ski pants. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PLAN 8a FRAME (our accepted frame, earlier that day): the hero's face in our rendering, AND the young woman in the mint green ski jacket and the light grey knitted beanie with goggles pushed up on it: take her face, hair and clothes exactly. Do NOT take the chairlift, the man in the blue jacket or the camera angle.",
            "image_4": "PROP SHEET: take only the pair of red skis with black tips and the white graphic, exactly as drawn.",
            "image_5": "PLAN 9 FRAME (our accepted frame) = STYLE for the new content: its PlayStation 2 game rendering, painted snow, fir trees and jagged snowy peaks. Do NOT take its daylight, its camera angle, the skier, the lake or the town."
        },
        "scene": {
            "plan": "15 of 16, 34.1–37.0 s, sunset on the slope with the woman from the chairlift",
            "subject": "at the end of the day the hero and the young woman he met on the chairlift stand at the edge of the slope at sunset, chatting and laughing",
            "action": "he talks to her with a smile, holding a snowball in his right hand at chest height and his skis upright at his side with his left hand; she laughs, looking at him",
            "location": "the snowy edge of a slope high on the mountain, at a big fir tree, with a view over the peaks",
            "time_of_day": "sunset",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 in the same place, size and pose, turned towards her: the charcoal beanie with the teal band and the orange goggles pushed up on it, his face as in image 3, the brick-red jacket open at the collar, the backpack straps, the black gloves, the wide charcoal-black ski pants.",
                "Replace the football with a round white snowball in his right hand at chest height.",
                "Replace the surfboard with the pair of red skis from image 4 held upright at his left side, the tails in the snow; full-size adult skis, 170 cm long, a little taller than his shoulder.",
                "Replace the woman with the young woman from image 3: the mint green ski jacket, the light grey knitted beanie with her goggles pushed up on it, her face and her long brown hair; black ski pants; she laughs, looking at him. Fully dressed in her ski clothes.",
                "Replace the tropical tree with a big fir tree whose snowy branches frame the top left of the frame.",
                "Replace the sea and the beach with a snowy slope and a wide view over jagged snowy peaks; the low orange sun sits just above a ridge in the middle right, its glow lies on the snow like the glitter on the sea.",
                "Replace the car with a snowy mound; nothing of the beach remains.",
                "Warm sunset light: orange and pink on the peaks and on the snow, the two people lit from behind with a warm rim light on their beanies and shoulders, long blue shadows on the snow towards the camera."
            ],
            "logic": [
                "Exactly two people: our hero and the woman from image 3. No animals.",
                "Both wear full winter ski clothes; nothing of the beach clothes remains.",
                "The sun is low and stays in the same place, the only warm-light frame of the film.",
                "Measure every object against the people: skis 170 cm, a fir tree 15 to 25 m.",
                "Everything has the same game rendering as image 5: painted textures, not photographic.",
                "No captions, signs, labels or letters anywhere."
            ]
        }
    },
    16: {
        "reference_images": {
            "image_1": "BASE: the frame to edit, from the original video. Keep its exact camera angle, framing and composition (the man seen from behind in the middle of the frame from the knees up; a group of people around him on the right and in the background; a vehicle with boards on the left; a portable stereo and balls on the ground at the bottom left; a tree framing the top; the low setting sun at the right), AND keep its kind of rendering and its warm sunset light. Only the content changes.",
            "image_2": "OUTDOOR CHARACTER SHEET: the hero exactly, his BACK VIEW: the charcoal beanie with the dark teal band, the orange goggles pushed up on the beanie, dark hair at the nape, the brick-red jacket with the grey chevrons on the back, the dark grey backpack, the black gloves, the wide charcoal-black ski pants, the dark grey ski boots. Do NOT take the standing pose or the sky and snow background.",
            "image_3": "PLAN 8a FRAME (our accepted frame): the two friends exactly: the young woman in the mint green ski jacket and the light grey beanie with goggles, and the young man in the royal blue ski jacket and the white ski helmet with goggles. Do NOT take the chairlift or the camera angle.",
            "image_4": "CAR SHEET: the same off-white SUV, with the roof rack. Take the car exactly, seen from its side and front; on its roof rack a few pairs of skis. Do NOT take the grey sky or the empty snow field.",
            "image_5": "PLAN 15 FRAME (our accepted frame, a minute earlier): the sunset light, the pink and orange sky, the low sun just above the ridge on the right at the same height, the snowy peaks, the PlayStation 2 game rendering. Do NOT take its camera angle.",
            "image_6": "PROP SHEET: the red skis with black tips and the black poles, exactly as drawn."
        },
        "scene": {
            "plan": "16 of 16, 37.0–40.4 s, the finale: after-ski with friends at sunset (still image with a slow push-in)",
            "subject": "the hero seen from behind among his friends, a small cheerful after-ski get-together in the snow next to his car at sunset",
            "action": "everyone stands relaxed in the snow, laughing and talking; the woman in the mint jacket laughs next to him; some hold steaming cups of tea",
            "location": "a snowy flat spot at the edge of the ski area by the parking, with a view to the peaks",
            "time_of_day": "sunset",
            "edit_instructions": [
                "Replace the surfer with the hero from image 2 seen from behind in the same place and size, in the middle of the frame from the knees up: the charcoal beanie with the teal band and the orange goggles pushed up on it, the brick-red jacket with the grey chevrons on the back, the dark grey backpack, the wide charcoal-black ski pants.",
                "Replace the woman next to him with the young woman from image 3 in the mint green ski jacket and the light grey beanie, laughing, fully dressed in her ski clothes.",
                "Replace the other people with a few adult skiers in colourful winter ski jackets, beanies and helmets, among them the young man from image 3 in the royal blue jacket and the white helmet; some hold steaming cups of tea; all fully dressed in winter ski clothes.",
                "Replace the old van with the surfboards with the off-white SUV from image 4 on the left, with a few pairs of skis on its roof rack.",
                "Replace the portable stereo with a small portable speaker standing in the snow; replace the balls with a pair of red skis and a snowboard stuck upright in the snow.",
                "Replace the palm tree with a big fir tree with snow on its branches framing the top of the frame.",
                "Replace the sea and the beach with trampled snow, the snowy slope and the jagged snowy peaks; the low orange sun just above the ridge on the right, exactly where it is in image 5.",
                "Warm sunset light like image 5: orange and pink on the peaks and the snow, warm rim light on the people, long blue shadows on the snow towards the camera.",
                "Remove all captions; nothing of the beach, the swimsuits or the bare skin remains."
            ],
            "logic": [
                "Everyone wears full winter ski clothes; no swimsuits, no bare skin, no beach.",
                "Our hero appears exactly once, seen from behind in the middle.",
                "The woman in the mint jacket and the man in the blue jacket look exactly like in image 3.",
                "The car is the same off-white SUV as image 4.",
                "The sun is in the same place and at the same height as in image 5.",
                "No alcohol: the cups hold hot tea.",
                "Everything has the same game rendering as image 5: painted textures, not photographic.",
                "No captions, signs, labels, logos or letters anywhere, also not on the speaker, the car or the clothes."
            ]
        }
    }
}


def main():
    (HERE / "style_master.json").write_text(json.dumps(MASTER, ensure_ascii=False, indent=2), encoding="utf-8")
    for n, plan in PLANS.items():
        full = {"reference_images": plan["reference_images"], "scene": plan["scene"], **{k: v for k, v in MASTER.items() if k not in ("usage", "style_name")}}
        (HERE / (f"plan_{n:02d}.json" if isinstance(n, int) else f"plan_{int(n[:-1]):02d}{n[-1]}.json")).write_text(json.dumps(full, ensure_ascii=False, indent=2), encoding="utf-8")
        print(n, len(json.dumps(full)), "chars")


if __name__ == "__main__":
    main()
