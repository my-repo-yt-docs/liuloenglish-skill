DAY=24; TOPIC="Christmas"
WORDS=[
('santa','Santa','Santa brings presents.','Wave and say... ho, ho, ho!'),
('reindeer','Reindeer','The reindeer can fly.','Jump like a reindeer!'),
('snowman','Snowman',"Let's build a snowman.",'Roll a big snowball!'),
('elf','Elf','The elf makes toys.','Tap, tap, tap!'),
('tree','Tree','We decorate the Christmas tree.','Reach up high!'),
('gift','Gift','I have a gift for you.','Shake it... shake, shake!'),
('stocking','Stocking','Hang up your stocking.','Stand on your toes!'),
('candy_cane','Candy cane','The candy cane is red and white.','Yummy, yummy!'),
('gingerbread','Gingerbread','The gingerbread man runs fast.','Run, run, run!'),
('bell','Bell','The bell goes ding dong.','Ring, ring, ring!'),
('star','Star','The star is on top of the tree.','Twinkle, twinkle!'),
('wreath','Wreath','The wreath is on the door.','Knock, knock, knock!'),
('ornament','Ornament','The ornament is shiny.','Spin around!'),
('angel','Angel','The angel has white wings.','Flap your wings!'),
('sleigh','Sleigh','Santa rides in a sleigh.','Hold on tight! Whee!'),
('penguin','Penguin','The penguin likes the snow.','Waddle, waddle!'),
('polar_bear','Polar bear','The polar bear is white.','Give a big bear hug!'),
('mrs_claus','Mrs. Claus','Mrs. Claus bakes cookies.','Yum, yum!'),
('santa_hat','Santa hat','Put on your Santa hat.','Pat your head!'),
('mittens','Mittens','Mittens keep my hands warm.','Rub your hands!'),
]
HOOK=["Ho, ho, ho! Let's learn twenty Christmas words!","And get a surprise gift at the end!","Ready? Go!"]
HOOK_TEXT=["Learn 20 Christmas words!","Surprise gift at the end!"]
FAST_HOOK=True; ACTION_EVERY=2; TURN_WAIT=2.4; MUSIC='jingle'; MUSIC_VOL=0.13
ITEM_DIR='assets/christmas'; VOICE_DIR='voice24'
BGS=['night','bedroom','forest','study','fence','meadow','night','lotus','rainbow','farm']
GAMES_AFTER=[5,10,15,20]
GAME_ROUNDS=[
 [('snowman',['santa','snowman','tree']),('elf',['elf','reindeer','santa']),('tree',['snowman','elf','tree']),('reindeer',['reindeer','tree','elf'])],
 [('bell',['gift','bell','stocking']),('candy_cane',['candy_cane','gingerbread','bell']),('stocking',['bell','gift','stocking']),('gingerbread',['gingerbread','stocking','gift'])],
 [('wreath',['star','wreath','angel']),('sleigh',['sleigh','ornament','star']),('angel',['wreath','sleigh','angel']),('ornament',['ornament','angel','wreath'])],
 [('mittens',['penguin','mittens','santa_hat']),('polar_bear',['polar_bear','mrs_claus','penguin']),('santa_hat',['mittens','polar_bear','santa_hat']),('penguin',['penguin','santa_hat','mrs_claus'])],
]
GAME_BGS=['night','forest','bedroom','meadow']
REVIEW_BG='night'; OUTRO_BG='night'
INTERACTIVE=True; HOOK_BG='night'
PLURALS=('mittens',)
TIGHT=True
