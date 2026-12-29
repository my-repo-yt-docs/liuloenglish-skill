"""Monkey's Animal Party: ONE story (replaces the 3-video compilation). a = Lulo, k = little Monkey. Each friend: listen -> peekaboo -> say it -> feed -> joins the parade."""
COLD = [('c0', 'k', "It's my party today! But my friends are hiding!"), ('c1', 'a', "Don't worry, Monkey! Let's find them all!"), ('c2', 'k', "The last friend is very, very big!")]
ROUNDS = [
 dict(key='cow', word='Cow', art='The', bg='farm2', spot='F_hay', sound='cow', call='MOO!', food='grass', eats='grass', wrong='fish', mouth=(-.33, -.23), lines=dict(ask="Listen! Someone is in the hay!", guess="Moo! I hear a moo!", rev="It's a cow!", hello="I found you, cow!",
      say="Say it with me... cow!", rep="A cow!", hungry="Uh-oh! The cow is hungry!", wrong="Here is a fish!", no="No, no! The cow eats grass!", right="Here you go! Yummy grass!", yum="Munch, munch! Good cow!", come="Come to my party, cow!")),
 dict(key='dog', word='Dog', art='The', bg='fence', spot='F_grass', sound='dog', call='WOOF!', food='bone', eats='a bone', wrong='lettuce', mouth=(.047, -.068), lines=dict(ask="Look! The grass is moving!", guess="Woof, woof! I know that sound!", rev="It's a dog!", hello="Hi, dog! You are so cute!",
      say="Say it with me... dog!", rep="Dog!", hungry="The dog's tummy says rumble, rumble!", wrong="Here is some lettuce!", no="Oh no! The dog eats a bone!", right="Here is a big bone!", yum="Crunch, crunch! Happy dog!", come="Come on, dog! Party time!")),
 dict(key='elephant', word='Elephant', art='The', bg='jungle2', spot='P_rock', sound='elephant', call='TOOT!', food='banana', eats='bananas', wrong='cheese', mouth=(-.10, .02), lines=dict(ask="Wow! Something big is behind the rock!", guess="Toot, toot! It's very, very big!", rev="It's an elephant!", hello="Wow! Hello, big elephant!",
      say="Say it with me... elephant!", rep="Elephant!", hungry="A big elephant needs a big snack!", wrong="I have some cheese!", no="Not cheese! The elephant eats bananas!", right="Bananas for you! I love them too!", yum="Yum, yum! Happy elephant!", come="Now we can start the party!")),
]
WALK = [('w0', 'k', "One friend! Let's find more!"), ('w1', 'k', "Two friends! One more to find!")]
END = [('e0', 'a', "Cow! Dog! Elephant! Everyone is here!"), ('e1', 'k', "Thank you, friends! This is the best party!"), ('e2', 'a', "Bye-bye! See you next time!")]
