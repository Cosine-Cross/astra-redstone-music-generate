import csv, json, mido, subprocess, os
import xml.etree.ElementTree as ET
from evidence import *
from review import apply
def encode(x,label):
    x=x*(.935/max(abs(x).max(),.001))
    subprocess.run([os.environ['FFMPEG'],'-v','error','-y','-f','f32le','-ac',str(1 if x.ndim==1 else x.shape[1]),'-ar',str(fs),'-i','-','-b:a','224k',str(D/(label+'.mp3'))],input=x.astype('<f').tobytes(),check=True)
def sub(el,key,val=None,**attrs):
    a=ET.SubElement(el,key,attrs)
    if val is not None:a.text=str(val)
    return a
def write_xml(ns):
    root=ET.Element('score-partwise',version='4.0')
    sub(sub(root,'work'),'work-title','sense of wonder · 主旋律校对稿')
    sub(sub(sub(root,'part-list'),'score-part',id='P1'),'part-name','Melody')
    part=sub(root,'part',id='P1')
    ix=np.full(4416,-1)
    for k,(i,j,*_) in enumerate(ns):ix[i:j]=k
    types={32:'whole',16:'half',8:'quarter',4:'eighth',2:'16th',1:'32nd'}
    for b in range(138):
        m=sub(part,'measure',number=str(b+1))
        if not b:
            attr=sub(m,'attributes')
            sub(attr,'divisions',8)
            time=sub(attr,'time');sub(time,'beats',4);sub(time,'beat-type',4)
            clef=sub(attr,'clef');sub(clef,'sign','G');sub(clef,'line',2)
            dr=sub(m,'direction');mm=sub(sub(dr,'direction-type'),'metronome')
            sub(mm,'beat-unit','quarter');sub(mm,'per-minute',178);sub(dr,'sound',tempo='178')
        i=b*32
        while i<(b+1)*32:
            k=ix[i]
            length=next(l for l in types if i%l==0 and np.all(ix[i:i+l]==k))
            a=sub(m,'note')
            ties=[]
            if k<0:sub(a,'rest')
            else:
                start,end,p=ns[k][:3]
                label='C Db D Eb E F Gb G Ab A Bb B'.split()[p%12]
                pt=sub(a,'pitch');sub(pt,'step',label[0])
                if len(label)>1:sub(pt,'alter',-1)
                sub(pt,'octave',p//12-1)
                if i>start:ties.append('stop')
                if i+length<end:ties.append('start')
            sub(a,'duration',length)
            for typ in ties:sub(a,'tie',type=typ)
            sub(a,'type',types[length])
            if ties:
                el=sub(a,'notations')
                for typ in ties:sub(el,'tied',type=typ)
            i+=length
    ET.ElementTree(root).write(D/'主旋律.musicxml',encoding='utf-8',xml_declaration=True)
def export(ns):
    D.mkdir(exist_ok=True)
    m=mido.MidiFile(ticks_per_beat=960);tr=m.add_track('sense of wonder')
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(178)))
    tr.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
    tr.append(mido.Message('program_change',program=0))
    on=np.mean([np.load(w/f'nn_{s}.npz')['reg_onset'][:18600] for s in ('original','original_3','piano','clean')],0)
    def refine(i,n):
        t=i*step
        center=round(t*100)
        z=on[center-2:center+4,n-21]
        delta=(center-2+z.argmax())*.01-.005-t
        return t+(np.clip(delta,-.016,.016) if max(z)>.45 else 0)
    begins=[refine(i,n) for i,j,n,*_ in ns]+[duration]
    solo=np.zeros(len(au),'f')
    data=[];prev=0
    for k,(i,j,n,margin,alt,att) in enumerate(ns):
        t=begins[k];end=min(j*step,begins[k+1])
        dt=max(.019,end-t-.006)
        vel=round(75+min(22,np.std(au[round(fs*t):round(fs*(t+.06))])*54))
        tick=round(t*178*16);off=round((t+dt)*178*16)
        tr.append(mido.Message('note_on',note=n,velocity=vel,time=tick-prev))
        tr.append(mido.Message('note_off',note=n,velocity=0,time=off-tick))
        prev=off
        start=round(t*fs)
        x=np.arange(min(len(au)-start,round((dt+.21)*fs)))/fs
        ph=2*np.pi*x*hz(n)
        sig=sum(a*np.sin(ph*r)*np.exp(-x*r*1.75) for r,a in enumerate([0,1,.36,.135,.052,.031]))
        sig+=.41*np.sin(ph)
        solo[start:start+len(x)]+=sig*(1-np.exp(-x/.003))*np.exp(-np.maximum(x-dt,0)/.042)*vel/100
        flag='分轨修订' if margin is None else ('待复核' if margin<.17 or j-i==1 or j-i>36 else '自动转写')
        data.append([i//32+1,1+i%32/8,round(t,5),round(dt,5),nm(n),n,flag,nm(alt) if flag=='待复核' else '',i,j])
    tr.append(mido.MetaMessage('end_of_track',time=4416*120-prev))
    m.save(D/'主旋律.mid')
    with (D/'逐音表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow('小节 拍位 起始秒 时长秒 音名 MIDI 标记 备选音 起点32分格 终点32分格'.split());writer.writerows(data)
    write_xml(ns)
    encode(solo,'主旋律独奏')
    ref=au.copy()
    for s in ['drums','bass']:
        ref-=np.memmap(w/(s+'.f32'),'f',mode='r').reshape(-1,2)
    encode(ref,'原声去鼓贝斯')
    encode(np.column_stack([ref.mean(1)*.98,solo*.31]),'左原声右独奏')
    (D/'同步校对.html').write_text((root/'player.html').read_text(encoding='utf8').replace('__EVENTS__',json.dumps(data,ensure_ascii=False)),encoding='utf8')
    from collections import Counter
    print(len(ns),Counter(row[6] for row in data))
if __name__=='__main__':export(apply(json.loads((w/'path.json').read_text()),nm))
