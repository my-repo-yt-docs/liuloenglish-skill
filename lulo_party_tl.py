import sys,importlib,os;sys.path.insert(0,'.')
import peek28 as X
if os.environ.get('DEMO'): pass
T=importlib.import_module('topics.lulo_party_full');dm=[int(x) for x in os.environ['DEMO'].split(',')] if 'DEMO' in os.environ else None;X.AP=X.AP;tl=X.build(T,dm);X.R=X.AP.R;X.R.CUR_T=X.E._M
