from pathlib import Path
import mido, csv, xml.etree.ElementTree as ET
D=Path(__file__).parent/'交付'
rows=list(csv.DictReader((D/'逐音表.csv').open(encoding='utf-8-sig')))
m=mido.MidiFile(D/'主旋律.mid')
assert abs(m.length-138*240/178)<.001
t=k=0
for msg in m:
    t+=msg.time
    if msg.type in ('note_on','note_off'):
        r=rows[k]
        assert int(r['MIDI'])==msg.note
        a=float(r['起始秒'])
        if msg.type=='note_off':
            a+=float(r['时长秒'])
            k+=1
        assert abs(t-a)<.0004
assert k==len(rows)
bars=ET.parse(D/'主旋律.musicxml').findall('.//measure')
assert len(bars)==138
seen=[]
for i,b in enumerate(bars):
    tick=0
    for note in b.findall('note'):
        p=note.find('pitch')
        if p is not None and note.find("tie[@type='stop']") is None:
            n=12*(1+int(p.findtext('octave')))+'C D EF G A B'.index(p.findtext('step'))+int(p.findtext('alter','0'))
            seen.append((i*96+tick,n))
        tick+=int(note.findtext('duration'))
    assert tick==96
assert seen==[(int(r['起点96分格']),int(r['MIDI'])) for r in rows]
assert sum(len(b.findall('.//tuplet[@type="start"]')) for b in bars)==28
assert sum(len(b.findall('.//time-modification')) for b in bars)==84

from zipfile import ZipFile
from collections import Counter
report=list(csv.DictReader((D/'三版71处复核.csv').open(encoding='utf-8-sig')))
prior=list(csv.DictReader((D.parent/'三版/逐音表.csv').open(encoding='utf-8-sig')))
assert len(report)==71
assert [(r['小节'],round(float(r['拍位']),5),r['三版']) for r in report]==[(r['小节'],round(float(r['拍位']),5),r['音名']) for r in prior if r['标记']=='待复核']
allrows=list(csv.DictReader((D/'六声部逐音表.csv').open(encoding='utf-8-sig')))
m=mido.MidiFile(D/'六声部合奏.mid')
assert len(m.tracks)==6
counts=[]
for k,tr in enumerate(m.tracks):
    time=0;live={};events=[]
    for msg in tr:
        time+=msg.time
        if msg.type=='note_on':
            assert msg.note not in live
            live[msg.note]=(time,msg.velocity)
        elif msg.type=='note_off':
            start,velocity=live.pop(msg.note)
            events.append((start,time,msg.note,velocity))
    assert not live and time==138*3840
    expected=[tuple(int(r[key]) for key in ['起始tick','终止tick','MIDI','力度']) for r in allrows if r['声部']==['主旋律','副旋律','钢琴和弦','弦乐','贝斯','鼓组'][k]]
    assert sorted(events)==sorted(expected)
    counts.append(len(events))
with ZipFile(D/'六声部总谱.mxl') as z:
    pp=ET.fromstring(z.read('score.musicxml')).findall('part')
    assert len(pp)==6
    for k,p in enumerate(pp):
        bars=p.findall('measure');assert len(bars)==138
        assert all(sum(int(n.findtext('duration')) for n in b.findall('note') if n.find('chord') is None)==(96 if k==0 else 32) for b in bars)
        attacks=sum(n.find('rest') is None and n.find("tie[@type='stop']") is None for n in p.iter('note'))
        print(k,counts[k],attacks)
        assert counts[k]==attacks
print('MIDI and CSV:',sum(counts),'review:',len(report))
