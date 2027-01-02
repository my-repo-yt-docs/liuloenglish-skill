# Líu Lo English – assets & build method (mirror of Claude's memory notes, updated 2026-12-15)

## Assets the user sent
- Lulo mascot: "Glossy_Lulo_Graduation_Sticker_Sheet" (4 poses) and "Graduation_Owl_Expression_Sticker_Sheet" (12 expressions: wow, wink, shock "!!", thinking "?", love heart, crying, angry, shy, sleeping, reading, idea bulb, party) — transparent PNG sheets
- 10 backgrounds (Dec 13): clay rainbow + flowers, kids' study room desk, pastel night sky, village garden white fence, magic forest glowing mushrooms, tropical beach, farm red barn, lotus pond bridge, blue kids' bedroom, spring meadow
- Frames/boards: kindergarten classroom scenes set, fantasy timber-house empty banner, kindergarten colourful banner, tree-stump house frame; landscapes 49682, 49686–49689
- Item sheets: Dinosaurs chart, Careers poster, 20 emotions chibi, Garden insects chart, Space sheets (2), cute chibi icon sheets (24 and 25 icons — use instead of stock icons), Weather (14), Actions (20), Christmas (20), Food (Day 22, 20 items)
- Lulo set 2 (Dec 15, assets/lulo2, 20 more): excited, thumbs_up, shock2, think2, laugh, love2, cry2, angry2, shy2, cool (sunglasses), sleep2 (cloud), read2, idea2, peek, cheer (pom-poms), determined (fire), happy_flowers, dizzy, worried, hi ("Hi!" wave), gift (Lulo popping out of a gift box hugging a present, confetti — for rewards/surprises/endings), hi_gift (waving "Hi!" holding a present — for openings). Preview: docs/lulo2_expressions.png
- Clothes (Day 23, Dec 16, assets/clothes): 20 chibi girl illustrations wearing each item (T-shirt, Shirt, Dress, Skirt, Pants, Shorts, Jacket, Coat, Sweater, Hoodie, Pajamas, Socks, Shoes, Boots, Sneakers, Hat, Cap, Scarf, Gloves, Swimsuit). User wants these item sets reused in later videos to make interaction with the mascot livelier.
- Word-scene frame images (Dec 15): spiral notebook, open book, pink sticky note, red retro TV, blue sky cloud frame, wooden sign board, green chalkboard (white text on it). Code-drawn frames too: TV, curtain stage, whiteboard, lined notebook, wooden picture frame, tablet, window, taped photo, candy-stripe, speech bubble. Vary frames/layouts between videos.
- Word titles: letters spaced a little apart; spelling letters as loud as spoken words.

## Build method (approved)
- Voice: Kokoro TTS, af_heart, US English, style "B": slower (~0.9, key word ~0.88), expressive punctuation and breath pauses ("Say it with me... pizza!", "Now, let's spell it!"). Every line checked with Whisper; regenerate misheard lines.
- Spelling letters = old approved letters cut from the Day 17 Dinosaurs video (Demucs vocals); F, J, Q, W, Z generated. Never regenerate/pitch-shift letters.
- Per word: "Word!" → "Say it with me... word!" → "Now, let's spell it!" → letters ~0.85–0.9s apart → "Word!" → example sentence → action line → 1s pause → "Now, your turn!" → ~3.2s wait with ticks → praise (Great job / Well done / Awesome / Super).
- Opening: find-mission hook with a Found counter; first word within ~10s.
- Future videos: livelier and more interactive (guess-the-silhouette, Lulo acting out actions, clap/point/say-it-loud prompts, varied mini games, bigger rewards, yes/no questions); reuse items from earlier topics as decorative details.
- Long compilation/review videos: 1440p output is enough; daily videos 4K.
- Frames bigger (Dec 15): image frames fill ~1680x1110 px of the 1920x1080 scene, drawn frames 430–1500 x 95–990; header and counter both top-left; Lulo smaller at bottom-left.
- Items must be big in word scenes (Dec 15: enlarged to ~61% of the frame height in lessons, ~74% in review); don't redo the Big Review video.
- Reading pace of the Big Review video approved (Dec 16) — keep it: voice B (word ~0.88, lines ~0.9); per word silhouette ~1.3s → reveal → "Word!" → ~1.1s pause → "Say it with me... word!" → ~0.7s.
- Big Review (Dec 15): 166 words — Dinosaurs, Space, Bugs, Birds, Food, Jobs, Feelings, Weather, Actions (Christmas kept for a holiday video).
- Backups: push every asset/code/voice change and these notes to this repo automatically.

