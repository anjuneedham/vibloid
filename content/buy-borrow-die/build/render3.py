"""Animated render: word-synced captions + keyword motion graphics + particles. Usage: python3 render2.py <workdir>
Needs vo1..vo7.mp3/.wav and vo1..vo7.txt in workdir. Reuses clip cuts from render.py."""
import json, subprocess, sys, os, re, random, difflib, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars
W = sys.argv[1]; U = "/root/.claude/uploads/fe942771-b2e8-57f1-91c9-83df0565d3fe"
sys.argv=[sys.argv[0],"/dev/null"]  # keep render.py's argv parsing harmless
CLIPS = {"A":("9d87961a",15.6,20.6),"B":("9d87961a",1.1,5.5),"C":("c81447a2",1.0,8.5),
         "D":("67892207",3.0,10.0),"E":("d18c7e24",10.5,15.5),"F":("59b07251",1.0,8.5)}
ORDER = ["vo1","A","vo2","B","vo3","C","vo4","D","vo5","E","vo6","F","vo7"]
if os.environ.get("ONLY"): ORDER=os.environ["ONLY"].split(",")
GOLD="&H0030C8FF&"; GREEN="&H0060D040&"; RED="&H003838FF&"; WHITE="&H00FFFFFF&"
def run(c): subprocess.run(c, check=True)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def norm(t): return re.sub(r"[^a-z0-9%$]","",t.lower())
_model=None
def words_for(mp3, text):
    """Script tokens with times aligned from Whisper word timings on the real recording."""
    global _model
    cache=mp3+".align.json"
    if os.path.exists(cache): return [(t,tuple(x)) for t,x in json.load(open(cache))]
    from faster_whisper import WhisperModel
    if _model is None: _model=WhisperModel("base.en",device="cpu",compute_type="int8")
    tmp=f"{W}/_16k.wav"; run(["ffmpeg","-v","error","-y","-i",mp3,"-ar","16000","-ac","1",tmp])
    w=wave.open(tmp); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    hw=[x for s in _model.transcribe(a,word_timestamps=True)[0] for x in s.words]
    toks=text.replace("[pause]","").split()
    sm=difflib.SequenceMatcher(None,[norm(t) for t in toks],[norm(x.word) for x in hw],autojunk=False)
    T=[None]*len(toks)
    for i,j,n in sm.get_matching_blocks():
        for k in range(n): T[i+k]=(hw[j+k].start,hw[j+k].end)
    # interpolate unmatched tokens
    known=[i for i,t in enumerate(T) if t]
    for i in range(len(toks)):
        if T[i]: continue
        p=max([k for k in known if k<i],default=None); n=min([k for k in known if k>i],default=None)
        a0=T[p][1] if p is not None else 0.0; b0=T[n][0] if n is not None else dur(mp3)
        lo=p if p is not None else -1; hi=n if n is not None else len(toks)
        step=(b0-a0)/(hi-lo); T[i]=(a0+step*(i-lo), a0+step*(i-lo+1))
    res=list(zip(toks,T)); json.dump(res,open(cache,"w")); return res
def particles(d, n=36, seed=1):
    random.seed(seed); out=[]
    for _ in range(n):
        x=random.randint(0,1920); y=random.randint(0,1080); dx=random.randint(-160,160); dy=random.randint(-220,-60)
        r=random.choice([3,4,5,7]); col=random.choice([GOLD,"&H00E0A060&","&H00FFFFFF&"]); al=random.choice(["&H60&","&H80&","&HA0&"])
        out.append(f"Dialogue: 0,{ts(0)},{ts(d)},Fx,,0,0,0,,{{\\an7\\move({x},{y},{x+dx},{y+dy})\\bord0\\shad0\\blur2\\1c{col}\\1a{al}\\p1}}m 0 0 b {r} 0 {r} {r} 0 {r} b {-r} {r} {-r} 0 0 0{{\\p0}}")
    return out
ICON={
 "chart":"m 0 160 l 60 100 l 110 130 l 200 20 l 200 50 l 112 160 l 60 128 l 18 170",
 "bank":"m 100 0 l 200 50 l 0 50 m 15 60 l 45 60 l 45 150 l 15 150 m 85 60 l 115 60 l 115 150 l 85 150 m 155 60 l 185 60 l 185 150 l 155 150 m 0 160 l 200 160 l 200 180 l 0 180",
 "glass":"m 30 0 l 170 0 l 170 15 l 110 90 l 170 165 l 170 180 l 30 180 l 30 165 l 90 90 l 30 15",
}
def slam(t0,t1,text,col,size=200,y=380):
    return f"Dialogue: 3,{ts(t0)},{ts(t1)},Hero,,0,0,0,,{{\\an5\\pos(960,{y})\\fs{size}\\1c{col}\\fscx260\\fscy260\\alpha&HFF&\\t(0,160,\\fscx100\\fscy100\\alpha&H00&)\\t(160,240,\\frz-3)\\t(240,320,\\frz2)\\t(320,400,\\frz0)\\fad(0,200)}}{text}"
