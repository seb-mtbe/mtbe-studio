import sys,subprocess,json
sys.path.insert(0,'/mnt/project-files/mtb-explorer/passation/campagne-existante/scripts-montage')
from engine import *
sys.path.insert(0,'/tmp/montage')
from endcard import end_text
from PIL import Image, ImageDraw
cfg=json.load(open(sys.argv[1]))
IMG='/mnt/project-files/mtb-explorer/passation/demo/images/'
LOGO=Image.open('/mnt/project-files/mtb-explorer/demo/marque/logo-mtbe.png').convert('RGBA')
BG=(17,20,22); FPS=30
img=Image.open(IMG+cfg['image']).convert('RGB')
hook=cfg['hook']; sc_list=cfg['scenes']; T0=cfg.get('hook_dur',3); TEND=sc_list[-1]['end']; END=TEND+3
def fit(text,size,weight='ExtraBold',maxw=980):
    from PIL import ImageDraw as D
    d=D.Draw(Image.new('RGB',(10,10)))
    while size>28 and d.textlength(text,font=font(size,weight))>maxw: size-=2
    return size
def view(t,scroll_from,scroll_to,dur):
    sc=cfg.get('scale',0.78); im=img.resize((int(img.width*sc),int(img.height*sc)),Image.LANCZOS)
    vw,vh=im.width,min(1230,im.height)
    off=int((scroll_from+(scroll_to-scroll_from)*ease(t/dur))*sc); off=max(0,min(off,im.height-vh))
    crop=im.crop((0,off,vw,off+vh)).convert('RGBA')
    fr=Image.new('RGBA',(vw+24,vh+24),(0,0,0,0)); d=ImageDraw.Draw(fr)
    d.rounded_rectangle([0,0,vw+23,vh+23],radius=44,fill=(14,12,10,255),outline=BRONZE+(255,),width=4)
    crop.putalpha(rr_mask(vw,vh,34)); fr.alpha_composite(crop,(12,12)); return fr
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','96k',cfg['out']],stdin=subprocess.PIPE)
prev_end=T0
for n in range(int(END*FPS)):
    t=n/FPS; cv=Image.new('RGBA',(W,H),BG+(255,))
    paste_a(cv,text_layer([[('MTB ',WHITE),('EXPLORER',BRONZE)]],44,shadow=False),0,70)
    if t<T0:
        a=ease(t/0.6); hs=min(fit(h,104) for h in hook[:2]); paste_a(cv,text_layer(hook[:1],hs),0,700+int((1-a)*40),a)
        paste_a(cv,text_layer(hook[1:2],hs,[BRONZE]),0,840+int((1-a)*40),ease((t-0.4)/0.6))
        if len(hook)>2: paste_a(cv,text_layer(hook[2:3],52,[WHITE],'SemiBold',shadow=False),0,1060,ease((t-1.2)/0.6))
    elif t<TEND:
        s0=T0
        for s in sc_list:
            if s0<=t<s['end']:
                lt=t-s0; dur=s['end']-s0
                a=ease(lt/0.4)*(1-ease((lt-(dur-0.4))/0.4))
                ph=view(lt,s.get('from',0),s.get('to',0),dur)
                paste_a(cv,ph,(W-ph.width)//2,560+int((1-ease(lt/0.5))*60),a)
                paste_a(cv,text_layer(s['title'],min(84,min(fit(x,84) for x in s['title'])),[WHITE,BRONZE] if len(s['title'])>1 else [BRONZE],gap=1.05),0,170,a)
                paste_a(cv,text_layer([s['sub']],fit(s['sub'],40,'SemiBold'),[WHITE],'SemiBold',shadow=False),0,470 if len(s['title'])>1 else 400,a)
            s0=s['end']
    else:
        lt=t-TEND; a=ease(lt/0.6)
        paste_a(cv,LOGO.resize((420,420),Image.LANCZOS),(W-420)//2,420,a)
        paste_a(cv,text_layer(['Maîtrise','ton terrain.'],112,[WHITE,BRONZE]),0,900,a)
        end_text(cv,lt)
    p.stdin.write(cv.tobytes())
p.stdin.close(); p.wait()
