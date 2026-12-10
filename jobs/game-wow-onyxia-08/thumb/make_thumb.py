# 오닉시아 1분 공략 썸네일 (1080x1920). 배경: 깊은 숨 장면, 글자는 가운데 안전 영역
import sys; sys.path.insert(0, "pipeline")
from PIL import Image, ImageDraw, ImageEnhance
import importlib.util
src = open("pipeline/science_thumb_style.py", encoding="utf-8").read().split("# 롱폼")[0]
ns = {}; exec(src, ns)
f, shadow_text, pill, AM, CY = ns["f"], ns["shadow_text"], ns["pill"], ns["AM"], ns["CY"]
bg, out = sys.argv[1], sys.argv[2]
im = Image.open(bg).convert("RGB")   # 실제 오닉시아 장면 (1280x720)
crop = im.crop((470, 60, 1230, 720)).resize((1150, 999))
crop = ImageEnhance.Contrast(ImageEnhance.Color(crop).enhance(1.15)).enhance(1.1)
base = Image.new("RGB", (1080, 1920), (11, 8, 6)); base.paste(crop, (-35, 921))
base = base.convert("RGBA")
ov = Image.new("RGBA", base.size); d = ImageDraw.Draw(ov)
for y in range(0, 1160):
    a = 235 if y < 900 else int(235 * (1 - (y - 900) / 260) ** 1.4)
    d.line([(0, y), (1080, y)], fill=(10, 7, 6, a))
base = Image.alpha_composite(base, ov)
pill(base, 300, 300, "WOW FOREVER · 레이드 공략", 32)
shadow_text(base, (540, 430), "오닉시아", f("Black", 210), (255, 255, 255, 255), anchor="ma")
# 1분 공략 칩
d = ImageDraw.Draw(base); ft = f("Black", 150); w = d.textlength("1분 공략", font=ft)
x0 = 540 - w / 2 - 50; y0 = 700
d.rounded_rectangle((x0, y0, x0 + w + 100, y0 + 200), radius=40, fill=(20, 14, 10, 235), outline=AM + (255,), width=8)
d.text((540, y0 + 100), "1분 공략", font=ft, fill=AM + (255,), anchor="mm")
shadow_text(base, (540, 960), "깊은 숨 한 번에 전멸 주의", f("Bold", 62), (255, 120, 100, 255), anchor="ma")
base.convert("RGB").save(out, quality=93)
