"""Get multiple views of the user's audio, never synthesize missing notes here."""
import time, sys
import onnxruntime as ort
from pulse import *
def ses(path,nthreads=5):
    opt=ort.SessionOptions()
    opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    opt.intra_op_num_threads=nthreads
    opt.inter_op_num_threads=1
    opt.add_session_config_entry('session.intra_op.allow_spinning','0')
    return ort.InferenceSession(str(path),opt,providers=['CPUExecutionProvider'])
def audio(view):
    def read(stem):return np.memmap(w/(stem+'.f32'),'<f',mode='r').reshape(-1,2)
    if view=='clean':x=au-read('drums')-.82*read('bass')
    elif view=='kp':x=read('piano')+.27*(au-read('drums')-read('bass')-read('piano'))
    elif view=='pad':x=au-read('drums')-read('bass')-read('piano')
    elif view=='p_left':return read('piano')[:,0]
    elif view=='p_right':return read('piano')[:,1]
    elif view=='p_side':return (read('piano')[:,0]-read('piano')[:,1])*.5
    elif view=='p_slow':return signal.resample(read('piano').mean(1),len(au)*2)
    elif view=='side':return (au[:,0]-au[:,1])*.5
    elif view=='left':return au[:,0]
    elif view=='right':return au[:,1]
    else:x=read(view)
    return x.mean(1)
def piano(session,view,transpose=0):
    # Uniform 100 Hz grid for all files, no accumulating overlap correction.
    t=time.time()
    x=audio(view)
    if transpose: x=signal.resample(x,round(len(x)/2**(transpose/12)))
    x=signal.resample_poly(x,160,441)
    x=x*(.083/(np.mean(x**2)**.5+.0002))
    x=np.pad(x,(40000,160000))
    outputs={}
    for i in range(0,len(x)-160000,80000):
        r=session.run(None,{'audio':x[None,i:i+160000]})
        for name,arr in zip(session.get_outputs(),r):
            outputs.setdefault(name.name,[]).append(arr[0,250:750])
        if not i%800000:print(view,transpose,i/16000,round(time.time()-t,1),flush=True)
    out={k:np.concatenate(v) for k,v in outputs.items()}
    if transpose:
        for k,v in out.items():
            o=nd.map_coordinates(np.roll(v,-transpose,1),np.broadcast_arrays(np.arange(int(duration*100+1))[:,None]*(2**(-transpose/12)),np.arange(v.shape[1])[None]),order=1)
            out[k]=o.astype('f')
    np.savez_compressed(w/('nn_'+view+(('_%d'%transpose) if transpose else '')+'.npz'),**out)
    print('finished',view,round(time.time()-t,1),[(k,float(np.max(v))) for k,v in out.items()],flush=True)
def basic(session,view):
    t=time.time()
    x=signal.resample_poly(audio(view),1,2)
    x=np.pad(x,(32*256,43844))
    on=[];fr=[];ct=[]
    for i in range(0,len(x)-43844,108*256):
        y=session.run(['StatefulPartitionedCall:'+str(z) for z in [2,1,0]],{'serving_default_input_2:0':x[None,i:i+43844,None]})
        for arr,d in zip(y,(on,fr,ct)): d.append(arr[0,32:140])
    out={k:np.concatenate(v) for k,v in zip(('on','fr','ct'),(on,fr,ct))}
    np.savez_compressed(w/('bp_'+view+'.npz'),**out)
    print('bp',view,round(time.time()-t,2),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='bp':
        session=ses(lab/('lib' if (lab/'lib/basic_pitch').is_dir() else 'ml')/'basic_pitch/saved_models/icassp_2022/nmp.onnx',3)
        for a in sys.argv[2:]:basic(session,a)
    else:
        session=ses(lab/'models/piano_crnn.onnx',6)
        for a in sys.argv[2:]:
            view,_,tr=a.partition(':')
            piano(session,view,int(tr or 0))
