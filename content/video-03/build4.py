import json,subprocess,os,re
SP='/tmp/claude-0/s/185874534562/scratchpad/'
ns={};exec(open('build3.py').read().split("os.makedirs")[0],ns)
SEC,CR,src=ns['SEC'],ns['CR'],ns['src']
W=[w for s in json.load(open(SP+'vo/vo.json')) for w in s['w']]
DUR=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SP+'vo/vo.m4a'],capture_output=True,text=True).stdout)
CUT=[(0,W[0][0]-0.35),(51.40,52.05),(108.07,108.85),(133.40,133.92),(234.36,234.85),(440.22,445.14),(528.60,549.05),(W[-1][1]+0.6,DUR)]
def cut_at(t):return any(a<=t<b for a,b in CUT)
# compress long silences between words
words=[w for w in W if not cut_at((w[0]+w[1])/2)]
for a,b in zip(words,words[1:]):
    g=b[0]-a[1]
    if g>1.1 and not any(a[1]<x<b[0] for x,_ in CUT): CUT.append((a[1]+0.45,b[0]-0.35))
CUT.sort()
keep=[];t=0
for a,b in CUT:
    if a>t:keep.append((t,a))
    t=max(t,b)
if t<DUR:keep.append((t,DUR))
def mp(x):
    acc=0
    for a,b in keep:
        if x<a:return acc
        if x<=b:return acc+x-a
        acc+=b-a
    return acc
TOT=sum(b-a for a,b in keep)
# clean VO
fc=''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012}:d=0.012[a{i}];' for i,(a,b) in enumerate(keep))
fc+=''.join(f'[a{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1,highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i',SP+'vo/vo.m4a','-filter_complex',fc,'-map','[o]','-ar','48000','-ac','2',SP+'vo/vo-clean.wav'],check=True)
cw=[[mp(a),mp(b),x.strip()] for a,b,x in words]
txt=' '.join(x for _,_,x in cw).lower()
def find(phrase,after):
    ph=phrase.lower().split()
    for i in range(len(cw)):
        if cw[i][0]<after:continue
        if all(i+k<len(cw) and re.sub(r'[^a-z0-9]','',cw[i+k][2].lower())==re.sub(r'[^a-z0-9]','',p) for k,p in enumerate(ph)):return cw[i][0]
    raise Exception(phrase)
anch=['December 2008','Before the rockets','spent that money','September 28th','What came next','in 2022 Musk buys','But remember what','So where does','So whats the','So is Elon']
st=[0];a=0
for p in anch[1:]:
    a=find(p,a+1)-0.15;st.append(a)
st.append(TOT)
print('total',TOT,[round(x,1) for x in st])
json.dump({'starts':st,'total':TOT},open('vo_map.json','w'))
os.makedirs('seg4',exist_ok=True);lst=[];n=0
def sdur(k):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src(k)],capture_output=True,text=True).stdout)
for si,sec in enumerate(SEC):
    L=st[si+1]-st[si];base=sum(d for _,_,d in sec);acc=0;T0=0
    for j,(k,ss,d) in enumerate(sec):
        nd=round((acc+d)*L/base,3)-T0 if j<len(sec)-1 else L-T0
        acc+=d;T0+=nd
        out=f'seg4/s{n:03d}.mp4';n+=1;lst.append(out)
        sd=sdur(k)
        if k.startswith('a_'):
            ss=0;vf=f'fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration={nd}'
        else:
            if ss+nd>sd-0.2:ss=max(0,sd-0.2-nd)
            c=ns['crop'](k) if 'crop' in ns else None
            cred=CR[k].replace("'","’").replace(':','\\:')
            vf=(f'split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30,eq=brightness=-0.15[bg];'
                f'[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,'
                f"drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:text='Source\\: {cred}':x=40:y=40:fontsize=28:fontcolor=white@0.9:box=1:boxcolor=black@0.45:boxborderw=10,fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration={nd}")
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',src(k),'-t',str(nd),'-filter_complex' if not k.startswith('a_') else '-vf',vf,'-t',str(nd),'-an','-c:v','libx264','-preset','veryfast','-crf','20','-r','30',out],check=True)
open('list4.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
FIX={'2096,':'2006,','2097,':'2007,','moscow\'s':'Musk\'s','most':None,'must':'Musk','robotaxes':'robotaxis','xai.':'xAI.','xai':'xAI','anyways.':'anyway.','anyways':'anyway','bank':None}
out=[];prev=''
for a,b,x in cw:
    l=x.lower()
    if l in ('most',) and prev.endswith('.') : x='Musk'
    elif l=='must':x='Musk'
    elif l in FIX and FIX[l]:x=FIX[l]
    out.append([a,b,x]);prev=x
s=' '.join(w[2] for w in out)
for a,b in [('Musk is cut','Musk\'s cut'),('Solar City','SolarCity'),('X AI','xAI'),('bank stop','banks stop'),('trillion dollar dollars','trillion dollars'),('up to the right','up and to the right')]:pass
def ts(t):return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
ev=[];ch=[]
for i,w in enumerate(out):
    ch.append(w);nx=out[i+1][0] if i+1<len(out) else 1e9
    if w[2].endswith(('.','?','!',',')) and len(ch)>=4 or len(ch)>=7 or nx-w[1]>0.5:
        t=' '.join(c[2] for c in ch)
        for a,b in [('Musk is cut',"Musk's cut"),('Solar City','SolarCity'),('X AI','xAI'),('trillion dollar dollars','trillion dollars'),('up to the right','up and to the right'),('Robo, taxes','robotaxis')]:t=t.replace(a,b)
        ev.append(f'Dialogue: 0,{ts(ch[0][0])},{ts(min(ch[-1][1]+0.25,nx))},D,,0,0,0,,{t}');ch=[]
open('cap4.ass','w').write(open('cap.ass').read().split('[Events]')[0]+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+'\n'.join(ev)+'\n')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list4.txt','-i',SP+'vo/vo-clean.wav','-stream_loop','-1','-i',SP+'music.wav',
 '-filter_complex',f'[0:v]ass=cap4.ass[v];[2:a]volume=0.22,aformat=channel_layouts=stereo:sample_rates=48000[m];[1:a]asplit[vo][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[vo][md]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={TOT-2}:d=2[a]',
 '-map','[v]','-map','[a]','-t',str(TOT),'-c:v','libx264','-preset','medium','-crf','21','-c:a','aac','-b:a','192k','-movflags','+faststart',SP+'video-03-final-v3.mp4'],check=True)
print('done')
