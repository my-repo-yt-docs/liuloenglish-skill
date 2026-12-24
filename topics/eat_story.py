TITLE = "What Does It Eat?"
# ('F', animal key (farm_hd), Animal, answer food, funny wrong try, other distractor, sentence, turn line)
# ('W', eating-image key (food_hd), Animal, food, [2 other eating images], question, sentence, action, munch bubble, sound or None)
ROUNDS = [
 ('F', 'dog', 'Dog', 'bone', 'carrot', 'banana', "The dog eats a bone. Yum, yum!", "Your turn! Say, yum, yum!"),
 ('W', 'cat_eat', 'Cat', 'milk', ['mouse_eat', 'squirrel_eat'], "Who drinks milk?", "The cat drinks milk. Slurp, slurp!", "Let's drink like a cat! Slurp, slurp, slurp!", 'Slurp!', 'cat'),
 ('F', 'rabbit', 'Rabbit', 'carrot', 'bone', 'fish', "The rabbit eats a carrot. Crunch, crunch!", "Your turn! Say, crunch, crunch!"),
 ('W', 'monkey_eat', 'Monkey', 'banana', ['bear_eat', 'panda_eat'], "Who eats bananas?", "The monkey eats a banana. Yum, yum!", "Let's peel a banana like a monkey! Peel, peel, yum!", 'Yum!', None),
 ('F', 'cow', 'Cow', 'grass', 'fish', 'cheese', "The cow eats grass. Munch, munch!", "Your turn! Say, munch, munch!"),
 ('F', 'horse', 'Horse', 'hay', 'cheese', 'bone', "The horse eats hay. Munch, munch!", "Your turn! Say, munch, munch!"),
 ('W', 'mouse_eat', 'Mouse', 'cheese', ['cat_eat', 'monkey_eat'], "Who eats cheese?", "The mouse eats cheese. Nibble, nibble!", "Let's nibble like a mouse! Nibble, nibble, nibble!", 'Nibble!', None),
 ('F', 'hen', 'Hen', 'worm', 'honey', 'lettuce', "The hen eats a worm. Peck, peck!", "Your turn! Say, yum, yum!"),
 ('W', 'squirrel_eat', 'Squirrel', 'nuts', ['bear_eat', 'mouse_eat'], "Who eats nuts?", "The squirrel eats nuts. Crunch, crunch!", "Let's crunch like a squirrel! Crunch, crunch, crunch!", 'Crunch!', None),
 ('F', 'chick', 'Chick', 'seeds', 'banana', 'bone', "The chick eats seeds. Yum, yum!", "Your turn! Say, yum, yum!"),
 ('F', 'goat', 'Goat', 'lettuce', 'fish', 'honey', "The goat eats lettuce. Munch, munch!", "Your turn! Say, munch, munch!"),
 ('W', 'panda_eat', 'Panda', 'bamboo', ['monkey_eat', 'bear_eat'], "Who eats bamboo?", "The panda eats bamboo. Munch, munch!", "Let's munch like a panda! Munch, munch, munch!", 'Munch!', None),
 ('F', 'pig', 'Pig', 'apple', 'bamboo', 'bone', "The pig eats an apple. Yum, yum!", "Your turn! Say, yum, yum!"),
 ('W', 'bear_eat', 'Bear', 'honey', ['squirrel_eat', 'panda_eat'], "Who eats honey?", "The bear eats honey. Yummy, yummy!", "Let's lick honey like a bear! Yummy, yummy!", 'Yummy!', None),
 ('F', 'rooster', 'Rooster', 'corn', 'cheese', 'fish', "The rooster eats corn. Peck, peck!", "Your turn! Say, yum, yum!"),
]
# mouth position as a fraction of the sprite height, from the sprite centre
MOUTH = {'dog': (.047, -.068), 'rabbit': (-.05, -.15), 'cow': (-.33, -.23), 'horse': (-.27, -.08), 'hen': (.22, -.19),
         'chick': (.07, -.10), 'goat': (.01, -.10), 'pig': (-.16, -.17), 'rooster': (-.37, -.19)}
