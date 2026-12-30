import os
__file__ = os.path.abspath("render.py"); exec(open("render.py").read().split("if __name__")[0])
from PIL import Image, ImageEnhance, ImageFilter
def bg(f, ss, crop, w, h):
    p = "/tmp/mg/t.png"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(ss), "-i", C + f, "-frames:v", "1", p]); i = Image.open(p).convert("RGB"); W, H = i.size; x, y, c = crop; ch = c * W * h / w; i = i.crop((int(x * W), int(y * H), int(x * W + c * W), int(y * H + ch))).resize((w, h), Image.LANCZOS); a = np.array(i) / 255.
    g = 1.0
    while g < 3 and (a ** (1 / g)).mean() < .5: g += .05
    i = Image.fromarray((np.clip(a ** (1 / g), 0, 1) * 255).astype(np.uint8)); return ImageEnhance.Color(i).enhance(1.35).convert("RGBA")
im = bg("O5vzOHxUlOQ_00210_00755.mp4", 24, (.26, .1, .47), 1280, 720); im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
R.pill(d, 640, 78, "비전 법사 전투 기록 분석", font("Black", 52), (25, 110, 215))
T_(d, 640, 225, "딜사이클은 비슷한데", 128, WHT, sw=14, mw=1220); T_(d, 640, 385, "왜 나만 딜이 낮지?", 146, GOLD, sw=15, mw=1240)
for i, (n, v, c) in enumerate((("상위", 958, GRN), ("하위", 780, RED))):
    y = 520 + i * 98; T_(d, 175, y, n, 66, c, sw=8); bar(d, 270, y - 38, 790 * v / 958, 76, 1, c); T_(d, 270 + 790 * v / 958 + 105, y, str(v), 80, WHT, sw=9)
im.convert("RGB").save(J + "/thumb.jpg", quality=93)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", "0.5", "-i", OUT + "/S00.mp4", "-frames:v", "1", "-q:v", "2", J + "/thumb_short.jpg"])
