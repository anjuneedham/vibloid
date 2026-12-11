from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,720
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
img=Image.new("RGB",(W,H),(6,9,18)); d=ImageDraw.Draw(img)
for r in range(520,0,-8):  # radial glow behind figure
    c=int(18+40*(1-r/520)); d.ellipse([330-r,380-r,330+r,380+r],fill=(c//3,c//2,c))
g=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
gd.ellipse([700,40,1260,600],fill=(40,200,90,90)); img.paste(Image.alpha_composite(img.convert("RGBA"),g.filter(ImageFilter.GaussianBlur(90))).convert("RGB"))
d=ImageDraw.Draw(img)
# billionaire stick figure
cx,base,s=330,690,2.35; L=lambda pts:[(cx+x*s,base+y*s) for x,y in pts]
for seg in [[(0,-140),(0,-60)],[(0,-60),(-32,0)],[(0,-60),(32,0)],[(0,-120),(-50,-150)],[(0,-120),(55,-95)]]:
    d.line(L(seg),fill="white",width=16)
d.ellipse([cx-30*s,base-200*s,cx+30*s,base-140*s],fill=(38,38,38),outline="white",width=12)
d.rectangle([cx-12*s,base-178*s,cx-6*s,base-172*s],fill="white"); d.rectangle([cx+6*s,base-178*s,cx+12*s,base-172*s],fill="white")
d.arc([cx-12*s,base-172*s,cx+12*s,base-152*s],20,160,fill="white",width=8)  # smirk
d.rectangle([cx-42*s,base-202*s,cx+42*s,base-194*s],fill=(15,15,15),outline="white",width=6)
d.rectangle([cx-25*s,base-255*s,cx+25*s,base-200*s],fill=(15,15,15),outline="white",width=6)
bx,by=cx+80*s,base-80*s
d.ellipse([bx-42*s,by-40*s,bx+42*s,by+40*s],fill=(255,200,48),outline=(144,96,16),width=8)
f=ImageFont.truetype(F,int(52*s)); d.text((bx,by+4),"$",font=f,fill=(120,80,10),anchor="mm")
# text
def T(xy,txt,size,fill,stroke=14,anchor="mm"):
    d.text(xy,txt,font=ImageFont.truetype(F,size),fill=fill,stroke_width=stroke,stroke_fill="black",anchor=anchor)
T((975,250),"$0",320,(70,230,110),18)
T((975,480),"TAX",160,"white",14)
tag=Image.new("RGBA",(420,130),(0,0,0,0)); td=ImageDraw.Draw(tag)
td.rounded_rectangle([0,0,419,129],28,fill=(230,40,40)); td.text((210,66),"LEGAL?",font=ImageFont.truetype(F,82),fill="white",anchor="mm")
tag=tag.rotate(8,expand=True,resample=Image.BICUBIC); img.paste(tag,(830,535),tag)
img.save("thumbnail.png"); img.resize((320,180)).save("thumbnail_small_preview.png")
