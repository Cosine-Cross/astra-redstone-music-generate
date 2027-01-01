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
report=list(csv.DictReader((D/'二版106处复核.csv').open(encoding='utf-8-sig')))
prior=list(csv.DictReader((D.parent/'二版/逐音表.csv').open(encoding='utf-8-sig')))
assert len(report)==106
assert [(r['小节'],r['拍位'],r['二版']) for r in report]==[(r['小节'],r['拍位'],r['音名']) for r in prior if r['标记']=='待复核']
print('MIDI / MusicXML / CSV',len(rows),len(bars),round(m.length,4))
