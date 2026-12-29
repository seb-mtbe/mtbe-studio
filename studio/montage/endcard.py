from engine import *
from PIL import Image, ImageDraw
def ig_glyph(size,col):
    s=size*4; im=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(im); w=int(s*0.08)
    d.rounded_rectangle([w//2,w//2,s-w//2,s-w//2],radius=int(s*0.28),outline=col,width=w)
    c=s//2; r=int(s*0.22); d.ellipse([c-r,c-r,c+r,c+r],outline=col,width=w)
    k=int(s*0.06); x=int(s*0.74); d.ellipse([x-k,s-x-k,x+k,s-x+k],fill=col)
    return im.resize((size,size),Image.LANCZOS)
def insta_line(cv,y,al):
    txt='@mtbexplorer.fr'; f=font(56,'Bold'); d=ImageDraw.Draw(Image.new('RGB',(10,10)))
    tw=d.textlength(txt,font=f); g=64; gap=20; x0=(W-(g+gap+tw))/2
    paste_a(cv,ig_glyph(g,BRONZE+(255,)),x0,y+4,al)
    lay=Image.new('RGBA',(W,100),(0,0,0,0)); ImageDraw.Draw(lay).text((x0+g+gap,6),txt,font=f,fill=BRONZE+(255,))
    paste_a(cv,lay,0,y,al)
def end_text(cv,lt):
    paste_a(cv,text_layer(['Bêta : 50 testeurs Android','et 50 testeurs iPhone'],52,[WHITE,WHITE],'SemiBold',shadow=False),0,1230,ease((lt-0.5)/0.6))
    paste_a(cv,text_layer(['Inscription'],44,[WHITE],'SemiBold',shadow=False),0,1420,ease((lt-1.0)/0.6))
    insta_line(cv,1490,ease((lt-1.0)/0.6))
    paste_a(cv,text_layer(['tally.so/r/yXDGL0'],54,[BRONZE],'Bold',shadow=False),0,1610,ease((lt-1.4)/0.6))
