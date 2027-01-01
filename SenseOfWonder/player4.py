"""Local audio for sample-aligned playback from file URLs. Keep outside the public tree."""
import base64,json
from pathlib import Path
root=Path(__file__).resolve().parent
D=root/'交付'
data=(root/'_work/ensemble.json').read_text(encoding='utf8')
page=(root/'mix4.html').read_text(encoding='utf8').replace('__MUSIC__',data)
(D/'同步校对.html').write_text(page,encoding='utf8')
with (D/'同步音轨.js').open('w',encoding='ascii') as f:
    f.write('window.audioBank=[')
    for name in ['主旋律','副旋律','钢琴和弦','弦乐','贝斯','鼓组']:
        f.write('"'+base64.b64encode((D/(name+'分轨.mp3')).read_bytes()).decode()+'",')
    f.write('];')
