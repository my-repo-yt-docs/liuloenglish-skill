# Líu Lo English – channel rules (mirror of Claude's memory notes, updated 2026-12-15)

## Channel
- "Líu Lo English": kids' English vocabulary, daily topic videos ("Day N · Topic"), fully in English, US voice, foreign audience. Mascot Lulo the owl. Audience setting ("Made for kids"): the user sets it himself in YouTube Studio; Claude never changes it (user, 2026-12-29). Sister music channel "Bé hát líu lo".
- New channel since Dec 2 (old one deleted). Google account liulotienganh@gmail.com. Facebook page for Reels.
- Deliver every video with title, tags, description — each in its own code block, English.
- Don't redo already posted videos; apply fixes to future videos.

## Content
- Long videos: 20 words, single topic (title subject first), ~10–15 min; Big Review compilation when new words pass ~250; Story Time recap every 8 topics (paused after the Dec 15 reset).
- Research trending topics (past ~1 year only) before each video; topics must not overlap earlier ones (repeat allowed only with different words and title).
- Holiday videos 3–4 days before the holiday, holiday name in title/tags (New Year due ~Dec 27–28).
- No copyrighted characters, no branded toys. Background music: original code-synthesized, different every video, quiet.
- Each video must differ for real (story, games, interactive questions), Lulo hosts with personality, avoid repetitive/templated look.
- Check pronunciation of every line with Whisper; fix misheard words.
- Opening: find-mission hook, first word within ~10s. Shorts currently paused (focus on long videos).

## Visuals
- Icons cheerful, bright, cute, sharp (4K); use the user's own sheets/icons, not stock icon sets.
- Lulo must not cover items or text; Lulo interacts with items; nothing overlaps; vary frames, backgrounds, Lulo expression every video.

