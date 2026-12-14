from PIL import Image, ImageDraw, ImageFont
import math
W,H=620,300; FB="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
f=ImageFont.truetype(FB,44); fs=ImageFont.truetype(FB,26)
RED=(214,20,28); GRAY=(70,74,84); GOLD=(212,175,55)
def bell(d,cx,cy,s,ang,col=(255,255,255)):
    pts=[(-0.55,0.45),(-0.45,-0.05),(-0.35,-0.4),(0,-0.6),(0.35,-0.4),(0.45,-0.05),(0.55,0.45)]
    r=math.radians(ang)
    def T(x,y): 
        x,y=x*s,y*s+ s*0.1; return (cx+x*math.cos(r)-y*math.sin(r), cy+x*math.sin(r)+y*math.cos(r))
    d.polygon([T(*p) for p in pts],fill=col)
    d.polygon([T(-0.62,0.42),T(0.62,0.42),T(0.62,0.54),T(-0.62,0.54)],fill=col)
    bx,by=T(0,0.68); d.ellipse([bx-s*0.13,by-s*0.13,bx+s*0.13,by+s*0.13],fill=col)
def cursor(d,x,y,k):
    p=[(0,0),(0,46),(12,35),(21,55),(29,51),(20,32),(36,32)]
    p=[(x+a*k,y+b*k) for a,b in p]
    d.polygon(p,fill=(0,0,0)); 
    q=[(x+(a*0.82+3)*k,y+(b*0.82+5)*k) for a,b in [(0,0),(0,46),(12,35),(21,55),(29,51),(20,32),(36,32)]]
    d.polygon(q,fill=(255,255,255))
def ease(t): return 1-pow(1-max(0,min(1,t)),3)
N=135
for i in range(N):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    # aparición con rebote
    t=i/12; sc=0 if i==0 else (1+0.12*math.sin(min(t,1)*math.pi)) if t<1.0 else 1
    sc=min(1.12,ease(t)*1.0+ (0.1*math.sin(t*math.pi) if t<1 else 0))
    alpha=1.0
    if i>N-15: alpha=(N-i)/15
    clicked=i>=58
    bw,bh=440,96; cx,cy=W//2-20,150
    w,h=int(bw*sc),int(bh*sc)
    if w>4:
        btn=Image.new("RGBA",(bw,bh),(0,0,0,0)); b=ImageDraw.Draw(btn)
        b.rounded_rectangle([0,0,bw-1,bh-1],22,fill=GRAY if clicked else RED)
        txt="SUSCRITO" if clicked else "SUSCRÍBETE"
        tw=b.textlength(txt,font=f); tx=(bw-tw-60)/2+60
        b.text((tx,bh/2),txt,font=f,fill=(255,255,255),anchor="lm")
        ang=0
        if clicked and i<100: ang=22*math.sin((i-58)*0.9)*math.exp(-(i-58)/18)
        bell(b,tx-38,bh/2-4,34,ang)
        btn=btn.resize((w,h),Image.LANCZOS); im.alpha_composite(btn,(cx-w//2,cy-h//2))
        if i>=14:
            la=ease((i-14)/10)
            lab="¿Te sirve? Suscríbete" if not clicked else "¡Gracias!"
            tl=Image.new("RGBA",(W,40),(0,0,0,0)); ImageDraw.Draw(tl).text((W//2-20,20),lab,font=fs,fill=GOLD+(255,),anchor="mm")
            tl.putalpha(tl.getchannel("A").point(lambda v:int(v*la))); im.alpha_composite(tl,(0,cy+h//2+12))
    # cursor
    if 18<=i:
        m=ease((i-18)/34); sx,sy=W-30,H-20; ex,ey=cx+120,cy+10
        x=sx+(ex-sx)*m; y=sy+(ey-sy)*m
        k=0.85 if 52<=i<=60 else 1.0
        if 52<=i<=72:
            r=(i-52)*5; a=int(200*(1-(i-52)/20))
            ImageDraw.Draw(im).ellipse([ex-r,ey-r,ex+r,ey+r],outline=(255,255,255,a),width=4)
        cursor(ImageDraw.Draw(im),x,y,k*1.25)
    if alpha<1: im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    im.save(f"sub/{i:03d}.png")