## Accessories set (Dec 16, Day 23)
- `assets/accessories/` – 26 items cut from the user's accessories sheet (`_sheet_accessories.png`): straw_hat, sun_hat, crown, cap, beret, beanie, fedora, cat_ears, goggles, santa_hat, shoes, sneakers, boots, sneakers_purple, rain_boots, handbag, backpack, scarf, mittens, gloves, heart_glasses, star_glasses, bow_blue, bow_pink, hair_clip, umbrella.
- User rule: for shoes, hats and similar accessories, use these standalone item images (not the girl-wearing versions). Girl versions kept as `assets/clothes/*_girl.png`.
- Reuse them as props or rewards with Lulo in later videos (more interaction).
- Day 23 Clothes: interactive mode (silhouette guess → reveal, reward sticker, gift outro). Output: 4K, about 11:30.

## Retention check (Dec 20, vidIQ, last 28 days)
- Average view ~45–60 s (≈10%). On the sampled video, 25% had left by ~10 s and 60% by ~25 s. Relative retention was 0.12–0.2 (far below similar videos), so most loss happens in the opening.
- Traffic sources:
  - Suggested: 7.7K views, 69 s avg.
  - Ads: 2.7K views, 26 s avg (drags the channel average down).
  - Search/subscribers/browse: ~2 min, 19–27%.
- Changes from Day 24 (flags in the topic config):
  - FAST_HOOK: ~5 s hook with an item burst and the promise "surprise gift at the end".
  - TIGHT: pauses 0.9 → 0.7 s, letters ≥0.8 s apart. Voice speed unchanged.
  - ACTION_EVERY=2.
  - TURN_WAIT=2.4.
  - MUSIC='jingle': Jingle Bells, public domain, synthesized.
  - MUSIC_VOL=0.13.
  - Bigger game cards.
- Day 24 Christmas: 20 items cut from the Christmas sheet plus santa_hat/mittens from accessories. Video ~10:42.

## New format: "Lulo's Adventure" (Dec 20, sample)
- User decisions:
  - Content felt repetitive, had no story and static pictures, so switch to a story adventure with illustrated sentence scenes.
  - Keep 15 words; drop spelling.
- Reference channels: Ms. B Early Education (each word a mini game ~1 min: guess, sound, reveal, repeat), Ms. Rachel (pauses, direct address), Cocomelon (familiar frame with fresh content).
- `story.py` sample flow:
  1. Story hook: Santa's sack has a hole and the gifts fall.
  2. Travel: Lulo flies over a snowy panorama.
  3. For each word:
     - guess by sound, with the item buried in a snow mound;
     - reveal, then the word ×4;
     - animated sentence (bell swings with sound waves);
     - action + Your turn;
     - "Which box?" game;
     - item flies into the gift counter.
- Planned variations per word: guess by sound / peek / shadow / falling; games: which box / what's missing / puzzle / count / odd one out.

## Christmas Adventure, full story video (Dec 20)
- `story2.py` + `topics/xmas_story.py`. Voice is in `voice_xs/`. Command: `python3 story2.py topics.xmas_story out/Name`.
- Structure:
  - Hook: Santa's sleigh, then "follow Santa to the North Pole, find 15 words, surprise gift at the end".
  - 4 locations with a travel scene and a location title: forest, village (winterized), workshop (indoor + decor), North Pole.
  - 15 words, about 32 s each.
  - Guess types: sound / peek / shadow / zoom (magnifier) / fall.
  - Scene animations: swing, hop, build, twinkle, run, smoke, bounce, fill, wave, shake, slide, waddle.
  - Games: boxes / where / missing / shadowgame / count.
  - Review, then outro with Santa and the gift. Length 8:56.
