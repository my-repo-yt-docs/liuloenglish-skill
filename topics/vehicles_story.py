"""Surprise Eggs: Vehicles. roles: a = Lulo (adult), k = little Monkey (child). Monkey's wish (a fire truck) runs through the video."""
COLD = [('c0', 'a', "Hello, Monkey! Let's open surprise eggs!"), ('c1', 'k', "Yay! I want a big fire truck!"), ('c2', 'a', "Let's find your fire truck!")]
ROUNDS = [
 dict(key='train', word='Train', egg=1, kind='road', lines=dict(ask="Listen to this egg!", guess="Choo choo! Something goes choo choo!", rev="It's a train!", wow="Wow! A long, long train!",
      say="Say it with me... train!", rep="Train!", go="All aboard! Here comes the train!", ride="Choo choo! I'm on the train!", end="Great job! Let's open another egg!")),
 dict(key='airplane', word='Airplane', egg=2, kind='sky', lines=dict(ask="Wow! This egg is very loud!", guess="Whoosh! I think it can fly!", rev="It's an airplane!", wow="Yay! An airplane!",
      say="Say it with me... airplane!", rep="Airplane!", go="Look up! The airplane is flying!", ride="Yay! I'm flying so high!", end="Super! One more egg for you, Monkey!")),
 dict(key='fire_truck', word='Fire Truck', egg=0, kind='road', lines=dict(ask="Listen! I hear a siren!", guess="Wee-oo, wee-oo! That's my fire truck!", rev="It's a fire truck!", wow="Yay! My fire truck! I found it!",
      say="Say it with me... fire truck!", rep="Fire truck!", go="Go, go, fire truck!", ride="Wee-oo! I'm a firefighter!", end="Hooray! You found your fire truck!")),
]
END = [('e0', 'a', "Train! Airplane! Fire truck!"), ('e1', 'k', "I love surprise eggs! See you next time!")]
