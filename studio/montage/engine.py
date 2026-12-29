import numpy as np, json, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1080,1920
BRONZE=(212,173,115); WHITE=(244,244,244); INK=(17,21,23)
FD='/usr/share/fonts/opentype/inter/'
_f={}
def font(sz,w='ExtraBold'):
    k=(sz,w)
    if k not in _f: _f[k]=ImageFont.truetype(FD+f'Inter-{w}.otf',sz)
    return _f[k]
def ease(u): u=max(0,min(1,u)); return 1-(1-u)**3
def clamp(u): return max(0,min(1,u))
_tc={}
def text_layer(lines,size,colors=None,weight='ExtraBold',gap=1.12,align='center',shadow=True,stroke=0):
    key=(repr(lines),size,repr(colors),weight,gap)
    if key in _tc: return _tc[key]
    f=font(size,weight); lh=int(size*gap); w=W; h=lh*len(lines)+60
    lay=Image.new('RGBA',(w,h),(0,0,0,0)); sh=Image.new('RGBA',(w,h),(0,0,0,0))
    d=ImageDraw.Draw(lay); ds=ImageDraw.Draw(sh)
    for i,l in enumerate(lines):
        col=(colors[i] if colors else WHITE)
        # segments colorés : liste de (texte,couleur)
        segs=l if isinstance(l,list) else [(l,col)]
        tw=sum(d.textlength(s,font=f) for s,_ in segs); x=(w-tw)/2 if align=='center' else 60
        for s,c in segs:
            ds.text((x,30+i*lh+6),s,font=f,fill=(0,0,0,200)); d.text((x,30+i*lh),s,font=f,fill=c+(255,),stroke_width=stroke,stroke_fill=(0,0,0,255)); x+=d.textlength(s,font=f)
    if shadow: lay=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)),lay)
    _tc[key]=lay; return lay
def paste_a(cv,lay,x,y,alpha=1.0):
    if alpha<=0: return
    if alpha<1:
        lay=lay.copy(); a=lay.getchannel('A').point(lambda v:int(v*alpha)); lay.putalpha(a)
    cv.alpha_composite(lay,(int(x),int(y)))
def rr_mask(w,h,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],radius=r,fill=255); return m
def phone(cv,screen,cx,cy,pw,t,pop=1.0):
    ph=int(pw*960/540); scr=screen.resize((pw,ph),Image.LANCZOS).convert('RGBA'); scr.putalpha(rr_mask(pw,ph,56))
    bz=Image.new('RGBA',(pw+30,ph+30),(0,0,0,0)); d=ImageDraw.Draw(bz)
    d.rounded_rectangle([0,0,pw+29,ph+29],radius=70,fill=(14,12,10,255),outline=BRONZE+(255,),width=4); bz.alpha_composite(scr,(15,15))
    s=pop; nw,nh=int(bz.width*s),int(bz.height*s); bz=bz.resize((nw,nh),Image.LANCZOS)
    sh=Image.new('RGBA',(nw+160,nh+160),(0,0,0,0)); sh.paste((0,0,0,170),(80,100,80+nw,100+nh),rr_mask(nw,nh,70)); sh=sh.filter(ImageFilter.GaussianBlur(36))
    cv.alpha_composite(sh,(int(cx-nw/2-80),int(cy-nh/2-80)))
    gl=Image.new('RGBA',(nw+240,nh+240),(0,0,0,0)); gl.paste(BRONZE+(60,),(120,120,120+nw,120+nh),rr_mask(nw,nh,70)); gl=gl.filter(ImageFilter.GaussianBlur(50)); cv.alpha_composite(gl,(int(cx-nw/2-120),int(cy-nh/2-120)))
    cv.alpha_composite(bz,(int(cx-nw/2),int(cy-nh/2)))
class Footage:
    def __init__(s,d,n): s.d=d; s.n=n; s.c={}
    def get(s,t,speed=1.0,off=0):
        i=int(t*30*speed)+off; i=i%s.n+1
        if i not in s.c:
            if len(s.c)>40: s.c.clear()
            s.c[i]=Image.open(f'{s.d}/{i:04d}.jpg').convert('RGB')
        return s.c[i]
def key_overlay(png,seed=None):
    """UI sur fond de carte clair -> RGBA (fond = composante connexe claire)"""
    from scipy import ndimage as ndi
    im=Image.open(png).convert('RGB'); a=np.asarray(im).astype(np.int16)
    lum=a.mean(2); sat=a.max(2)-a.min(2)
    bg=(lum>214)&(sat<26)
    lab,n=ndi.label(bg); c=lab[900,540]; m=(lab==c)
    m=ndi.binary_dilation(m,iterations=2)
    al=np.where(m,0,255).astype(np.uint8)
    out=np.dstack([a.astype(np.uint8),al]); return Image.fromarray(out,'RGBA')
def vignette():
    a=np.zeros((H,W),np.uint8); top=np.linspace(215,0,760); a[:760]=top[:,None].astype(np.uint8)
    bot=np.linspace(0,230,620); a[H-620:]=np.maximum(a[H-620:],bot[:,None].astype(np.uint8))
    v=Image.new('RGBA',(W,H),(6,5,4,0)); v.putalpha(Image.fromarray(a)); return v
VIG=None
def grade(im):
    a=np.asarray(im).astype(np.float32); a=a*0.92; a[...,0]*=1.03; a[...,2]*=0.94
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def blurbg(im,dark=0.45):
    s=im.resize((135,240),Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR)
    return Image.blend(grade(s),Image.new('RGB',(W,H),(8,6,5)),1-dark)
def captions(cv,words,t,y,size=54,gap=0.25,maxw=5):
    # regroupe les mots en chunks
    chunks=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)>=maxw or w[0][-1] in '.?!,;:':
            chunks.append(cur);cur=[]
    if cur: chunks.append(cur)
    for c in chunks:
        a=c[0][1]-0.05; b=c[-1][2]+gap
        if a<=t<=b:
            txt=' '.join(x[0] for x in c).replace(' ?','\u202f?')
            lay=text_layer([txt],size,[WHITE],weight='Bold',shadow=True)
            u=ease((t-a)/0.15); paste_a(cv,lay,0,y-20+(1-u)*14,u*clamp((b-t)/0.12))
            return
def encode(frames_fn,total,out,voice,music=None,music_gain=0.30,audio_voice_only=None):
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-an','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','/tmp/mk/_v.mp4'],stdin=subprocess.PIPE)
    n=int(total*30)
    for i in range(n):
        enc.stdin.write(np.asarray(frames_fn(i/30)).tobytes())
    enc.stdin.close(); enc.wait()
def mux(vid,voice,total,out,music=None,gain=0.30):
    cmd=['ffmpeg','-v','error','-y','-i',vid,'-i',voice]
    if music:
        cmd+=['-ss','109','-t',str(total),'-i',music]
        fl=(f'[1:a]apad,atrim=0:{total}[v];[2:a]volume={gain},atrim=0:{total}[m0];[v]asplit=2[v1][v2];'
            f'[m0][v2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=500[duck];[duck][v1]amix=inputs=2:normalize=0,afade=t=in:d=0.3,afade=t=out:st={total-1.2}:d=1.2,alimiter=limit=0.95[a]')
    else:
        fl=f'[1:a]apad,atrim=0:{total},afade=t=out:st={total-1.0}:d=1.0[a]'
    cmd+=['-filter_complex',fl,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(total),out]
    subprocess.run(cmd,check=True)