- `assets/christmas_hd/`: 10 HD items from the user (~1000–1500 px). The tree file had a fake checkerboard background, cleaned with rembg.
- User: will prepare better images for future videos (separate HD items).

## Sound effects (Dec 20)
- User: the synthesized laugh/clap sounds felt too mechanical. Now using real recorded sound effects from the vidIQ library (free search), saved in `assets/sfx_real/`:
  - reveal: magic_dust + kids_woah;
  - praise: cheer/applause;
  - hop: boing; run/waddle: snow_steps;
  - twinkle/sparkle;
  - giggle on wave/bounce/shake;
  - hammer for the elf; sleigh bells built from keys_jingle;
  - gift_alert + correct_flourish when a game answer opens;
  - desk_bell when counting.
- "Ho ho ho" uses the Kokoro am_santa voice.

## Farm Animals assets (Dec 21, part 1)
- `assets/farm_hd/`, cut from the user's HD images:
  - cow, cow_call
  - pig
  - sheep, sheep_call
  - horse, horse_call
  - duck_call (white)
  - duckling_call (yellow)
- Speech bubbles ("Moo!", "Baa!", "Neigh!") and backgrounds were removed (rembg + manual mask).
- `assets/sfx_animals/`: real sounds from the vidIQ library for cow, pig, sheep, horse, duck, hen, dog, cat, frog.
- Still waiting on the user for the remaining animals (chicken, rooster, chick, goat, donkey, dog, cat, rabbit, turkey, goose).

## Smoother motion (Dec 21)
- `blend()` now positions sprites to a fraction of a pixel (warpAffine), so slow moves no longer step 1 px at a time.
- `sprite()` rounds sizes to 1 px instead of 2 px.
- `lulo_draw()`: breathing with squash & stretch (feet stay planted). When the pose changes it cross-fades over 0.18 s with a small 6% kick, instead of a hard cut.
- story2 `alive()`: items squash & stretch gently while on screen.
- Frame rate is set with env `LULO_FPS` (default 30). 60 fps takes about 46 ms per frame, roughly 25 min for a 9-minute video.
- Options weighed and not adopted:
  - Remotion/Motion Canvas: would need a full rewrite in JS plus headless Chrome.
  - Manim: aimed at math animation.
  - RIFE interpolation: far too slow on CPU.
  - Spine: needs rigged characters.
  - Meta AnimatedDrawings: humanoid figures only. Could be worth trying for Lulo dancing.

## Lottie effects (Dec 21)
- rlottie-python is installed (`pip install rlottie-python --break-system-packages`).
- `lottie_fx.lottie_draw(fr, path, t, cx, cy, width)` overlays a Lottie JSON with frame caching. Speed: about 35 ms per new frame at 960 px.
- Put Lottie JSON files in `assets/lottie/`. Source: LottieFiles free animations (confetti, stars, clapping, check, balloons…), downloaded by the user; my shell cannot reach the site.

## Approved format (Dec 21)
- The user approved the farm sample (`farm.py`). Use this structure for new videos:
  1. Cold open where frame 1 = the thumbnail, with a real sound in the first second and the big title "Guess the Sound!".
  2. For each word:
     - guess by real sound, the silhouette wiggling on each sound;
     - reveal with sparkle and kids "woah";
     - the word ×4;
     - a scene where the animal speaks (call pose + speech bubble);
     - action, then Your turn, then applause;
     - a game card;
     - the item flies into the "Found x/15" counter.
  3. A teaser for the next item: its sound + a peek.
- Render at 60 fps. Real animal sounds; 15 words; no spelling.

## Farm Animals full video (Dec 22)
- `farm2.py` + `topics/farm_story.py`, voice in `voice_farm2/`. Command: `LULO_FPS=60 python3 farm2.py topics.farm_story out/Farm_Animals`.
- 15 animals across 4 locations: barnyard, meadow, pond, chicken coop. Length 8:08.
- Real sounds for cow, pig, horse, goat, sheep, dog, duck, hen, chick. Duckling = duck sound pitched up.
- Kokoro am_puck voices the donkey, turkey, goose and rooster.
- Rabbit has no sound: "Who is hiding?" peek from a bush, and it hops.

