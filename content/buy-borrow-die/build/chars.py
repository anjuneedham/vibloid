"""Original stick-figure characters drawn with ASS vector paths."""
def _ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ARMS={"down":"m 0 -120 l -35 -65 m 0 -120 l 35 -65",
      "pointL":"m 0 -120 l -75 -135 m 0 -120 l 35 -65",
      "pointR":"m 0 -120 l 75 -135 m 0 -120 l -35 -65",
      "shrug":"m 0 -120 l -45 -130 l -60 -165 m 0 -120 l 45 -130 l 60 -165",
      "up":"m 0 -120 l -45 -185 m 0 -120 l 45 -185",
      "hold":"m 0 -120 l 45 -95 m 0 -120 l 50 -105"}
def stick(t0,t1,x,y,s=1.0,arms="down",hat=False,tie=False,bag=False,mouth=False,col="&H00FFFFFF&",move=None,layer=5,extra="",flip=False):
    pos=f"\\move({move[0]},{move[1]},{move[2]},{move[3]},{move[4]},{move[5]})" if move else f"\\pos({x},{y})"
    fx=-100*s if flip else 100*s
    base=f"{{\\an7{pos}\\fscx{fx:.0f}\\fscy{100*s:.0f}\\shad0{extra}"
    ev=[]
    def d(L,path,fill,border,bcol=col,alpha="&H00&"):
        ev.append(f"Dialogue: {L},{_ts(t0)},{_ts(t1)},Fx,,0,0,0,,{base}\\bord{border}\\3c{bcol}\\1c{fill}\\1a{alpha}\\p1}}{path}{{\\p0}}")
    body="m 0 -140 l 0 -60 m 0 -60 l -32 0 m 0 -60 l 32 0 "+ARMS[arms]
    d(layer,body,"&H00000000&",6,alpha="&HFF&")
    d(layer+1,"m 0 -200 b 17 -200 30 -187 30 -170 b 30 -153 17 -140 0 -140 b -17 -140 -30 -153 -30 -170 b -30 -187 -17 -200 0 -200","&H00262626&",5)
    d(layer+2,"m -12 -176 l -8 -176 l -8 -172 l -12 -172 m 8 -176 l 12 -176 l 12 -172 l 8 -172","&H00FFFFFF&",0)
    d(layer+2,("m -9 -160 b -9 -152 9 -152 9 -160" if mouth else "m -8 -157 l 8 -157 l 8 -155 l -8 -155"),"&H00FFFFFF&",1)
    if hat: d(layer+3,"m -40 -198 l 40 -198 l 40 -192 l -40 -192 m -24 -198 l -24 -250 l 24 -250 l 24 -198","&H00101010&",3)
    if tie: d(layer+3,"m 0 -138 l -7 -122 l 0 -98 l 7 -122","&H003838FF&",0)
    if bag:
        hx=75 if arms in ("pointR","hold") else 35
        d(layer+3,f"m {hx} -100 b {hx+28} -100 {hx+34} -70 {hx+34} -60 b {hx+34} -40 {hx-34} -40 {hx-34} -60 b {hx-34} -70 {hx-28} -100 {hx} -100","&H0030C8FF&",3,bcol="&H00106090&")
    return ev
def label(t0,t1,x,y,text,size=48,col="&H00FFFFFF&",layer=8,extra=""):
    return [f"Dialogue: {layer},{_ts(t0)},{_ts(t1)},Hero,,0,0,0,,{{\\an5\\pos({x},{y})\\fs{size}\\1c{col}\\bord4{extra}}}{text}"]
def rect(t0,t1,x,y,w,h,fill,layer=4,extra="",border=0,bcol="&H00FFFFFF&"):
    return [f"Dialogue: {layer},{_ts(t0)},{_ts(t1)},Fx,,0,0,0,,{{\\an7\\pos({x},{y})\\bord{border}\\3c{bcol}\\shad0\\1c{fill}{extra}\\p1}}m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\\p0}}"]
# ---- scenes (stage area y 120..680) ----
GOLD="&H0030C8FF&"; GREEN="&H0060D040&"; RED="&H003838FF&"
def scene_buy(a,b):
    ev=stick(a,b,0,0,1.6,"pointR",hat=True,bag=True,move=(560,-100,640,640,0,350))
    # rising chart drawn progressively via clip
    ev.append(f"Dialogue: 6,{_ts(a)},{_ts(b)},Fx,,0,0,0,,{{\\an7\\pos(900,250)\\bord8\\3c{GREEN}\\1a&HFF&\\shad0\\clip(900,150,900,700)\\t(300,2200,\\clip(900,150,1500,700))\\p1}}m 0 380 l 120 300 l 220 330 l 360 160 l 460 190 l 580 20{{\\p0}}")
    ev+=label(a+0.4,b,1200,620,"STOCKS · COMPANIES · REAL ESTATE",40,"&H00D0D0D0&",extra="\\fad(300,0)")
    ev+=label(a,b,960,150,"STEP 1: BUY",90,GREEN,extra="\\fad(150,0)")
    return ev
