import json,subprocess,os,re,html
SP='/tmp/claude-0/s/185874534562/scratchpad/'
U='/home/user/vibloid/content/video-03/clips-raw/'
import glob
def src(k):
    if k.startswith('a_'):return SP+'v3/'+k+'.mp4'
    if k.startswith('n'):return glob.glob('/root/.claude/uploads/b4d601fa-05e1-5403-92b3-5fc9c149de56/*_20261209_'+k[1:]+'_YouTube.mp4')[0]
    if k.startswith('c'):return glob.glob(U+k+'_*.mp4')[0]
    return SP+'drive3/d_'+k+'.mp4'
CR={'c01':'Spacevidcast','c02':'Spacevidcast','c03':'Spacevidcast','c04':'YouTube (channel TBC)','c05':'YouTube (channel TBC)','c06':'60 Minutes / CBS News','c07':'YouTube: "SpaceX Falcon 1 first successful launch"','c08':'YouTube (channel TBC)','c09':'Yahoo Finance',
'203905':'NBC News NOW','204651':'Associated Press','204754':'CNN (1999)','205052':'60 Minutes Overtime / CBS News','205151':'CNBC (2008)','205404':"Jay Leno's Garage",'205545':'YouTube (channel TBC)','205654':'YouTube (channel TBC)','205823':'SpaceX','205923':'Reuters','210246':'CNBC','210411':'ABC News','210559':'YouTube (channel TBC)','210711':'Ellie in Space','n133617':'SpaceX','n133946':'M3 Motivation','n134111':'SpaceX','n134133':'NBC News NOW'}
SEC=[
[('a_dec2008',0,3),('n133617',6,6),('205545',41,4),('205151',15,5),('a_jun2026',0,3),('a_trillion',0,5),('n134133',1,6),('a_minus25',0,4),('210411',35,5)],
[('n133946',2,9),('a_route',0,7),('a_timeline',0,9),('204754',0,8),('a_22m',0,3),('204754',6,8),('204754',12,7),('204651',22,8),('a_180m',0,3),('204651',15,8),('205052',8,8),('204754',0,9),('204754',18,6)],
[('205052',15,8),('a_10pct',0,3),('n133617',2,10),('a_rockets',0,8),('n133617',5,10),('205404',12,10),('205151',0,10),('205151',20,9),('c04',6,8),('205052',21,9)],
[('c07',0,14),('205545',13,10),('205545',27,8),('a_nasa',0,4),('205404',30,10),('205654',30,12)],
[('205654',0,10),('n134111',2,14),('205823',10,8),('210246',0,8),('205052',10,8),('205404',40,8),('204651',0,8),('205823',30,8)],
[('a_twitter',0,10),('205923',18,10),('c09',3,14),('c09',15,10),('c08',0,6),('210246',10,8),('a_merger',0,7),('203905',30,8)],
[('210411',37,8),('a_minus25',0,4),('210246',22,8),('c09',20,6),('205151',25,5),('210411',42,5),('203905',45,8),('n133946',5,8),('a_chartdown',0,4),('a_trillion',0,4)],
[('210559',12,10),('210711',20,10),('205823',20,10),('210711',35,9)],
[('a_l1',0,5),('c07',2,8),('a_l2',0,5),('a_paper',0,8),('a_l3',0,5),('n134111',4,8),('a_l4',0,5),('210559',20,10),('a_nextbet',0,12)],
[('203905',20,6),('c07',9,7),('n134111',8,7)]]
os.makedirs('seg',exist_ok=True)
crops={}
def crop(k):
    if k in crops:return crops[k]
    o=subprocess.run(['ffmpeg','-ss','5','-i',src(k),'-t','6','-vf','cropdetect=24:2:0','-f','null','-'],capture_output=True,text=True).stderr
    m=re.findall(r'crop=(\d+:\d+:\d+:\d+)',o);crops[k]=m[-1] if m else None;return crops[k]
lst=[];n=0;T=0;secstart=[]
for si,sec in enumerate(SEC):
    secstart.append(T)
    for k,ss,d in sec:
        out=f'seg/s{n:03d}.mp4';n+=1;T+=d;lst.append(out)
        if os.path.exists(out):continue
        if k.startswith('a_'):
            vf='fps=30,format=yuv420p'
        else:
            c=crop(k);cf=f'crop={c},' if c else ''
            cred=CR[k].replace("'","’").replace(':','\\:')
            vf=(f'{cf}split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30,eq=brightness=-0.15[bg];'
                f'[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,'
                f"drawbox=x=40:y=40:w=iw*0:h=0,drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:text='Source\\: {cred}':x=40:y=40:fontsize=28:fontcolor=white@0.9:box=1:boxcolor=black@0.45:boxborderw=10,fps=30,format=yuv420p")
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',src(k),'-t',str(d),'-filter_complex' if not k.startswith('a_') else '-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf','20','-r','30',out],check=True)
open('list.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
secstart.append(T)
# guide captions: script lines spread by word count over each section
S=json.load(open('S.json'))
def ts(t):return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
ev=[]
for i,s in enumerate(S):
    a,b=secstart[i],secstart[i+1]
    lines=[html.unescape(re.sub('<[^>]+>','',l)).strip() for l in s[2]]
    lines=[l for l in lines if l and l!='⏸']
    w=[len(l.split())+2 for l in lines];tot=sum(w);t=a
    for l,x in zip(lines,w):
        d=(b-a)*x/tot;ev.append(f'Dialogue: 0,{ts(t)},{ts(t+d-0.05)},D,,0,0,0,,{l}');t+=d
open('cap.ass','w').write('''[Script Info]
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: D,Inter Black,58,&H00FFFFFF,&H00000000,&H80000000,1,1,4,0,2,120,120,70
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(ev)+'\n')
print('total',T,secstart)
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-stream_loop','-1','-i',SP+'music.wav','-filter_complex',f'[0:v]ass=cap.ass[v];[1:a]volume=0.35,afade=t=out:st={T-4}:d=4[a]','-map','[v]','-map','[a]','-t',str(T),'-c:v','libx264','-preset','medium','-crf','21','-c:a','aac','-b:a','160k','-movflags','+faststart',SP+'video-03-final-v2.mp4'],check=True)
