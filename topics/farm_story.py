TITLE = "Guess the Animal Sound - Farm"
LOCS = [('barn', 'farm', 'The Barnyard'), ('meadow', 'meadow', 'The Meadow'), ('pond', 'lotus', 'The Pond'), ('coop', 'fence', 'The Chicken Coop')]
# key, word, sound text, sentence, action, guess(sound/shadow/peek), game, loc, sound source ('real:x' or 'tts')
WORDS = [
 ('cow','Cow','MOO!',"The cow says moo!","Let's moo like a cow! Moo! Moo!",'sound','where',0,'real:cow'),
 ('pig','Pig','OINK!',"The pig says oink, oink!","Wiggle your nose like a pig! Oink, oink!",'sound','missing',0,'real:pig'),
 ('horse','Horse','NEIGH!',"The horse says neigh!","Gallop like a horse! Clip, clop, clip, clop!",'sound','shadowgame',0,'real:horse'),
 ('donkey','Donkey','HEE-HAW!',"The donkey says hee-haw!","Kick your legs like a donkey! Hee-haw!",'shadow','where',0,'real:donkey'),
 ('goat','Goat','MAA!',"The goat says maa!","Jump like a goat! Jump, jump!",'sound','missing',0,'real:goat'),
 ('sheep','Sheep','BAA!',"The sheep says baa, baa!","Let's say baa like a sheep! Baa, baa!",'sound','shadowgame',1,'real:sheep'),
 ('dog','Dog','WOOF!',"The dog says woof, woof!","Wag your tail like a dog! Woof, woof!",'sound','where',1,'real:dog'),
 ('rabbit','Rabbit','HOP!',"The rabbit goes hop, hop, hop!","Hop like a rabbit! Hop, hop, hop!",'peek','missing',1,'none'),
 ('turkey','Turkey','GOBBLE!',"The turkey says gobble, gobble!","Flap your wings like a turkey! Gobble, gobble!",'shadow','shadowgame',1,'tts'),
 ('duck','Duck','QUACK!',"The duck says quack, quack!","Waddle like a duck! Quack, quack!",'sound','where',2,'real:duck'),
 ('duckling','Duckling','PEEP!',"The little duckling says peep, peep!","Swim like a duckling! Swim, swim!",'sound','missing',2,'real:duckpeep'),
 ('goose','Goose','HONK!',"The goose says honk, honk!","Stretch your neck like a goose! Honk, honk!",'shadow','shadowgame',2,'tts'),
 ('hen','Hen','CLUCK!',"The hen says cluck, cluck!","Peck like a hen! Peck, peck, peck!",'sound','where',3,'real:hen'),
 ('rooster','Rooster','COCK-A-DOODLE-DOO!',"The rooster says cock-a-doodle-doo!","Wake up! Stretch your arms! Cock-a-doodle-doo!",'sound','missing',3,'real:rooster'),
 ('chick','Chick','PEEP!',"The chick says peep, peep!","Flap your little wings! Peep, peep!",'sound','count',3,'real:chick'),
]
TTS_SOUND = {'donkey': ("Hee-haw! Hee-haw!", 'am_puck', .85, .9), 'turkey': ("Gobble, gobble, gobble!", 'am_puck', .95, 1.1),
             'goose': ("Honk! Honk!", 'am_puck', .9, 1.0), 'rooster': ("Cock-a-doodle-doo!", 'am_puck', .9, 1.05)}
