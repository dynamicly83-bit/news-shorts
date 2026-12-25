"""hf_out → images 로 옮기며 어긋난 컷 교체·보정. (크레딧이 떨어져 다시 만들지 않고 있는 그림을 활용)"""
import cv2, glob, os, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rd = lambda k: cv2.resize(cv2.imread(f"hf_out/{k}.jpg"), (1920, 1080), interpolation=cv2.INTER_AREA)
nm = lambda k: "images/s%s_l%s" % tuple(k.split("."))
def wr(k, im): cv2.imwrite(nm(k) + ".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 93])
def crop(im, x0, y0, w): # 16:9 잘라 확대
    h = int(w * 9 / 16); return cv2.resize(im[y0:y0 + h, x0:x0 + w], (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
def soft(im, x0, y0, x1, y1, s=17):  # 뭉개진 글자 흐리기
    m = np.zeros(im.shape[:2], np.uint8); cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1); m = cv2.GaussianBlur(m, (0, 0), 14)[..., None] / 255.
    return (im * (1 - m) + cv2.GaussianBlur(im, (0, 0), s) * m).astype(np.uint8)
for p in glob.glob("hf_out/*.jpg"): shutil.copy(p, nm(os.path.basename(p)[:-4]) + ".jpg")
# 이야기와 맞지 않는 컷 교체
wr("3.1", crop(rd("3.17"), 260, 60, 1500))
wr("4.24", crop(rd("1.11"), 420, 180, 1400)); wr("5.27", rd("4.14"))
wr("6.1", rd("12.8")); wr("12.8", crop(rd("7.1"), 0, 0, 1000))
wr("6.14", crop(rd("6.14"), 0, 50, 1190)); wr("7.29", crop(rd("5.13"), 420, 170, 1120))
wr("11.24", crop(rd("10.3"), 420, 40, 1080)); wr("12.32", rd("12.13")[:, ::-1]); wr("13.26", crop(rd("13.12"), 150, 40, 1500))
b = rd("5.8").astype(np.float32); g = cv2.cvtColor(b.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
wr("11.34", np.clip((b * .35 + g * .65) * np.array([1.18, .92, .74]) * .86, 0, 255).astype(np.uint8))   # 회상(푸른 톤)
wr("11.25", crop(rd("11.25"), 40, 24, 1840))
wr("3.8", crop(rd("3.8"), 330, 390, 1180))
x = rd("6.26")[60:1024, 100:1813]; wr("6.26", np.clip(255 * (cv2.resize(x, (1920, 1080)) / 255.) ** .62, 0, 255).astype(np.uint8))
# 뭉개진 글자
wr("1.17", soft(rd("1.17"), 850, 40, 1880, 420)); wr("7.26", soft(rd("7.26"), 330, 800, 700, 1080, 14)); wr("7.26", soft(cv2.imread(nm("7.26") + ".jpg"), 940, 880, 1240, 1080, 14))
im = rd("1.12"); wr("1.12", cv2.GaussianBlur(im, (0, 0), 5))
# 간판: 2.3 은 빈 간판, 2.5 는 '영숙주방'
s = rd("2.3"); K = 1920 / 620
def sign(text):
    im = s.copy(); m = np.zeros(im.shape[:2], np.uint8)
    for a in ((10, 8, 378, 158), (378, 8, 618, 50), (550, 50, 618, 150)): cv2.rectangle(m, (int(a[0] * K), int(a[1] * K)), (int(a[2] * K), int(a[3] * K)), 255, -1)
    gm = cv2.dilate((cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 128).astype(np.uint8) * 255, np.ones((29, 29), np.uint8)); m2 = cv2.bitwise_and(m, gm)
    small = cv2.resize(im, (480, 270)); im2 = cv2.resize(cv2.inpaint(small, cv2.resize(m2, (480, 270), interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA), (1920, 1080), interpolation=cv2.INTER_CUBIC)
    im2 = cv2.GaussianBlur(im2, (0, 0), 12); a = cv2.GaussianBlur(cv2.erode(m, np.ones((15, 15))), (0, 0), 6)[..., None] / 255.
    im = (im * (1 - a) + im2 * a).astype(np.uint8)
    if text:
        t = Image.new("L", (1920, 1080)); ImageDraw.Draw(t).text((605, 245), text, font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 262, index=1), fill=255, anchor="mm")
        q = cv2.GaussianBlur(np.array(t), (0, 0), 3)[..., None] / 255. * .9; im = (im * (1 - q) + np.array([30, 44, 60]) * q).astype(np.uint8)
    return im
wr("2.3", sign("")); wr("2.5", sign("영숙주방"))
# 영상 컷: 구간·속도 맞추기 (검은 보자기 영상은 그림에 바람 움직임을 넣어 만듦)
for k, ss, sp in (("1.1", 2.2, 1.0), ("1.2", 0.0, 1.0), ("1.11", 0.3, 1.25), ("6.16", 0.0, 1.0), ("11.10", 0.5, 1.3)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", f"hf_out/{k}.mp4", "-an", "-vf", f"setpts=PTS/{sp},fps=30,scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", nm(k) + ".mp4"], check=True)
# 다음 대사가 이어받을 정지 그림은 영상의 마지막 장면으로
for k in ("1.1", "1.2", "1.11", "6.16", "11.10"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", nm(k) + ".mp4", "-frames:v", "1", "-q:v", "2", nm(k) + ".jpg"], check=True)
c = rd("13.12"); H, W = c.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); box = np.zeros((H, W), np.uint8); cv2.fillPoly(box, [np.array([[6070 * 0 + 150, 140], [1500, 170], [1500, 800], [170, 800]])], 255)
x0, x1, y0, y1 = 150, 1490, 180, 830    # 천이 있는 영역
wx = np.clip(np.minimum(xx - x0 + 40, x1 + 40 - xx) / 140, 0, 1); wy = np.clip((yy - y0) / (y1 - y0), 0, 1.0) * np.clip((y1 + 150 - yy) / 150, 0, 1)
w = wx * wy ** 1.2
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", nm("13.12") + ".mp4"], stdin=subprocess.PIPE)
for f in range(210):
    t = f / 30; ph = xx / 210 - t * 2.3; gust = .75 + .25 * np.sin(t * .9)
    dy = w * gust * (17 * np.sin(ph) + 8 * np.sin(ph * 1.9 + 1)); dx = w * gust * (9 * np.sin(ph * .8 + yy / 170 + .6))
    z = 1.04 + .04 * f / 210; mx = (xx - W / 2) / z + W / 2; my = (yy - H / 2) / z + H / 2
    o = cv2.remap(c, (mx + cv2.remap(dx, mx, my, 1)).astype(np.float32), (my + cv2.remap(dy, mx, my, 1)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sh = 1 + .10 * cv2.remap((w * np.cos(ph)).astype(np.float32), mx, my, 1); p.stdin.write(np.clip(o * sh[..., None], 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ── 2차: 한 그림이 오래 이어지거나 말하는 사람과 화면이 다른 곳을 기존 그림으로 보강
from_img = lambda k: cv2.resize(cv2.imread(nm(k) + ".jpg"), (1920, 1080))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "5.6", "-i", "hf_out/1.1.mp4", "-frames:v", "1", "-vf", "scale=1920:1080:flags=lanczos", "-q:v", "2", nm("1.4") + ".jpg"], check=True)
FILL = {"1.5": ("5.1", None), "1.8": ("1.14", (160, 0, 1500)), "3.11": ("3.3", (250, 0, 1500)), "3.15": ("3.17", (120, 0, 1700)),
        "5.22": ("5.23", (0, 0, 1350)), "6.2": ("9.9", None), "8.13": ("8.8", (240, 0, 1450)), "8.14": ("8.18", (260, 0, 1600)), "8.24": ("8.21", (300, 0, 1500)),
        "9.6": ("9.3", (260, 0, 1500)), "9.13": ("9.11", (420, 0, 1450)), "9.20": ("9.18", (0, 0, 1300)), "11.21": ("11.12", (420, 0, 1450)), "11.30": ("11.32", (240, 0, 1450)),
        "12.15": ("12.7", None), "13.10": ("9.23", None), "13.11": ("13.17", (200, 0, 1600)),
        "13.21": ("8.21", None), "13.22": ("1.16", None), "13.23": ("10.18", None)}
for k, (src, c4) in FILL.items():
    im = rd(src); wr(k, crop(im, *c4) if c4 else im)