def card(t0,t1,step,word,col,icon):
    return [f"Dialogue: 3,{ts(t0)},{ts(t1)},Fx,,0,0,0,,{{\\an7\\move(560,-260,560,190,0,260)\\bord0\\shad0\\1c&H00202020&\\1a&H30&\\fad(0,200)\\p1}}m 0 0 l 800 0 l 800 380 l 0 380{{\\p0}}",
            f"Dialogue: 4,{ts(t0)},{ts(t1)},Fx,,0,0,0,,{{\\an7\\move(600,-200,600,250,0,260)\\bord0\\shad0\\1c{col}\\fad(0,200)\\fscx110\\fscy110\\p1}}{ICON[icon]}{{\\p0}}",
            f"Dialogue: 4,{ts(t0)},{ts(t1)},Hero,,0,0,0,,{{\\an4\\move(860,-60,860,330,0,260)\\fs70\\1c&H00B0B0B0&\\fad(0,200)}}STEP {step}",
            f"Dialogue: 4,{ts(t0)},{ts(t1)},Hero,,0,0,0,,{{\\an4\\move(860,40,860,440,0,260)\\fs130\\1c{col}\\fad(0,200)}}{word}"]
def flash(t0,t1,text):
    return [f"Dialogue: 3,{ts(t0)},{ts(t1)},Hero,,0,0,0,,{{\\an5\\pos(960,380)\\fs170\\1c{RED}"+"".join(f"\\t({k*300},{k*300+150},\\alpha&H60&)\\t({k*300+150},{k*300+300},\\alpha&H00&)" for k in range(int((t1-t0)/0.3)))+f"}}{text}"]
