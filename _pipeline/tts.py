import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M=__import__('os').environ.get('MODELS','/home/claude/models')+'/'
k=Kokoro(M+'kokoro-v1.0.onnx',M+'voices-v1.0.bin')
lines=json.load(open(sys.argv[1])); out=sys.argv[2]
sr=24000; gap=int(0.32*sr); parts=[]; seg=[]; t=0.35
parts.append(np.zeros(int(0.35*sr),np.float32))
for i,(sid,txt) in enumerate(lines):
    a,sr=k.create(txt,voice='am_michael',speed=1.06,lang='en-us')
    # trim silence
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+480]
    d=len(a)/sr; seg.append({'id':sid,'text':txt,'start':round(t,3),'end':round(t+d,3)})
    parts.append(a.astype(np.float32)); g=gap*(2 if sid in('hook2','exp','brand') else 1)
    parts.append(np.zeros(g,np.float32)); t+=d+g/sr
y=np.concatenate(parts); sf.write(out+'/voice_raw.wav',y,sr)
json.dump(seg,open(out+'/segments.json','w'),indent=1); print(round(len(y)/sr,2)); [print(s) for s in seg]
