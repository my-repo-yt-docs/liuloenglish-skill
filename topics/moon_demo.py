"""Monkey's Trip to the Moon (15 vehicles in the full video; demo = 3). Monkey wants to go to the moon; every vehicle is fun but "can't go to the moon", until the rocket."""
COLD = [('m0', 'k', "I want to go to the moon!"), ('m1', 'a', "Wow! The moon is very far, Monkey!"), ('m2', 'k', "Maybe a rocket is in the eggs!")]
R3 = [
 dict(key='ice_cream_truck', word='Ice Cream Truck', place='town', cols=['#ff4d8d', '#ffd93d', '#8a5bff'], h=3.0, ride='rideTown', call='DING DING!', lines=dict(ask="Listen! What a sweet sound!", guess="Ding, ding, ding! I hear music!", rev="It's an ice cream truck!", wow="Yummy! I love ice cream!",
   say="Say it with me... ice cream truck!", rep="Ice cream truck!", rep2="A pink ice cream truck!", go="Beep, beep! Look at me! I'm driving!", nope="Oh no! It can't go to the moon!", nxt="That's okay! Let's open another egg!")),
 dict(key='submarine', word='Submarine', place='beach', cols=['#ffb52e', '#ffffff', '#1fa9e8'], h=2.9, ride='rideSea', call='PING! PING!', lines=dict(ask="Look! This egg is all wet!", guess="Ping, ping! It comes from the sea!", rev="It's a submarine!", wow="Wow! It can go under the water!",
   say="Say it with me... submarine!", rep="Submarine!", rep2="A yellow and red submarine!", go="Hello, fish! I'm under the sea!", nope="But the moon is up, not down!", nxt="One more egg, Monkey!")),
 dict(key='rocket', word='Rocket', place='pad', cols=['#ff4438', '#ffd93d', '#3b3f8f'], h=3.2, ride='rideRocket', call='WHOOSH!', lines=dict(ask="Stand back! This egg is shaking!", guess="Whoosh! It sounds so strong!", rev="It's a rocket!", wow="Yes! A rocket can go to the moon!",
   say="Say it with me... rocket!", rep="Rocket!", rep2="My big white rocket!", go="Blast off!", nope="Goodbye, Earth! Hello, moon!", nxt="")),
]
END = [('m8', 'k', "We made it! I'm on the moon!"), ('m9', 'a', "Great job, Monkey! See you next time!")]
