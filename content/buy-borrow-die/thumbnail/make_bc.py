from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,720; F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(F,s)
def T(d,xy,txt,size,fill,stroke=12,anchor="mm"): d.text(xy,txt,font=font(size),fill=fill,stroke_width=stroke,stroke_fill="black",anchor=anchor)
def bg(c0,c1):
    img=Image.new("RGB",(W,H),c0); d=ImageDraw.Draw(img)
    for r in range(700,0,-10):
        k=1-r/700; d.ellipse([640-r,360-r,640+r,360+r],fill=tuple(int(c0[i]+(c1[i]-c0[i])*k) for i in range(3)))
    return img
# ---- B: comparison bars ----
img=bg((6,8,16),(20,32,56)); d=ImageDraw.Draw(img)
T(d,(330,95),"WEALTH GREW",62,"white",8); T(d,(950,95),"TAX PAID",62,"white",8)
d.rectangle([150,170,510,640],fill=(60,210,100),outline="black",width=8)
T(d,(330,405),"$13.9B",96,"white",10)
d.rectangle([770,600,1130,640],fill=(235,50,50),outline="black",width=8)
T(d,(950,520),"$455M",96,(255,90,90),10)
tag=Image.new("RGBA",(360,170),(0,0,0,0)); td=ImageDraw.Draw(tag)
td.rounded_rectangle([0,0,359,169],30,fill=(255,200,40)); td.text((180,88),"3%",font=font(130),fill="black",anchor="mm")
tag=tag.rotate(-8,expand=True,resample=Image.BICUBIC); img.paste(tag,(780,180),tag)
img.save("thumbnail_B.png")
# ---- C: three steps ----
img=bg((8,6,10),(40,16,20)); d=ImageDraw.Draw(img)
cols=[(70,220,110),(255,200,40),(240,60,60)]; words=["BUY","BORROW","DIE"]
xs=[215,640,1065]
for x,w,c in zip(xs,words,cols):
    d.rounded_rectangle([x-185,120,x+185,470],34,fill=(22,22,28),outline=c,width=10)
    T(d,(x,190),["1","2","3"][words.index(w)],70,c,6)
    T(d,(x,400),w,86 if w!="BORROW" else 70,c,10)
# icons
d.line([(110,330),(170,290),(215,310),(300,240)],fill=cols[0],width=14); d.polygon([(300,225),(320,255),(285,255)],fill=cols[0])
d.polygon([(640,235),(560,280),(720,280)],fill=cols[1]); [d.rectangle([x,285,x+22,340],fill=cols[1]) for x in (575,620,665)]; d.rectangle([555,345,725,360],fill=cols[1])
d.rounded_rectangle([1015,240,1115,350],40,fill=(110,110,120)); d.text((1065,300),"RIP",font=font(30),fill=(30,30,30),anchor="mm")
for x in (425,850): T(d,(x,300),"→",90,"white",6)
T(d,(640,600),"= $0 TAX",150,"white",14)
img.save("thumbnail_C.png")
# preview at phone size
A=Image.open("thumbnail.png"); B=Image.open("thumbnail_B.png"); C=Image.open("thumbnail_C.png")
p=Image.new("RGB",(3*400+40,260),(15,15,15)); dp=ImageDraw.Draw(p)
for i,(im,l) in enumerate([(A,"A"),(B,"B"),(C,"C")]):
    p.paste(im.resize((380,214)),(10+i*410,10)); dp.text((10+i*410+190,245),l,font=font(26),fill="white",anchor="mm")
p.save("abc_preview.png")
