"""Compressed MusicXML. The foreground retains tuplets. Round backing parts to 32nds for reading."""
from render4 import *
from export import sub
import xml.etree.ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
def write():
    data=json.loads((w/'ensemble.json').read_text(encoding='utf8'))[0]
    doc=ET.parse(D/'主旋律.musicxml').getroot()
    doc.find('work/work-title').text='sense of wonder · 六声部'
    listing=doc.find('part-list')
    listing.find('score-part/part-name').text=names[0]
    drums={36:('F',4),38:('C',5),42:('G',5),46:('A',5),49:('B',5)}
    lengths={32:'whole',16:'half',8:'quarter',4:'eighth',2:'16th',1:'32nd'}
    for k,track in enumerate(data):
        pid='P'+str(k+1)
        if k:
            sp=sub(listing,'score-part',id=pid);sub(sp,'part-name',names[k])
        else:sp=listing.find('score-part')
        keys=sorted(drums) if k==5 else [0]
        for n in keys:sub(sub(sp,'score-instrument',id=pid+'I'+str(n)),'instrument-name',labels[k]+(str(n) if n else ''))
        for n in keys:
            m=sub(sp,'midi-instrument',id=pid+'I'+str(n))
            sub(m,'midi-channel',channels[k]+1)
            if n:sub(m,'midi-unpitched',n+1)
            else:sub(m,'midi-program',programs[k]+1)
        if not k:continue
        timeline=[{} for _ in range(4416)]
        for index,(_,_,p,v,i,j) in enumerate(track):
            a=round(i/3);b=max(a+1,round(j/3))
            if k==5:b=a+1
            for q in range(a,b):timeline[q][p]=index
        part=sub(doc,'part',id=pid)
        for bar in range(138):
            measure=sub(part,'measure',number=str(bar+1))
            if not bar:
                attr=sub(measure,'attributes');sub(attr,'divisions',8)
                meter=sub(attr,'time');sub(meter,'beats',4);sub(meter,'beat-type',4)
                clef=sub(attr,'clef');sub(clef,'sign',['G','G','G','G','F','percussion'][k]);sub(clef,'line',4 if k==4 else 2)
            i=bar*32
            while i<(bar+1)*32:
                chord=timeline[i]
                l=next(n for n in lengths if not i%n and all(t==chord for t in timeline[i:i+n]))
                if not chord:
                    el=sub(measure,'note');sub(el,'rest');sub(el,'duration',l);sub(el,'type',lengths[l])
                for z,(p,ix) in enumerate(sorted(chord.items())):
                    el=sub(measure,'note')
                    if z:sub(el,'chord')
                    if k==5:
                        pt=sub(el,'unpitched');sub(pt,'display-step',drums[p][0]);sub(pt,'display-octave',drums[p][1])
                    else:
                        pt=sub(el,'pitch');label='C Db D Eb E F Gb G Ab A Bb B'.split()[p%12]
                        sub(pt,'step',label[0])
                        if len(label)>1:sub(pt,'alter',-1)
                        sub(pt,'octave',p//12-1)
                    sub(el,'duration',l)
                    ties=[]
                    if i and timeline[i-1].get(p)==ix:ties.append('stop')
                    if i+l<len(timeline) and timeline[i+l].get(p)==ix:ties.append('start')
                    for mark in ties:sub(el,'tie',type=mark)
                    if k==5:sub(el,'instrument',id=pid+'I'+str(p))
                    sub(el,'type',lengths[l])
                    if k==5 and p>=42:sub(el,'notehead','x')
                    if ties:
                        notations=sub(el,'notations')
                        for mark in ties:sub(notations,'tied',type=mark)
                i+=l
    with ZipFile(D/'六声部总谱.mxl','w',ZIP_DEFLATED) as z:
        z.writestr('META-INF/container.xml','<?xml version="1.0" encoding="UTF-8"?><container><rootfiles><rootfile full-path="score.musicxml" media-type="application/vnd.recordare.musicxml+xml"/></rootfiles></container>')
        z.writestr('score.musicxml',ET.tostring(doc,encoding='utf-8',xml_declaration=True))
if __name__=='__main__':write()
