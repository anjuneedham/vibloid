from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
W,H=1080,1920;F='/usr/share/fonts/opentype/inter/'
def f(s,w='Black'):return ImageFont.truetype(F+f'Inter-{w}.otf',s)
RED=(232,52,46);CORAL=(255,111,89);WHITE=(255,255,255);LIME=(230,245,200);DARK=(8,10,9)
def fill(im,box):  # crop to fill box (w,h)
    w,h=box;r=max(w/im.width,h/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=(im.width-w)//2;y=(im.height-h)//2;return im.crop((x,y,x+w,y+h))
def grade(im,c=0.55,b=0.85):return ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(1.15)).enhance(b)
def T(d,y,t,s,col):d.text((W/2,y),t,font=f(s),fill=col,anchor='mm',stroke_width=4,stroke_fill=DARK)
def fade(im,top=True):
    g=Image.new('L',(1,H));[g.putpixel((0,y),int(255*max(0,1-y/700)) if top else int(255*max(0,(y-H+700)/700))) for y in range(H)]
    return Image.composite(Image.new('RGB',(W,H),DARK),im,g.resize((W,H)))
# 1: broke -> trillionaire split
y=grade(Image.open('young.png').convert('RGB').crop((380,30,1250,1000)),0.7,0.95)
o=grade(Image.open('src.png').convert('RGB').crop((450,20,1300,800)))
im=Image.new('RGB',(W,H),DARK);im.paste(fill(y,(W,H//2)),(0,0));im.paste(fill(o,(W,H//2)),(0,H//2))
d=ImageDraw.Draw(im);d.rectangle([0,H//2-6,W,H//2+6],fill=CORAL)
d.rounded_rectangle([60,720,250,820],20,fill=DARK);d.text((90,770),'THEN',font=f(56),fill=WHITE,anchor='lm')
d.rounded_rectangle([60,1700,640,1800],20,fill=DARK);d.text((90,1750),'NOW: $1.1 TRILLION',font=f(56),fill=LIME,anchor='lm')
T(d,180,'BROKE TO',120,WHITE);T(d,320,'TRILLIONAIRE',120,CORAL)
im.save('scover-1.png')
# 2: last launch, earth from orbit
e=grade(Image.open('f4b.png').convert('RGB').crop((20,40,1700,1040)),0.8,0.9)
im=fade(fill(e,(W,H)));d=ImageDraw.Draw(im)
T(d,200,'HIS LAST',130,WHITE);T(d,350,'LAUNCH',130,CORAL)
for i in range(3):
    x=230+i*310;yy=1600
    d.line([x-55,yy-55,x+55,yy+55],fill=RED,width=22);d.line([x+55,yy-55,x-55,yy+55],fill=RED,width=22)
d.text((W/2,1760),'3 FAILED. 1 LEFT.',font=f(64),fill=WHITE,anchor='mm')
im.save('scover-2.png')
# 3: subtle face + falling line
fc=grade(Image.open('src.png').convert('RGB').crop((420,0,1320,900)))
v=fill(fc,(W,H));im=fade(fade(v),False);d=ImageDraw.Draw(im)
pts=[(70,520),(120,505),(160,540),(200,525),(240,610),(270,595),(305,750),(330,735),(360,980)]
d.line(pts,fill=RED,width=8,joint='curve')
T(d,1560,'−$25,000,000,000',92,RED);T(d,1690,'IN ONE DAY',80,WHITE)
im.save('scover-3.png')
