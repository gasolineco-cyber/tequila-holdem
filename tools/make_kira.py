import mido,subprocess,numpy as np,wave
NOTES=[81,84,86,88,91,93,96,98,100,103,105];R=44100;SL=1.25
def rend(prog,shift,vel,out):
    mf=mido.MidiFile(ticks_per_beat=500);t=mido.MidiTrack();mf.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=500000));t.append(mido.Message('program_change',program=prog));t.append(mido.Message('control_change',control=91,value=45));last=0
    for i,n in enumerate(NOTES):
        s=int((i*SL+.1)*1000);t.append(mido.Message('note_on',note=n+shift,velocity=vel,time=s-last));t.append(mido.Message('note_off',note=n+shift,time=700));last=s+700
    mf.save('k.mid');subprocess.run(['fluidsynth','-ni','-g','0.6','-r',str(R),'-C','0','-F',out,'/usr/share/sounds/sf2/FluidR3_GM.sf2','k.mid'],check=True,capture_output=True)
    w=wave.open(out);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768;N=int(SL*len(NOTES)*R);x=np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N];return x
parts=[(9,0,112,1.0),(8,0,96,.55),(10,0,100,.6),(112,-12,90,.18)]
mix=0
for k,(p,s,v,g) in enumerate(parts):
    x=rend(p,s,v,f'k{k}.wav');
    for i in range(len(NOTES)):                      # 楽器ごとに、音の大きさをそろえて重ねる
        a,b=int(i*SL*R),int((i+1)*SL*R);m=abs(x[a:b]).max()
        if m>1e-4:x[a:b]=x[a:b]/m*g
        else:print('無音',p,NOTES[i])
    mix=mix+x
rng=np.random.default_rng(3)
for i in range(len(NOTES)):                          # コインのチャリン(2回当たる)
    st=int((i*SL+.1)*R)
    for at,v in((0,.30),(.038,.2)):
        n=int(.4*R);t=np.arange(n)/R
        for f,a,d in((4180+i*60,.8,.10),(6350+i*85,1,.13),(8870+i*70,.6,.08),(11200,.35,.05)):
            s=a*v*np.exp(-t/d)*np.sin(2*np.pi*f*t+rng.random()*6);j=st+int(at*R);mix[j:j+n]+=np.stack([s*(.9 if at else 1),s*(1 if at else .85)],1)
for i in range(len(NOTES)):
    a,b=int(i*SL*R),int((i+1)*SL*R);y=mix[a:b];y/=abs(y).max()/.85;n=int(.25*R);y[-n:]*=np.linspace(1,0,n)[:,None]**2
    S=abs(np.fft.rfft(y[:,0]))**2;f=np.fft.rfftfreq(len(y),1/R);e=np.cumsum((y**2).sum(1));e/=e[-1];print(NOTES[i],'一番強い音',int(f[S.argmax()]),'Hz(期待',int(440*2**((NOTES[i]-69)/12)),') 響き',round(float(np.argmax(e>.95)/R-.1),2),'秒')
w=wave.open('kira.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes());w.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','kira.wav','-b:a','128k','kira.mp3'],check=True)
