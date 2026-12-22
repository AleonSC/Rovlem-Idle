"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers."""
import math,sys
import make as m
from PIL import Image, ImageDraw
A='Assets/Resources/Art/'; op=lambda p:Image.open(A+p).convert('RGBA')
VERB=dict(pull_weeds='weed',sift_weeds='sift',till_soil='harvest',gather_water='haul',plant_seeds='sow',mend_fences='build',pick_vegetables='pluck')
def fr(im,i,s=2):
    return im.crop((i*48,0,i*48+48,48)).resize((48*s,48*s),0)
def pose(n,since,p):
    if since<.1:return n-2
    if since<.22:return n-1
    if n>7:return min(n-3,int(p*(n-2)))
    return 0 if p<.2 else 1 if p<.4 else 2 if p<.6 else 3 if p<.88 else 4
def bar(w,ch,crew,look,t,secs):
    node,name,loot=ch; H=144; portrait=w<700
    im=Image.new('RGBA',(w,H)); sc=max(w/960,2)
    ox=int((w-960*2)/2)
    def put(a,x,y): 
        a=a.resize((a.width*2,a.height*2),0); X=ox+x*2
        im.alpha_composite(a,(max(0,X),y*2),(max(0,-X),0)) if X<w and X+a.width>0 else None
    put(op('FarmStrip/sky_%s.png'%look),0,0)
    if look=='night': put(op('FarmStrip/stars_0.png'),0,0)
    c=op('FarmStrip/clouds_light.png'); put(c,0,0)
    for ln in open(A+'BackdropFx/farmstrip_%s_living_%s.txt'%(node,look)):
        q=ln.split()
        if q[0]!='loop': continue
        g=op('BackdropFx/%s.png'%q[1]); n,cols=int(q[5]),int(q[6]); rows=(n+cols-1)//cols; cw,chh=g.width//cols,g.height//rows; i=int(t*float(q[4]))%n
        put(g.crop((i%cols*cw,i//cols*chh,i%cols*cw+cw,i//cols*chh+chh)),int(q[2]),int(q[3]))
    pad=4 if portrait else 12; W=w-2*pad; total=140*crew; pet=0
    spare=W-total; fits=spare>=0 or crew==1; gap=spare/(crew+1) if fits else spare/(crew-1)
    x=gap if fits else 0
    if crew==1 and W>=700: x=round(W*.36-64)
    step=W if crew==1 else total/crew+gap
    v=VERB[node]; d=ImageDraw.Draw(im)
    for i in range(crew):
        X=int(pad+x); top=144-18-96
        pt=(t+i*.62)%secs; prog=pt/secs; since=pt
        tn='_iron' if v in('harvest','build') else ''
        a=op('Anim/%s_%s%s.png'%(m.WHO[i],v,tn)); wk=op('Anim/%s_work.png'%node); n=a.width//48; k=pose(n,since,prog)
        def al(s,px):
            s=m.tinted(s,look); im.alpha_composite(s,(max(0,px),top),(max(0,-px),0)) if px<w else None
        al(fr(wk,k),X+44); al(fr(a,k),X)
        b=int(since*14)
        if b<9: al(fr(op('Anim/%s_burst.png'%node),b),X+44)
        pw=math.floor(min(104 if i==0 else 72,step-4)); px=X+64-pw//2; y=144-18-4
        d.rectangle((px,y,px+pw-1,y+19),fill=(13,11,9),outline=(217,173,85) if i==0 else (138,106,44))
        d.rectangle((px+1,y+1,px+1+int((pw-3)*prog),y+18),fill=(110,88,45))
        ic=m.item(loot,16); bare=i==0 and pw<66; tw=d.textlength('YOU',font=m.font(11)) if i==0 else 0
        gx=int(px+(pw-tw-(0 if bare else 16 if i else 20))/2)
        if not bare: im.paste(ic,(gx,y+2),ic); gx+=20
        if i==0: d.text((gx,y+3),'YOU',font=m.font(11),fill=(239,227,204))
        if since<.9: 
            g=m.item(loot,28); im.paste(g,(min(w-30,X+64),int(top-8+0-44*since)),g) if top-8-44*since>-20 else None
        x+=140+gap
    return m.frame_card(im.convert('RGB'),1)
if __name__=='__main__':
    L=['day','day','dawn','day','night','dusk','day']
    m.OUT='mockups/farm-chores'
    m.sheet([(c[1],bar(1250,c,n,l,2.1+i*.37,3.2)) for i,(c,l,n) in enumerate(zip(m.CHORES,L,(1,5,3,5,1,5,2)))],'6-built.png',1)
