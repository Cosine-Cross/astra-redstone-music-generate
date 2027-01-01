from midiout import *
import subprocess as sp,os,hashlib
from concurrent.futures import ThreadPoolExecutor
tracks=[
 ('studio','01 全曲重奏','从所给录音提取单次击键和鼓击，按本次分轨重新演奏。'),
 ('sole','02 主旋律独奏','仅按主旋律谱重奏，无伴奏。'),
 ('blocks_full','03 红石全曲','按游戏引擎实际触发记录，以本机音符盒采样模拟出生点听感。'),
 ('blocks_solo','04 红石主旋律','音符盒独奏。保留高音区的同度叠奏。'),
 ('arrangement','05 通用音色分轨试听','完全使用通用乐器音色和合成鼓声，按谱重新演奏。'),
 ('reference','06 原钢琴分离对照','原录音分离出的钢琴参考声部，包含和声及少量其余声部串音。'),
 ('keyswap','07 重奏钢琴与原伴奏','钢琴由扒谱重奏，其余部分为原录音减去分离钢琴后的伴奏。'),
 ('scroll','08 红石长卷','按照实体中继器的实测触发和巡游位置合成，已扣除按钮后的 1.30 秒准备时间。'),
 ('precise','09 音符盒原谱时序','按原谱时刻在游戏外渲染音符盒，保留滑奏中相距不足一个游戏刻的各次起音。')]
def outfile(f):return PLAY/(f+'.mp3')
def encode(track):
    src,title,desc=track
    path=outfile(title)
    ff=os.environ['FFMPEG']
    file=w/(src+'.wav')
    if not path.is_file() or path.stat().st_mtime<file.stat().st_mtime:
        sp.run([ff,'-y','-nostdin','-loglevel','error','-i',str(file),'-map','0:a','-c:a','libmp3lame','-b:a','256k','-ar','44100',
                '-id3v2_version','3','-metadata','title=Kaguya · '+title[3:],'-metadata','composer=BlackY','-metadata','album=Kaguya / 辉夜月台',
                '-metadata','comment='+desc,'-metadata','track='+str(int(title[:2])),'-write_xing','1',str(path)],check=True)
    r=sp.run([ff,'-v','error','-nostdin','-i',str(path),'-f','f32le','-ac','1','-ar','44100','-'],stdout=sp.PIPE,check=True)
    x=np.frombuffer(r.stdout,dtype='<f')
    assert len(x)==len(au) and np.isfinite(x).all() and x.std()>.06,(src,len(x),len(au))
    return [path.name,len(x),float(x.std()),hashlib.sha256(path.read_bytes()).hexdigest()]
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as ex:result=list(ex.map(encode,tracks))
    (w/'audio_check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    for f,count,a,h in result:print(f,count,round(a,3),h[:10])
