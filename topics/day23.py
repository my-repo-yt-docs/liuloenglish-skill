DAY=23; TOPIC="Clothes"
WORDS=[
('t_shirt','T-shirt','I wear a T-shirt on hot days.','Pull it on over your head!'),
('shirt','Shirt','My shirt has buttons.','Button your shirt. One, two, three!'),
('dress','Dress','She wears a pink dress.','Spin around in your dress!'),
('skirt','Skirt','The skirt is blue.','Twirl, twirl, twirl!'),
('pants','Pants','I wear long pants.','Put one leg in, then the other!'),
('shorts','Shorts','I wear shorts in summer.','Jump up high!'),
('jacket','Jacket','Put on your jacket.','Zip it up! Zzzip!'),
('coat','Coat','My coat is warm.','Hug yourself. So warm!'),
('sweater','Sweater','The sweater is soft.','Pat your tummy. So soft!'),
('hoodie','Hoodie','My hoodie has bunny ears.','Put your hood up!'),
('pajamas','Pajamas','I wear pajamas at night.','Yawn and stretch!'),
('socks','Socks','I have two white socks.','Wiggle your toes!'),
('shoes','Shoes','Put on your shoes.','Stomp, stomp, stomp!'),
('boots','Boots','I wear boots in the rain.','Splash in the puddles!'),
('sneakers','Sneakers','I run in my sneakers.','Run on the spot!'),
('hat','Hat','The sun hat is big.','Tip your hat. Hello!'),
('cap','Cap','He wears a blue cap.','Turn your cap around!'),
('scarf','Scarf','My scarf is long.','Wrap it around your neck!'),
('gloves','Gloves','Gloves keep my hands warm.','Clap your hands!'),
('swimsuit','Swimsuit','I wear a swimsuit to swim.','Swim, swim, swim!'),
]
HOOK=["Oh no! Lulo's clothes are all mixed up!","They are hiding in the boxes!","Can you help me find them all?"]
ITEM_DIR='assets/clothes'; VOICE_DIR='voice23'
BGS=['bedroom','fence','beach','rainbow','meadow','study','lotus','forest','farm','bedroom']
GAMES_AFTER=[5,10,15,20]
GAME_ROUNDS=[
 [('dress',['skirt','dress','shirt']),('pants',['pants','t_shirt','skirt']),('shirt',['dress','pants','shirt']),('skirt',['skirt','t_shirt','dress'])],
 [('coat',['jacket','coat','hoodie']),('pajamas',['pajamas','sweater','shorts']),('hoodie',['coat','sweater','hoodie']),('shorts',['jacket','shorts','pajamas'])],
 [('boots',['shoes','boots','socks']),('hat',['hat','sneakers','boots']),('socks',['sneakers','hat','socks']),('sneakers',['sneakers','shoes','hat'])],
 [('scarf',['cap','scarf','gloves']),('swimsuit',['swimsuit','cap','scarf']),('gloves',['scarf','swimsuit','gloves']),('cap',['gloves','cap','swimsuit'])],
]
GAME_BGS=['rainbow','farm','lotus','beach']
REVIEW_BG='bedroom'; OUTRO_BG='meadow'
INTERACTIVE=True; HOOK_BG='bedroom'
PLURALS=('pants','shorts','pajamas','socks','boots','sneakers','gloves','shoes')