## Thumbnails (current style = Day 17–22 sticker style)
- One giant main subject (sticker outline + shadow), 1–3 smaller props, Lulo smaller beside it reacting with a varied expression (12-expression sheet).
- Big multicolour chunky title word (dark outline + white outer stroke), short ("YUMMY!", "DINOS!", "166 WORDS!"); position varies.
- Different illustrated background each day (user's background set), bright colours, no sunburst/light rays.
- Nothing overlaps; bottom-right ~15% kept clear (duration badge); don't cut subject details.

## Posting schedule
- From Dec 20, 2026: one video every 2 days, not daily.

## Topic research (Dec 21, vidIQ)
- Own channel, best videos (28 days): Jobs 1.37K views, Sea Animals 1.2K, Action Words 1.17K, Body Parts 969, Dinosaurs 824, Toys 821. Reviews and compilations are weaker.
- Keywords:
  - "guess the animal sound": 90K/mo, competition 48.
  - "farm animal sounds": 104K, +144%.
  - "animal sounds for kids": 183K, +42%.
  - "farm animals for kids": 89K.
  - "wild animals for kids": 81K, competition 47.
- Next topic: Farm Animals with sounds, in story format ("Lulo visits the farm", guess the sound). After that: Wild/Jungle animals with sounds. New Year around Dec 27.
- Real animal sounds in the vidIQ library: cow, pig, sheep, horse, duck, dog, cat, hen, frog, goat. No rooster or donkey; generating them costs credits.

## Video formats (Dec 22)
- User: guess-the-sound alone feels repetitive. Rotate formats every 2 days:
  1. Guess the Sound / shadow.
  2. Matching / sorting games ("What does it eat?", "Where does it live?", "Big or small?").
  3. Short vocabulary stories (Lulo solves a problem; words woven in).
- Plan:
  - 25/12: What Does It Eat? (matching; farm animals + foods).
  - 27/12: Lulo's New Year Party (story + countdown).
  - 29/12: Wild Animals (guess the sound/shadow).

## 2026-12-24 – "What Does It Eat?" (matching format, Day 28)
- Demo approved by the user. Full video: 15 rounds, 6:10, rendered 1080p60 and upscaled to 1440p.
- Two question types alternate:
  - Feed: "What does the X eat?". Hungry rumble, 3 food cards, a funny wrong try ("Yuck!" + buzzer), then the right food flies into the mouth with chomps.
  - Who: "Who eats Y?". The food is shown with 3 animal silhouettes taken from the eating images; the correct animal comes alive and munches.
- Pairs: dog–bone, cat–milk, rabbit–carrot, monkey–banana, cow–grass, horse–hay, mouse–cheese, hen–worm, squirrel–nuts, chick–seeds, goat–lettuce, panda–bamboo, pig–apple, bear–honey, rooster–corn. Fish is only used as a distractor.
- Engine: eat.py + topics/eat_story.py. Cutouts in assets/food_hd. The user's PNGs already have alpha; for glow-edged ones use the original alpha remapped from 110–230 to 0–1.
- Kokoro reads "peck" as "pack", so avoid that word in voice lines.
- Titles and descriptions: aimed at children (final decision 2026-12-29).

## Rule: avoid repeating backgrounds (user, 2026-12-24)
- Farm Animals and What Does It Eat? (posted back to back) both used farm.jpg in the thumbnail and the cold open. Don't repeat this.
- Each new video's thumbnail and cold open must use a different background from the previous video's. Log it below.
- Inside a video, consecutive rounds or scenes must not share a background. eat.py cycles 6 backgrounds: CYC = rainbow, forest, fence, meadow, lotus, farm.
- Background log (thumbnail / cold open):
  - Farm Animals: farm / farm.
  - What Does It Eat?: farm / farm as uploaded. A rainbow thumbnail exists if the user wants to swap it.
  - Peekaboo Jungle: radial sky-blue gradient / jungle.
  - New Year Countdown: night_city / night_city (rounds in party_room).
- Don't re-render a delivered video just for this. Apply it from the next video on.

## Rule: every thumbnail must look different (user, 2026-12-26)
- Thumbnails of consecutive videos must not share a layout. Change at least 3 of these from the previous thumbnail:
  - layout: hero position, close-up vs full body, number of characters;
  - title: style (rainbow letters vs single color), position (top-left / bottom / side) and tilt;
  - color scheme;
  - background;
  - Lulo: position and pose.
- Log:
  - Farm (A/B/C): rainbow title top-left, sticker animal centre, Lulo bottom-left, farm background.
  - What Does It Eat?: same template, rainbow background. Too similar to Farm.
  - Peekaboo Jungle: close-up lion face between big leaves; yellow one-color tilted title at the bottom; "Who is hiding?" pill top-left; small Lulo peeking top-right; blurred jungle2 background.
  - Peekaboo Jungle v2 (FINAL): vidIQ scored v1 (busy close-up between leaves) 33/100: "too busy / low energy". v2 scored 86/100: plain radial sky-blue gradient with soft rays, one huge white-outlined lion over one bush on the right, stacked title PEEK / A / BOO! on the left (white + yellow, thick dark outline), tiny Lulo bottom-left.
  - Lessons: plain, saturated backdrops beat busy scene backgrounds; one big hero with a sticker outline; the hero's colour should contrast the backdrop (orange on blue); big short words.
  - Title score: "Peekaboo Animals! 🦁 Who Is Hiding in the Jungle? | Wild Animal Names for Toddlers" = 99, the earlier one = 96.
  - Next video: keep the plain vivid backdrop but change colour, layout and title placement (e.g. split screen, title on the right).
  - New Year Countdown (thumb_party.py): night_city background, giant clock left, yellow "10 → 1 / NEW YEAR 2027" badge right, rainbow COUNTDOWN! across the top, Lulo party + monkey + owl bottom-right, fireworks bursts. vidIQ score 75. A plain purple-gradient version scored only 62 ("too busy", "low energy"), so the plain-backdrop lesson doesn't always hold: test both.
  - Title score: "New Year Countdown 10 to 1! 🎉 Count Down with Lulo | Happy New Year 2027 Party for Toddlers" = 89.

## Rule: say the word often, ask fewer questions (user, 2026-12-26)
- Feedback on Peekaboo Jungle: the animal name was said too few times and there were too many questions.
- Spoken lines should be statements, not questions: "Shh! Someone is hiding!", "I see a fluffy mane!", "One, two, three... Peekaboo!". At most one on-screen question.
- Say the target word about 10 times per round:
  1. "It's a lion!"
  2. "Lion!"
  3. "Say it with me... lion!"
  4. "Lion! Lion! Lion!" (built by joining the clean single-word clip 3 times)
  5. "Peekaboo, lion! I see you, lion!"
  6. Kid's turn: "Peekaboo, lion!"
  7. "Bye bye, lion!"
- Apply the same to all future formats.
- Approved spacing (2026-12-26): about 1.2 s between repeats in "Lion! … Lion! … Lion!", and 1.1–1.3 s between lines that contain the word. The earlier 0.3 s gaps were too tight for kids to repeat.
- (2026-12-26, later) The user found plain repetition ("Lion! Lion! Lion!" plus the same chant every round) boring. Approved replacement:
  - Keep the core: "It's a lion!", "Lion!", "Say it with me… lion!", "Peekaboo, lion!".
  - Add one movement line per animal, different for each, e.g. "Let's roar like a lion! Roar!", "Hop like a frog!".
  - Rotate a mini game: loud/whisper (word card grows / shrinks) or the animal introducing itself in a cartoon voice ("Hi! I'm a monkey!").
- Also reinstated, because the user noticed they were missing: the word goes inside one of the user's frame images (rotating notebook / book / sticky note / TV / cloud / wood sign / chalkboard), and icons from earlier sheets (insects, birds) flutter across every scene. Always include frames and icons in new formats.

## Feedback on the New Year demo (user, 2026-12-27)
- Counting must follow real seconds: one number exactly every 1.0 s, steady rhythm (also the 10 → 1 countdown). Not chained to clip length.
- No text may overlap other text: a speech bubble must disappear before a pill appears; no small labels under counted items.
- Speech bubbles: rounded, thick coloured border, dark brown bold text, soft shadow, tail toward the speaker (party.py speech_bubble). The old farm.bubble looked ugly.
- Word frames: use the user's frames, big; inside put the item icon + the word as one centred group; word in bold rainbow letters with a dark-brown outline and shadow (fword_spr), not white-outlined letters (too pale on cream frames). Prefer frames with a wide writing area (wood_sign, notebook_pencil, tv_red, cloud_sky, chalkboard).
- Retention (Peekaboo): keep rounds short (~25 s), end each round with an open loop (doorbell + next friend's shadow), tease the payoff in the cold open ("Stay for the big countdown at the end!").

## Background music (user, 2026-12-27)
- The user wants louder, more kid-catching background music. New Year video uses lib_audio.party_music (original bouncy track: xylophone hook, ukulele off-beat strums, bass, kick/clap/shaker, C–G–Am–F, 126 BPM, compressed), MUSIC_VOL 0.38 (was 0.07 jingle). Music is ducked to 60% under the voice; Whisper still hears every line clearly.
- Use this level (music clearly audible between lines) for the next videos too. The user chose code-made music over a 25-credit vidIQ track.

## Instrument / hint sounds (user, 2026-12-27)
- The sound inside the egg was buried under the background music, so it couldn't be guessed. Rule: whenever an instrument or a guessing sound plays (render.mix kind='inst'), the music drops to ~6% (not the 60% voice duck), and the hint sound is only lightly filtered and loud (lib_instr.muffled vol .8).

## Audience & posting time (Studio, 28 days to 2026-12-26)
- Viewers watch YouTube most 19:00–23:00 Vietnam time (peak 20–22h, strongest Fri–Sun), smaller peak 06–10h; 13–18h is dead. Publish ~17:30–18:30 VN time (not 00:00).
- Geography: India 29.1%, USA 18.0%, Philippines 9.4%. Device: TV 59.7% (co-viewing 1.47), mobile 21.2%, tablet 13.6%. Age 25–44 = 82.7% (parents). New viewers 99.8%, returning <0.1%.
- Upcoming regional hooks: Makar Sankranti kite festival (India, 14 Jan 2027), Sinulog (Philippines, 17 Jan 2027), Lunar New Year – Year of the Goat (6 Feb 2027), US winter/snow, Valentine's Day.
- Surprise Eggs thumbnail (thumb_eggs.py): warm yellow/orange sunburst, cracked red egg + drum centre, instruments around, title at the bottom, Lulo wow top-left. Title score: "Surprise Eggs! 🥚🥁 Guess the Musical Instrument Sound | Drum, Trumpet, Piano & More for Toddlers" = 96.

## Long videos (user, 2026-12-28)
- The user wants ~20-minute videos (videos were getting shorter). First step: Animal Fun compilation (Peekaboo + What Does It Eat + Farm, 22:31, loudness-normalised -16 LUFS, video stream-copied; Farm upscaled to 1440p). New videos should also be planned for ~20 min.

## Data findings via Windsor.ai (2026-12-29, 28 days)
- Ads ran only on older videos (Jobs 1,244 of 1,382 views from ads; Toys 728/824). The 4 newest videos have no ads.
- Organic leaders: Action Words, Sea Animals, Body Parts, 238 Words, Vegetables. Longest watch: Story Time 6:04 avg, 238 Words 3:15, Fruits 2:41. Game formats (Peekaboo 41 s, Christmas Adventure 58 s, Farm 69 s) don't hold better than simple vocab.
- Peekaboo: 71% at 10 s, 34% at 25 s, 18% at 49 s; relative retention 0.05–0.10 (bottom 10%).
- Suggested from: Boppy Blocks (Good Bloo vs Bad Bloo stories), Mania Zone, Visualopedia (200 First Words), Monkey Junior. 0 views from YouTube Kids app.
- Tool split: Windsor = analytics (free), Metricool = posting time/scheduling (YouTube not connected yet), vidIQ = keywords + title/thumbnail scores only.
- Animal Fun compilation v2 (make_comp2.py): 8 s highlight montage, Farm first, Peekaboo last, no mid-video outros, 'Game 2/3' cards.

- Title cards: frames drawn in Python (smooth pop-in + Lulo bob); ffmpeg zoompan on a still image jitters, do not use it.
- 3 Animal Games thumbnail (thumb_comp2.py): three numbered tiles (cow MOO? / dog + bone / lion in bush BOO!), title top, 20+ MIN badge.

## Free voices (2026-12-29)
- User wants free, locally installable voices only (no paid vidIQ voiceover). Kokoro (Apache 2.0): 54 voices, 12 tested for English. KittenTTS mini (Apache 2.0): model from github.com/k2-fsa/sherpa-onnx releases, tag tts-models, kitten-mini-en-v0_1-fp16; run with class Kitten in voice_samples.py (sid 1,3,5,7 = female). Supertonic drops short words: rejected.
- Labelled comparison: voice_samples.py then voice_samples_video.py -> out/So_sanh_giong_doc.mp4. User picked no. 1 (Heart) for adults and no. 17 (Kitten D) for children.

## Two voice roles (user's choice, 2026-12-29)
- ADULT = Kokoro af_heart, lib_tts.say(). CHILD = KittenTTS mini **v0.8** voice "Kiki" (expr-voice-5-f), lib_tts.kid(), speed 1.0. Model kept in tts_models/kitten08 (copy it back when restoring).
- User found the v0.1 child voice "a bit slow and raspy"; v0.8 is about twice as fast and cleaner. Single words: check with heard(); if an extra "s" is heard, use speed .9.
- Demo: duo_demo.py (Lulo + little Monkey).
- APPROVED by the user 2026-12-29 as the standard for all future videos: Lulo/adults = say() (no. 1), child characters = kid() (no. 17, v0.8). Dialogue format of duo_demo.py approved too.

## Surprise Eggs - Vehicles (demo 2026-12-29, waiting for approval)
- User sent 10 pictures (assets/vehicle_hd): car, bus, fire_truck, police_car, ambulance, train, helicopter, airplane, boat, motorcycle. Still missing: bicycle, tractor, ice cream truck, submarine (rocket exists in review/space).
- vehicles.py + topics/vehicles_story.py: drawn city street, drawn vehicle egg, story = little Monkey wants a fire truck and finds it in the last egg; Monkey rides each vehicle across the screen. Sounds in lib_vehicle.py (siren/train synthesised, jet from the vidIQ library).

## Monkey's Party - story version of the compilation (demo 2026-12-29, waiting for approval)
- User asked to remake the compilation as ONE story instead of joining 3 videos. animal_party.py + topics/animal_party.py: Monkey's friends are hiding; each friend = listen -> count 1-2-3 -> peekaboo -> say the word -> wrong food, right food -> balloon, joins the parade (Walk scene grows); biggest friend is last; ends with the party.
- "Cow!" alone in the child voice is heard as "Ciao": use "A cow!".

## Demo and label rules (user, 2026-12-29)
- Demos: render at 720p (OUT_H=720 LULO_FPS=30). Final videos stay 1440p60.
- Always use the newest frames: animal/vehicle sounds = party.call_bubble(); sentences and counters = party.badge(); speech = party.speech_bubble(). Do not use the old plain white pills (farm.bubble, pill_spr, pillc) in new videos.
- (user, 2026-12-29) Future videos: MORE child voice. The child guesses, counts, greets, repeats the word twice, notices the hunger, praises; Lulo only sets up, names the word and corrects. Aim for the child to have about 2/3 of the speech.
- Child voice says "Uh-oh!" badly (sounds like "E-O"): use "Oh no!".

## three.js 3D scenes (user, 2026-12-29: use them in future videos too)
- Combine short 3D scenes with the 2D rounds: openings, reveals, transitions, rides, endings. Folder three/: scene.js (egg + car, animal train with the 2D animals as passengers, 3D Lulo with bouncing HELLO!), cap.mjs renders frame by frame in headless Chromium (software WebGL, about 1 s/frame at 720p), audio.py mixes the sound.
- Setup: cd three; npm i three esbuild opentype.js@1.3.4; in three/examples/jsm/loaders/TTFLoader.js import 'opentype.js' instead of the CDN URL; link playwright from /opt/npm-tools/node_modules; npx esbuild scene.js --bundle --outfile=bundle.js --loader:.ttf=binary; node cap.mjs prev 1,2,3 or node cap.mjs full.

## Monkey's Party, full version (28 friends, 19:30)
- topics/animal_party_full.py + party_full_tl.py; render with render_chunks.py (12 resumable chunks, 2 at a time). Mini games rotate: feed / act / loud-whisper; roll call after 7, 14, 21 friends. Child voice says "chick" as "check" (adult too): cat used instead.
- (user, 2026-12-29) Do NOT model Lulo in 3D (looked ugly). Mascot and animals stay the user's 2D art inside the 3D world, with movement: bounce on the beat (126 BPM), sway, squash and stretch, pose changes (toon() in three/party3d.js).
- party3d.js trainScene = approved direction pending; render with cap3d.mjs job.json (about 1.25 s per 720p frame).
- Main video "Monkey's Party" must include 3D scenes; the all-2D render was cancelled.
- APPROVED 3D style (2026-12-29). party3d.js scenes: train, balloon, boat, cold (3D title + bushes), carousel (all friends around a cake). animal_party.py uses them through Clip3D / Walk3 / PCold3 / BigEnd3; bub3() puts the 2D speech bubble on the speaker's head (positions saved by cap3d.mjs). Order: python writes party_jobs.json, node cap3d.mjs party_jobs.json, then render_chunks.py.

## Metadata wording (user, FINAL on 2026-12-29 22:12)
- KEEP titles, descriptions and tags aimed at children (for kids, toddlers, preschool...). This replaces every earlier note that asked to leave such words out.
- The "Made for kids" audience setting is separate from the wording. Claude never switches it on or off; the user decides (told on 2026-12-29 that YouTube requires it for content directed at children).
- Monkey's Party final: 19:34, 1440p30, 12 chunks joined with loudnorm -15 LUFS.

## Quality rule (user said the 3D looked broken, 2026-12-29)
- Final 3D: render at 1920x1080 (never 900p), JPEG .98, intermediate crf 10-12. Final file: HEVC (libx265 crf ~25, hvc1), never x264 capped at 2.1 Mbps. Chain: render_master.py -> encode_hevc.sh. Send limit 400 MiB.
- Lulo cut-outs are small (~400 px): use assets/lulo_hd (lulo_smooth.py). Textures need edge bleeding (no white dots).

## Monkey's Trip to the Moon (vehicles video, demo 2026-12-29, waiting for approval)
- Replaces the first vehicles demo. Monkey wants to go to the moon; opens eggs; each vehicle is fun but "can't go to the moon"; the rocket is last. moon.py + topics/moon_demo.py; 3D worlds in three/party3d.js: moonCold, egg (places town/beach/pad), rideTown, rideSea, rideRocket, moonEnd. Monkey sits INSIDE the vehicle (key_m textures; rocket_off = no flame).
- All 15 vehicle pictures are in assets/vehicle_hd. Full order idea: bicycle, car, bus, motorcycle, tractor, ice cream truck, police car, ambulance, fire truck, train, boat, submarine, helicopter, airplane, rocket.

## Retention findings (30/12/2026)
- New videos get 1-2 days of suggested traffic, then stop; ~97% of views come from suggested videos.
- Peekaboo: 100% -> 31% of viewers by 0:30, average 0:40 of 8:13 (below most videos of similar length).
- Best average watch time: Lulo's Big Adventure (20-min story) 5:10, 238 English Words (21 min) 2:51; most vocabulary/guess videos 0:40-1:00.
- Rule for next videos: open with the most exciting moment (0-3 s), first reveal within ~7 s, no counting for the first egg, a story goal from the start. Story videos 10-20 min.
- Trip to the Moon v2 follows this (first reveal 0:06 instead of 0:17). `splice_head.py` re-renders only the beginning and joins it to the finished rest.
- (user, 2026-12-30) The words on a thumbnail must match the video title (same key phrase); max one phrase and 2-3 big elements.
- (user, 2026-12-31) Side-by-side poses look unattractive on thumbnails: show an action moment (present bursting open, friends jumping out), big happy faces, 3D background.
- (user, 2026-12-31) NEW MASCOT DECISION: Lulo is now real 3D (three/lulo3d.js, modelled on the original 2D art; replaces the old rule "never model Lulo in 3D"). He is the main character running through all new videos, not Monkey. Titles must not be built around Monkey: use SEO keywords people search for.
- 31/12/2026 18:50: full Lulo vehicles video (15 vehicles, 3D user backgrounds, road_music) delivered; metadata in docs/lulo_vehicles_youtube.md. Post 2/1/2027 18:00 instead of Monkey's Trip to the Moon.
- 31/12/2026, standing rule from the user for ALL later videos: moving parts of the item pictures must move a little (wheels turn, rotors and propellers spin), 3D edges must be crisp (no blurry outlines), use his backgrounds and word frames in their 3D versions, and give the 3D Lulo many expressions.
- 31/12/2026 21:35, the user: Lulo now plays a CHILD and has the child's voice (Kiki, `kid`); the narrator keeps the old adult voice (af_heart, `say`), shown as a badge at the bottom. topics: HOST = 'k'.
- 31/12/2026 21:38: redo the peekaboo compilation (nA2F5jpgskQ, still private) in this style FIRST, then the vehicles video. Monkey is REMOVED as host: Lulo gives the party ("my party"); new title and description needed.
- 31/12/2026 22:26: no clapping / applause sounds in the videos (music and effects).
- 1/1/2027 07:04: full "Peekaboo Animals with Lulo" delivered (19:12, 1440p HEVC, 403 MB): no clapping, cheering kept, name boards never cover the animals' faces, sound words below the purple badge, HELLO FRIENDS above the bubble. Metadata docs/lulo_party_youtube.md.
- 1/1/2027: background music was a bit loud at .30 → MUSIC_VOL .19 (about 4 dB lower) for the vehicles video and as the new default with the 'happy' track.
- 1/1/2027 09:16: vehicles video rebuilt and delivered (8:18, 1440p, 234 MB): Lulo with the child voice, narrator adult, 'happy' music at .19, turning wheels, no clapping. Replaces the 31/12 file.
- 1/1/2027 09:25: new Peekaboo video is RlFkMPxS1ZE (public 07:32, first CTR 1.6% with only 5 views so far). Old thumbnail (4 friends in a row, nothing hidden) replaced by proposals docs/thumbnail_peekaboo_A.jpg (dark shape + "?", recommended) and _B.jpg (one huge elephant). Reference: Ms. B "What's That Animal?" (5.4M / 4.9M views) hides a silhouette; own Jungle video (1,044 views) shows one big animal. Guessing videos: hide something in the thumbnail, few big objects, warm background.
- 1/1/2027 11:32: user does not want flat colour / sunburst-ray backgrounds in thumbnails (looks generic). Use the natural 3D scenes (theme3: jungle2, farm2...) with a light depth blur and soft sunlight.
- 1/1/2027 14:06: next video = topic 1, sea animals ("What's That Sea Animal?"). User: whale must look like a real whale; polish every animal's shape carefully; make the full video directly, no demo for this one.
- All 15 sea animals are own 3D models (three/sea3d.js, sea3d_b.js): crab, clownfish, turtle, octopus, starfish, jellyfish, seahorse, pufferfish, stingray, squid, penguin, seal, dolphin, shark, whale. Lulo travels in an air bubble. Script: sea_story.py, build: build_sea.sh.
- 1/1/2027 15:48: penguin redrawn (round head, soft neck, pear body, white heart face, yellow chest); the first version looked like an egg.
- 1/1/2027 16:45: sea animals video delivered (6:19, 1440p HEVC, 309 MB, new penguin). Suggested posting 4/1/2027, vehicles 2/1. Metadata docs/lulo_sea_youtube.md. Peekaboo RlFkMPxS1ZE: 297 views at 15:07 (49 at 13:00), tags added 15:07.

## Real video clips (user rule, 2/1/2027, for every next video)
- Put in a little real footage of the things taught (free for commercial use: Pexels through vidIQ `find_broll`, Mixkit), not much: about 2-2.5 seconds per clip.
- The clip plays inside a decorated 3D frame (never bare full screen), with Lulo next to it: he points at it, leans in, copies the movement.
- Credit the Pexels/Mixkit authors in the description. No people's faces, no scary or hurt animals.

## Thumbnails must differ (user, 2/1/2027)
- The user found the thumbnails too much alike (Lulo left, item right, yellow words at the bottom, blue sky). From now on every thumbnail gets its own camera, main colour, pose of Lulo and lettering (place, font, colour, plate, angle); never repeat the layout of the last five videos. Words still = key phrase of the title, 2–3 big elements, bottom right corner free (duration badge).
- Layouts used in `thumb_set.py` (kind `thx`): vehicles = three open eggs with fire truck, police car, bus, green road sign at the bottom; sea = Lulo rides the whale, words top left; dino = giant head from the right, slanted orange words; monster = centre, purple night, words left and right; doctor = giant face left, words on a pill top right; race = pink, crowd from the front, arched red words on top; house = warning sign plate; ice = tower left, three stacked colour words right; garden = cut through the soil; move = three slanted comic pictures (parrot, Lulo, monkey), words bottom left.
- Posting rhythm recommended 2/1/2027: one video every 2 days, about 18:00. The user has scheduled everything up to Doctor Lulo.

## Lulo must move around more (user, 1/1/2027, repeated 2/1/2027: "remember this rule")
- Standing rule for EVERY video: Lulo changes place several times in every scene and does not stay on one side. In a round he crosses the picture at least once (left <-> right, in front of or around the friend), comes closer to the camera and goes back.
- Check before rendering: in the `way` list of each scene there are at least 4 places, and at least one big move (3 units or more in x). Small steps of a few tenths do not count.
