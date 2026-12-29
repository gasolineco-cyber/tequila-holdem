import mido,random,subprocess,numpy as np,wave,sys
BPM=132;TPB=480;E=TPB//2;BARS=24;N=BARS*8;LOOP=N*30/BPM;SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'
Am=(45,[57,60,64]);E7=(40,[56,59,62,64]);Dm=(38,[57,62,65]);F=(41,[57,60,65]);G=(43,[59,62,67]);C=(48,[60,64,67])
bars=[Am,Am,E7,E7,E7,E7,Am,Am, Dm,Dm,Am,Am,F,F,E7,E7, F,G,C,Am,F,E7,Am,E7]
random.seed(5)
class St:
    def __init__(s): s.ev=[];s.ch={};s.setup=[]
    def inst(s,name,prog,vol,pan,rev=50):
        c=9 if prog is None else [i for i in range(16) if i!=9][len([1 for x in s.ch if x!='dr'])];s.ch[name]=c
        if prog is not None:s.setup.append(mido.Message('program_change',channel=c,program=prog))
        for cc,v in((7,vol),(10,pan),(91,rev)):s.setup.append(mido.Message('control_change',channel=c,control=cc,value=v))
    def n(s,name,p,l,m,v,j=5):
        t=p*E+random.randint(-j,j);v=max(1,min(127,int(v+random.randint(-6,6))));s.ev.append((t,1,s.ch[name],m,v));s.ev.append((t+max(20,l*E),0,s.ch[name],m,0))
    def render(s,out):
        ev=[]
        for k in range(4):ev+=[(t+k*N*E+TPB,o,c,m,v) for t,o,c,m,v in s.ev]
        ev.sort(key=lambda e:(e[0],e[1]));mf=mido.MidiFile(ticks_per_beat=TPB);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
        tr.extend(s.setup);last=0
        for t,o,c,m,v in ev:
            t=max(0,int(t));tr.append(mido.Message('note_on' if o else 'note_off',channel=c,note=m,velocity=v,time=t-last));last=t
        mf.save(out+'.mid');subprocess.run(['fluidsynth','-ni','-g','0.5','-r','44100','-R','1','-C','1','-o','synth.polyphony=512','-F',out+'.raw.wav',SF,out+'.mid'],check=True,capture_output=True)
