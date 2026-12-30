"""썸네일: 전체 게임 화면 위에 카드 하나. 쇼츠 썸네일은 쇼츠 첫 화면"""
import render as m
from render import *
p = P(1280, 720); p.t(56, 92, "비전 법사 전투 기록 분석", 38, BLU); p.t(56, 205, "딜사이클은", 118, w="ExtraBold"); p.t(56, 330, "비슷한데", 118, w="ExtraBold"); p.t(56, 462, "왜 딜이 낮지?", 124, COR, w="ExtraBold", mw=700)
for i, (n, v, c) in enumerate((("상위", 958, BLU), ("하위", 780, COR))): y = 580 + i * 72; p.t(56, y, n, 40, c); p.bar(150, y - 17, 440, 34, v / 958, c); p.t(610, y, str(v), 58, w="ExtraBold")
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", "576", "-i", C + H1, "-vf", "crop=954:536:0:0,scale=1280:720:flags=lanczos,unsharp=5:5:0.7,eq=gamma=1.35:saturation=1.2", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
o = Image.frombytes("RGB", (1280, 720), raw).convert("RGBA"); q = p.im.resize((1280, 720), Image.LANCZOS).crop((24, 40, 744, 710)).resize((645, 600), Image.LANCZOS).convert("RGB"); o.alpha_composite(plate(685, 640), (0, 0), (30, 20)); o.paste(q, (50, 60)); o.convert("RGB").save(J + "/thumb.jpg", quality=95); still(True, 0, .5).save(J + "/thumb_short.jpg", quality=95)
