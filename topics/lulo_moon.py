"""Vehicles for Kids: 15 surprise eggs with the real 3D Lulo. He wants to go to the moon; the child's voice (the viewer at home) guesses, repeats and cheers."""
import copy, topics.moon_full as F
L3 = 1; VDIR = 'voice_lulo_kid'; DIR3 = 'three/lulo_moon/'; ROLE = dict(go='k', nope='k', nxt='a'); HOST = 'k'     # 31/12: Lulo is a child (Kiki's voice), the adult voice is the narrator
R3 = copy.deepcopy(F.R3)
COLD = [('m0', 'k', "I want to go to the moon!")]
NX = dict(bicycle="That's okay, Lulo! One more egg!", car="Keep looking, Lulo!", bus="Let's try the next egg!", motorcycle="Good try, Lulo!", tractor="Five eggs! You are doing great!", ice_cream_truck="That looks yummy, Lulo!", police_car="The moon is waiting for you, Lulo!", ambulance="You are so kind, Lulo!", fire_truck="We need a very long ladder!", train="Ten eggs! Let's go to the beach!", boat="Let's look under the water!", submarine="Now let's go up, up, up!", helicopter="So close, Lulo! Two more eggs!", airplane="Only one egg left!", rocket="")
for r in R3: r['lines']['nxt'] = NX[r['key']]
PARADE = {5: ('p5', 'a', "Five vehicles! Let's say them all!", 'park'), 10: ('p10', 'a', "Ten vehicles! Say them with me!", 'coast')}
PG = [('pg5', 'k', "But where is the rocket?"), ('pg10', 'k', "The rocket is still hiding!")]
END = [('m8', 'k', "We made it! I'm on the moon!"), ('m10', 'k', "Thank you, rocket! I love you, moon!"), ('m9', 'a', "Great job, Lulo! See you next time!")]
MUSIC = 'happy'; MUSIC_VOL = .19
_BG = dict(motorcycle='jungle2', tractor='farm2', ice_cream_truck='rainbow', police_car='ncity')     # the user's own backgrounds in 3D
for r in R3:
    if r['key'] in _BG: r['theme'] = r['place'] = _BG[r['key']]
PARADE[5] = PARADE[5][:3] + ('rainbow',)
