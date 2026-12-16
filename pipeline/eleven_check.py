#!/usr/bin/env python3
"""ElevenLabs 키 확인 + 사연극장 해설 목소리 자동 배정 (짧은 한 문장만 만들어 크레딧을 거의 안 씀)"""
import json, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEYGEN_API_KEY", "x")
import senior_longform as S  # noqa: E402

sub = S.eleven_call("GET", "/v1/user/subscription")
print("요금제:", sub.get("tier"), "남은 크레딧:", sub.get("character_limit", 0) - sub.get("character_count", 0))
v = S.eleven_pick({"name": "해설(50)", "gender": "female", "age": 52, "fixed": "narrator"}, set())
out = pathlib.Path("jobs/eleven-check"); out.mkdir(parents=True, exist_ok=True)
m = S.tts_eleven("안녕하세요, 사연극장입니다.", out / "narrator_turbo.mp3", v["voice_id"], 1.0, "eleven_v4_turbo")
print("생성 모델:", m, "목소리:", v)
