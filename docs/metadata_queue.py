"""Cleaned YouTube metadata waiting to be applied (10 Windsor writes a day). Run: python3 docs/metadata_queue.py -> prints JSON in order. restore=True: only write the description if it is still empty on YouTube."""
import json
SUB = "👍 Subscribe to Líu Lo English for a new topic every day!"
def classic(intro, words, checks, tags): return f"{intro}\n\nWords in this video: {words}.\n\n" + "\n".join("✅ " + c for c in checks) + f"\n\nWatch, listen and repeat together!\n\n🔔 Subscribe to Líu Lo English for more vocabulary videos!\n\n{tags}"
GFX = "Graphics: Microsoft Fluent Emoji (MIT), Google Noto Emoji (Apache 2.0), EmojiOne (CC-BY 4.0), Twemoji (CC-BY 4.0)"
C = ["Clear, slow American English pronunciation", "Spelling for every word (letter by letter)", "Simple example sentences"]
Q = []
def add(id, title=None, desc=None, tags=None, restore=False): Q.append(dict(video_id=id, title=title, description=desc, tags=tags, restore=restore))
add('5vrqBGltrb0', "New Year Countdown 10 to 1! 🎉 Count Down with Lulo | Happy New Year 2027 Party", """🎉 Happy New Year 2027! Lulo the owl is getting ready for a big New Year party, and all the animal friends are bringing party things!

Count with Lulo: 10 balloons, 9 stars, 8 candles, 7 cupcakes, 6 party hats, 5 gifts, 4 confetti poppers, 3 fireworks, 2 clocks and 1 big cake. The room fills up with decorations… and at midnight we count down together from 10 to 1! 🎆

⏱ Chapters
0:00 Lulo's New Year Party!
0:06 10 Balloons
0:36 9 Stars
1:04 8 Candles
1:31 7 Cupcakes
1:57 6 Party hats
2:24 5 Gifts
2:48 4 Confetti
3:12 3 Fireworks
3:35 2 Clocks
3:56 1 Cake
4:16 Countdown 10 to 1!

✨ In this video:
• Count numbers 1–10 slowly, one number every second
• Learn 10 party words in English with clear American pronunciation
• Say it with me + fun move-along actions: blow up a balloon, twinkle like a star, shake a gift box…
• A big New Year countdown with fireworks at the end

Subscribe to Líu Lo English for more videos! 💛

#HappyNewYear #NewYearCountdown #Counting #LearnEnglish #LiuLoEnglish""", ["2027 Countdown", "Counting Down", "Family Countdown", "Happy New Year", "Lulo Party", "New Year", "New Year Celebration", "New Year Fun", "Party Countdown", "Party Time", "Learn English", "Count 10 to 1"])
add('E-3F_cpSlYI', None, """Let's move and learn! 🏃‍♀️💃🚲 In this fun English video, Lulo teaches 20 action words with clear pictures, slow spelling, easy sentences and fun mini games.

Words in this video:
crawl, run, walk, dance, laugh, jump, play, stand, drink, write, think, read, sleep, clean, cry, ride, kick, clap, sneeze, sing

⭐ Say each word out loud
⭐ Spell it letter by letter
⭐ Play "What comes next?", "Odd one out" and "Find it!"
⭐ Story time: Lulo's Busy Day
⭐ Collect all the stars for a surprise at the end!

Subscribe to Líu Lo English for a new topic every day!

#ActionWords #LearnEnglish #EnglishVocabulary #Verbs #LiuLoEnglish""", ["action words", "action verbs", "run jump dance", "learn english verbs", "learn english", "english vocabulary", "Líu Lo English"], True)
add('JN9pDsBApKY', None, f"""Let's dive into the ocean and learn sea animals names in English! 🐳🐬🐙 Join Lulo the owl and learn 14 amazing sea animals with clear US English pronunciation, spelling, example sentences, fun games and a story: "Lulo Under the Sea".

Sea animals in this video:
Whale, Dolphin, Shark, Octopus, Crab, Fish, Turtle, Seal, Jellyfish, Shrimp, Squid, Lobster, Penguin, Otter

⭐ Collect all 14 stars for a surprise at the end!
🎮 Games: Who has eight arms?, What comes next?, Which sea animal is it?, Final quiz

{SUB}

Sound effects: Freesound.org (CC0).

#SeaAnimals #OceanAnimals #LearnEnglish #LiuLoEnglish""", ["sea animals", "sea animals name", "learn sea animals names", "sea animals in english", "ocean animals", "learn english", "english vocabulary", "liu lo english"], True)
add('Oy_5gLMzZ9k', None, """👀 What body part is this? Learn 20 body parts in English with Lulo the owl!

In this video you will:
✅ Hear and repeat each body part
✅ Spell every word letter by letter
✅ Say simple sentences like "This is my head!"
✅ Play "What's missing?" and quiz games

Body parts in this video:
Head • Face • Eye • Eyebrow • Ear • Nose • Mouth • Lips • Teeth • Tongue • Arm • Muscle • Hand • Fingers • Leg • Foot • Heart • Brain • Bone • Body

📚 Subscribe to Líu Lo English and learn with Lulo! 🔔

#bodyparts #learnenglish #englishvocabulary #liuloenglish""", ["learn body parts in english", "parts of the body", "body parts vocabulary", "head shoulders knees and toes", "learn english", "english vocabulary", "Líu Lo English"], True)
add('VSzAdo6s3hk', None, """Let's review EVERYTHING we've learned! 🎉 In this Big Review, Lulo goes through all the words from Day 1 to Day 15 – 238 English words.

Look, listen and say it with Lulo! Each word is shown with a clear picture and said slowly twice, with time to repeat. After every topic there's a quick "Find it!" quiz.

📚 Topics in this video:
Day 1 – Fruits 🍎
Day 2 – Animals 🦁
Day 3 – Vehicles 🚒
Day 4 – Colors 🌈
Day 5 – Toys ⚽
Day 6 – Sweets 🍦
Day 7 – Sea Animals 🐳
Day 8 – Vegetables 🥕
Day 9 – Weather ☀️
Day 10 – Actions 🏃
Day 11 – Christmas 🎄
Day 12 – Shapes 🔺
Day 13 – Numbers 1–20 🔢
Day 14 – Santa's Workshop 🎅
Day 15 – Body Parts 👀

Subscribe to Líu Lo English for more videos! 💛

#LearnEnglish #EnglishVocabulary #EnglishWords #LiuLoEnglish""", None, True)
add('C9rZwdYiLTg', None, classic("Fun toys! 🧸⚽🤖 Learn toy names in English with Lulo the owl and Líu Lo English!", "Ball, Teddy bear, Doll, Kite, Balloon, Robot, Puzzle, Yo-yo, Drum, Toy car, Toy train, Dinosaur, Rocket and Bubbles", [C[0], "Real toy sounds: bounce, boom, beep beep!", *C[1:], "Story time: Lulo's Toy Box", "Fun review games and a surprise at the end!"], GFX + "\nSound effects: Freesound.org (CC0)\n\n#toys #toynames #learnenglish #liuloenglish"), ["toy names in english", "toys names", "teddy bear", "robot toy", "toy car", "learn english", "english vocabulary", "líu lo english"], True)
add('BX2I_jbtli4', None, """🚀 Day 21 – Space! Oh no, the planets are hiding! Help Lulo the owl find all 20 space words and learn them in English.

See, hear, spell and say each word, then join in with fun "Your turn!" actions: shine like the sun, spin like Saturn's rings, float like an astronaut and blast off like a rocket! Play "What's missing?", enjoy a short story about Lulo's rocket trip, and finish with a fun quiz.

🪐 Words in this video:
Sun, Moon, Earth, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Star, Comet, Meteor, Galaxy, Rocket, Astronaut, Space Station, Satellite, Telescope, UFO

📅 Subscribe to Líu Lo English and learn with Lulo!

#LearnEnglish #Space #Planets #EnglishVocabulary #LiuLoEnglish""", ["solar system", "learn planets in english", "planet names", "space words", "rocket", "astronaut", "learn english", "english vocabulary", "Líu Lo English", "Lulo owl"], True)
add('XcYJ--0pj10', None, """Let's count from 1 to 20 with Lulo the owl! 🦉🔢 Each number is shown with fun pictures to count, read slowly and clearly, spelled letter by letter, and used in a simple sentence.

🔢 Numbers in this video: One, Two, Three, Four, Five, Six, Seven, Eight, Nine, Ten, Eleven, Twelve, Thirteen, Fourteen, Fifteen, Sixteen, Seventeen, Eighteen, Nineteen, Twenty

🎮 Fun games: easy math (2 + 1 = 3!) · What comes next? · How many can you count? · Odd one out · Find it!
📖 Story time: Lulo counts the party

Say each number out loud and collect all 20 stars for a surprise at the end!

Subscribe to Líu Lo English for more videos 💛

#Numbers #Counting #LearnEnglish #Count1to20 #LiuLoEnglish""", None, True)
add('jQe8O4csUPo', None, """🦜 What bird is this? Guess, listen and learn 20 beautiful birds in English with Lulo the owl!

In this video you will:
✅ Hear and repeat each bird name
✅ Spell every word letter by letter
✅ Learn a fun sentence about each bird
✅ Play quiz games to remember them

Birds in this video:
Owl • Parrot • Eagle • Flamingo • Peacock • Swan • Crow • Dove • Rooster • Turkey • Chick • Sparrow • Pigeon • Woodpecker • Hummingbird • Ostrich • Toucan • Seagull • Robin • Kingfisher

📚 Subscribe to Líu Lo English and learn with Lulo! 🔔

#birds #birdnames #learnenglish #englishvocabulary #liuloenglish""", ["learn birds in english", "birds vocabulary", "bird names", "peacock", "parrot", "owl", "flamingo", "toucan", "learn english", "Líu Lo English"], True)
add('jEAVn-IyGpQ', None, """🦉 Big Review with Lulo! Can you guess them all? Review 166 English words in one fun video. Guess each picture, say the word with Lulo, and play a find-it game after every topic!

⏱️ Chapters:
0:00 Hello from Lulo!
0:07 Dinosaurs
2:47 Space
5:14 Bugs
7:23 Birds
9:48 Food
12:14 Jobs
14:15 Feelings
16:40 Weather
18:31 Actions
20:54 Bye bye!

Watch, guess and say it out loud! 👍 Subscribe to Líu Lo English for more videos.

#LearnEnglish #EnglishVocabulary #EnglishWords #BigReview #LiuLoEnglish""", ["big review", "english words", "learn english", "english vocabulary", "dinosaurs", "space words", "Lulo", "Líu Lo English"], True)
# ---- day 2 ----
add('FvTwVyvNqJc', None, """Ho, ho, ho! 🎄 Santa's sleigh is flying home to the North Pole — let's follow it with Lulo the owl!
On the way, we find 15 Christmas words: listen to sounds, guess the shadows, find what's hiding in the snow, and play fun games. And there's a surprise gift at the end! 🎁

Words: bell, reindeer, snowman, Christmas tree, gingerbread man, gingerbread house, candy cane, stocking, elf, gift, star, Mrs. Claus, penguin, sleigh, Santa.

⏱ Chapters
0:00 Santa's sleigh!
0:13 Snowy Forest – Bell
0:47 Reindeer
1:19 Snowman
1:51 Christmas tree
2:20 Christmas Village – Gingerbread man
2:57 Gingerbread house
3:28 Candy cane
4:02 Stocking
4:30 Santa's Workshop – Elf
5:05 Gift
5:37 Star
6:06 Mrs. Claus
6:38 North Pole – Penguin
7:11 Sleigh
7:44 Santa
8:18 Say them all!
8:47 Surprise gift & Merry Christmas!

🦉 Subscribe to Líu Lo English for more learning adventures with Lulo!
#christmas #christmaswords #learnenglish #englishvocabulary #liuloenglish""", None, True)
add('cqsouUqM0jo', None, classic("Cool vehicles! 🚗🚌🚒 Learn vehicle names in English with Lulo the owl and Líu Lo English!", "Car, Bus, Truck, Train, Airplane, Boat, Bicycle, Motorcycle, Helicopter, Fire truck, Ambulance, Police car, Taxi, Tractor, Rocket and Scooter", [C[0], "Real vehicle sounds: beep beep, choo choo, nee-naw!", *C[1:], "Story time: Lulo's Big Trip", "Fun review games and a surprise at the end!"], GFX + "\nSound effects: Freesound.org (CC0)\n\n#vehicles #vehiclenames #learnenglish #liuloenglish"), None, True)
add('3fRgXR-Mq-E', None, f"""What's the weather like today? ☀️🌧️❄️🌈 Join Lulo the owl and learn 14 weather words in English with clear US English pronunciation, spelling, example sentences, real weather sounds, fun games and a story: "Lulo's Weather Day".

Weather words in this video:
Sun, Cloud, Rain, Snow, Wind, Rainbow, Storm, Lightning, Tornado, Umbrella, Hot, Cold, Snowman, Thermometer

⭐ Collect all 14 stars for a surprise at the end!
🎮 Games: Silly Lulo, What comes next?, What do we need?, Final quiz

{SUB}

Sound effects: Freesound.org (CC0).

#Weather #WeatherWords #LearnEnglish #LiuLoEnglish""", ["weather words", "weather vocabulary", "learn weather in english", "sunny rainy snowy", "learn english", "english vocabulary", "liu lo english"], True)
add('e42Y_k9KVek', None, classic("Bright colors! 🌈🍎☀️🐟 Learn color names in English with Lulo the owl and Líu Lo English!", "Red apple, Blue fish, Yellow sun, Green frog, Orange, Purple grapes, Pink pig, Brown bear, Black cat, White cloud and Gray elephant", [*C, "Story time: Lulo Paints a Rainbow", "Fun games: What color is it? Find the odd one!", "A colorful surprise at the end!"], GFX + "\n\n#colors #learncolors #learnenglish #liuloenglish"), ["color names in english", "learn colors", "rainbow colors", "learn english", "english vocabulary", "líu lo english"], True)
add('CHXHlEp7qAI', None, classic("Yummy fruits! 🍎🍌 Learn fruit names in English with Lulo the owl and Líu Lo English!", "Apple, Banana, Orange, Grapes, Strawberry, Watermelon, Mango, Pineapple, Lemon, Cherry, Pear, Peach, Kiwi, Coconut, Blueberries and Melon", [*C, "Fun review games: What fruit is it? What comes next?", "A yummy surprise at the end!"], GFX + "\n\n#fruits #fruitnames #learnenglish #liuloenglish"), None, True)
add('b116CEZ867g', None, classic("Cute animals! 🐶🐱🦁 Learn animal names in English with Lulo the owl and Líu Lo English!", "Dog, Cat, Cow, Pig, Horse, Sheep, Chicken, Duck, Rabbit, Monkey, Elephant, Lion, Tiger, Giraffe, Zebra and Bear", [*C, "Story time: Lulo Visits the Farm", "Fun review games and a surprise at the end!"], GFX + "\n\n#animals #animalnames #learnenglish #liuloenglish"), None, True)
add('ke77hSSWtTQ', "Sweets in English 🧁 Cake, Ice Cream, Donut, Lollipop & More", f"""Let's learn yummy sweets in English! 🍰🍦🍩 Join Lulo the owl and learn 14 sweet words with clear US English pronunciation, spelling, example sentences, fun mini games and a story: "Lulo's Sweet Party".

Words in this video:
Cake, Cupcake, Ice cream, Lollipop, Candy, Chocolate, Cookie, Donut, Popcorn, Pancakes, Pie, Honey, Juice, Pudding

⭐ Collect all 14 stars for a surprise at the end!
🎮 Games: Quick Peek, What comes next?, Which sweet is it?, Final quiz

{SUB}

Sound effects: Freesound.org (CC0).

#Sweets #LearnEnglish #EnglishVocabulary #LiuLoEnglish""", ["sweets in english", "sweets names", "learn english", "english vocabulary", "liu lo english"], True)
add('yGizviOZrIU', None, """Help Lulo the owl find his clothes! 👕👗🧢
Learn 20 clothes words in English with clear pronunciation, spelling, example sentences, actions and mini games.

✨ Guess the hidden picture, say it, spell it, then it's YOUR turn!
🎮 4 "Where is it?" games to practice
🎁 A surprise gift at the end!

⏱ Chapters
0:00 Help Lulo find his clothes!
0:07 T-shirt
0:34 Shirt
0:58 Dress
1:23 Skirt
1:46 Pants
2:11 Game 1 – Where is it?
2:44 Shorts
3:09 Jacket
3:35 Coat
3:58 Sweater
4:25 Hoodie
4:50 Game 2
5:24 Pajamas
5:50 Socks
6:14 Shoes
6:38 Boots
7:03 Sneakers
7:30 Game 3
8:04 Hat
8:26 Cap
8:48 Scarf
9:12 Gloves
9:37 Swimsuit
10:04 Game 4
10:38 Review all 20 clothes
11:12 Surprise gift & goodbye

🦉 Subscribe to Líu Lo English for more word videos!
#clothes #learnenglish #englishvocabulary #liuloenglish""", ["clothes vocabulary", "clothes in english", "learn clothes names", "what are you wearing", "clothing words", "learn english", "english vocabulary", "Líu Lo English", "Lulo owl"], True)
add('emoBzTqV9xo', None, """Oh no! Lulo is so hungry, and the food is hiding in the lunch boxes! 🍔🍕 Can you help Lulo find all 20 foods?

Learn 20 food words in English: say each word, spell it letter by letter, hear it in a simple sentence and do a fun action. There are 4 "Where is the…?" mini games along the way and a quick review at the end.

🍞 Words in this video:
Bread, Egg, Rice, Noodles, Soup, Salad, Cheese, Milk, Juice, Pancake, Cereal, Chicken, Fish, Sausage, Pizza, Burger, Hot dog, Sandwich, French fries, Spaghetti

⏱️ Chapters:
0:00 Help Lulo find the food!
0:07 Bread, Egg, Rice, Noodles, Soup
2:01 Game time!
2:34 Salad, Cheese, Milk, Juice, Pancake
4:34 Game time!
5:07 Cereal, Chicken, Fish, Sausage, Pizza
7:08 Game time!
7:42 Burger, Hot dog, Sandwich, French fries, Spaghetti
9:57 Game time!
10:31 Review: say it fast!
11:05 Bye bye!

👍 Subscribe to Líu Lo English for more videos.

#LearnEnglish #FoodWords #EnglishVocabulary #LiuLoEnglish""", ["Easy English", "Educational videos", "English alphabet", "Food English", "Food words", "Fun learning", "Learn English", "Lulo learning", "Say words", "Spell words", "Word games", "English vocabulary"], True)
add('mUMHw-xziKU', None, """Merry Christmas! 🎅🎄⛄ In this festive English video, Lulo teaches 20 Christmas words with clear pictures, falling snow, slow spelling, easy sentences and fun Christmas mini games.

Christmas words in this video:
Santa, tree, present, reindeer, snowman, stocking, candy cane, gingerbread, bells, star, ornament, wreath, candle, angel, snowflake, holly, mistletoe, cake, pudding, sled

⭐ Say each word out loud
⭐ Spell it letter by letter
⭐ Play "What comes next?", "Odd one out" and "Find it!"
⭐ Story time: Lulo's Christmas Eve
⭐ Collect all the stars for a Christmas surprise!

Subscribe to Líu Lo English for more videos! Merry Christmas! 🎁

#Christmas #ChristmasVocabulary #LearnEnglish #Santa #LiuLoEnglish""", None, True)
# ---- day 3 ----
add('lasyQXjATXs', None, f"""Let's learn healthy vegetables in English! 🥕🥦🌽 Join Lulo the owl and learn 14 vegetable names with clear US English pronunciation, spelling, example sentences, fun games and a story: "Lulo's Garden Soup".

Vegetables in this video:
Carrot, Broccoli, Corn, Tomato, Potato, Onion, Garlic, Cucumber, Pepper, Eggplant, Lettuce, Mushroom, Chili, Peas

⭐ Collect all 14 stars for a surprise at the end!
🎮 Games: Quick Peek, Silly Lulo, What comes next?, Odd one out, Final quiz

{SUB}

Sound effects: Freesound.org (CC0).

#Vegetables #LearnEnglish #EnglishVocabulary #LiuLoEnglish""", ["vegetables name", "learn vegetables", "vegetables in english", "learn english", "english vocabulary", "liu lo english"])
add('EW2LsV7x59Y', None, "Can you guess the animal shadow? 🐘🐰🦒 Say the answer before it appears! Learn English with Lulo and Líu Lo English.\n\n#shorts #guesstheshadow #animals #learnenglish #liuloenglish")
add('V2BnEyD8vfc', None, "Can you guess the fruit shadow? 🍎🍌🍍 Say the answer before it appears! Learn English with Lulo and Líu Lo English.\n\n#shorts #guesstheshadow #fruits #learnenglish #liuloenglish")
add('cc79q2S8Ebs', None, """🦖 What dinosaur is this? ROAR! Learn 20 amazing dinosaur names in English with Lulo the owl!

In this video you will:
✅ Hear and repeat each dinosaur name
✅ Spell every name – even the super long ones!
✅ Learn a fun fact about each dinosaur
✅ Play "What's missing?" and quiz games

Dinosaurs in this video:
T-Rex • Triceratops • Stegosaurus • Brachiosaurus • Velociraptor • Pterodactyl • Ankylosaurus • Spinosaurus • Diplodocus • Parasaurolophus • Pachycephalosaurus • Iguanodon • Allosaurus • Mosasaurus • Dilophosaurus • Apatosaurus • Carnotaurus • Gallimimus • Plesiosaurus • Archaeopteryx

📚 Subscribe to Líu Lo English and learn with Lulo!
#learnenglish #dinosaurnames #liuloenglish""", ["dinosaur names", "learn dinosaur names", "t rex", "triceratops", "dinosaur vocabulary", "learn english", "english vocabulary", "Líu Lo English"])
for i, t in {'7Qv07m6Mku0': ["learn feelings in english", "feelings and emotions", "how do you feel", "happy sad angry", "emotions vocabulary"], 'mqB1Pes4r1E': ["guess the animal sound", "animal sounds", "farm animal sounds", "farm animals", "animal sounds quiz", "cow pig sheep horse"], 'qTk5r8OvT2Q': ["Animal Food", "Animal Game", "Feed Animals", "Food Vocabulary", "Food Words", "Pet Food", "Vocabulary Game", "What Animals Eat"], 'uofJDdgrKOI': ["learn jobs in english", "jobs vocabulary", "community helpers", "doctor", "firefighter", "police officer", "astronaut"]}.items(): add(i, tags=t + ["learn english", "english vocabulary", "Líu Lo English"])
if __name__ == '__main__': print(json.dumps(Q, ensure_ascii=False, indent=1))
