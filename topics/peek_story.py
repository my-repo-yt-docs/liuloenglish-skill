TITLE = "Peekaboo Jungle"
# spot: bush | rock | bamboo | hay | log | water ; peek: top (rises over the prop) | side (beside it) | tall (head above it)
# depth: how far below the final peek the animal starts (bigger = hides more)
ROUNDS = [
 dict(key='lion', word='Lion', spot='bush', peek='top', sound='lion', bubble='ROAR!', clue="I see a fluffy mane! Who is it?", bg='jungle2'),
 dict(key='monkey', word='Monkey', spot='bamboo', peek='side', sound='monkey', bubble='OOH-OOH-AAH!', clue="I see a curly tail! Who is it?", bg='jungle'),
 dict(key='zebra', word='Zebra', spot='bush', peek='top', depth=170, sound='zebra', bubble='HEE-HAW!', clue="I see black and white stripes! Who is it?", bg='meadow'),
 dict(key='hippo', word='Hippo', spot='water', peek='top', depth=120, sound='hippo', bubble='HONK!', clue="I see little ears in the water! Who is it?", bg='lotus'),
 dict(key='elephant', word='Elephant', spot='rock', peek='top', depth=90, sound='elephant', bubble='TOOT!', clue="I see big floppy ears! Who is it?", bg='jungle2'),
 dict(key='snake', word='Snake', spot='log', peek='top', depth=150, sound='snake', bubble='HISS!', clue="Oh! I see green spots! Who is it?", bg='jungle'),
 dict(key='giraffe', word='Giraffe', spot='bamboo', peek='tall', sound=None, bubble='Hee hee!', clue="Look! A very long neck! Who is it?",
      extra="Silly giraffe! Your neck is too long to hide!", bg='meadow'),
 dict(key='crocodile', word='Crocodile', spot='water', peek='top', depth=140, sound='crocodile', bubble='SNAP!', clue="I see bumpy eyes in the water! Who is it?", bg='lotus'),
 dict(key='tiger', word='Tiger', spot='hay', peek='top', depth=150, sound='tiger', bubble='GRRR!', clue="I see orange and black stripes! Who is it?", bg='jungle2'),
 dict(key='parrot', word='Parrot', spot='bush', peek='top', depth=150, sound='parrot', bubble='SQUAWK!', clue="Oh! I see colorful feathers! Who is it?", bg='jungle'),
 dict(key='gorilla', word='Gorilla', spot='rock', peek='top', depth=110, sound='gorilla', bubble='THUMP THUMP!', clue="I see black fuzzy hair! Who is it?", bg='meadow'),
 dict(key='frog', word='Frog', spot='water', peek='top', depth=130, sound='frog', bubble='RIBBIT!', clue="I see two big round eyes! Who is it?", bg='lotus'),
 dict(key='bear', word='Bear', spot='log', peek='top', depth=130, sound='bear', bubble='GRRR!', clue="Oh! I see round fuzzy ears! Who is it?", bg='jungle2'),
 dict(key='wolf', word='Wolf', spot='bush', peek='top', depth=150, sound='wolf', bubble='AWOOO!', clue="I see pointy ears in the dark! Who is it?", bg='night'),
 dict(key='owl', word='Owl', spot='bamboo', peek='side', sound='owl', bubble='HOO-HOO!', clue="I see big round eyes! Who is it?",
      extra="Hello, owl! You look just like me!", bg='night'),
]
