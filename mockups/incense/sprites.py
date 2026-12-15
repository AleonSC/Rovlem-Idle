# Placeholder 32x32 sprites for the Incense mockup only (real art goes through Tools/ArtGen).
from PIL import Image, ImageDraw
O=(20,14,10,255)
def new(): return Image.new('RGBA',(32,32),(0,0,0,0))
def smoke(d,x,y,c):
    for i,(dx,dy) in enumerate(((0,0),(2,-3),(0,-6),(-2,-9),(0,-12))):
        d.point((x+dx,y+dy),fill=c); d.point((x+dx+1,y+dy-1),fill=c)
def stick(name,head,band):
    # three sticks in a small clay pot, coloured heads, smoke
    im=new(); d=ImageDraw.Draw(im)
    d.polygon([(9,24),(23,24),(21,30),(11,30)],fill=(150,95,60,255),outline=O); d.line([9,24,23,24],fill=(190,130,80,255))
    for x,top in ((12,12),(16,9),(20,13)):
        d.line([x,top,x,24],fill=(110,80,50,255),width=1)
        d.rectangle([x-1,top,x+1,top+6],fill=head,outline=O)
        d.point((x,top-1),fill=(255,170,80,255))
    d.rectangle([10,26,22,27],fill=band)
    smoke(d,16,7,(200,200,210,170))
    im.save('inc_'+name+'.png')
for n,h,b in (('ash',(120,115,110,255),(90,85,80,255)),('sage',(140,170,120,255),(110,140,90,255)),('thyme',(110,150,80,255),(200,160,60,255)),
              ('lavender',(160,130,200,255),(130,100,170,255)),('moonleaf',(150,190,220,255),(90,120,180,255)),('glowcap',(230,140,60,255),(200,90,40,255)),
              ('starbloom',(250,230,140,255),(220,180,80,255))): stick(n,h,b)
# censer: hanging brass bowl with lid and smoke
im=new(); d=ImageDraw.Draw(im)
d.line([16,0,16,7],fill=(150,120,60,255)); d.ellipse([13,6,19,10],outline=(200,160,70,255))
d.polygon([(8,14),(24,14),(22,10),(10,10)],fill=(200,160,70,255),outline=O)
d.pieslice([6,10,26,30],0,180,fill=(185,140,55,255),outline=O); d.line([7,20,25,20],fill=(120,85,35,255))
for x in (11,16,21): d.point((x,12),fill=O)
d.rectangle([12,28,20,30],fill=(150,110,45,255),outline=O)
smoke(d,9,9,(210,210,220,160)); smoke(d,23,9,(210,210,220,160))
im.save('censer.png')
