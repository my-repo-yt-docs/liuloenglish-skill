"""Child-oriented metadata to put back on YouTube, most viewed first. python3 docs/restore_queue.py [first] [count] -> JSON. Built from metadata_original.py + metadata_queue.py."""
import json, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metadata_original as O, metadata_queue as M
C = {q['video_id']: q['description'] for q in M.Q}
C['molx4NZc374'] = """Let's learn shapes with Lulo! ⭐🔺🟦 In this English video for kids, Lulo shows 20 shapes with cute smiling pictures, finds them in real life, spells each word slowly and plays fun games with you.

Shapes in this video:
circle, square, triangle, rectangle, oval, star, heart, diamond, pentagon, hexagon, octagon, crescent, cross, arrow, semicircle, trapezoid, cube, sphere, cone, cylinder

⭐ Say each shape out loud
⭐ Spell it letter by letter
⭐ Spot shapes in real life: a clock, a pizza slice, the moon, an ice cream cone…
⭐ Play "What comes next?", "Odd one out" and "Find it!"
⭐ Story time: Lulo's Shape Hunt
⭐ Collect all the stars for a surprise at the end!

Made for toddlers, preschool and kindergarten kids learning English (ESL).
Subscribe to Líu Lo English for a new topic every day!

#ShapesForKids #LearnShapes #EnglishForKids #Preschool #ESL"""
C['xL3tCsgXND8'] = """🥚 Surprise eggs with Lulo the owl! Listen to the sound inside each egg, count 1, 2, 3… and CRACK! Which musical instrument is hiding inside? 🎶

Kids hear 15 instruments, learn each name in English, say it out loud and play along. Then we play a guess-the-sound game, and at the end all 15 instruments play together in a big music show!

⏱ Chapters
0:00 Surprise Eggs!
0:09 Drum
0:42 Flute
1:14 Piano
1:45 Maracas
2:14 Trumpet
2:43 Harp
3:13 Guitar
3:46 Bell
4:16 Violin
4:47 Tambourine
5:16 Saxophone
5:46 Harmonica
6:18 Xylophone
6:48 Accordion
7:17 Cymbals
7:48 Guess the sound!
10:13 Music show!

✨ In this video:
• 15 musical instruments with their real sounds
• Count 1, 2, 3 slowly with Lulo
• Clear American English pronunciation
• Say it with me + play-along actions
• A guess-the-sound game for little ears

Made for toddlers, preschool and kindergarten kids learning English (ESL).
Subscribe to Líu Lo English for a new video every day! 💛

#SurpriseEggs #MusicalInstruments #GuessTheSound #LearnEnglish #LiuLoEnglish"""
C['tYh0PFzc67o'] = "Can you find Jupiter, Neptune and the satellite? 🚀 Play along with Lulo the owl and learn space words in English!\n\nWatch the full video: Day 21 – Space on Líu Lo English 🌙\n\n#shorts #SpaceForKids #LearnEnglish #KidsGames #LiuLoEnglish"
READY = ('molx4NZc374', 'xL3tCsgXND8', 'tYh0PFzc67o')
LINE = {'VSzAdo6s3hk': "Perfect for vocabulary review, toddlers, preschoolers, ESL kids and early learners.", 'XcYJ--0pj10': "Perfect for toddlers, preschoolers, kindergarten and ESL kids.", 'jQe8O4csUPo': "", 'Oy_5gLMzZ9k': "", 'FvTwVyvNqJc': "", 'yGizviOZrIU': "Great for toddlers, preschool and kindergarten kids."}
def desc(i):
    d = C.get(i)
    if not d or i in READY: return d
    if i not in O.PATCH: return None
    line, tags = O.PATCH[i]; line = LINE.get(i, line)
    d = re.sub(r'\n#[^\n]*$', '\n' + tags, d); d = d.replace('In this video you will', 'In this video your child will').replace('Words in this video: ', 'In this video, kids will learn: ')
    d = d.replace('\n\nWatch, listen and repeat together!', '')
    if i == 'jEAVn-IyGpQ': d = d.replace('\nWatch, guess and say it out loud! 👍', '\n👍')
    if line:
        k = re.search(r'\n[^\n]*Subscribe to Líu Lo English', d); d = d[:k.start()] + '\n' + line + d[k.start():]
    return d
ORDER = ['uofJDdgrKOI','E-3F_cpSlYI','JN9pDsBApKY','Oy_5gLMzZ9k','cc79q2S8Ebs','VSzAdo6s3hk','C9rZwdYiLTg','xL3tCsgXND8','lasyQXjATXs','oksQ5E-rOM4',
         'BX2I_jbtli4','XcYJ--0pj10','jQe8O4csUPo','jEAVn-IyGpQ','mqB1Pes4r1E','ra3YFuzrcoM','FvTwVyvNqJc','ke77hSSWtTQ','molx4NZc374','cqsouUqM0jo',
         'dDcpZW6Tu28','3fRgXR-Mq-E','e42Y_k9KVek','7Qv07m6Mku0','CHXHlEp7qAI','b116CEZ867g','mUMHw-xziKU','yGizviOZrIU','emoBzTqV9xo','p34kgbwcknc',
         'qTk5r8OvT2Q','tYh0PFzc67o','EpLP2RxDu48']
Q = [dict(video_id=i, title=O.TITLE.get(i), description=desc(i), tags=O.TAGS[i].split(',') if i in O.TAGS else None) for i in ORDER]
NOTE = """description=None: read the live description and only put back what is missing (uofJDdgrKOI, cc79q2S8Ebs, 7Qv07m6Mku0: 'you will'/'your will' -> 'your child will'; hashtags #jobsforkids #englishforkids / #dinosaursforkids #englishforkids / #feelingsforkids #emotionsforkids #englishforkids; mqB1Pes4r1E: #englishforkids; ra3YFuzrcoM: '👶 Perfect for toddlers, preschoolers, kindergarten and ESL kids ages 2–7.' and #InsectsForKids #KidsVocabulary #ESLKids #LiuLoEnglish; qTk5r8OvT2Q: #animalsforkids; dDcpZW6Tu28: 'English Story for Kids'). lasyQXjATXs: description is still original, leave it."""
if __name__ == '__main__':
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0; n = int(sys.argv[2]) if len(sys.argv) > 2 else len(Q); print(json.dumps(Q[a:a + n], ensure_ascii=False, indent=1)); print(NOTE)
