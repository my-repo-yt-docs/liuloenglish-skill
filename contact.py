import sys,glob,os
from PIL import Image, ImageDraw
sets=sys.argv[1:]; th=200; cols=10
fs=[f for s in sets for f in sorted(glob.glob(f'assets/review/{s}/*.png'))]
rows=(len(fs)+cols-1)//cols; sh=Image.new('RGB',(cols*th,rows*(th+20)),(200,225,240)); d=ImageDraw.Draw(sh)
for i,f in enumerate(fs):
    im=Image.open(f); im.thumbnail((th-8,th-8)); x=(i%cols)*th; y=(i//cols)*(th+20)
    sh.paste(im,(x+(th-im.width)//2,y+(th-im.height)//2),im); d.text((x+4,y+th+3),os.path.basename(f)[:-4],fill=(0,0,0))
sh.save('out/contact_'+'_'.join(sets)+'.jpg')
