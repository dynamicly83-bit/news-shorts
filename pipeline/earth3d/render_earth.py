#!/usr/bin/env python3
"""실사풍 3D 지구 영상 만들기 (헤드리스 크롬 WebGL → ffmpeg).
사용: python3 pipeline/earth3d/render_earth.py <출력.mp4> <초> '<설정 JSON>'
설정 예: {"lon0":127,"latView":20,"degPerSec":10,"stopAt":3,"stopDur":1.0,"cx":-0.3}
  lon0: 화면 가운데 경도(127 = 한국), degPerSec: 화면용 자전 속도(실제는 0.0042°/초라 보기 좋게 빠르게),
  stopAt/stopDur: 감속해서 멈추는 연출, cx/cy: 지구 위치(-1~1), dist: 카메라 거리(작을수록 크게)
세로(쇼츠)는 {"w":1080,"h":1920}.
"""
import json, os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "earth"))
out, secs, cfg = sys.argv[1], float(sys.argv[2]), json.loads(sys.argv[3] if len(sys.argv) > 3 else "{}")
fps = cfg.pop("fps", 30); W, H = cfg.get("w", 1920), cfg.get("h", 1080)
cfg.setdefault("day", "file://" + os.path.join(ASSETS, "day.jpg"))
cfg.setdefault("nightTex", "file://" + os.path.join(ASSETS, "night2.jpg"))
url = "file://" + os.path.join(HERE, "earth.html") + "#" + json.dumps(cfg)
n = int(round(secs * fps))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None,
                          args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                "--allow-file-access-from-files", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": W, "height": H})
    pg.goto(url); pg.evaluate("window.ready")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    for i in range(n):
        pg.evaluate(f"window.renderFrame({i / fps})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=95))
        if i % 60 == 0:
            print(f"{i}/{n}", flush=True)
    ff.stdin.close(); ff.wait(); b.close()
print("완성", out)
