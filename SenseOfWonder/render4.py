"""Render only the six measured score tracks. No guide mix under the score."""
from arrangement4 import *
from render3 import onset
from edition3 import select
import triple_xml,subprocess
programs=[11,24,0,48,33,0]
channels=[0,1,2,3,4,9]
pan=[0,-.31,.29,.1,0,0]
labels=['Melody','Countermelody','Piano','Strings','Bass','Drums']
def midi(parts):
    render=[]
    for track,events in enumerate(parts):
        stream=[]
        for i,j,n,v in events:
            if not track:
                u,h=onset(i,n);v=round(76+23*h)
            else:u=i*unit
            start=round(u*178*16)
            end=round(j*120/3)
            stream.append([start,end,n,v,i,j])
        stream.sort();after={}
        for row in reversed(stream):
            start,end,n,v,i,j=row
            key=n if track not in (0,1,4) else 0
            row[1]=min(end-4,after.get(key,END*40)-3)
            assert row[1]>start
            after[key]=start
        render.append(stream)
    for only in [False,True]:
        m=mido.MidiFile(ticks_per_beat=960)
        for k,notes in enumerate(render[:1] if only else render):
            tr=m.add_track(labels[k])
            if not k:
                tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(178)))
                tr.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
            ch=channels[k]
            if ch!=9:tr.append(mido.Message('program_change',channel=ch,program=programs[k]))
            for ctrl,value in [(10,round(64+pan[k]*63)),(7,[105,84,84,72,87,85][k])]:
                tr.append(mido.Message('control_change',channel=ch,control=ctrl,value=value))
            last=0
            for tick,v,n in sorted([(a,v,n) for a,b,n,v,*_ in notes]+[(b,0,n) for a,b,n,v,*_ in notes]):
                tr.append(mido.Message('note_on' if v else 'note_off',channel=ch,note=n,velocity=v,time=tick-last))
                last=tick
            tr.append(mido.MetaMessage('end_of_track',time=END*40-last))
        m.save(D/('主旋律.mid' if only else '六声部合奏.mid'))
    return render
def kit(n,v,rng):
    t=np.arange(int(fs*{36:.33,38:.24,42:.085,46:.31,49:.95}[n]))/fs
    noise=rng.normal(0,1,len(t))
    if n==36:
        return np.sin(2*np.pi*(49*t+3.6*(1-np.exp(-t/.019))))*np.exp(-t*15)+.15*noise*np.exp(-t*350)
    if n==38:
        snap=signal.sosfilt(signal.butter(2,[1400,10800],fs=fs,btype='bandpass',output='sos'),noise)
        return (.39*snap+.47*np.sin(2*np.pi*(211*t+1.2*(1-np.exp(-t/.012)))))*np.exp(-t*24)
    hi=signal.sosfilt(signal.butter(3,6100,fs=fs,btype='highpass',output='sos'),noise)
    return hi*{42:.24,46:.26,49:.22}[n]*np.exp(-t*{42:64,46:16,49:5}[n])
def voice(k,n,v,dt,rng,at):
    if k==5:return kit(n,v,rng)
    release=[.050,.073,.090,.104,.032][k]
    t=np.arange(round((dt+release*4)*fs))/fs
    phase=t*2*np.pi*hz(n)
    if k==0:
        # Follow the recorded change from struck to bowed lead. No guide audio mixed in.
        f0=hz(n);ix=round(at*200)
        colour=E[1:,ix:ix+12,n-48,1].mean(1)
        bowed=np.clip((colour[1]+.01)/(colour.sum()+.03),.08,.89)
        bright=np.clip(1-(n-75)/32,.28,1)
        ph=phase+.21*bowed*np.sin(2*np.pi*5.4*t)*(1-np.exp(-t*6))
        s=np.sin(ph)+.14*np.sin(ph*.9983)
        for h in range(2,10):
            if f0*h<15500:
                partial=(.97*bowed/h**1.02+(1-bowed)*.97/h**1.3*np.exp(-h*2.5*t))
                s+=bright*partial*np.sin(ph*h*(1+.00003*h*h))
        s*=(.39+.61*np.exp(-3*t)+.49*bowed*(1-np.exp(-4*t)))*np.clip(1-(n-75)*.015,.65,1.1)
    elif k==1:
        s=(np.sin(phase+.42*np.sin(phase*2)*np.exp(-14*t))+.27*np.sin(2*phase))*np.exp(-2*t)
    elif k==2:
        s=sum(g*np.sin(phase*h*(1+.00009*h*h))*np.exp(-t*(1.2+h*1.7)) for h,g in enumerate([0,1,.47,.24,.08,.064,.029]) if h*hz(n)<18000)
        s+=.18*np.sin(phase*1.0017)*np.exp(-2*t)
    elif k==3:
        s=0
        for a in [-.0027,.0004,.0025]:
            ph=phase*(1+a)+.14*np.sin(32*t+rng.uniform(0,6))+rng.uniform(-.65,.65)
            s+=sum(np.sin(ph*h)*h**-1.2 for h in range(1,8) if h*hz(n)<16000)/3
    else:
        s=np.tanh(1.3*np.sin(phase)+.42*np.sin(phase*2)+.25*np.sin(phase*3)*np.exp(-t*8))
    return s*(1-np.exp(-t/[.0025,.004,.002,.028,.004][k]))*np.exp(-np.maximum(t-dt,0)/release)