## Farm v2 (Dec 22)
- User said the horse and pig sounds were not right, and asked for more fun.
- New real sounds from Mixkit (free license, commercial use, no attribution), saved in `assets/sfx_mixkit/`: pig grunt, stallion neigh, donkey, rooster crow, goat baa, hen cluck, horse gallop.
- The best 1–3 s segment is picked automatically by energy window and saved to `assets/sfx_animals/`.
- OpenGameArt has CC0 animal sounds too, e.g. donkey bray. Only turkey and goose are still TTS (am_puck).
- Fun additions:
  - Background music: "Old MacDonald" (traditional, public domain) on marimba + bass + shaker (`farm_music`, MUSIC=farm).
  - Confetti bursts on reveal, praise and game answer.
  - Sunburst behind the reveal.
  - Zoom punch on reveal and on each call.
  - Kids "whoop" when an animal is found.

## Thumbnail Lulo poses (Dec 22)
- User: Lulo had the same pose on every thumbnail. Never reuse the pose from the last 3 thumbnails, and match the pose to the topic, e.g. shock2 / think2 for a guessing video.
- Already used: love (Day 2x, twice), wow, cool (Day 23), gift (Day 24), excited (Christmas Adventure, Farm v1).
- Farm options made: A = shock2, B = laugh, C = think2.
- Unused so far: shock2, laugh, think2, peek, cheer, thumbs_up, hi, idea2, determined, party, wink, read, dizzy.

## Monkey's Trip to the Moon – full (30/12/2026)
- 8:38, 15 vehicles, 1440p HEVC (313 MiB, crf 22). Build: `python3 vehicle_tex.py && python3 rocket_fix.py`, then `H3=1080 JOBS=three/moon_full_jobs.json python3 moon.py topics.moon_full out/Moon jobs`, then `./build_moon_full.sh` (resumable, ~2 h: 3D 75 min, compositing 15, encode 25).
- 3D scenes in three/party3d.js: egg2 (static background drawn once = 3x faster), rideRoad themes (park, town, autumn, coast, farm, pink, night, sunset, rail), rideWater, rideSky, parade.
- Voice files are cached by key: when a line's text changes, delete the wav first (4 lines were wrong because of the demo's cache). Always run the final check: Whisper on every spoken line of the finished mp4.
- No cloud_sky frame on 3D scenes (it has a solid rectangle). Word frame stays >= 10 px from the top edge; ride bubbles avoid Lulo.

## Monkey's Party v2 opening (30/12/2026)
- 19:14. 0-3 s: carousel close-up (three/party_hd/tease.mp4, rendered 2400x1350 and cropped), cow found at 0:06 (was 0:18), lion without long pauses (`fast` 1 / 2 in topics/animal_party_full.py).
- `splice_party.py` renders only up to a keyframe of the old file after the dog scene starts and stream-copies the rest. Keep the file under 400 MiB (head at crf 25).

## Vertical 3D Short "Where is Monkey?" (30/12/2026)
- short3d.py (prev t,t | full) + shell3 scene in three/party3d.js: shell game with 3 identical eggs, wrong eggs hold a cow and a lion, Monkey is in the last one; ends with "Come to Monkey's party!". 1080x1920, 24 s, about 5 min to render. Reusable: change order/wrong/swaps/colours for new episodes.
- Thumbnails can use a 3D backdrop: `stage` scene in three/party3d.js (balloons, gifts, flags, raised 3D title; settings in three/s2.json) + thumb_party_3d.py puts the 2D characters on top. User asked for 3D thumbnail backgrounds (31/12/2026).
- Short 2 "Who's in the box?" (31/12/2026): short_box.py (prev | full | comp = only text/sound again) + boxGame scene: present shakes and calls, 3-2-1, lid bursts open; duck, horse, Monkey; fireworks + Happy New Year ending. 28 s. Change animals via RD/SND/SAY.
- 3D Lulo: `makeLulo()` in three/lulo3d.js; root.pose({wingL, wingR, flapY, blink, happy, talk, lookX, lookY, turn, tilt, nod, sq, tassel, footL, footR, hatY}). Height 3.05 units below centre * scale. Short 3 (1/1/2027): short_dance.py + luloDance scene (freeze dance; music is muted during freeze).

