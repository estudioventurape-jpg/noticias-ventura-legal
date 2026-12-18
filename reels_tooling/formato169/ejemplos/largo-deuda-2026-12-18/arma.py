import json, subprocess, numpy as np, soundfile as sf
S="/root/.claude/plugins/synced/ad08ddab-db6b-433c-8236-08ce824122fc_e81489cd-d47d-405a-bb1b-aec488941deb/crea-un-reel/skills/crea-un-reel/scripts/alinear_subtitulos.py"
sr=44100; T=0.3; GAP=1.5; GAP_CIERRE=0.8; OUTRO=9.0; N=8
parts=[np.zeros(int(T*sr))]; secs=[]; t=T
for i in range(1,N+1):
    y,_=sf.read(f"sec/v{i}.wav")
    if y.ndim>1: y=y.mean(1)
    d=len(y)/sr; secs.append({"n":i,"ini":round(t,3),"fin":round(t+d,3)})
    parts.append(y); t+=d
    if i<N:
        g=GAP if i<N-1 else GAP_CIERRE
        parts.append(np.zeros(int(g*sr))); t+=g
parts.append(np.zeros(int(OUTRO*sr))); t+=OUTRO
sf.write("voz.wav",np.concatenate(parts),sr)
subs=[]
for s in secs:
    subprocess.run(["python3",S,"--voz",f"sec/v{s['n']}.wav","--guion",f"sec/{s['n']}.txt","--duracion",str(s['fin']-s['ini']+0.6),"--offset","0","--salida",f"sec/p{s['n']}.json"],check=True,capture_output=True)
    p=json.load(open(f"sec/p{s['n']}.json"))
    off=round(s['ini']*30); s["subs"]=[]
    for x in p["subs"]:
        x=dict(x); x["startFrame"]+=off; x["endFrame"]+=off; subs.append(x); s["subs"].append(x)
json.dump({"subs":subs},open("props.json","w"),ensure_ascii=False)
for s in secs:
    s["primeros"]=[(round(x["startFrame"]/30,2),x["text"]) for x in s.pop("subs")[:6]]
json.dump({"secciones":secs,"total":round(t,3)},open("secciones.json","w"),indent=1,ensure_ascii=False)
open("guion.txt","w").write("\n".join(open(f"sec/{i}.txt").read().strip() for i in range(1,N+1)))
print(round(t,2),len(subs))