def under(m,p):
    ch=[x%12 for x in bars[(p%N)//8][1]];m-=3
    while m%12 not in ch:m-=1
    return m
sec=lambda b:b//8
# ---- 0: 伴奏(いつも鳴る)
a=St();a.inst('bass',33,112,64,20);a.inst('gt',24,104,30,45);a.inst('gt2',25,84,100,45);a.inst('pno',0,96,82,40);a.inst('str',48,70,64,70);a.inst('dr',None,112,64,30)
for b,(r,ch) in enumerate(bars):
    p=b*8;nx=bars[(b+1)%BARS][0];lo=r if r<44 else r-12
    for i,m,l,v in((0,lo,1.4,112),(3,lo+7,.9,96),(4,lo+12,.9,104),(6,lo+7,.9,100),(7,(nx if nx<44 else nx-12)+(1 if b%2 else -1),.8,92)):a.n('bass',p+i,l,m,v,3)
    for i,v,l in((0,62,.4),(1,50,.3),(2,104,.55),(3,70,.4),(3.5,52,.3),(4,60,.4),(5,52,.3),(6,106,.55),(7,74,.4),(7.5,56,.3)):
        up=i%1 or i%2
        for k,m in enumerate(sorted(ch,reverse=bool(up))):
            a.n('gt',p+i+k*.045,l,m,v,2);a.n('gt2',p+i+k*.045+.02,l,m+12,v-14,2)
    t=ch+[ch[0]+12]
    for i,ms,v in((0,[t[0],t[0]+12],92),(1,t[1:3],74),(1.5,t[1:3],60),(2.5,[t[0],t[0]+12],90),(3.5,t[1:3],84),(4.5,[t[2],t[2]+12],88),(5.5,t[1:3],78),(6.5,[t[0],t[0]+12],96),(7.5,t[1:3],84)):
        for m in ms:a.n('pno',p+i,.45,m+12,v,3)
    for m in ch:a.n('str',p,7.9,m+12,58 if sec(b)<2 else 78,2)
    D=lambda i,m,v:a.n('dr',p+i,.3,m,v,3)
    for i in(0,2,4,6):D(i,36,104 if i in(0,4) else 88)
    for i in(2,6):D(i,38,72)
    for i in range(16):D(i/2,70,[92,50,70,54][i%4])
    for i,m,v in((0,74,82),(2,73,74),(3,73,70),(4,74,82),(6,73,74),(7,73,70)):D(i,m,v)
    for i,m,v in((1,62,84),(3,64,96),(3.5,64,86),(5,62,84),(6,63,92),(7,63,104),(7.5,63,88)):D(i,m,v)
    for i in(1,3,5,7):D(i,46 if i==7 else 42,64)
# ---- 1: 旋律
A=[[2,1,76],[3,1,81],[4,2,84],[6,1,83],[7,1,81],[8,3,81],[12,3,76],[18,1,76],[19,1,80],[20,2,83],[22,1,81],[23,1,80],[24,5,76],[34,1,86],[35,1,86],[36,2,84],[38,1,83],[39,1,81],[40,3,83],[44,2,80],[46,2,83],[48,6,81]]
Cc=[[128,3,84],[131,1,81],[132,2,84],[134,2,89],[136,3,86],[139,1,83],[140,2,86],[142,2,91],[144,3,88],[147,1,86],[148,2,84],[150,1,86],[151,1,88],[152,2,84],[154,4,81],[160,2,81],[162,2,84],[164,2,89],[166,2,88],[168,2,86],[170,2,83],[172,2,80],[174,2,83],[176,2,81],[178,1,84],[179,1,88],[180,4,93]]
m=St();m.inst('t1',56,116,48,60);m.inst('t2',56,104,84,60);m.inst('tb',57,108,64,55);m.inst('vl',48,100,40,75);m.inst('vh',48,92,96,75);m.inst('mar',12,112,92,50);m.inst('acc',21,84,30,55);m.inst('br',61,96,64,55)
for p,l,x in A:
    u=under(x,p);m.n('t1',p,l*.93,x,112);m.n('t2',p,l*.93,u,102);m.n('tb',p,l*.93,under(u,p)-(0 if under(u,p)<72 else 12),96);m.n('acc',p,l*.95,x-12,84)
for p,m0,l in((56,81,1),(57,84,1),(58,88,1),(59,84,1),(60,83,1),(61,80,1),(62,76,1)):m.n('mar',p,l,m0,110);m.n('mar',p,l,m0-12,92)
for n,q in enumerate([[74,77,81,77,86,81,77,81],[74,77,81,86,84,81,77,74],[76,81,84,81,88,84,81,84],[76,81,84,88,86,84,83,81],[77,81,84,81,89,84,81,84],[77,81,84,89,88,86,84,81]]):
    for i,x in enumerate(q):m.n('mar',64+n*8+i,.8,x,108 if i%2==0 else 88);m.n('acc',64+n*8+i,.7,x-12,78)
    ch=bars[8+n][1]                                     # トロンボーンとトランペットの合いの手
    for i,l in((3,.5),(4,1.2)) if n%2==0 else ((1,.5),(2,.5),(3.5,.5),(4.5,1.6)):
        for x in ch:m.n('tb',64+n*8+i,l,x-0,104)
        m.n('t1',64+n*8+i,l,ch[-1]+12,106);m.n('t2',64+n*8+i,l,ch[1]+12,98)
for k,x in enumerate([76,77,80,83,84,86,88,89]):         # 山を登る
    m.n('t1',112+k,.85,x-5 if k<2 else x-3,96+k*3);m.n('vl',112+k,.95,x-12,92+k*4)
for k in range(8):
    x=[76,76,80,80,83,83,86,88][k]
    for y in(x,under(x,120),x-12):m.n('t1' if y==x else 't2' if y==under(x,120) else 'tb',120+k,.6,y,104+k*3)
for p,l,x in Cc:                                         # サビ: 金管は1オクターブ下で太く、弦が上で歌う
    y=x-12 if x-12>=69 else x;u=under(y,p);w=under(u,p)
    m.n('t1',p,l*.95,y,120);m.n('t2',p,l*.95,u,112);m.n('tb',p,l*.95,w,110);m.n('br',p,l*.95,y,96);m.n('br',p,l*.95,u,90)
    m.n('vl',p,l,x,108);m.n('vh',p,l,x-12,104);m.n('acc',p,l,y,80)
for i,l in((0,.5),(1.5,.5),(3,1)):
    for x,c in((76,'t1'),(71,'t2'),(68,'t2'),(64,'tb'),(56,'tb')):m.n(c,184+i,l,x,118)
for k,x in enumerate([64,68,71,74]):m.n('t1',188+k,.8,x+12,108+k*4);m.n('t2',188+k,.8,x+8 if k else 68,100+k*4)
# ---- 2: あおり(賭けが大きくなるほど前に出る)
h=St();h.inst('br',61,118,64,45);h.inst('tb',57,112,40,45);h.inst('st',48,96,90,60);h.inst('syn',38,96,64,10);h.inst('tim',47,118,64,60);h.inst('dr',None,124,64,25)
for b,(r,ch) in enumerate(bars):
    p=b*8;lo=r if r<44 else r-12
    D=lambda i,x,v:h.n('dr',p+i,.3,x,v,2)
    for i in(0,2,4,6):D(i,36,122);D(i,56,104);D(i+1,56,76)
    for i in(2,6):D(i,39,116);D(i,38,108);D(i,54,100)
    for i in range(16):D(i/2,54,[90,46,66,50][i%4]);D(i/2,42,[80,48,70,48][i%4])
    for i,x in((1.5,65),(3,65),(3.5,66),(5.5,65),(7,66),(7.5,66)):D(i,x,96)
    if b%8==0:D(0,49,120);D(0,57,100)
    if b%4==3:
        for i in range(8):D(4+i/2,[38,38,50,50,48,48,45,41][i],86+i*5)
    if b in(14,15):
        for i in range(16):D(i/2,38,50+(b-14)*30+i*2)
    for i in range(16):h.n('syn',p+i/2,.42,lo+(12 if i%4==2 else 0),108 if i%4==0 else 84,2)
    for i in range(16):
        x=ch[i%len(ch)]+24 if i%2==0 else ch[(i+1)%len(ch)]+12;h.n('st',p+i/2,.5,x,84 if i%4 else 100,2)
    for i,l in((0,.5),(1.5,.5),(3,.5),(6,.5),(7,.5)) if b%2==0 else ((0,.5),(1.5,.5),(3,1),(5,.5),(6,1.4)):
        for x in ch:h.n('br',p+i,l,x+12,112,2);h.n('br',p+i,l,x,104,2)
        h.n('tb',p+i,l,lo+12,110,2)
    h.n('tim',p,1,lo+(12 if lo<40 else 0),116);h.n('tim',p+3,1,lo+(12 if lo<40 else 0),96);
for k in range(16):h.n('tim',120+k/2,.5,40,60+k*4)
def load(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768;return x
info=[]
for i,(s,fx) in enumerate(((a,'highpass=f=45,equalizer=f=110:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2'),(m,'highpass=f=120,equalizer=f=2600:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=2'),(h,'highpass=f=45,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2'))):
    s.render(f's{i}');pre=TPB/(2*E)*60/BPM
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f's{i}.raw.wav','-af',fx,f's{i}.fx.wav'],check=True)
    x=load(f's{i}.fx.wav');K=round(LOOP*44100);st=int((pre+LOOP)*44100);F=3500;y=x[st:st+K].copy();w=np.sin(np.linspace(0,np.pi/2,F))[:,None];y[-F:]=y[-F:]*np.cos(np.linspace(0,np.pi/2,F))[:,None]+x[st-F:st]*w;M=8820*2;y=np.concatenate([y[-M:],y,y[:M]]);target=[.115,.115,.105][i];y=y*target/np.sqrt(np.mean(y**2));info.append(y)
pk=max(np.abs(info[0]+info[1]+info[2]).max(),1e-9);print('合計の最大',round(pk,2))
for i,y in enumerate(info):
    y=np.tanh(y*1.15)/1.15;w=wave.open(f'bgm{i}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'bgm{i}.wav','-ar','44100','-b:a','96k',f'bgm{i}.mp3'],check=True)
    e=[round(float(np.sqrt(np.mean(z**2))),3) for z in np.array_split(y,24)];side=np.sqrt(np.mean((y[:,0]-y[:,1])**2))/np.sqrt(np.mean(y**2))
    k=round(LOOP*44100);d=float(np.sqrt(np.mean((y[:4000]-y[k:k+4000])**2))/np.sqrt(np.mean(y[:4000]**2)));print(i,'秒',round(len(y)/44100,2),'小節別RMS',e,'広がり',round(float(side),2),'周回の差',round(d,2),'最大',round(float(abs(y).max()),2))
print('LOOP',LOOP)
