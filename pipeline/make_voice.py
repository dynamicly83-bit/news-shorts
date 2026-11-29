"""jobs/<작업>/voice.json 의 lines 를 HeyGen 목소리로 만들어 jobs/<작업>/voice/voice_NN.wav 로 저장.
voice.json: {"voice_env": "NEWS_VOICE_ID"(선택), "lines": ["문장1", "문장2", ...]}
게임 쇼츠처럼 화면 편집을 따로 하는 작업에서 목소리만 필요할 때 쓴다."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_video import tts

job = pathlib.Path(sys.argv[1])
cfg = json.loads((job / "voice.json").read_text(encoding="utf-8"))
out = job / "voice"; out.mkdir(exist_ok=True)
for n, line in enumerate(cfg["lines"], 1):
    p = out / f"voice_{n:02d}.wav"
    if not p.exists():
        tts(line, p, cfg.get("voice_env", "NEWS_VOICE_ID"), cfg.get("language", "ko"))
        print("만듦", p)
