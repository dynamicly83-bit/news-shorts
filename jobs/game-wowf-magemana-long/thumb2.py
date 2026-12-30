"""썸네일 '마나 부족 없이': 전체 게임 화면 + 큰 글씨 + 마나 막대"""
import render as m
from render import *
W, H, Z = 1280, 720, 2
def bg(ss, f=H1, crop="954:536:0:0", g=1.4):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-i", C + f, "-vf", f"crop={crop},scale={W*Z}:{H*Z}:flags=lanczos,unsharp=5:5:0.7,eq=gamma={g}:saturation=1.3", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W * Z, H * Z), raw).convert("RGBA")
def txt(o, x, y, s, z, c, anchor="lm", w="ExtraBold", sh=True):
    f = F(w, 10).font_variant(size=z * Z)
    if sh:
        q = Image.new("L", o.size, 0); ImageDraw.Draw(q).text((x * Z, (y + 4) * Z), s, font=f, fill=230, anchor=anchor, stroke_width=5 * Z); l = Image.new("RGBA", o.size, (10, 14, 40, 0)); l.putalpha(q.filter(ImageFilter.GaussianBlur(7 * Z))); o.alpha_composite(l)
    ImageDraw.Draw(o).text((x * Z, y * Z), s, font=f, fill=c, anchor=anchor); return f.getlength(s) / Z
def bar(o, x, y, w, h, p, c, back=(255, 255, 255, 235)):
    d = ImageDraw.Draw(o); d.rounded_rectangle([v * Z for v in (x, y, x + w, y + h)], h * Z // 2, fill=back); d.rounded_rectangle([v * Z for v in (x + 6, y + 6, x + 6 + max(h - 12, (w - 12) * p), y + h - 6)], (h - 12) * Z // 2, fill=c)
def B():   # 카드 + 막대 두 개
    o = bg(27.5, g=1.3); pl = plate(760, 640).resize((880 * Z, 760 * Z), Image.LANCZOS); o.alpha_composite(pl, (0, 0), ((60 - 30) * Z, (60 - 40) * Z))
    t = lambda *a, **k: txt(o, *a, sh=False, **k)
    t(80, 148, "마나 부족 없이", 116, NAVY); t(80, 290, "끝까지 딜!", 156, BLU)
    for y, n, p, c in ((430, "그냥 치면", .06, COR), (560, "이렇게 치면", .62, BLU)):
        t(80, y, n, 38, c, w="Bold"); bar(o, 80, y + 30, 660, 50, p, c, (226, 230, 240, 255))
    ImageDraw.Draw(o).rounded_rectangle([v * Z for v in (850, 566, 1240, 680)], 28 * Z, fill=(20, 24, 44, 255)); ic = Image.open('/tmp/rt/ic/ri_classicon_mage.jpg').convert('RGB').resize((82 * Z, 82 * Z), Image.LANCZOS); mk = Image.new('L', ic.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, ic.width, ic.height), 16 * Z, fill=255); o.paste(ic, (868 * Z, 582 * Z), mk); txt(o, 970, 622, '비전 법사', 62, (255, 255, 255), sh=False)
    return o
NAVY = (20, 24, 44)
if __name__ == "__main__": B().convert("RGB").resize((W, H), Image.LANCZOS).save(J + "/thumb.jpg", quality=95)
