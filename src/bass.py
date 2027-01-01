"""Bass-line reduction checked against the six-stem isolate, including octave slaps."""
from lead import *
def bassline():
    rows={}
    def line(bars,seq,positions=(0,3,6,10,12,14)):
        if isinstance(bars,int):bars=[bars]
        for b in bars:
            assert b not in rows and len(seq.split())==len(positions),(b,seq)
            rows[b]=list(zip(positions,seq.split()))
    line([1,5],'A1',[0])
    line([3,7],'Bb1 Bb1 D2 F2 A2',[0,12,13,14,15])
    line(4,'Bb2 C3 Bb2 A2 F2 Bb1',[0,8/3,16/3,8,32/3,40/3])
    line(8,'Bb2 C3 Bb2 C3 D3 Bb2 F2',[0,8/3,16/3,8,9,32/3,40/3])
    line([9,10],'A1 A1 A1',[0,6,12])
    line([11,12],'Bb1 Bb1 Bb1',[0,6,12])
    line(13,'A1 A1 A1 B1 C2 A2',[0,8,11,13,14,15])
    line(14,'A2 A2 Bb2 A2 A1',[0,6,8,11,14])
    line(15,'Bb1 F2 Ab2 Bb2',[0,4,6,7])
    line(16,'C3 Bb2 D3 Bb2 Bb1',[1,3,6,9,12])
    line(17,'E1',[0])
    line([19,23,27,31,73,81,87,91,95,99,106],'A1 A2 G2 A2 E2 G2')
    line([20,24,28,88,92,96],'A1 G2 A2 A2 G2 A2')
    line([21,25,29,89,93,97],'F1 F2 F1 F#1 G1 G2 G1',[0,2,4,6,8,11,14])
    line([22,30,90,98],'A1 A2 C2 C3 B1 B2 Bb1 Bb2',range(0,16,2))
    line([26,94],'Bb1 F2 Bb1 Bb2 C3 Bb2 F2',[0,3,4,6,9,12,14])
    line([32,100],'A1 G2 A2 A2 G2 D2')
    line([33,101],'F1 F2 F1 G1 G2 G1 Bb1',[0,2,4,6,10,12,14])
    line(34,'Bb1 F2 Bb1 Bb2 C3 Bb2 F2',[0,2,4,6,8,10,14])
    for b in [35,37,39,41,47]:
        line(b,'A1 G2 A2 A1 '+('A2' if b==41 else 'C3')+' A1 A2',[0,3,6,9,10,12,14])
    line([36,40,44,48],'A1 G2 A2 A1 D2 E2 G2',[0,3,6,9,10,12,14])
    line([38,46],'A1 G2 A2 A1 Eb2 D2 C2',[0,3,6,9,10,12,14])
    line(42,'A1 G2 A2 A1 F2 E2',[0,3,6,9,10,14])
    line([43,45],'A1 G2 A2 C3 A2',[0,3,6,10,14])
    line(49,'A1 C2 D2 Eb2 E2',[0,4,8,11,14])
    line(50,'E1',[2])
    line([71,79,104],'F1 F1 F2 F2 F1 F#1',[0,6,10,12,14,15])
    line([72,80,105,113],'G1 G2 G1 G2 G1 G2 G1',[0,3,6,10,11,13,14])
    line([74,107],'A1 G2 A2 C3 A1 A2')
    line([75,108],'F1 F2 F1 F2 G2 F2')
    line([76,84,109],'E2 E1 G1 E1 G1 G#1',[0,4,8,10,11,15])
    line([77,114],'A1 A2 G2 A2 A1 G1')
    line([78,115],'F#1 C#2 F#2 E2 F#2',[0,6,8,11,14])
    line(82,'Bb1 F2 Bb2 Bb2 Bb1',[0,3,6,10,14])
    line(83,'B1 F#2 B2 B2 B2',[0,6,8,11,14])
    line(85,'A1 G2 A1 G2',[0,6,8,14])
    line(86,'A1',[0])
    line([102,103],'Bb1 '*8,range(0,16,2))
    line(110,'A1 A2 G2 A2 A1 G2')
    line(111,'A1 A2 B1 B2 C2 C3 C#2 C#3',range(0,16,2))
    line(112,'D2 D2 D3 D2 A1',[0,6,9,11,14])
    line(116,'F1 F1 F2 C2',[0,6,12,14])
    line(117,'F1 F2 G2 F2',[0,6,9,14])
    line(118,'E2 E1 E1 E2 E1',[0,3,8,11,14])
    line(119,'E1 C1 E2 E2 E2 E1',[0,2,5,8,11,14])
    line([138,146,154,158,162,166],'Gb1 Gb1 Gb2 Gb2 Gb1',[0,6,9,12,14])
    line([139,147,159,167],'Ab1 Ab2 Ab1 Ab2 Ab1 Ab1',[0,3,6,10,11,14])
    line([140,148,156,160,164],'Bb1 Bb2 Ab2 Bb2 F2 Ab2')
    line([141,161],'Bb1 Ab2 Bb2 Db3 Bb1 Bb2')
    line(142,'Gb1 Gb2 Gb1 Gb2 Ab2 Gb2')
    line([143,151],'F2 F1 Ab1 F1 Ab1 A1',[0,4,8,10,11,15])
    line(144,'Bb1 Bb2 Ab2 Bb2 Bb1 Ab1')
    line(145,'G1 D2 G2 F2 G2',[0,6,8,11,14])
    line(149,'B1 Gb2 B2 B2',[0,3,6,10])
    line(150,'C2 G2 C3 Bb2 C3',[0,6,8,11,14])
    line([152,168],'Bb1 Bb2 Ab2 Bb1 Bb2 Ab2',[0,3,6,8,11,14])
    line(153,'Bb1 D3 E3 Eb3 Db3 C2 Eb2 Db2',[0,2,3,4,6,9,12,14])
    line([155,163],'Ab1 Ab2 Ab1 Ab2 Ab1 Ab1',[0,3,6,8,11,14])
    line(157,'Bb1 Bb2 Bb1 Bb2',[0,5,8,12])
    line(165,'Bb1 Ab2 Bb2 Bb1 Bb2 Db3 Bb2',[0,3,5,8,11,12,14])
    line(169,'Bb1 Bb2 Ab2 Bb1 Bb1 Bb1',[0,4,7,8,11,14])
    # Recheck variations against the bass-only take. Avoid filling a silent beat
    # merely because an earlier statement has a pluck in the equivalent slot.
    omit={29:[2],35:[9],37:[3],39:[9],41:[9],44:[9],46:[9],47:[9],48:[9],
        72:[10,13],76:[15],79:[0],80:[10],84:[10],94:[3],97:[2],107:[3],
        108:[3],115:[8],139:[10],140:[3],143:[10,15],146:[0],147:[10],
        161:[3],167:[3,10]}
    for b,ids in omit.items():rows[b]=[(i,k) for i,k in rows[b] if i not in ids]
    change={(37,14):'A1',(38,6):'G1',(48,0):'A2',(71,14):'F2',
            (90,6):'A2',(101,4):'F2',(104,14):'F2',(153,9):'C1'}
    for b in [144,168]:
        rows[b]=[(5 if i==3 else i,k) for i,k in rows[b]]
    rows[79].insert(0,(4,'F2'))
    rows[146].insert(0,(4,'Gb1'))
    allnotes=[(bt(b,i),pitch(change.get((b,i),k)),b,i) for b in sorted(rows) for i,k in rows[b]]
    feat=np.load(w/'bass_features.npz')
    q=feat['rms'];pts=feat['p'];v=[]
    for j,(t,n,b,i) in enumerate(allnotes):
        end=allnotes[j+1][0] if j+1<len(allnotes) else 245.42
        idx=round((t-t0)*11.2)
        amp=q[idx:idx+2].max()
        k=idx+1
        while k<len(q) and q[k]>.034 and t0+(k+.5)/11.2<end:k+=1
        d=max(.056,min(end-.01,t0+(k+.12)/11.2)-t)
        vel=int(np.clip(70+amp*200+(7 if i in (0,8) else 0),73,109))
        v.append((t,n,d,vel,b,i,pts[idx]))
    return v
if __name__=='__main__':
    out=bassline()
    print(len(out),'notes, low-energy or different pitches')
    print(' '.join('%d.%g%s=%s'%(b,i,key(n),key(k)) for t,n,d,vel,b,i,k in out if n!=k and b<87))
