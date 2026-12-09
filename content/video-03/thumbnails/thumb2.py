import numpy as np,random,mediapipe as mp
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from mediapipe.tasks.python import vision,BaseOptions
F='/usr/share/fonts/opentype/inter/'
def f(s,w='Black'):return ImageFont.truetype(F+f'Inter-{w}.otf',s)
INK=(20,24,22);CORAL=(255,111,89);RED=(214,40,40);GREEN=(0,70,60)
im=Image.open('e6.png').convert('RGB')
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='seg.tflite'),output_confidence_masks=True))
m=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.array(im))).confidence_masks[0].numpy_view()[...,0]
mask=Image.fromarray((np.clip(m*1.4-0.2,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))
# crop to person, drop logo
bb=list(mask.point(lambda v:255 if v>128 else 0).getbbox());bb[3]-=60;im=im.crop(bb);mask=mask.crop(bb)
W,H=1280,720
def paper(c=(242,236,222)):
    rng=np.random.default_rng(1);n=rng.normal(0,1,(H//8,W//8))
    n=np.array(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(float)
    fine=rng.normal(0,6,(H,W));a=np.array(c,float)[None,None,:]+((n-128)*0.18+fine)[...,None]
    # crumple creases
    p=Image.fromarray(np.clip(a,0,255).astype('uint8'));d=ImageDraw.Draw(p)
    random.seed(4)
    for _ in range(14):
        x0,y0=random.randint(0,W),random.randint(0,H);x1,y1=x0+random.randint(-500,500),y0+random.randint(-400,400)
        d.line([x0,y0,x1,y1],fill=(215,206,188),width=2);d.line([x0+2,y0+2,x1+2,y1+2],fill=(252,248,238),width=1)
    return p
c=paper()
# Elon as a torn paper cutout
s=640/im.height;pe=im.resize((int(im.width*s),640));pm=mask.resize(pe.size)
gray=Image.blend(pe,pe.convert('L').convert('RGB'),0.25)
ol=pm.filter(ImageFilter.MaxFilter(25))
x0=W-pe.width+60;y0=H-640
sh=Image.new('L',(W,H),0);sh.paste(ol,(x0+12,y0+12));sh=sh.filter(ImageFilter.GaussianBlur(14))
c.paste((90,80,70),(0,0),sh.point(lambda v:v*0.5))
c.paste((252,250,244),(x0,y0),ol)
c.paste(gray,(x0,y0),pm)
d=ImageDraw.Draw(c)
# top banner: 3 words, huge for TV
d.rectangle([0,0,W,150],fill=INK)
import sys
t1,t2=sys.argv[1],sys.argv[2];ft=f(118)
while d.textlength(t1+t2,font=ft)>1220:ft=f(ft.size-4)
w1=d.textlength(t1,font=ft);w2=d.textlength(t2,font=ft);x=(W-w1-w2)/2
d.text((x,8),t1,font=ft,fill=(255,255,255));d.text((x+w1,8),t2,font=ft,fill=CORAL)
# left: printed $1.1T torn, -$25B stamp
d.text((40,215),'$1.1T',font=f(200),fill=GREEN)
d.line([30,330,620,300],fill=(242,236,222),width=14)  # tear through
d.line([30,336,620,306],fill=(200,190,170),width=3)
st=Image.new('RGBA',(520,170),(0,0,0,0));sd=ImageDraw.Draw(st)
sd.rounded_rectangle([6,6,514,164],18,outline=RED,width=10);sd.text((40,22),'−$25B',font=f(120),fill=RED)
st=st.rotate(8,expand=True,resample=Image.BICUBIC);c.paste(st,(40,430),st)
d.text((60,655),'IN ONE DAY',font=f(40,'Bold'),fill=INK)
c.save(sys.argv[3])