def scene_borrow(a,b):
    ev=stick(a,b,560,640,1.6,"hold",hat=True)
    ev+=stick(a,b,1360,640,1.6,"down",tie=True)
    ev+=rect(a,b,1220,540,300,100,"&H00305070&",border=4)
    ev+=label(a,b,1370,590,"BANK",44)
    # share certificate travels to banker, then cash bag comes back
    ev.append(f"Dialogue: 9,{_ts(a+0.6)},{_ts(a+2.6)},Hero,,0,0,0,,{{\\an5\\move(680,480,1260,480,0,1600)\\fs46\\1c&H00303030&\\3c&H00FFFFFF&\\bord18}}SHARES")
    ev.append(f"Dialogue: 9,{_ts(a+2.6)},{_ts(b)},Hero,,0,0,0,,{{\\an5\\move(1260,500,700,500,0,1400)\\fs90\\1c{GOLD}\\bord5}}$$$")
    ev+=label(a,b,960,150,"STEP 2: BORROW",90,GOLD,extra="\\fad(150,0)")
    return ev
def scene_die(a,b):
    ev=rect(a,b,560,380,220,260,"&H00606060&",border=5,bcol="&H00A0A0A0&")
    ev+=label(a,b,670,460,"R.I.P.",56,"&H00202020&")
    ev+=stick(a,b,0,0,1.0,"down",hat=True,extra="\\frz-20\\alpha&H60&")[0:0]  # placeholder (no ghost)
    ev+=rect(a,b,630,330,80,50,"&H00101010&",layer=6,border=3)  # top hat on stone
    ev+=stick(a+0.4,b,0,0,1.6,"up",bag=False,move=(1700,640,1200,640,0,1200))
    ev.append(f"Dialogue: 9,{_ts(a+1.6)},{_ts(b)},Hero,,0,0,0,,{{\\an5\\pos(1200,330)\\fs110\\1c{GOLD}\\fscx0\\fscy0\\t(0,300,\\fscx100\\fscy100)}}$$$")
    ev+=label(a+1.6,b,1200,420,"HEIRS · TAX CLOCK RESETS",40,"&H00D0D0D0&",extra="\\fad(300,0)")
    ev+=label(a,b,960,150,"STEP 3: DIE",90,RED,extra="\\fad(150,0)")
    return ev
def scene_margin(a,b):
    ev=stick(a,b,960,640,1.7,"up",hat=True,extra="\\t(0,80,\\frz-4)\\t(80,160,\\frz4)\\t(160,240,\\frz-4)\\t(240,320,\\frz4)\\t(320,400,\\frz0)")
    ev.append(f"Dialogue: 9,{_ts(a)},{_ts(b)},Fx,,0,0,0,,{{\\an7\\pos(1150,250)\\bord8\\3c{RED}\\1a&HFF&\\shad0\\p1}}m 0 0 l 90 40 l 150 20 l 230 200 l 300 160 l 380 330{{\\p0}}")
    ev+=label(a,b,960,150,"MARGIN CALL",110,RED,extra="".join(f"\\t({k*300},{k*300+150},\\alpha&H70&)\\t({k*300+150},{k*300+300},\\alpha&H00&)" for k in range(12)))
    return ev
def scene_hook(a,b):
    ev=stick(a,b,960,640,1.7,"shrug",hat=True,bag=True)
    ev+=label(a,b,960,170,"FEDERAL INCOME TAX: $0",80,GOLD,extra="\\fscx0\\fscy0\\t(0,200,\\fscx100\\fscy100)")
    return ev
def scene_poll(a,b):
    ev=stick(a,b,600,640,1.6,"pointR",hat=True)
    ev+=rect(a,b,900,260,600,320,"&H00202020&",border=4)
    ev+=label(a,b,1200,300,"SELL 10% OF TESLA?",44)
    ev+=rect(a+0.3,b,940,360,0,60,GREEN,layer=6,extra="\\t(0,1200,\\fscx100)")  # filled bar via width anim below
    ev.append(f"Dialogue: 6,{_ts(a+0.3)},{_ts(b)},Fx,,0,0,0,,{{\\an7\\pos(940,360)\\bord0\\shad0\\1c{GREEN}\\clip(940,360,940,420)\\t(0,1200,\\clip(940,360,1400,420))\\p1}}m 0 0 l 520 0 l 520 60 l 0 60{{\\p0}}")
    ev.append(f"Dialogue: 6,{_ts(a+0.3)},{_ts(b)},Fx,,0,0,0,,{{\\an7\\pos(940,450)\\bord0\\shad0\\1c{RED}\\clip(940,450,940,510)\\t(0,1200,\\clip(940,450,1260,510))\\p1}}m 0 0 l 520 0 l 520 60 l 0 60{{\\p0}}")
    ev+=label(a+1.5,b,1440,390,"YES",40,"&H00FFFFFF&"); ev+=label(a+1.5,b,1300,480,"NO",40,"&H00FFFFFF&")
    return ev
def narrator(words, d, x=1770, y=1050, s=1.25):
    """words: list of (start,end,tok). Mouth opens on each word, small bounce, shrugs on questions."""
    ev=[]; t=0.0
    for st,en,tok in words:
        if st>t+0.02: ev+=stick(t,st,x,y,s,"pointL")
        pose="shrug" if tok.endswith("?") else "pointL"
        ev+=stick(st,en,x,y-6,s,pose,mouth=True); t=en
    if t<d: ev+=stick(t,d,x,y,s,"pointL")
    return ev
