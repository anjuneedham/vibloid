from anim import *
def route(name,dur=7):
    P=[(1971,'SOUTH AFRICA','born',(1080,840)),(1989,'CANADA','age 17',(520,230)),(1992,'UNITED STATES','university',(620,470))]
    def dr(t):
        im=bg(GREEN);d=ImageDraw.Draw(im);ctext(d,60,'THE MOVE',f(70),WHITE)
        for i,(y,c,s,(x,yy)) in enumerate(P):
            ts=i*1.8
            if t<ts:break
            if i>0:
                px,py=P[i-1][3];p=ease((t-ts)/1.2)
                d.line([px,py,px+(x-px)*p,py+(yy-py)*p],fill=CORAL,width=8)
                if p<1:continue
            d.ellipse([x-22,yy-22,x+22,yy+22],fill=LIME)
            d.text((x+40,yy-50),str(y),font=f(54),fill=WHITE);d.text((x+40,yy+10),c+' · '+s,font=f(36,'Bold'),fill=CREAM)
        return im
    render(name,dur,dr)
def twitter(name,dur=10):
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);p=ease((t-2)/1)
        ctext(d,300,'TWITTER',f(150),tuple(int(a+(b-a)*p) for a,b in zip((29,161,242),(90,90,90))))
        if t>2:d.line([560,390,1360,390],fill=RED,width=18)
        if t>3.2:ctext(d,520,'X',f(260),WHITE)
        if t>4.5:ctext(d,860,'Bought for $44 BILLION · October 2022',f(50,'Bold'),LIME)
        return im
    render(name,dur,dr)
def chart(name,dur,up=0.6,title='TESLA SHARE PRICE',note=''):
    import random;random.seed(3);pts=[]
    v=1
    for i in range(120):
        v*= (1+random.uniform(-0.02,0.045)) if i<120*up else (1+random.uniform(-0.06,0.02));pts.append(v)
    mx=max(pts);mn=min(pts)
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);ctext(d,60,title,f(64),WHITE)
        n=max(2,int(len(pts)*ease(t/(dur*0.8))))
        xy=[(160+i*13,900-(pts[i]-mn)/(mx-mn)*650) for i in range(n)]
        for a,b in zip(xy,xy[1:]):d.line([a,b],fill=(120,230,120) if b[1]<=a[1] else RED,width=7)
        if n==len(pts) and note:ctext(d,960,note,f(56),CORAL)
        return im
    render(name,dur,dr)
def paper(name,dur=8):
    def dr(t):
        im=bg((40,8,8));d=ImageDraw.Draw(im);x=ease((t-1)/4)
        v=1.10-0.025*x
        ctext(d,250,'NET WORTH, ON PAPER',f(56,'Bold'),(255,180,170));ctext(d,350,f'${v:.3f} TRILLION',f(140),WHITE)
        if t>1:ctext(d,580,f'−${25*x:.1f} BILLION',f(110),RED)
        if t>5.5:ctext(d,800,'No cash spent. Just a share price.',f(50,'Bold'),CREAM)
        return im
    render(name,dur,dr)
def nextbet(name,dur=12):
    labs=['FALCON 1','TESLA','STARSHIP','SPACEX IPO','NEXT BET']
    def dr(t):
        im=bg();d=ImageDraw.Draw(im);ctext(d,80,'EVERY BET SO FAR SURVIVED',f(64),WHITE)
        for i,l in enumerate(labs):
            x=230+i*365;ts=i*1.4
            if t<ts:continue
            last=i==4
            d.rounded_rectangle([x-150,330,x+150,650],30,fill=GREEN if not last else (60,20,20),outline=LIME if not last else CORAL,width=5)
            ctext(d,360,l,f(40),WHITE,x)
            mark='✓' if not last else '?'
            if not last or int(t*2)%2==0:ctext(d,440,mark,f(150),(120,230,120) if not last else CORAL,x)
        if t>7.5:ctext(d,780,'Will this be the one that doesn’t?',f(60),CORAL)
        return im
    render(name,dur,dr)
chart('a_chartdown',4,0.55,'TESLA SHARE PRICE · illustrative')
