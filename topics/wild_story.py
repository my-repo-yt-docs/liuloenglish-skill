TITLE = "Guess the Animal Sound - Wild Animals"
# (key, bg, title, travel line)
LOCS = [('jungle', 'jungle2', 'The Jungle', "Let's go to the jungle!"),
        ('night', 'night', 'The Night Forest', "Shh! Let's visit the forest at night!"),
        ('savanna', 'meadow', 'The Savanna', "Let's visit the big savanna!"),
        ('river', 'lotus', 'The River', "Let's go down to the river!")]
# key, word, sound text, sentence, action, guess(sound/shadow/peek), game(where/missing/shadowgame), loc, sound source
WORDS = [
 ('lion', 'Lion', 'ROAR!', "The lion says roar!", "Let's roar like a lion! Roar!", 'sound', 'where', 0, 'real:lion'),
 ('monkey', 'Monkey', 'OOH-OOH-AAH!', "The monkey says ooh, ooh, aah, aah!", "Scratch your head like a monkey! Ooh, ooh, aah, aah!", 'sound', 'missing', 0, 'real:monkey'),
 ('wolf', 'Wolf', 'AWOOO!', "The wolf says awooo!", "Let's howl like a wolf! Awooo!", 'sound', 'shadowgame', 1, 'real:wolf'),
]
DEMO = True
