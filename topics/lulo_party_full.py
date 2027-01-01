"""Lulo's Party: the 28 friends of Monkey's Party, but Lulo (a child) is the host; the adult voice is the narrator."""
import copy, topics.animal_party_full as F
ROUNDS = copy.deepcopy(F.ROUNDS); WALKS = F.WALKS; ROLL = F.ROLL; TEASE = F.TEASE; COLD = F.COLD
GOOD = [('fg0', 'a', "Great job, Lulo!")] + F.GOOD[1:]
END = [F.END[0], F.END[1], ('fe2', 'a', "Happy party, Lulo! You found all your friends!"), F.END[3]]
VDIR = 'voice_lulo_party'; DIR3 = 'three/lulo_party/'; MUSIC = 'happy'; MUSIC_VOL = .19
