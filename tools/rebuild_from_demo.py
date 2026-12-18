import subprocess,numpy as np,json,re,sys,wave
from scipy.signal import fftconvolve
SR=44100
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).astype(np.float64)
G=json.loads(re.search(r"const GUIDED = (\{.*?\});\n",open("index.html").read(),re.S).group(1))
med=[m for m in G["meditations"] if m["id"]=="atem"][0]
vid,demo,outp=sys.argv[1],sys.argv[2],sys.argv[3]
sp=med["sprites"][vid]; s=load(sp["file"]); d=load(demo)
new=np.zeros(len(s)); pos=0; corrs=[]; old=[]
clips=sp["clips"]
for i,(t,l) in enumerate(clips):
    a0=int(t*SR); n=int(l*SR); c=s[a0:a0+n]
    lo=pos; hi=min(len(d),pos+SR*150)
    x=fftconvolve(d[lo:hi],c[::-1],mode="valid"); k=lo+int(np.argmax(x))
    seg=d[k:k+n]; r=np.corrcoef(seg,c)[0,1]; g=np.dot(seg,c)/np.dot(seg,seg)
    nxt0=int(clips[i+1][0]*SR) if i+1<len(clips) else len(s)
    if r<0.95:  # andere Aufnahme in der Vergleichsfassung: bisherige Datei behalten
        new[a0:nxt0]=s[a0:nxt0]; corrs.append(r); old.append(i); continue
    # mit Hallfahne (bis 0,4 s, nicht in den nächsten Satz)
    nxt=int(clips[i+1][0]*SR) if i+1<len(clips) else len(s)
    tail=min(int(0.4*SR), nxt-(a0+n)-int(0.05*SR))
    full=d[k:k+n+tail]*g
    f=min(400,tail); 
    if f>0: full[-f:]*=np.linspace(1,0,f)
    new[a0:a0+len(full)]=full
    corrs.append(r); pos=k+n
print(vid,"clips",len(corrs),"corr min %.3f mean %.3f"%(min(corrs),np.mean(corrs)), "alt behalten:",old)
raw=outp+".wav"
with wave.open(raw,"wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(new,-1,1)*32767).astype(np.int16).tobytes())
name={"elias":"Elias","thomas":"Thomas","lana":"Lana","kathy":"Kathy"}[vid]
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-ar",str(SR),"-ac","1","-c:a","libmp3lame","-b:a","96k","-metadata",f"title=Ankommen im Atem – {name}","-metadata","comment=Stimme KI-generiert (ElevenLabs)",outp],check=True)
subprocess.run(["rm",raw])
