# Lulo's Christmas Adventure (story format, no spelling)
TITLE = "Lulo's Christmas Adventure"
LOCS = [  # (key, bg, snow, travel line, label)
 ('forest', 'night', True, "Let's go to the snowy forest!", 'Snowy Forest'),
 ('village', 'fence', True, "Let's go to the Christmas village!", 'Christmas Village'),
 ('workshop', 'study', False, "Let's go to Santa's workshop!", "Santa's Workshop"),
 ('pole', 'night', True, "Let's go to the North Pole!", 'North Pole'),
]
# key, word, reveal, sentence, action(or None), guess, anim, game, loc
WORDS = [
 ('bell','Bell',"Look! It's a bell!","The bell goes, ding, dong!","Ring the bell with me! Ring, ring, ring!",'sound','swing','boxes',0),
 ('reindeer','Reindeer',"Look! It's a reindeer!","The reindeer can jump high!","Jump like a reindeer! Jump, jump, jump!",'peek','hop','where',0),
 ('snowman','Snowman',"Look! It's a snowman!","Let's build a snowman!","Roll a big snowball! Roll, roll, roll!",'shadow','build','missing',0),
 ('tree','Christmas tree',"Look! It's a Christmas tree!","The Christmas tree has bright lights.",None,'zoom','twinkle','shadowgame',0),
 ('gingerbread','Gingerbread man',"Look! It's a gingerbread man!","The gingerbread man runs fast!","Run, run, run! As fast as you can!",'fall','run','where',1),
 ('gingerbread_house','Gingerbread house',"Look! It's a gingerbread house!","The gingerbread house is sweet.",None,'zoom','smoke','boxes',1),
 ('candy_cane','Candy cane',"Look! It's a candy cane!","The candy cane is red and white.","Yummy, yummy! Rub your tummy!",'peek','bounce','missing',1),
 ('stocking','Stocking',"Look! It's a stocking!","The stocking is full of presents!",None,'shadow','fill','shadowgame',1),
 ('elf','Elf',"Look! It's an elf!","The elf makes toys for Santa.","Tap, tap, tap! Let's make toys!",'sound','wave','where',2),
 ('gift','Gift',"Look! It's a gift!","The gift is for you!","Shake the gift! Shake, shake, shake!",'peek','shake','missing',2),
 ('star','Star',"Look! It's a star!","The star shines on top of the tree.","Twinkle, twinkle! Open and close your hands!",'shadow','twinkle','count',2),
 ('mrs_claus','Mrs. Claus',"Look! It's Mrs. Claus!","Mrs. Claus bakes yummy cookies.",None,'zoom','wave','boxes',2),
 ('penguin','Penguin',"Look! It's a penguin!","The penguin likes the snow.","Waddle like a penguin! Waddle, waddle!",'peek','waddle','where',3),
 ('sleigh','Sleigh',"Look! It's a sleigh!","Santa rides in a sleigh.","Hold on tight! Whee!",'sound','slide','shadowgame',3),
 ('santa','Santa',"We found Santa!","Santa brings presents to children.","Wave to Santa! Ho, ho, ho!",'sound','wave','missing',3),
]
HD = ('santa','mrs_claus','reindeer','snowman','elf','tree','gingerbread','gingerbread_house','candy_cane','stocking')
SOUNDS = {'bell':'bell','elf':'tap','sleigh':'sleighbells','santa':'hohoho'}
