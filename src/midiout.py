from arrange import *
import mido as md
chapters=[
(0,'序 · 逆向渐强'),(1,'月起 · 三连音'),(9,'切分和弦'),(17,'停顿与引入'),(19,'主题 A'),(35,'八度应答'),
(51,'钢琴间奏'),(59,'低音下行'),(67,'渐强与颤音'),(71,'主题 B'),(87,'主题 A 再现'),
(104,'展开'),(121,'第二段钢琴间奏'),(130,'三连音变奏'),(138,'上移半音'),(154,'尾段变奏'),(162,'终段跑句'),(169,'收束与滑奏')]
chmap=dict(zip(PARTS,[0,1,2,3,4,9,9,9,9]))
program=dict(zip(PARTS,[0,0,0,33,89,0,0,0,0]))
level=dict(zip(PARTS,[114,82,74,94,82,106,106,106,106]))
pan=dict(zip(PARTS,[66,77,53,64,64,64,64,64,64]))
SCORE=D/'02 扒谱'
PLAY=D/'01 试听'
SCORE.mkdir(exist_ok=True);PLAY.mkdir(exist_ok=True)
def midi(notes,path,grid=False):
    offset=t0 if grid else 0
    def tick(t):return round((t-offset)*PPQ/spb)
    mid=md.MidiFile(type=1,ticks_per_beat=PPQ,charset='utf-8')
    def track(name,events):
        tr=md.MidiTrack();mid.tracks.append(tr)
        tr.append(md.MetaMessage('track_name',name=name,time=0))
        last=0
        for ti,priority,e in sorted(events,key=lambda z:z[:2]):
            e.time=ti-last;last=ti
            assert e.time>=0
            tr.append(e)
        tr.append(md.MetaMessage('end_of_track',time=max(0,tick(duration)-last)))
    master=[(0,0,md.MetaMessage('set_tempo',tempo=round(spb*1e6))),(0,1,md.MetaMessage('key_signature',key='Am'))]
    if not grid:
        # One partial measure and a full measure before the first downbeat.
        master.append((0,2,md.MetaMessage('time_signature',numerator=13,denominator=16)))
    master.append((0 if grid else 13*PPQ//4,2,md.MetaMessage('time_signature',numerator=4,denominator=4)))
    master.append((tick(bt(138)),2,md.MetaMessage('key_signature',key='Bbm')))
    for b,title in chapters:
        if b==0 and grid:continue
        master.append((tick(bt(b)) if b else 0,3,md.MetaMessage('marker',text='m%03d  %s'%(b,title))))
    track('BlackY / Kaguya    168 BPM',master)
    for part in PARTS:
        es=[e for e in notes if e.part==part and e.t>=offset]
        if not es: continue
        ch=chmap[part]
        events=[]
        if ch!=9:events.append((0,0,md.Message('program_change',channel=ch,program=program[part])))
        if ch!=9 or part=='kick':
            for num,val in [(7,level[part]),(10,pan[part]),(91,30 if part in ['lead','left','right'] else 14)]:
                events.append((0,1,md.Message('control_change',channel=ch,control=num,value=val)))
        if part=='swell':
            for i in range(48):
                events.append((tick(2.57*i/47),1,md.Message('control_change',channel=ch,control=11,value=1+round(126*(i/47)**3))))
        for e in es:
            t1=tick(e.t)
            events.append((t1,4,md.Message('note_on',channel=ch,note=e.p,velocity=e.v)))
            events.append((max(t1+1,tick(e.t+e.d)),3,md.Message('note_off',channel=ch,note=e.p,velocity=0)))
        track(part.title()+' | '+CN[part],events)
    mid.save(path)
    verify_midi(path,notes,offset)
def verify_midi(path,src,off):
    mid=md.MidiFile(path,charset='utf-8');on={};observed=[];tick=0
    for e in md.merge_tracks(mid.tracks):
        tick+=e.time
        if e.type in ('note_on','note_off'):
            k=(e.channel,e.note)
            if e.type=='note_on' and e.velocity:
                assert k not in on,(tick,k)
                on[k]=tick;observed.append((tick,k,e.velocity))
            else:assert on.pop(k)<tick
    assert not on
    gold=[(round((e.t-off)*PPQ/spb),(chmap[e.part],e.p),e.v) for e in src if e.t>=off]
    assert sorted(gold)==sorted(observed)
    print(path.name,len(observed),round(mid.length,6))
if __name__=='__main__':
    a=read_notes()
    midi(a,SCORE/'Kaguya · 原曲同步分轨.mid')
    midi(a,SCORE/'Kaguya · 第一小节起拍.mid',True)
    midi([x for x in a if x.part=='lead'],SCORE/'Kaguya · 仅主旋律.mid')