## Vehicles video with the real 3D Lulo (31/12/2026) - replaces "Monkey's Trip to the Moon" for 2/1/2027
- topics/lulo_moon.py (15 vehicles) and lulo_moon_demo.py (3). `L3 = 1` switches moon.py to: lulo3() host, driver() = 3D Lulo inside the 2D vehicle through window masks (vehicle_win.py -> three/tex_lulo, win.json; WebGL stencil), lips follow his voice (E.env), child's lines as a badge at the bottom, no Monkey.
- Full build: H3=1080 JOBS=three/lulo_moon_jobs.json python3 moon.py topics.lulo_moon out/LuloMoon jobs, then the same steps as build_moon_full.sh with a timeline file for topics.lulo_moon. Waiting for the user's OK on the demo.
- Keywords (vidIQ, 31/12/2026, searches/month): surprise eggs 447k, cars for kids 212k, vehicles for kids 186k (competition 50), trucks for kids 116k, learn vehicles 78k (+76%), vehicles for toddlers 52k, learn vehicles for kids 45k, vehicle names for kids 16k (competition 36).

## New background music (user asked for a change, 31/12/2026)
- music2.py: road_music (whistle + ukulele + marimba, 116 BPM swing) and zoom_music (synth-pop, 128 BPM). Set MUSIC = 'road' / 'zoom' in the topic file; moon.py passes it to render.mix. demo_mix.py makes both demo versions. Music can be swapped after the picture is rendered: run render_chunks.py TL -1 12 DIR, then remux.
- User chose road_music (Nhạc 1) for the vehicles video (31/12/2026); use it as the default style for the next Lulo journeys.

## The user's backgrounds rebuilt in real 3D (31/12/2026, demo sent)
- The user asked to turn the backgrounds he sent into 3D and combine them with the videos. party3d.js `BG3` / theme3(): farm2 (barn, windmill, pond), jungle2 (waterfall, vines, mushrooms), ncity (skyline, crescent, trees with lights), rainbow (clay flowers, arch). Use them as `theme` in rideRoad and `place` in egg2. bg_demo.py makes the comparison demo (4 rides, 30 s).
- The full vehicles render was stopped on his request ("demo trước"); first 6 clips are in three/lulo_moon.

## Scene store (1/1/2027, user asked to keep rendered frames for reuse)
- `three/store/` keeps every finished 3D clip (no words, no sound) under a hash of scene + arguments + lip-sync + length + size; `cap3d.mjs` links it (`REUSE`) instead of drawing again. `store_add.mjs JOBS` adds older clips. After changing the 3D models themselves set `"fresh": 1` in the job file.
- Not in git (1.3 GB+); a workspace reset loses it, the clips are then drawn again.
- Browser restarts every 3 clips (`max` in the job file): memory grew until the kernel killed one renderer.

- 1/1/2027: vehicles thumbnail remade with `thumb_veh2.py` (3D scene `tveh` in party3d_t.js): natural 3D street, one huge egg with the fire truck inside, amazed Lulo, words SURPRISE EGGS!. Replaces the sunburst version. `keep` argument = recompose without redrawing 3D.

