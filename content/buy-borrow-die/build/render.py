"""Render Buy, Borrow, Die: VO segments + source clips + kinetic captions. Usage: python3 render.py <workdir>"""
import json, subprocess, sys, os, re
W = sys.argv[1]; U = "/root/.claude/uploads/fe942771-b2e8-57f1-91c9-83df0565d3fe"
def src(p): return [f for f in os.listdir(U) if f.startswith(p)][0]
# (file prefix, start, end) — trimmed to segments with no YouTube UI or burned-in captions
CLIPS = {
 "A": ("9d87961a", 15.6, 20.6),   # NewsNation: Musk, no income tax 2018
 "B": ("9d87961a", 1.1, 5.5),     # NewsNation: The Secret IRS Files
 "C": ("c81447a2", 1.0, 8.5),     # ProPublica: Step one, Buy
 "D": ("67892207", 3.0, 10.0),    # CNBC: Larry Ellison
 "E": ("d18c7e24", 10.5, 15.5),   # Torque News: TSLA chart
 "F": ("59b07251", 1.0, 8.5),     # Forbes: Warren
}
ORDER = ["vo1","A","vo2","B","vo3","C","vo4","D","vo5","E","vo6","F","vo7"]
HL = {"zero":"&H0000D7FF&","$0":"&H0000D7FF&","buy.":"&H0050D020&","borrow.":"&H0050D020&","die.":"&H003030FF&",
      "legal.":"&H0000D7FF&","three":"&H0000D7FF&","weakness.":"&H003030FF&","margin":"&H003030FF&","call.":"&H003030FF&",
      "eleven":"&H0000D7FF&","billion":"&H0000D7FF&","billions.":"&H0000D7FF&","resets.":"&H0000D7FF&","collateral,":"&H0000D7FF&"}
def run(c): subprocess.run(c, check=True)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"

def speech_spans(mp3):
    o=subprocess.run(["ffmpeg","-i",mp3,"-af","silencedetect=n=-35dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
    ss=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)]; se=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
    total=dur(mp3); spans=[]; cur=0.0
    for i,a in enumerate(ss):
        if a>cur+0.05: spans.append((cur,a))
        cur=se[i] if i<len(se) else total
    if cur<total-0.05: spans.append((cur,total))
    return spans
def timed_chunks(text, mp3):
    text=text.replace("[pause]","")
    spans=speech_spans(mp3); speech=sum(b-a for a,b in spans)
    def at(frac):
        t=frac*speech
        for a,b in spans:
            if t<=b-a: return a+t
            t-=b-a
        return spans[-1][1]
    groups=[]; g=[]
    for t in text.split():
        g.append(t)
        if len(g)>=4 or re.search(r"[.?!,;]$",t): groups.append(g); g=[]
    if g: groups.append(g)
    total=sum(len(" ".join(g))+1 for g in groups); pos=0; out=[]
    for g in groups:
        n=len(" ".join(g))+1; out.append((at(pos/total),at(min(1,(pos+n)/total)),g)); pos+=n
    return out
VF = "crop=iw*0.94:ih*0.94,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=30,format=yuv420p"
parts=[]
for i,key in enumerate(ORDER):
    out=f"{W}/part{i:02d}.mp4"
    if key in CLIPS:
        p,a,b=CLIPS[key]
        run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",f"{U}/{src(p)}","-vf",VF+",fade=in:0:6,fade=out:st=%.2f:d=0.2"%(b-a-0.2),
             "-af","loudnorm=I=-16:TP=-1.5,aresample=48000","-ac","2","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k",out])
    else:
        mp3=f"{W}/{key}.mp3"; d=dur(mp3)+0.4; ass=f"{W}/{key}.ass"
        ev=timed_chunks(open(f"{W}/{key}.txt").read(), mp3); lines=[]
        for k,(st,en0,toks) in enumerate(ev):
            en=ev[k+1][0] if k+1<len(ev) else en0+0.4
            txt=" ".join((("{\\c"+HL[t.lower()]+"}"+t+"{\\c&HFFFFFF&}") if t.lower() in HL else t) for t in toks)
            lines.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\fad(80,60)\\t(0,120,\\fscx104\\fscy104)\\t(120,220,\\fscx100\\fscy100)}}{txt.upper()}")
        open(ass,"w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,DejaVu Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,6,3,5,120,120,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(lines)+"\n")
        bg=(f"gradients=s=1920x1080:c0=0x05070d:c1=0x14202e:x0=0:y0=0:x1=1920:y1=1080:speed=0.004:d={d},format=yuv420p,"
            f"drawgrid=w=120:h=120:t=1:c=0x2a3a4a@0.25,vignette=PI/4,ass={ass}")
        run(["ffmpeg","-v","error","-y","-f","lavfi","-i",bg+",fps=30","-i",mp3,"-t",str(d),
             "-af","loudnorm=I=-16:TP=-1.5,aresample=48000,apad","-ac","2","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k",out])
    parts.append(out)
open(f"{W}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{W}/list.txt","-c","copy","-movflags","+faststart",f"{W}/final.mp4"])
print("done", dur(f"{W}/final.mp4"))
