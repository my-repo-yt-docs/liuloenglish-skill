import sys,importlib,re;sys.path.insert(0,'.')
import animal_party as X
X.voices.__defaults__=('voice_party_full',)
T=importlib.import_module('topics.animal_party_full');tl=X.build(T);X.R.CUR_T=X.E._M
