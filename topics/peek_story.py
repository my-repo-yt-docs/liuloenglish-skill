TITLE = "Peekaboo Jungle"
# spot: bush | rock | bamboo ; peek: how the animal shows before the reveal
ROUNDS = [
 dict(key='lion', word='Lion', spot='bush', peek='top', sound='lion', bubble='ROAR!', clue="I see a fluffy mane! Who is it?", bg='jungle2'),
 dict(key='elephant', word='Elephant', spot='rock', peek='top', depth=90, sound='elephant', bubble='TOOT!', clue="I see big floppy ears! Who is it?", bg='jungle'),
 dict(key='giraffe', word='Giraffe', spot='bamboo', peek='tall', sound=None, bubble='Hee hee!', clue="Look! A very long neck! Who is it?",
      extra="Silly giraffe! Your neck is too long to hide!", bg='jungle2'),
]
