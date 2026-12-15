DAY=22; TOPIC="Food"
WORDS=[ # key, word, sentence, action
('bread','Bread','I eat bread for breakfast.','Take a big bite. Yum!'),
('egg','Egg','The egg is round.','Crack the egg. Tap, tap!'),
('rice','Rice','I like white rice.','Eat with a spoon.'),
('noodles','Noodles','The noodles are long.','Slurp the noodles!'),
('soup','Soup','The soup is hot.','Blow on the soup. Whoo!'),
('salad','Salad','Salad is green and fresh.','Mix the salad. Round and round!'),
('cheese','Cheese','The cheese is yellow.','Say cheese! Big smile!'),
('milk','Milk','I drink milk every day.','Drink the milk. Gulp, gulp!'),
('juice','Juice','Orange juice is sweet.','Sip the juice with a straw.'),
('pancake','Pancake','Mom makes pancakes.','Flip the pancake. Up high!'),
('cereal','Cereal','I eat cereal with milk.','Pour the cereal. Shake, shake!'),
('chicken','Chicken','The chicken is yummy.','Rub your tummy. Yummy!'),
('fish','Fish','The fish is blue.','Swim like a fish!'),
('sausage','Sausage','The sausage is long.','Make a long sausage with your arms.'),
('pizza','Pizza','I love pizza!','Pull the cheesy pizza. Stretch!'),
('burger','Burger','My burger is so big.','Hold it with two hands.'),
('hotdog','Hot dog','I eat a hot dog.','Squeeze the mustard. Squish!'),
('sandwich','Sandwich','The sandwich has cheese.','Clap like a sandwich. Clap!'),
('fries','French fries','French fries are crunchy.','Crunch, crunch, crunch!'),
('spaghetti','Spaghetti','I twirl my spaghetti.','Twirl your fork. Round and round!'),
]
HOOK=["Oh no! Lulo is so hungry!","The food is hiding in the lunch boxes!","Can you help me find it all?"]
ITEM_DIR='assets/food2'; VOICE_DIR='voice22b'
BGS=['study','meadow','fence','beach','bedroom','lotus','farm','rainbow','forest','study']
GAMES_AFTER=[5,10,15,20]
GAME_ROUNDS=[
 [('egg',['rice','egg','bread']),('soup',['soup','noodles','egg']),('bread',['noodles','rice','bread']),('rice',['rice','soup','egg'])],
 [('cheese',['milk','cheese','salad']),('juice',['juice','pancake','soup']),('pancake',['bread','salad','pancake']),('milk',['egg','milk','juice'])],
 [('fish',['chicken','fish','cereal']),('pizza',['pizza','sausage','milk']),('chicken',['sausage','juice','chicken']),('cereal',['cereal','salad','fish'])],
 [('hotdog',['burger','sandwich','hotdog']),('fries',['fries','spaghetti','pizza']),('sandwich',['hotdog','sandwich','sausage']),('spaghetti',['noodles','burger','spaghetti'])],
]
GAME_BGS=['rainbow','farm','lotus','beach']
REVIEW_BG='bedroom'; OUTRO_BG='meadow'
