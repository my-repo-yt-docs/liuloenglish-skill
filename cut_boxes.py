import numpy as np, cv2, json, os, sys
from PIL import Image, ImageFilter
from rembg import remove, new_session
SES=new_session('isnet-general-use')
U='/mnt/user-data/uploads/'
def grid(cols_rows,label_tops_rows,names):
    out=[];k=0
    for (cols,(y0,y1)) in zip(cols_rows,label_tops_rows):
        for (x0,x1) in cols: out.append((names[k],(x0,y0,x1,y1))); k+=1
    return out
C5=lambda W:[(int(W*i/5),int(W*(i+1)/5)) for i in range(5)]
SETS={}
SETS['dino']=(U+'b6bd3e84-Cute_3D_Dinosaur_Discovery_Chart.png','rembg',grid([C5(1672)]*4,[(0,206),(255,432),(478,648),(688,882)],
 ['t_rex','triceratops','stegosaurus','brachiosaurus','velociraptor','pterodactyl','ankylosaurus','spinosaurus','diplodocus','parasaurolophus','pachycephalosaurus','iguanodon','allosaurus','mosasaurus','dilophosaurus','apatosaurus','carnotaurus','gallimimus','plesiosaurus','archaeopteryx']))
SETS['birds']=(U+'45275a5e-51608.png','rembg',grid([C5(1672)]*4,[(0,218),(262,440),(485,658),(692,882)],
 ['owl','parrot','eagle','flamingo','peacock','swan','crow','dove','rooster','turkey','chick','sparrow','pigeon','woodpecker','hummingbird','ostrich','toucan','seagull','robin','kingfisher']))
SETS['jobs']=(U+'8bc7090f-Kawaii_Careers_Educational_Poster.png','rembg',grid([C5(1536),C5(1536),[(0,265),(265,550),(550,805),(805,1040),(1040,1300),(1300,1536)]],[(0,243),(292,572),(622,916)],
 ['doctor','nurse','dentist','vet','pharmacist','paramedic','firefighter','police_officer','lifeguard','soldier','security_guard','teacher','scientist','astronaut_job','librarian','engineer']))
SETS['feelings']=(U+'a935b05d-20_emotions_chibi_fullhd.png','rembg',grid([[(170+i*320,170+(i+1)*320) for i in range(5)]]*4,[(0,222),(268,487),(532,750),(796,1015)],
 ['happy','sad','angry','scared','surprised','excited','tired','sleepy','hungry','thirsty','shy','bored','silly','proud','worried','sick','calm','brave','confused','loved']))
ins=[('butterfly',(30,20,330,224)),('bee',(340,25,545,220)),('ladybug',(580,85,750,218)),('ant',(810,40,1020,218)),('caterpillar',(1070,45,1310,222)),('dragonfly',(1300,25,1650,224)),
('grasshopper',(20,262,300,418)),('beetle',(325,268,560,432)),('firefly',(578,272,805,438)),('mosquito',(815,262,1105,432)),('fly',(1120,278,1360,440)),('spider',(1355,288,1665,448)),
('snail',(25,472,272,665)),('worm',(282,488,522,665)),('cricket',(535,482,830,658)),('moth',(838,482,1095,665)),('cockroach',(1095,482,1400,665)),('wasp',(1385,492,1650,662)),('praying_mantis',(268,662,705,868))]
SETS['insects']=(U+'3fe94144-Whimsical_Garden_Insect_Chart.png','rembg',ins)
sp=[('sun',(40,0,320,206)),('moon',(338,8,612,208)),('earth',(655,12,922,212)),('mercury',(982,18,1192,204)),('venus',(1305,18,1540,208)),
('mars',(82,258,282,428)),('jupiter',(362,248,598,430)),('saturn',(638,252,1018,430)),('uranus',(1042,252,1338,428)),('neptune',(1415,248,1620,430)),
('star',(42,476,238,638)),('comet',(332,462,702,640)),('meteor',(688,462,1052,640)),('galaxy',(962,468,1398,640)),('rocket',(1355,468,1655,630)),
('astronaut',(68,678,272,866)),('space_station',(306,668,702,860)),('satellite',(738,688,1022,860)),('telescope',(1062,688,1302,866)),('ufo',(1366,678,1645,858))]
SETS['space']=(U+'f36f5a25-53699.png','rembg',sp)
wx12=[(0,330),(330,650),(650,960),(960,1250),(1250,1536)]
SETS['weather']=(U+'932eb9df-54648.png','alpha',grid([wx12,wx12,[(0,330),(330,650),(650,1060),(1060,1536)]],[(0,335),(335,685),(685,1024)],
 ['sunny','cloudy','rainy','snowy','windy','rainbow','stormy','lightning','tornado','hot','cold','winter_hat','puddle','foggy']))
SETS['actions']=(U+'ce24a8d6-54649.png','rembg',grid([C5(1536)]*4,[(0,265),(265,525),(525,770),(770,1024)],
 ['crawl','run','walk','dance','laugh','jump','play','stand','drink','write','think','read','sleep','sweep','cry','ride','kick','clap','sneeze','sing']))
def clean(rgba,thr=100):
    a=rgba[...,3]; m=(a>thr).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m)
    if n<=1: return None
    big=1+np.argmax(st[1:,4]); keep=np.zeros_like(m)
    bx,by,bw,bh,_=st[big]
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        near= not (x>bx+bw+25 or x+w<bx-25 or y>by+bh+25 or y+h<by-25)
        if i==big or (ar>st[big,4]*0.01 and near): keep[lab==i]=1
    keep=cv2.dilate(keep,np.ones((3,3),np.uint8))
    rgba[...,3]=np.where(keep>0,a,0); ys,xs=np.where(rgba[...,3]>20)
    return rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
which=sys.argv[1:] or list(SETS)
for s in which:
    path,mode,items=SETS[s]; os.makedirs(f'assets/review/{s}',exist_ok=True)
    im=Image.open(path).convert('RGBA')
    for name,(x0,y0,x1,y1) in items:
        c=im.crop((x0,y0,x1,y1))
        if mode=='rembg': c=remove(c,session=SES)
        a=clean(np.array(c),thr=100 if mode=='rembg' else 140)
        if a is None: print('FAIL',s,name); continue
        a=np.pad(a,((6,6),(6,6),(0,0))); o=Image.fromarray(a)
        sc=2 if o.height<300 else 1.5
        o=o.resize((int(o.width*sc),int(o.height*sc)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
        o.save(f'assets/review/{s}/{name}.png')
    print('done',s,len(items),flush=True)
