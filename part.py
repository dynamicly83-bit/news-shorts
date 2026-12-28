import base64,json,subprocess,sys,os,time
from playwright.sync_api import sync_playwright
K,N=int(sys.argv[1]),int(sys.argv[2]);P=json.load(open('plan_n.json'));F=[(c,i) for c in P for i in range(round(c['dur']*30))]
BIG={501,502,505,508,519,521,522,523,517,510};w=json.load(open('w.json'));assert len(w)==len(F);T=sum(w);a=0;M=[]
for f,x in zip(F,w):
    if int(a/T*N+1e-9)==K: M.append(f)
    a+=x
os.makedirs('seg',exist_ok=True);o=f'seg/{K:03d}.tmp.mp4';t0=time.time()
with sync_playwright() as p:
    b=p.chromium.launch_persistent_context(f'/tmp/udd{K}x',executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-component-update','--no-first-run','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();pg.on('pageerror',lambda e:print('E',e));pg.goto('http://127.0.0.1:8123/n.html');pg.wait_for_function('window.ready',timeout=60000)
    f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','2','-r','30',o],stdin=subprocess.PIPE)
    for c,i in M:
        t=i/30;cp=next((x for x in c['caps'] if x[0]<=t<x[1]),None)
        d=pg.evaluate('async([a,b,c,d,e,z])=>{window.T0=z;await prep(a,b,c);return frame(a,b,c,d,e)}',[c['id'],t,c['dur'],cp[2] if cp else None,t-cp[0] if cp else 0,c['start']]);f.stdin.write(base64.b64decode(d.split(',')[1]))
    f.stdin.close();assert f.wait()==0;os.rename(o,o.replace('.tmp',''))
print('완료',K,len(M),'장',round(time.time()-t0),'초',flush=True)
