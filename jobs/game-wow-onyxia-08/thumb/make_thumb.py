# 오닉시아 1분 공략 썸네일 (1080x1920). 배경: 깊은 숨 장면, 글자는 가운데 안전 영역
import sys; sys.path.insert(0, "pipeline")
from PIL import Image, ImageDraw, ImageEnhance
import importlib.util
src = open("pipeline/science_thumb_style.py", encoding="utf-8").read().split("# 롱폼")[0]
ns = {}; exec(src, ns)
f, shadow_text, pill, AM, CY = ns["f"], ns["shadow_text"], ns["pill"], ns["AM"], ns["CY"]
bg, out = sys.argv[1], sys.argv[2]
im = Image.open(bg).convert("RGB").resize((1080, 1920))
# 배경 장면을 아래쪽으로 키워 배치
crop = im.crop((60, 250, 1020, 1110)).resize((1200, 1075))
base = Image.new("RGB", (1080, 1920), (11, 20, 38)); base.paste(crop, (-60, 790))
base = ImageEnhance.Brightness(base).enhance(0.9).convert("RGBA")
d = ImageDraw.Draw(base)
for y in range(0, 1000):
    a = 230 if y < 700 else int(230 * (1 - (y - 700) / 300) ** 1.5)
    d.line([(0, y), (1080, y)], fill=(6, 10, 22, a))
base = Image.alpha_composite(Image.new("RGBA", base.size), base)
pill(base, 300, 300, "WOW FOREVER · 레이드 공략", 32)
shadow_text(base, (540, 430), "오닉시아", f("Black", 210), (255, 255, 255, 255), anchor="ma")
# 1분 공략 칩
d = ImageDraw.Draw(base); ft = f("Black", 150); w = d.textlength("1분 공략", font=ft)
x0 = 540 - w / 2 - 50; y0 = 700
d.rounded_rectangle((x0, y0, x0 + w + 100, y0 + 200), radius=40, fill=(20, 14, 10, 235), outline=AM + (255,), width=8)
d.text((540, y0 + 100), "1분 공략", font=ft, fill=AM + (255,), anchor="mm")
shadow_text(base, (540, 960), "깊은 숨 한 번에 전멸 주의", f("Bold", 62), (255, 120, 100, 255), anchor="ma")
base.convert("RGB").save(out, quality=93)