def save(x,name):
    subprocess.run([os.environ['FFMPEG'],'-v','error','-y','-f','f32le','-ac','2','-ar',str(fs),'-i','-','-b:a','192k',str(D/(name+'.mp3'))],input=x.astype('<f').tobytes(),check=True)
def sound(parts):
    rng=np.random.default_rng(178)
    output=[]
    for k,notes in enumerate(parts):
        track=np.zeros_like(au,subok=False)
        for a,b,n,v,*_ in notes:
            start=round(a*fs/(178*16))
            x=voice(k,n,v,(b-a)/(178*16),rng,a/(178*16))[:len(track)-start]
            angle=(pan[k]+1+(.2*(n-60)/30 if k==2 else 0))*np.pi/4
            track[start:start+len(x)]+=x[:,None]*np.array([np.cos(angle),np.sin(angle)])*(v/95)**1.25
        if k<4:
            for d,r in [(.037,.08),(.067,.057),(.123,.045),(.176,.025)]:
                lag=int(d*fs);track[lag:]+=r*track[:-lag,::-1]
        rms=np.sqrt((track[:180*fs].reshape(-1,fs//4,2)**2).mean((1,2)))
        track*=[.129,.072,.087,.076,.111,.086][k]/max(.01,np.quantile(rms,.89))
        output.append(track)
    mix=sum(output);gain=.915/max(abs(mix).max(),max(abs(t).max() for t in output))
    for name,x in zip(names,output):save(x*gain,name+'分轨')
    save(mix*gain,'六声部合奏')
    save(output[0]*(.89/abs(output[0]).max()),'主旋律独奏')
    save(au*.77,'原曲参考')
    ref=au-stem('drums')-stem('bass')
    encode(np.column_stack([ref.mean(1)*.75,output[0].mean(1)*1.26]),'左原声右独奏')
    print('gain',gain,'mix rms',np.mean((mix*gain)**2)**.5)
def render():
    parts,review=build()
    _,groups=select()
    triple_xml.write(parts[0],groups)
    timed=midi(parts)
    table('六声部逐音表.csv','声部 小节 拍位 起始秒 时长秒 MIDI 力度 起始tick 终止tick',
        [[names[k],i//96+1,round(i%96/24+1,5),round(a/(178*16),5),round((b-a)/(178*16),5),n,v,a,b] for k,track in enumerate(timed) for a,b,n,v,i,j in track])
    data=[]
    for a,b,n,v,i,j in timed[0]:
        check=[r for r,q in zip(review,q4) if i<=q[0]<j]
        flag='声部待辨' if any(r[-1]=='声部待辨' for r in check) else '复核' if check else '延用'
        data.append([i//96+1,round(i%96/24+1,6),round(a/(178*16),5),round((b-a)/(178*16),5),nm(n),n,flag,'',i,j])
    table('逐音表.csv','小节 拍位 起始秒 时长秒 音名 MIDI 标记 备选音 起点96分格 终点96分格',data)
    (w/'ensemble.json').write_text(json.dumps([timed,review],ensure_ascii=False),encoding='utf8')
    page=(root/'mix4.html').read_text(encoding='utf8').replace('__MUSIC__',(w/'ensemble.json').read_text(encoding='utf8'))
    (D/'同步校对.html').write_text(page,encoding='utf8')
    sound(timed)
if __name__=='__main__':render()
