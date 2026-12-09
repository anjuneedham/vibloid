import subprocess,math,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30
F='/usr/share/fonts/opentype/inter/'
def f(s,b='Black'):return ImageFont.truetype(F+f'Inter-{b}.otf',s)
GREEN=(0,70,60);CREAM=(242,239,230);CORAL=(255,111,89);LIME=(230,245,200);INK=(20,24,22);WHITE=(255,255,255);RED=(220,50,47)
def ease(x):x=max(0,min(1,x));return 1-(1-x)**3
def bg(c=INK):
    im=Image.new('RGB',(W,H),c);d=ImageDraw.Draw(im)
    g=tuple(min(255,v+10) for v in c)
    for x in range(0,W,120):d.line([x,0,x,H],fill=g)
    for y in range(0,H,120):d.line([0,y,W,y],fill=g)
    return im
def ctext(d,y,t,fn,fill,x=W/2):
    w=d.textlength(t,font=fn);d.text((x-w/2,y),t,font=fn,fill=fill)
def render(name,dur,draw):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',name+'.mp4'],stdin=subprocess.PIPE)
    for i in range(int(dur*FPS)):p.stdin.write(draw(i/FPS).tobytes())
    p.stdin.close();p.wait();print(name)
def typed(name,txt,sub='',col=WHITE,dur=3):
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);n=int(min(len(txt),t/0.12))
        s=txt[:n]+('|' if int(t*3)%2==0 else ' ');ctext(d,420,s,f(170),col)
        if sub and t>n*0.12+0.3:ctext(d,640,sub,f(48,'Bold'),(180,180,170))
        return im
    render(name,dur,dr)
def money(v):
    if v>=1e12:return f'${v/1e12:,.2f} TRILLION'
    if v>=1e9:return f'${v/1e9:,.0f} BILLION'
    return f'${v/1e6:,.0f} MILLION'
def counter(name,a,b,dur=5,label='ELON MUSK NET WORTH'):
    def dr(t):
        im=bg(GREEN);d=ImageDraw.Draw(im);x=ease(t/(dur*0.75))
        v=math.exp(math.log(a)+(math.log(b)-math.log(a))*x)
        ctext(d,330,label,f(50,'Bold'),LIME);ctext(d,430,money(v),f(150),WHITE)
        if x>=1:ctext(d,650,'FIRST TRILLIONAIRE IN HISTORY',f(56),CORAL)
        ctext(d,1000,'Source: Forbes / Bloomberg Billionaires Index',f(26,'Bold'),(160,190,180))
        return im
    render(name,dur,dr)
def loss(name,dur=4):
    def dr(t):
        im=bg((40,8,8));d=ImageDraw.Draw(im);s=1+0.15*max(0,1-t/0.4)
        ctext(d,300,'IN ONE DAY',f(60,'Bold'),(255,180,170))
        fn=f(int(240*s));ctext(d,400-int(40*(s-1)*3),'−$25B',fn,RED if int(t*4)%2==0 or t>1.2 else WHITE)
        ctext(d,720,'Tesla stock −10%',f(56,'Bold'),WHITE)
        return im
    render(name,dur,dr)
def timeline(name,dur=9):
    ev=[(1995,'Zip2','starts with his brother'),(1999,'Sold to Compaq','$22M to Musk'),(1999.6,'X.com','bets most of it'),(2002,'PayPal → eBay','$180M to Musk')]
    def dr(t):
        im=bg(GREEN);d=ImageDraw.Draw(im);y=560
        p=ease(t/(dur*0.8));x0,x1=200,1720
        d.line([x0,y,x0+(x1-x0)*p,y],fill=LIME,width=8)
        for k,(yr,a,b) in enumerate(ev):
            fx=(yr-1995)/7;x=x0+(x1-x0)*fx
            if p>=fx-0.001:
                d.ellipse([x-18,y-18,x+18,y+18],fill=CORAL)
                up=k%2==0;ctext(d,y-190 if up else y+50,str(int(yr)),f(60),WHITE,x);ctext(d,y-120 if up else y+120,a,f(44,'Bold'),LIME,x);ctext(d,y-65 if up else y+175,b,f(32,'Bold'),CREAM,x)
        ctext(d,90,'THE SEED MONEY',f(70),WHITE)
        return im
    render(name,dur,dr)
