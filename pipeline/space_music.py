"""우주 롱폼 배경음악 배치: jobs/<작업>/music.json(구간별 곡·시작 위치) 대로 음악을 깔고, 목소리가 나올 때 자동으로 줄인다(사이드체인).
사용: python3 /tmp/mix.py <음악 평균 dB, 예: -23> build <출력.mp4>   (check 로 목소리/음악 크기 비교)
음원: music/tracks.json (Kevin MacLeod, CC BY 4.0 — 설명란에 출처 표기 필수)"""
import subprocess,json,sys,numpy as np
import os
cues=json.load(open(os.environ.get('MUSIC_JSON','jobs/space-artemis2-long-01/music.json')))
SRC=os.environ.get("MUSIC_SRC","/tmp/lf/artemis2_longform_01.mp4")
T=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]))
def rms(f,off,dur):
    raw=subprocess.run(["ffmpeg","-v","error","-ss",str(off),"-t",str(dur),"-i",f"music/{f}.mp3","-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(float)/32768; return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def build(target, only_music, dst):
    X=1.5; ins=["-i",SRC]; fc=[]; labs=[]
    for k,c in enumerate(cues):
        f,off,a,b=c["track"],c["offset"],c["from"],c["to"]
        a0=max(0,a-X/2); dur=b-a0+X/2 if b<T-0.1 else T-a0
        g=target-rms(f,off,dur)+(2 if f=="heroic_age" else 0)+c.get("gain",0)
        ins+=["-i",f"music/{f}.mp3"]
        fo=f"afade=t=out:st={dur-X:.2f}:d={X}" if b<T-0.1 else f"afade=t=out:st={dur-3:.2f}:d=3"
        fc.append(f"[{k+1}:a]atrim={off}:{off+dur:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume={g:.1f}dB,afade=t=in:st=0:d={X if a>0 else 2},{fo},adelay={int(a0*1000)}|{int(a0*1000)}[m{k}]")
        labs.append(f"[m{k}]")
    fc.append("".join(labs)+f"amix=inputs={len(labs)}:normalize=0:dropout_transition=0[mus]")
    if only_music:
        fc.append("[0:a]aresample=48000[v1]"); fc.append("[mus][v1]sidechaincompress=threshold=0.05:ratio=4:attack=40:release=500[aout]")
        vm=[]; ac=["-c:a","pcm_s16le"]
    else:
        fc.append("[0:a]aresample=48000,asplit=2[v1][v2]"); fc.append("[mus][v1]sidechaincompress=threshold=0.05:ratio=4:attack=40:release=500[duck]")
        fc.append("[v2][duck]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]"); vm=["-map","0:v","-c:v","copy"]; ac=["-c:a","aac","-b:a","192k","-movflags","+faststart"]
    r=subprocess.run(["ffmpeg","-y","-v","error",*ins,"-filter_complex",";".join(fc),*vm,"-map","[aout]",*ac,dst],capture_output=True,text=True); assert r.returncode==0, r.stderr[-600:]
tgt=float(sys.argv[1]); mode=sys.argv[2]
if mode=="check":
    build(tgt,True,"/tmp/mus.wav")
    rd=lambda p:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768
    a=rd(SRC); b=rd("/tmp/mus.wav"); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    print(" ".join(f"{t}:{int(db(a[t*8000:(t+3)*8000]))}/{int(db(b[t*8000:(t+3)*8000]))}" for t in range(0,int(T)-3,15)))
else:
    build(tgt,False,sys.argv[3])
