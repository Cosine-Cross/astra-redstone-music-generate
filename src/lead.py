"""Manually edited melody from BlackY - Kaguya.mp3. Positions in sixteenths
from the first piano downbeat. Non-integral positions include triplets and slides.
Only transcribed sounding attacks are entered, not written repeat instructions.
"""
from scoreview import *
import re
def pitch(name):
    if isinstance(name,(int,np.integer)):return int(name)
    z=re.fullmatch(r'([A-G])([#b]?)([0-9])',name)
    if not z: raise ValueError(name)
    a,sign,octave=z.groups()
    return (int(octave)+1)*12+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[a]+{'':0,'#':1,'b':-1}[sign]
def key(p):
    return 'C C# D Eb E F F# G Ab A Bb B'.split()[p%12]+str(p//12-1)
L={}
def put(b,s,positions=None,start=0,dx=1,voice='lead'):
    atoms=s.split() if isinstance(s,str) else s
    if positions is None:positions=np.arange(len(atoms))*dx+start
    assert len(positions)==len(atoms),(b,s,positions)
    for i,k in zip(positions,atoms):
        if k in ['.','-']: continue
        assert 0<=i<16,(b,i)
        a=b,round(float(i),6),voice
        assert a not in L,(a,s)
        L[a]=pitch(k)
def trip(b,s,start=0,voice='lead'):
    put(b,s,start=start,dx=4/3,voice=voice)
def hit(b,ts,s,voice='lead'):put(b,s,ts,voice=voice)
def respell(b):
    return ' '.join('%g%s'%(i,key(p)) for (x,i,v),p in sorted(L.items()) if x==b and v=='lead')
# 1–8. Triplet figurations. The initial rise before this is a reverse swell.
trip(1,'A3 Bb3 D4 E4 A4 Bb4 F5 E5 C5 Bb4 A4 F4')
trip(2,'E4 D4 E4 A4 Bb4 E5 A5 F5 E5 C5 Bb4 F4')
trip(3,'A3 Bb3 D4 E4 A4 Bb4 F5 E5 C5 Bb4 A4 F4')
trip(4,'E4 D4 E4 A4 Bb4 E5 A5 F5 E5 F5 A5 Bb5')
trip(5,'A3 Bb3 D4 E4 A4 Bb4 F5 E5 C5 Bb4 A4 F4')
trip(6,'E4 D4 E4 A4 Bb4 E5 A5 F5 E5 C5 Bb4 F4')
trip(7,'A3 Bb3 D4 E4 A4 Bb4 F5 E5 C5 Bb4 E5 F5')
trip(8,'A5 E5 F5 A5 Bb5 E6 Bb6 A6 F6 D6 Bb5 G5')
# Chordal stabs. Top voice, with the other sounding notes in the keys track.
for b,x in enumerate('B4 B4 C5 C5 D5 D5 G5 G5'.split(),9):put(b,[x]*5,dx=3)
put(17,'B3')
hit(18,[4,8,12],'E5 A5 Bb5')
# Two statements independently compared, beginning at 28.30 and 125.45.
for b in (19,87):
    hit(b,[0,6,10,14],'A5 G5 F#5 E5')
    hit(b+1,[2,3,4,6,10,14],'D5 D#5 E5 A4 G4 G4')
    hit(b+2,[0,4,6,10,14],'A4 E5 G5 A5 E5')
    put(b+3,'E6 D6 C6 B5 C6 D6 C6 B5 G5 E5 D5 B4',start=4)
    hit(b+4,[0,6,10,14],'A5 C6 B5 G5')
    hit(b+5,[2,3,4,6,10,14],'G5 G#5 A5 E5 D5 E5')
    hit(b+6,[0,4,6,10,14],'A4 E5 D5 G5 A5')
    put(b+7,'F4 . A4 B4 C5 E5 A5 B5 C6 E6 A6 B6 C7 E7',start=2)
    hit(b+8,[0,6,10,14],'A5 G5 F#5 E5')
    hit(b+9,[2,3,4,6,10,14],'D5 D#5 E5 A4 G4 G4')
    hit(b+10,[0,4,6,10,14],'A4 E5 G5 A5 E5')
    put(b+11,'G6 F#6 E6 D6 D#6 E6 D6 B5 C6 A5 E5 G#5',start=4)
    hit(b+12,[0,6,10,14],'A5 C6 D6 D#6')
    hit(b+13,[2,6,10,14,15],'E6 G6 A6 E6 G6')
    hit(b+14,[0,2,4,6,10,14],'A6 G6 A6 C7 B6 A6')
put(34,'A5 A6 '*5,start=2)
hit(34,[12,12.40,12.73,12.95,13.13,13.35,13.58,13.87,14.11,14.34,14.57,14.79,15.04,15.29,15.54],
    'G6 F6 E6 D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4 G4')
put(102,'A5 A6 '*7,start=2)
put(103,'A5 A6 '*4)
hit(103,[8,8.4,8.77,9.12,9.31,9.54,9.8,10.07,10.46,10.72,10.96,11.18,11.43,11.68,11.92,12.14,14],
    'A6 G6 F6 E6 D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4 G4 A4')
# 35–50. Syncopated octave answers.
for b in (35,37,39):hit(b,[0,3,6,10,14],'A4 G4 A4 C5 A4')
hit(36,[0,3,6,10,12,14],'A4 G4 A4 D4 E4 G4')
hit(38,[0,3,6,10,12,14],'A4 G4 A4 Eb5 D5 C5')
hit(40,[0,3,6,10,14],'A4 G4 A4 G5 F#5')
hit(41,[0,3,6],'F#5 G5 A5')
put(41,'C5 B4 C5 E5 A5 C6',start=10)
hit(42,[0,1,2,3,4,5,6,7,8,10,14],'G6 C6 A5 G6 C6 A5 G6 C6 A6 F6 E6')
for b in (43,45):hit(b,[0,3,6,10,14],'A5 G5 A5 C6 A5')
hit(44,[0,3,6,10,12,14],'A5 G5 A5 D5 E5 G5')
hit(46,[0,3,6,10,12,14],'A5 G5 A5 Eb6 D6 C6')
put(47,'A5 . C5 B4 G4 E4 G4 A4 C5 B4 C5 E5 A5 G5 A5 C6')
put(48,'G6 C6 G5 G6 C6 A5 G6 C6 G5 F#6 G5 A5 D6 . E6 A5')
hit(49,[0,4,8,11,14],'A5 C6 D6 D#6 E6')
hit(50,[2,3.4,3.73,4.03,4.43,8,10,11,13,14],'G#4 B5 D6 E6 G6 F#6 E5 D6 E5 E6')
# Piano interlude. The 54th and 56th bars have audible chromatic approach notes.
trip(51,'A5 B4 C5 C6 B4 C5 B5 C5 G5 C5 A5 C5')
trip(52,'B4 C5 C6 C5 D6 C5 C6 C5 B5 C5 G5 C5')
trip(53,'A5 B4 C5 C6 B4 C5 B5 C5 G5 C5 A5 C5')
trip(54,'B4 D5 B5 D5 C6 D5 D6 E5 G6 E5 E6 E5')
hit(54,[7.59],'C#6')
trip(55,'A5 G5 E5 D5 C5 B4 A4 C5 D5 E5 G5 A5')
trip(56,'B5 F5 G5 C6 F5 G5 B5 D5 G5 D5 A5 D5')
hit(56,[7.67],'A#5')
hit(57,[0,3.93,4.68,6,7.12,8,8.95,9.61,10.48,11.36,12.28,13.01,13.75,14.49,15.35],
    'E5 D5 D6 D#5 D#6 E5 E6 E5 E6 E5 E6 E5 E6 E5 E6')
put(58,'A6 G6 E6 D6 C#6 A5 E5 G5 E5 D5 C#5 A4 G4 D4 E4 G4')
# Offset inner runs below the upper chord voices
put(59,'A4 . . C5 E4 F4 G4 A4 E5 . A4 . . G4 A4 C5')
put(60,'D5 . . G4 A4 C5 E5 . . B4 C5 E5 G5 E5 D5 E5')
put(61,'E5 . . . G4 A4 B4 D5 C6 . . . D5 C5 D5 G5')
put(62,'B5 . D5 C5 D5 E5 G5 . B4 F5 E5 C5 A5 . G5 A5')
put(63,'D6 . D5 Eb5 F5 G5 G6 . Ab5 Bb5 D6 Eb6 F6 . D6 C6')
put(64,'D6 Eb5 Ab5 Bb4 G5 . F5 G5 Bb5 . Eb5 F5 G5 Ab5 C6 Eb6')
put(65,'C6 . C5 . F4 C5 F5 A4 C5 G4 A4 Bb4 C5 D5 Eb5 F5')
put(66,'A5 F5 Eb5 A5 F5 Eb5 A5 . Eb5 F5 C6 . A5 G5 E6 .')
put(67,'D6 E5 F5 A5',dx=4)
put(68,'E5 A5 A6 B6',dx=4)
put(69,'E7 F7 '*8)
hit(70,[0,8,11,14],'G#6 A5 C6 D6')
# Exposition and raised return. Each return was checked separately, including
# the different pickup notes in 82/149 and the turn at 86/153.
for b in (71,75,79,83):put(b,'D6 G6 E6 D6',dx=4)
for b in (72,80):put(b,'E6 C7 B6 G6',dx=4)
for b in (73,81):put(b,'E6 D6 E6 G6',dx=4)
for b in (76,84):put(b,'E6 C7 B6 G#6',dx=4)
put(74,'E6 . . . A6 G6 E6 D6 C6 B5 G5 E5 D5 E5 G5 A5')
hit(77,[0,3,6,8,11,14],'A6 G6 A6 C7 B6 C7')
put(78,'E7 . . D7 . . A6 . E6 D6 C#6 A5 E5 D5 E5 A5')
put(82,'E6 . . G6 C7 B6 G6 E6 C6 B5 G5 E5 D5 E5 G5 Bb5')
put(85,'A6 . A4 Bb4 D5 E5 A5 Bb5 A6 . Bb5 A5 G5 E5 C5 Bb4')
hit(86,[0,4,8,11,14],'A6 Eb5 Eb5 D5 C5')
for b in (138,142,146,150):put(b,'Eb6 Ab6 F6 Eb6',dx=4)
for b in (139,147):put(b,'F6 Db7 C7 Ab6',dx=4)
for b in (140,148):put(b,'F6 Eb6 F6 Ab6',dx=4)
for b in (143,151):put(b,'F6 Db7 C7 A6',dx=4)
put(141,'F6 . . . Bb6 Ab6 F6 Eb6 Db6 C6 Ab5 F5 Eb5 F5 Ab5 Bb5')
hit(144,[0,3,6,8,11,14],'Bb6 Ab6 Bb6 Db7 C7 Db7')
put(145,'F7 . . Eb7 . . Bb6 . F6 Eb6 D6 Bb5 F5 Eb5 F5 Bb5')
put(149,'F6 . . . Db7 C7 Ab6 F6 Db6 C6 Ab5 F5 Eb5 F5 Ab5 B5')
put(152,'Bb6 . Bb4 B4 Eb5 F5 Bb5 B5 Bb6 . B5 Bb5 Ab5 F5 Db5 B4')
put(153,'Bb6 . Bb4 B4 Db6 F5 Bb5 B5 Ab6 Db6 C6 Ab5 F6 Eb5 Db5 Ab4')
# Expanded development and off-beat answers.
for b in (104,105,112,113):hit(b,[0,3,6,10,14],'A5 G5 A5 C6 A5')
for b in (106,114):hit(b,[0,3,6,8,11,14,15.5],'A5 G5 A5 C6 B5 C6 D6')
put(107,'D#6 . E5 D6 G5 E5 C6 . G5 A5 Eb5 D5 C5 A4 C5 D5')
put(108,'E5 . F5 D5 . F5 E5 . G5 . A4 E5 . A4 G5 .')
put(109,'G#5 . . E5 . . D5 E5 C5 D5 . B4 G#4 E5 D4 E5')
put(110,'A4 G4 . E4 B4 C5 E5 D5 E5 A5 G5 A5 C6 D6 D#6 E6')
put(111,'A6 E6 G6 A6 A5 C7 B6 G6 E6 D#6 D6 C6 A5 G5 E5 G5')
put(115,'D#6 . E5 D6 . E5 C6 . G6 . E5 F#6 . E5 E6 .')
put(116,'C7 B6 A6 E6 G6 A6 D#6 D6 C6 D6 C6 A5 G5 A5 E5 G5')
put(117,'A5 C5 G5 A5 C5 E5 G5 G#5 A5 . . B5 . C5 C6 .')
put(118,'D6 . . C5 D5 F5 G#5 A5 B5 E5 D5 C6 E5 D5 D6 .')
put(119,'D6 C6 B5 C6 D6 C6 B5 C6 D6 . E5 F6 . . E6 .')
# Bar 120 is a rest after the held chord.
hit(121,[8,10+2/3,13+1/3],'A5 C6 D6')
trip(122,'D6 F5 A5 G6 A5 F5 E6 A5 F5 D6 F5 A5')
trip(123,'E6 F5 G5 C7 G5 B5 B6 G5 B5 G6 G5 D6')
hit(123,[15.61],'D#6')
trip(124,'E6 G5 A5 D6 G5 A5 E6 A5 C6 G6 A5 C6')
trip(125,'E6 A5 G5 E5 D5 E5 A5 E5 C6 E5 D6 E5')
trip(126,'D6 F5 A5 G6 A5 F5 E6 A5 F5 D6 F5 A5')
trip(127,'E6 E5 G#5 C7 G#5 B5 B6 G#5 B5 G#6 G#5 D6')
trip(128,'A6 A5 G6 A5 G6 A6 E6 E5 D6 E5 D6 E6')
trip(129,'C#6 F#5 D6 F#5 E6 F#5')
put(129,'C#5 D5 E5 G5 A5 G5 A5 C6',start=8)
trip(130,'D6 F5 A5 G6 A5 F5 E6 A5 F5 D6 F5 A5')
trip(131,'E6 F5 G5 C7 G5 B5 B6 G5 B5 G6 G5 D6')
trip(132,'E6 G5 A5 D6 G5 A5 E6 A5 C6 G6 A5 C6')
trip(133,'E6 Bb5 F5 D6 Bb5 F5')
hit(133,[8,10,11,14],'C6 E5 B5 G5')
put(134,'A5 . B4 C5 D5 E5 G5 A5 E6 . A5 G5 A5 B5 C6 E6')
hit(134,[15.54],'C#6')
put(135,'D6 . . . C6 . B5 . D5 E5 G5 . E5 G5 A5 .')
hit(136,[0,3,4,5.35,6.44,7.48,8.62,9.69,10.67,12.01,12.9,14,14.94],
    'A5 G5 G6 G#5 G#6 A5 A6 A5 A6 A5 A6 A5 A6')
hit(137,[0,.72,1.77,2.33,3.22,4.03,4.96,5.55,6.14,7.06],
    'A5 A6 A5 A6 A5 A6 A5 A6 A5 A6')
hit(137,[8,8.22,8.51,8.84,9.09,9.36,9.66,9.96,10.25,10.69,11.01,11.3,11.63,11.93,12.21,12.43,12.7],
    'B6 A6 G6 F6 E6 D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4 G4')
# Final page. Bass and inside notes of the octaves have separate tracks.
put(154,'Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5')
put(155,'Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 . Ab5 C6 F5 Ab5 Db6 Ab5')
put(156,'Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5')
put(157,'Bb5 Ab5 F5 Ab5 Bb5 Ab5 F5 Ab5 Bb5 F5 Ab5 C6 . Ab5 Db6 Ab5')
put(158,'F6 Db6 C6 Db6 F6 Db6 C6 Db6 F6 Db6 C6 Db6 F6 Db6 C6 Db6')
put(159,'F6 Db6 C6 Db6 F6 Db6 C6 Db6 F6 C6 Db6 Ab6 C6 Db6 Bb6 Db6')
put(160,'F6 Db6 C6 Db6 F6 Db6 C6 Db6 F6 C6 Db6 Ab6 C6 Db6 Bb6 C6')
put(161,'Db7 Ab5 F5 Bb6 Ab5 Bb5 Eb7 E7 Eb7 . Db7 . Bb6 . Ab6 .')
put(162,'Bb6 Ab6 F6 Ab6 Eb6 F6 Db6 Eb6 Db6 C6 Ab5 F5 Db5 C5 Db5 Eb5')
put(163,'F5 Eb5 F5 Db6 Eb5 F5 C6 Db6 Ab5 Bb5 Eb5 F5 Ab5 Bb5 Ab5 Bb5')
put(164,'Eb6 E6 F6 Bb5 . Ab5 Bb5 C6 Db6 C6 Ab5 Bb5 Db6 Bb5 Db6 Eb6')
put(165,'F5 Gb5 Bb5 B5 Db6 F6 Gb6 Bb6 Db7 C7 Ab6 F6 Db6 C6 Ab5 F5')
put(166,'Eb5 Db5 Eb5 Bb5 Eb5 Db5 Bb5 Eb5 Db5 Bb5 Eb5 Db5 Bb5 Ab5 Bb5 C6')
put(167,'Db6 C6 Db6 Ab6 Db6 C6 Ab6 Db6 C6 Ab6 Db6 C6 Ab6 Db6 Ab6 C7')
put(168,'Bb6 . Db6 C6 Db6 C6 Db6 Ab6 C6 Db6 C6 Ab6 F6 Eb6 Db6 C6')
put(169,'Ab5 Bb5 Db6 Ab6 E6 Db6 C6 Db6 Eb7 . . Db7 . . Bb6 .')
# A final descending piano glissando underneath a filtered sweep, after the hit.
hit(170,[1.59,2.03,2.45,2.78,3.16,3.52,3.94,4.29,4.74,5.10,5.45,5.76,6.10,6.47,6.83,7.22,7.65,8.18,8.53,8.86,9.14,9.47,9.87],
    'A6 G6 F6 E6 D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4 G4 F4 E4 D4 C4 B3 A3 G3')
def melody():
    return [(bt(b,u),p,b,u) for (b,u,v),p in sorted(L.items()) if v=='lead']
if __name__=='__main__':
    from collections import Counter
    bybar=Counter(b for _,_,b,_ in melody())
    print(len(L),len(bybar),[i for i in range(1,170) if i not in bybar])
