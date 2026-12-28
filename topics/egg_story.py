"""Surprise Eggs – 15 Musical Instruments + a guess-the-sound game + the big band finale."""
DAY = 31
R = lambda key, word, act, pill, hue, plural=False: dict(key=key, word=word, act=act, pill=pill, hue=hue, plural=plural)
ROUNDS = [
    R('drum', 'Drum', "Let's play the drum! Boom, boom, boom!", 'Boom, boom, boom!', 0),
    R('flute', 'Flute', "Let's play the flute! La, la, la!", 'La, la, la!', 100),
    R('piano', 'Piano', "Let's play the piano! Tap, tap, tap!", 'Tap, tap, tap!', 50),
    R('maracas', 'Maracas', "Let's shake the maracas! Shake, shake, shake!", 'Shake, shake, shake!', 140, True),
    R('trumpet', 'Trumpet', "Let's play the trumpet! Toot, toot, toot!", 'Toot, toot, toot!', 25),
    R('harp', 'Harp', "Let's play the harp! Pluck, pluck, pluck!", 'Pluck, pluck, pluck!', 160),
    R('guitar', 'Guitar', "Let's play the guitar! Strum, strum, strum!", 'Strum, strum, strum!', 75),
    R('bell', 'Bell', "Let's ring the bell! Ding, dong, ding!", 'Ding, dong, ding!', 120),
    R('violin', 'Violin', "Let's play the violin! Swish, swish, swish!", 'Swish, swish, swish!', 10),
    R('tambourine', 'Tambourine', "Let's shake the tambourine! Jingle, jingle!", 'Jingle, jingle!', 90),
    R('saxophone', 'Saxophone', "Let's play the saxophone! Doo, doo, doo!", 'Doo, doo, doo!', 150),
    R('harmonica', 'Harmonica', "Let's play the harmonica! Hoo, hoo, hoo!", 'Hoo, hoo, hoo!', 40),
    R('xylophone', 'Xylophone', "Let's play the xylophone! Ding, ding, ding!", 'Ding, ding, ding!', 130),
    R('accordion', 'Accordion', "Let's play the accordion! Squeeze and pull!", 'Squeeze and pull!', 65),
    R('cymbals', 'Cymbals', "Let's crash the cymbals! Crash, crash!", 'Crash, crash!', 170, True),
]
QUIZ = ['bell', 'drum', 'harp', 'trumpet', 'maracas', 'guitar', 'flute', 'cymbals', 'piano', 'tambourine', 'violin', 'saxophone', 'xylophone', 'harmonica', 'accordion']
