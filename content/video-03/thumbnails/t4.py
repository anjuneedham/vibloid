from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
import sys
F='/usr/share/fonts/opentype/inter/'
def f(s,w='Black'):return ImageFont.truetype(F+f'Inter-{w}.otf',s)
RED=(232,52,46)
im=Image.open('src.png').convert('RGB').crop((60,30,1460,818)).resize((1280,720),Image.LANCZOS)
im=ImageEnhance.Color(im).enhance(0.55);im=ImageEnhance.Contrast(im).enhance(1.15);im=ImageEnhance.Brightness(im).enhance(0.9)
# vignette
v=Image.new('L',(1280,720),0);ImageDraw.Draw(v).ellipse([-200,-250,1150,1000],fill=255);v=v.filter(ImageFilter.GaussianBlur(160))
im=Image.composite(im,Image.new('RGB',im.size,(8,10,9)),v)
d=ImageDraw.Draw(im)
# subtle: thin red falling line on the right, like a chart reflection
pts=[(1080,250),(1115,240),(1140,262),(1165,252),(1190,300),(1210,292),(1230,380),(1245,372),(1262,520)]
d.line(pts,fill=RED,width=6,joint='curve')
d.text((1050,535),'TSLA ▼10%',font=f(34),fill=RED)
mode=sys.argv[1]
if mode=='top':
    d.rectangle([0,0,1280,130],fill=(10,12,11));t='HE LOST $25B';w=d.textlength(t,font=f(104))
    d.text(((1280-w)/2,6),t,font=f(104),fill=(255,255,255))
else:
    d.text((60,600),'−$25,000,000,000',font=f(64),fill=RED)
im.save(sys.argv[2])