def rockets(name,dur=8):
    labs=['2006','2007','AUG 2008','SEP 2008']
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);ctext(d,90,'FALCON 1',f(80),WHITE)
        for i,l in enumerate(labs):
            x=330+i*420;ts=i*1.6
            if t<ts:continue
            d.polygon([(x,300),(x-45,420),(x-45,700),(x+45,700),(x+45,420)],fill=CREAM)
            d.polygon([(x-45,620),(x-95,720),(x-45,700)],fill=CORAL);d.polygon([(x+45,620),(x+95,720),(x+45,700)],fill=CORAL)
            ctext(d,760,l,f(48,'Bold'),WHITE,x)
            if t>ts+0.7:
                if i<3:
                    d.line([x-110,380,x+110,640],fill=RED,width=26);d.line([x+110,380,x-110,640],fill=RED,width=26);ctext(d,840,'FAILED',f(46),RED,x)
                else:ctext(d,840,'ORBIT ✓',f(46),(120,230,120),x)
        return im
    render(name,dur,dr)
def stamp(name,big,small,dur=4,col=LIME):
    def dr(t):
        im=bg(GREEN);d=ImageDraw.Draw(im);s=1+1.5*max(0,1-t/0.35)
        ctext(d,int(430-60*(s-1)),big,f(int(190*s)),col);
        if t>0.6:ctext(d,700,small,f(54,'Bold'),WHITE)
        return im
    render(name,dur,dr)
def merger(name,dur=7):
    co=['SpaceX','xAI','X']
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);p=ease((t-1.5)/2.5)
        for i,c in enumerate(co):
            sx=360+i*600;x=sx+(960-sx)*p;y=420+120*p
            d.rounded_rectangle([x-200,y-70,x+200,y+70],30,fill=GREEN,outline=LIME,width=4);ctext(d,y-35,c,f(60),WHITE,x)
        if p>=1:ctext(d,700,'ONE COMPANY',f(90),CORAL)
        ctext(d,90,'THE MERGER',f(70),WHITE)
        return im
    render(name,dur,dr)
def lesson(name,n,title,line,dur=5):
    def dr(t):
        im=bg(CREAM);d=ImageDraw.Draw(im);a=ease(t/0.5)
        y=int(300+60*(1-a));ctext(d,y,f'LESSON {n}',f(56,'Bold'),CORAL);ctext(d,y+90,title,f(130),GREEN)
        if t>0.8:ctext(d,y+300,line,f(50,'Bold'),INK)
        return im
    render(name,dur,dr)
if __name__=='__main__':
    typed('a_dec2008','DECEMBER 2008','borrowing money to pay rent')
    typed('a_jun2026','JUNE 2026',col=LIME)
    counter('a_trillion',2e9,1.1e12)
    loss('a_minus25')
    timeline('a_timeline')
    rockets('a_rockets')
    stamp('a_nasa','$1.6 BILLION','NASA contract · December 2008')
    stamp('a_22m','$22M','Musk’s cut of the Zip2 sale',3)
    stamp('a_180m','$180M','Musk’s cut of the PayPal sale',3)
    stamp('a_10pct','10%','his own odds for SpaceX',3,CORAL)
    merger('a_merger')
    lesson('a_l1',1,'SURVIVORSHIP','We only hear from the ones who made it')
    lesson('a_l2',2,'PAPER WEALTH','Shares rise fast. They fall fast too.')
    lesson('a_l3',3,'CONCENTRATION','All in on one bet cuts both ways')
    lesson('a_l4',4,'THE NEXT BET','Watch what he risks next, not what he says')
