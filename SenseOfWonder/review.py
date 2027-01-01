"""Positions in sixteenths, measured from the beginning of each bar in this recording."""
EDITS={
39:'0A#5 2A5 4D5 6C5 8G4 12G5 14A5',
40:'0A5 2C6 4F4 6A5 9F4 12F5 13A5 15F5',
41:'0A4 8F5 10F5 12F4 13C6 15F6',
42:'0G4 5D6 6C5 7D6 12C5 14F5 15D6',
43:'0F6 2D6 3C6 4F5 6G5 7C6 10C5 11F5 13C5 14D6 15C5',
44:'0C5 2A#4 4F4 6C5 7A#4 8F5 9F4 12F#4',
2:'0F5 10F4 13A#4',
3:'0C5 3C#5 6D#5 12C#5',
4:'0C5 6G#4 14F4 15D#4',
5:'0F4 4A#3 6C4 8C4 11C#4 14A#4',
6:'0G#4 14C5 15C#5',
7:'0A#4 6F4 8A#4 10C#5 12A#5 14D#6',
8:'0F6 2G6 4A#6 6G6 7F6 8G6 10A6 11G6 12C6 14C6 15A#6',
9:'1F#6 2F6 3F#6 5F#6 6F6 7F#6 8F6 9D#6 10C6 11F5 12D#6 13C#6 14C6 15D#5',
10:'0D#5 3C5 4A#4 5G#4 6F4 8D#4 10A#3 11C4 15D#4',
11:'0A#5 1G#5 2A#4 3D#4 4A#5 5G#5 6C5 7A#4 9A#3 10D#4 11G#4 12A#4 13D#5 14G#5',
26:'0F#5 3E5 5F#5 9E5 10E5 14E5',
27:'0E5 3E5 6B5 8E5 12E5 13G5 14E5',
28:'0F#5 1G5 2D5 3A5 4G5 5F#5 6D5 7E5 9D5 10F#5 11D5 12F#5 13D5',
29:'0E5 1F#5 3D5 4E5 5F#5 7B5 8E5 9F#5 10D5 11E5 12F#5 13B5 14G5 15G6',
30:'0C6 4C6 5D6 6C6 10C6 12G5',
31:'0G5 2- 8G5 12A5',
32:'0G5 4G5 5D5 7- 8F#5 9- 11E5 12- 13B5 14-',
33:'6G5 10- 12A5',
34:'0G5 6C6 12G5',
35:'0G5 2- 8G5 12A5 15G#5',
36:'0F#5 1D5 7-',
37:'8F#5 11G5 14A5',
38:'0D5 5G5 6C5 7D5 8G5 10C6 11D6 12F6 14D6 15C6',
82:'0G#4 6D5 7D#5 8F5 10A#5 12G#5 14G5',
83:'6F5 7D#5 8D5 10G4 11D#5 12F4 14F5',
103:'0D5 2A#4 4G4 8F4 9B4 10C5 11D5 12D#5 13D5 14D#5 15F5',
104:'0G5 12G#4 14G5',
105:'0G5 9F5 12D#5 14D5',
132:'0D5 4G6',
}
def apply(notes,nm):
    import re
    codes={nm(i):i for i in range(128)}
    bounds=set()
    changes={}
    for b,s in EDITS.items():
        pos=(b-1)*32
        bounds.update([pos,pos+32])
        for point in s.split():
            t,n=re.fullmatch(r'(\d+)(.+)',point).groups()
            changes[pos+int(t)*2]=codes.get(n) if n=='-' else codes[n]
    old={}
    for i,j,n,d,r,a in notes:
        old[i]=(n,d,r,a)
        old[j]=(None,0,0,0)
    out=[]
    for i in range(4416):
        b=i//32+1
        if i in old:current=old[i]
        if b not in EDITS and i in old: note,margin,rival,attack=current
        elif b in EDITS and i in changes:
            note=changes[i]
            margin=rival=attack=None
        elif i in bounds and b not in EDITS:
            note,margin,rival,attack=current
        else:continue
        if out and out[-1][1] is None:out[-1][1]=i
        if note is not None:out.append([i,None,note,margin,rival,attack])
    if out[-1][1] is None:out[-1][1]=4416
    return out
