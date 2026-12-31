import sys,importlib,os,subprocess,json;sys.path.insert(0,'.')
import moon as X
X.R=X.AP.R;T=importlib.import_module('topics.lulo_moon_demo');tl=X.build(T,'out/Demo_Lulo_Moon');X.R.CUR_T=X.AP.E._M;print(tl.t)
for m in ('road','zoom'):
    X.AP.E._M.MUSIC=m;X.R.mix(tl,f'out/dm_{m}.wav',31)
    subprocess.run(['ffmpeg','-y','-v','error','-i','out/Demo_Lulo_Moon_720p.mp4','-i',f'out/dm_{m}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'out/Demo_Lulo_music_{m}.mp4'],check=True)
