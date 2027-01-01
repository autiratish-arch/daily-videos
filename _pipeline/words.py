import sherpa_onnx, soundfile as sf, json, re, difflib
d=__import__('os').environ.get('MODELS','/home/claude/models')+'/sherpa-onnx-zipformer-en-2023-06-26/'
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder-epoch-99-avg-1.int8.onnx',decoder=d+'decoder-epoch-99-avg-1.onnx',joiner=d+'joiner-epoch-99-avg-1.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
a,sr=sf.read('vo/v16.wav',dtype='float32')
segs=json.load(open('vo/segments.json')); out=[]
norm=lambda w:re.sub(r"[^a-z']","",w.lower())
for s in segs:
    st=r.create_stream(); off=s['start']-0.05
    st.accept_waveform(sr,a[int(off*sr):int(s['end']*sr)+800]); r.decode_stream(st); res=st.result
    asr=[]
    for tok,ts in zip(res.tokens,res.timestamps):
        if tok.startswith(' ') or not asr: asr.append([tok.strip(),ts+off])
        else: asr[-1][0]+=tok
    sw=s['text'].split(); A=[norm(w) for w,_ in asr]; B=[norm(w) for w in sw]
    T=[None]*len(sw)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B).get_opcodes():
        if tag in('equal','replace'):
            for k in range(j2-j1): T[j1+k]=asr[min(i1+k,i2-1) if i2>i1 else i1][1]
    # interpolate gaps
    known=[(i,t) for i,t in enumerate(T) if t is not None]
    for i in range(len(T)):
        if T[i] is None:
            prev=max([k for k in known if k[0]<i],default=(-1,s['start']),key=lambda k:k[0]); nxt=min([k for k in known if k[0]>i],default=(len(T),s['end']),key=lambda k:k[0])
            T[i]=prev[1]+(nxt[1]-prev[1])*(i-prev[0])/(nxt[0]-prev[0])
    for w,t in zip(sw,T): out.append({'w':w,'t':round(t,3),'seg':s['id']})
json.dump(out,open('vo/words.json','w')); print(len(out)); print(out[:8]); print(out[-6:])