- 1/1/2027: **Pictures -> 3D puppets** (user's idea, approved way for animals): the user makes 2x2 sheets with ChatGPT (glossy 3D toy style, side view facing left, legs/tail separate, transparent). `dino_rig.py` cuts each animal, builds depth and movement weights (head, jaw, tail, legs, arms, wings; points are sheet pixels), `three/dino3d.js` = `makeDino(name, height)` with `.up(t,{walk,roar,sing,head,tail})`, `.dark()`. Much nicer than modelling shapes in code. Scenes: `three/dino.part.js` (dinoEgg, dinoGiant, dinoRow, dinoRide, 4 valley backgrounds with volcano). Use the slim texture folder `three/tex_dn` (memory!). Video: dino_story.py / build_dino.sh. Thumbnail: thumb_dino.py.

- 1/1/2027: **Hungry Monster** (fruit + colours): user's pictures assets/fruit_hd. `puff_rig.py` -> meshes and a fur mask, `three/puff3d.js` = makeFruit / makeMonster (`.fur(from, to, k)` colour wave, patterns: stripes, dots, pine, rainbow...), scenes `three/fruit.part.js` (mEat, mTalk, mRow), fruit_story.py, build_fruit.sh, thumb_fruit.py. Third voice 'm' = child's voice pitched down (.8).
- **User 1/1/2027: the mascot must change places more often.** Every scene gets a `way` ([[time, x, z], ...], `walkAt`), Lulo comes in from the side, goes to look, runs to the friend to celebrate; 6 layouts alternate left / middle / right; on the right he faces left (`faceIt`).

- 1/1/2027: **Doctor Lulo** (body parts): assets/doctor_hd (sad + happy pose per animal). `doctor_rig.py` (also repairs the drawings), `three/actor3d.js` makeActor(name, height), scenes `three/doctor.part.js` (clinic, curtain with shadow, dressDoctor coat, tools, dRoom, dGroup, dRow), doctor_story.py, build_doctor.sh, thumb_doctor.py. `lift()` keeps a mark over the same spot of a picture when it is drawn nearer to the camera.

- **User 2/1/2027: "Giọng con vật hơi chưa rõ".** Don't pitch the KittenTTS child's voice up or down for animals. Use `animal_voices.py`: one clean Kokoro speaker per animal (am_puck, af_bella, af_nova, am_fenrir, am_michael, af_sky, am_eric), raised 6-22 %, presence 2-5 kHz, louder (rms .155), slow. `replace()` keeps each line's length, so only the sound is rendered again (render_chunks -1, then mux with -c:v copy).

- 2/1/2027: **Short "Feed the Monster"** (1080x1920, 28 s, ~5 min to render): short_monster.py (prev | full | comp) + mShort scene (three/mshort.part.js). 6 fruits, one every 3.5 s, name -> bite -> ??? -> new colour; burp turns him white again so the end runs into the start. Change FR for new episodes. Monster voice = clean am_fenrir.

## Great Animal Race (Tet 2027, 2/1/2027)
- `zodiac_story.py` (voices | jobs | prev), `zodiac_story_tl.py`, `build_zodiac.sh`, `three/zset.part.js` (seven NEW places, `tetSet(0-6)`: village street, peach forest, river with red bridge, rice terraces, bamboo forest, mountain above the clouds, night lantern festival), `three/zodiac.part.js` (zOpen, zEnv red envelope, zRide, zRow, zLion, zFinish, zGoat). User: new backgrounds for new topics, not the old ones again.
- Puppets from the user's four sheets `assets/zodiac_hd/z1-z4.png` through `zodiac_rig.py`; build the slim folder `three/tex_zod` with it.
- `merge_parts.py name:MARK[:scene,...]` puts a part file into party3d.js and builds the bundle.
- `three/store/` is the user's reuse store: never delete it to free disk space (the files are hard links, so deleting frees almost nothing). Rebuild: `node store_add.mjs X_jobs.json` for every job file.
- Real clips: `assets/real/*.mp4` (1280x720, 30 fps, all-intra), scene `zTV` (3D screen, Lulo with a star pointer), `real_tv()` in zodiac_story.py; the overlay lays the clip only on the dark screen pixels. Pexels file links: WebFetch of the video page, "Edit in Canva" link. Mixkit: only "Stock Video Free License".
- Finished: out/Lulo_Animal_Race_1440p.mp4 (5:50, 253 MB), delivered 2/1/2027.

## Lulo Builds a House (construction machines, 2/1/2027) - no pictures needed
- `three/mach.part.js` (MX): eight machines made of real 3D parts: `machine(key)` -> group with `.up(t, { d: metres driven, on, a1/a2/a3 (excavator), tip/load, bl, sp, lift/bricks, bo/ext/rope/tw (crane) })`, `.h/.f/.b` sizes, `.dark()` for shadows; `fuse()` merges a rigid group into one mesh per material (fast on the software renderer).
- `three/site.part.js` (CX): `siteSet(0-6, time of day)`, `builder()` = Lulo with hard hat and safety vest, `houseB().set(step, p)` = the house grows in 8 steps, scenes cOpen, cGuess (garage), cWork, cRow, cRide, cHook, cTV (construction screen for real clips), cFinal, cParade.
- Wrap new part files in an IIFE (`const X = (() => { ... })()`), so short helper names cannot clash.
- Story `house_story.py`, build `build_house.sh`. Keep recognisable people out of the real clips.
- Do not let the child voice say "dig" alone: it sounds like a bad word (use "scoop").
- Finished: out/Lulo_Builds_a_House_1440p.mp4 (4:51, 196 MB), delivered 2/1/2027.

## Lulo's Ice Cream Shop (2/1/2027)
- `three/ice.part.js` (IX): `iceSet(0-6)` places (shop street, candy land, pier, ice-cream mountains, park, pink shop, night carnival), `seller()` = Lulo with whipped-cream hat and apron, `mixer(a, b, c)` color mixing machine, `tub(c)`, `cone5(c)`, `tower()` = 8 scoops falling one by one, `truckI`. Scenes iOpen, iServe, iTower, iRow, iRide, iTV, iParty. Textures `three/tex_ice/`.
- Story `ice_story.py`, build `build_ice.sh`, thumbnail `thumb_ice.py` (kind `tice` in party3d_d.js).
- Titles next to a tall tower sit at the side, never over it. Pexels files of ROMAN ODINTSOV need the `uhd_2732_1440_30fps` pattern.
- Finished: out/Lulo_Ice_Cream_Shop_1440p.mp4 (3:55, 158 MB), delivered 2/1/2027.

## Lulo's Magic Garden (2/1/2027)
- `three/garden.part.js` (VX): `veg(key, size)` = 8 vegetables with faces (carrot, tomato, corn, potato, pumpkin, onion, broccoli, peas), `farmer()` = Lulo with straw hat and dungarees, `gardenSet(0-6)` places (farm, sunflowers, greenhouse, orchard, lavender, mushrooms + rainbow, sunset party). Scenes vGrow (pull out / bud opens), vPull (everybody pulls the giant carrot), vRow, vRide (tractor + wagon), vTV, vParty.
- `farm_rig.py`: the farm animals with red scarves (tex_party) as puffy actors for `makeActor` (cow, pig, horse, sheep, goat, donkey, duck, bunny, dog, hen), textures `three/tex_gar/`; their voices are in `animal_voices.py`.
- Story `garden_story.py`, build `build_gar.sh`, thumbnail `thumb_gar.py` (kind `tgar`).
- **Painted look (user asked for finer drawing, 2/1/2027 – use it in all new videos):** in `garden.part.js`: `paint(root)` puts brush / leaf / wood / soil / grass textures and soft light from above on every plain shape (`plain: 1` = shading only), `tufts()` blades of grass, `leaf()` pointed leaves and petals with veins, `fz()` face with brown eyes, brows, cheeks, open smile and a real blink, `bloom()` flowers, `cloud`, `bigTree`, `tree`, `bush`, `barn`, mill, bees, denim dungarees with stitches. Static places are baked, so the extra detail costs no render time; keep moving parts light (fuse them, few triangles).
- Finished: out/Lulo_Magic_Garden_1440p.mp4 (4:31, 225 MB), delivered 2/1/2027. Recap captions sit at the top so they never touch the labels (ice cream video re-joined too).
- 2/1/2027: **Animals must really move** (user). `move_rig.py` cuts 8 animals into parts (frog, horse, elephant, duck, monkey, parrot, penguin, bear), `three/actor4.js` makes the rig (`makeMover`), `three/move.part.js` (YX) holds the moves (`MV`), Lulo's copies (`LM_`), 9 places (`actSet`) and the scenes yMove/yRow/yParade/yStage/yTV. Story: `move_story.py`, build: `build_mov.sh`.
