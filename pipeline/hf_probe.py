"""힉스필드 모델 경로마다 빈 요청을 보내 필요한 입력 이름(스키마 오류)을 확인한다. 비용 없음(오류만 받음)."""
import json, sys, os
sys.argv = ["x", "/tmp/_probe_job"]; os.makedirs("/tmp/_probe_job", exist_ok=True)
json.dump({"items": []}, open("/tmp/_probe_job/hf.json", "w"))
exec(open("pipeline/hf_gen.py").read().split("job = sys.argv[1]")[0])
P = ["/higgsfield-ai/soul/reference", "/higgsfield-ai/soul/character", "/higgsfield-ai/soul/cinema", "/higgsfield-ai/soul/standard",
     "/higgsfield-ai/soul/v2/standard", "/higgsfield-ai/soul/v2/character", "/higgsfield-ai/soul/v2/reference",
     "/google/nano-banana-pro/edit", "/google/nano-banana-pro", "/google/nano-banana/edit", "/google/nano-banana-2/edit",
     "/nano-banana-pro/edit", "/nano-banana-2/edit", "/bytedance/seedream/v4/edit", "/bytedance/seedream/v4.5/edit",
     "/bytedance/seedream/v5/edit", "/openai/gpt-image/edit", "/flux-pro/kontext", "/black-forest-labs/flux-kontext/pro"]
for p in P:
    for body in ({},):
        try:
            r = call("POST", p, {"prompt": "x", "zzz_probe": 1, "num_images": 0, "batch_size": 0, "resolution": "zzz"})
            print("응답", p, json.dumps(r)[:300], flush=True)
            try: call("POST", f"/requests/{r['request_id']}/cancel")
            except Exception as e: print("  취소", str(e)[:100])
        except Exception as e:
            print("오류", p, str(e)[:600], flush=True)
