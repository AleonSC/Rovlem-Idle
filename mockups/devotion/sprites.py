# Placeholder 32x32 sprites for the Devotion mockup only (real art goes through Tools/ArtGen).
from PIL import Image, ImageDraw
def new(): return Image.new('RGBA',(32,32),(0,0,0,0))
def save(im,n): im.save(n+'.png')
O=(20,14,10,255)
# tint ribbon tails gold
src=Image.open('../../Assets/Resources/Art/Ui/ribbon_tail.png'); src.save('tail_l.png'); src.transpose(Image.FLIP_LEFT_RIGHT).save('tail_r.png')
for n in ('tail_l','tail_r'):
    im=Image.open(n+'.png').convert('RGBA'); px=im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r,g,b,a=px[x,y]; v=(r+g+b)/765
            if a: px[x,y]=(int(217*v),int(173*v),int(85*v),a)
    im.save(n+'.png')
def flame(d,cx,base,h,w):
    cols=[(150,40,30,255),(220,90,40,255),(245,170,60,255),(255,235,150,255)]
    for i,c in enumerate(cols):
        s=1-i*0.22
        d.polygon([(cx-w*s,base),(cx,base-h*s),(cx+w*s,base)],fill=c)
def pyre(n,wood,bark):
    im=new(); d=ImageDraw.Draw(im)
    for y,x0,x1 in ((26,4,28),(22,6,26),(18,9,23)):
        d.rectangle([x0,y,x1,y+3],fill=bark,outline=O)
        for x in range(x0+3,x1,5): d.point((x,y+1),fill=wood)
    flame(d,16,20,16,7)
    save(im,'pyre_'+n)
for n,w,b in (('normal',(190,150,90,255),(120,85,50,255)),('oak',(200,160,100,255),(140,100,55,255)),('willow',(170,170,110,255),(105,110,60,255)),
              ('maple',(210,140,90,255),(150,70,45,255)),('yew',(190,120,80,255),(95,55,40,255)),('ironwood',(140,140,150,255),(70,70,80,255)),('elderwood',(150,200,170,255),(60,90,80,255))):
    pyre(n,w,b)
# skill icon: flame on altar
im=new(); d=ImageDraw.Draw(im); d.rectangle([7,23,24,29],fill=(120,110,100,255),outline=O); d.rectangle([5,21,26,23],fill=(150,140,128,255),outline=O); flame(d,16,22,18,8); save(im,'devotion')
# god sigils
im=new(); d=ImageDraw.Draw(im)  # Solenne sun
for a in range(0,360,45):
    import math; x=16+13*math.cos(math.radians(a)); y=16+13*math.sin(math.radians(a)); d.line([16,16,x,y],fill=(240,190,60,255),width=2)
d.ellipse([8,8,24,24],fill=(250,215,90,255),outline=(170,110,30,255)); d.point([(13,14),(19,14)],fill=O); d.line([13,19,19,19],fill=(170,110,30,255)); save(im,'god_solenne')
im=new(); d=ImageDraw.Draw(im)  # Meridane crown over waves
d.polygon([(8,16),(8,8),(12,12),(16,5),(20,12),(24,8),(24,16)],fill=(90,170,200,255),outline=O)
for y in (19,24,29):
    for x in range(2,30,8): d.arc([x,y-3,x+8,y+3],200,340,fill=(80,150,210,255),width=2)
save(im,'god_meridane')
im=new(); d=ImageDraw.Draw(im)  # Varkhul anvil + flame
d.polygon([(4,12),(26,12),(28,15),(20,17),(20,22),(24,27),(8,27),(12,22),(12,17),(6,16)],fill=(110,110,120,255),outline=O); flame(d,16,11,9,4); save(im,'god_varkhul')
im=new(); d=ImageDraw.Draw(im)  # Pellwick grinning mask
d.ellipse([5,4,27,28],fill=(140,200,120,255),outline=O); d.ellipse([9,11,14,15],fill=O); d.ellipse([18,11,23,15],fill=O); d.arc([9,13,23,24],10,170,fill=O,width=2); d.polygon([(5,8),(2,2),(10,5)],fill=(230,190,70,255)); d.polygon([(27,8),(30,2),(22,5)],fill=(230,190,70,255)); save(im,'god_pellwick')
im=new(); d=ImageDraw.Draw(im)  # Korrath banner + sword
d.line([7,2,7,30],fill=(140,110,70,255),width=2); d.polygon([(8,4),(26,4),(22,10),(26,16),(8,16)],fill=(190,50,45,255),outline=O)
d.line([12,30,27,15],fill=(200,205,215,255),width=2); d.line([15,22,20,27],fill=(200,160,60,255),width=2); save(im,'god_korrath')
im=new(); d=ImageDraw.Draw(im)  # Morvaine veiled skull
d.polygon([(4,30),(9,6),(16,2),(23,6),(28,30)],fill=(70,50,90,255),outline=O); d.ellipse([10,9,22,22],fill=(225,220,205,255),outline=O); d.rectangle([12,20,20,25],fill=(225,220,205,255),outline=O)
d.rectangle([12,13,14,15],fill=O); d.rectangle([18,13,20,15],fill=O); save(im,'god_morvaine')
# relics
im=new(); d=ImageDraw.Draw(im); d.ellipse([6,6,26,26],fill=(240,200,70,255),outline=(150,100,30,255)); d.ellipse([11,11,21,21],outline=(150,100,30,255)); save(im,'relic_sun_disc')
im=new(); d=ImageDraw.Draw(im); d.rectangle([7,22,25,27],fill=(70,50,90,255),outline=O); d.polygon([(7,22),(16,6),(25,22)],fill=(110,80,140,190),outline=O); save(im,'relic_widow_veil')
# scene backdrop 320x70: night sky + statue silhouette
bg=Image.new('RGBA',(320,70),(22,16,24,255)); d=ImageDraw.Draw(bg)
for y in range(70): d.line([0,y,320,y],fill=(int(22+y*0.5),int(16+y*0.25),int(24+y*0.1),255))
d.rectangle([0,58,320,70],fill=(40,30,24,255)); d.rectangle([146,20,174,58],fill=(60,52,48,255)); d.rectangle([140,52,180,58],fill=(75,66,60,255)); d.ellipse([150,6,170,24],fill=(60,52,48,255))
for x in (40,280): d.rectangle([x,10,x+10,58],fill=(48,40,36,255)); d.rectangle([x-3,8,x+13,12],fill=(60,52,48,255))
bg.save('bg_devotion.png')