# keyword triggers per part: (script phrase, kind, args)
TRIG={
 "vo1":[("zero",lambda a,b:chars.scene_hook(a,b))],
 "vo2":[("legal.",lambda a,b:[slam(a,b,"LEGAL",GREEN,220)]),("Buy.",lambda a,b:[slam(a,a+0.6,"BUY",GREEN,180,300)]),
        ("Borrow.",lambda a,b:[slam(a,a+0.6,"BORROW",GOLD,180,380)]),("Die.",lambda a,b:[slam(a,b,"DIE",RED,220,380)]),
        ("ProPublica",lambda a,b:[slam(a,b,"LEAKED IRS FILES",WHITE,120)])],
 "vo3":[("$13.9",lambda a,b:[slam(a,b,"+$13.9B",GREEN,190)]),("$455",lambda a,b:[slam(a,b,"$455M TAX",GOLD,170)]),
        ("3%.",lambda a,b:[slam(a,b,"3%",RED,300)]),("how?",lambda a,b:[slam(a,b,"?",GOLD,300)]),("Buy.",lambda a,b:chars.scene_buy(a,b))],
 "vo4":[("sell",lambda a,b:[slam(a,b,"TAXED ONLY WHEN YOU SELL",WHITE,90)]),("zero.",lambda a,b:[slam(a,b,"$0",GOLD,280)]),
        ("salary",lambda a,b:[slam(a,b,"$0 SALARY",GOLD,170)]),("Borrow.",lambda a,b:chars.scene_borrow(a,b)),
        ("collateral,",lambda a,b:[slam(a,b,"SHARES → COLLATERAL",WHITE,100)]),("aren't",lambda a,b:[slam(a,b,"LOANS ≠ INCOME",GREEN,140)])],
 "vo5":[("Ellison",lambda a,b:[slam(a,b,"ORACLE SHARES PLEDGED",WHITE,100)]),("richer",lambda a,b:[slam(a,b,"RICHER WHILE BORROWING",GREEN,100)]),
        ("Die.",lambda a,b:chars.scene_die(a,b)),("resets.",lambda a,b:[slam(a,b,"TAX CLOCK RESETS",GOLD,130)]),
        ("weakness.",lambda a,b:[slam(a,b,"THE WEAKNESS",RED,150)]),("margin",lambda a,b:chars.scene_margin(a,b)),
        ("Twitter",lambda a,b:chars.scene_poll(a,b))],
 "vo6":[("yes.",lambda a,b:[slam(a,b,"YES",GREEN,240)]),("$11",lambda a,b:[slam(a,b,"$11B TAX BILL",GOLD,170)])],
 "vo7":[("loophole,",lambda a,b:[slam(a,b,"LOOPHOLE?",GOLD,180)]),("One.",lambda a,b:[slam(a,b,"1 · OWN ASSETS",WHITE,120)]),
        ("Two.",lambda a,b:[slam(a,b,"2 · TIME",WHITE,140)]),("Three.",lambda a,b:[slam(a,b,"3 · LEARN TAX RULES",WHITE,110)]),
        ("Four.",lambda a,b:[slam(a,b,"4 · DEBT CUTS BOTH WAYS",WHITE,100)]),("education,",lambda a,b:[slam(a,b,"NOT FINANCIAL ADVICE",GOLD,100)]),
        ("Zero",lambda a,b:[slam(a,b,"$0 · LEGAL",GOLD,200)]),("$25",lambda a,b:[slam(a,b,"−$25B IN ONE DAY",RED,140)])],
}
HL={"zero","legal.","buy.","borrow.","die.","3%.","$0","margin","call.","resets.","weakness.","collateral,","$11","billion","$13.9","$455"}
def build_ass(key, mp3, d):
    tw=words_for(mp3, open(f"{W}/{key}.txt").read())
    fixed=[]; last=0.0
    for tok,(a,b) in tw:
        a=max(a,last); b=max(b,a+0.08); fixed.append((tok,(a,b))); last=b
    tw=fixed
    ev=particles(d, seed=hash(key)%1000)
    # caption groups of up to 4 words, break at punctuation; each word gets its own highlighted event
    groups=[]; g=[]
    for t in tw:
        g.append(t)
        if len(g)>=4 or re.search(r"[.?!,;]$",t[0]): groups.append(g); g=[]
    if g: groups.append(g)
    for gi,g in enumerate(groups):
        gend=groups[gi+1][0][1][0] if gi+1<len(groups) else g[-1][1][1]+0.5
        for wi,(tok,(s,e)) in enumerate(g):
            we=g[wi+1][1][0] if wi+1<len(g) else gend
            parts=[]
            for k,(t2,_) in enumerate(g):
                if k==wi: parts.append(f"{{\\1c{GOLD}\\fscx112\\fscy112}}{t2.upper()}{{\\1c{WHITE}\\fscx100\\fscy100}}")
                elif t2.lower() in HL: parts.append(f"{{\\1c{GOLD}}}{t2.upper()}{{\\1c{WHITE}}}")
                else: parts.append(t2.upper())
            pop="\\fscx90\\fscy90\\t(0,90,\\fscx100\\fscy100)" if wi==0 else ""
            ev.append(f"Dialogue: 2,{ts(s)},{ts(we)},Cap,,0,0,0,,{{\\an5\\pos(900,860){pop}}}"+" ".join(parts))
    ev+=chars.narrator([(s,e,t) for t,(s,e) in tw], d)
    # hero graphics
    hits=[]
    for phrase,fn in TRIG.get(key,[]):
        for i,(tok,(s,e)) in enumerate(tw):
            if norm(tok).startswith(norm(phrase)) and not any(h[2]==i for h in hits): hits.append((s,fn,i)); break
    hits.sort(key=lambda h:h[0])
    busy=-1
    kept=[h for h in hits]
    final=[]
    for s,fn,i in kept:
        scene='chars' in fn.__code__.co_names
        if s<busy: continue
        final.append((s,fn,scene))
        if scene: busy=s+6.5
    for k,(s,fn,scene) in enumerate(final):
        nxt=final[k+1][0]-0.05 if k+1<len(final) else d-0.2
        end=min(s+(6.5 if scene else 3.2), nxt)
        ev+=fn(s-0.05,max(end,s+0.5)-(0 if not scene else 0))
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,DejaVu Sans,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,6,3,5,80,80,0,1
Style: Hero,DejaVu Sans,160,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,3,0,1,8,5,5,40,40,0,1
Style: Fx,DejaVu Sans,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(ev)+"\n"
def src(p): return [f for f in os.listdir(U) if f.startswith(p)][0]
VF="crop=iw*0.94:ih*0.94,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=30,format=yuv420p"
ENC=["-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k","-ar","48000","-ac","2"]
parts=[]
for i,key in enumerate(ORDER):
    out=f"{W}/char{i:02d}.mp4"
    if key in CLIPS:
        p,a,b=CLIPS[key]
        run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",f"{U}/{src(p)}","-vf",VF+",fade=in:0:6,fade=out:st=%.2f:d=0.2"%(b-a-0.2),"-af","loudnorm=I=-16:TP=-1.5"]+ENC+[out])
    else:
        mp3=f"{W}/{key}.mp3"; d=dur(mp3)+0.4; ass=f"{W}/{key}_char.ass"
        open(ass,"w").write(build_ass(key,mp3,d))
        bg=(f"gradients=s=1920x1080:c0=0x05070d:c1=0x16243a:x0=0:y0=0:x1=1920:y1=1080:speed=0.006:d={d},format=yuv420p,"
            f"drawgrid=w=120:h=120:t=1:c=0x2a3a4a@0.22,vignette=PI/4,ass={ass},fps=30")
        run(["ffmpeg","-v","error","-y","-f","lavfi","-i",bg,"-i",mp3,"-t",str(d),"-af","loudnorm=I=-16:TP=-1.5,apad"]+ENC+[out])
    parts.append(out)
open(f"{W}/char_list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{W}/char_list.txt","-c","copy","-movflags","+faststart",f"{W}/final_characters.mp4"])
print("done", dur(f"{W}/final_characters.mp4"))
