"""힉스필드에서 참조 이미지(같은 얼굴 유지)를 받는 그림 모델을 찾는다. 첫 성공에서 멈춘다.
사용: python3 pipeline/hf_probe.py <참조 이미지 주소> <결과 jpg>"""
import json, sys, os
sys.argv_saved = list(sys.argv); ref, out = sys.argv[1], sys.argv[2]
sys.argv = ["x", "/tmp/_probe_job"]; os.makedirs("/tmp/_probe_job", exist_ok=True)
json.dump({"items": []}, open("/tmp/_probe_job/hf.json", "w"))
exec(open("pipeline/hf_gen.py").read().split("job = sys.argv[1]")[0])
P = "The same woman from the reference image, standing at a restaurant counter, smiling warmly, cinematic photo"
C = [
 ("/higgsfield-ai/soul/reference", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9", "resolution": "1080p"}),
 ("/higgsfield-ai/soul/character", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9"}),
 ("/nano-banana-pro/edit", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9", "resolution": "2k"}),
 ("/google/nano-banana-pro/edit", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9"}),
 ("/fal-ai/nano-banana-pro/edit", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9"}),
 ("/bytedance/seedream/v4.5/edit", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9"}),
 ("/bytedance/seedream/v4/edit", {"prompt": P, "image_urls": [ref], "aspect_ratio": "16:9"}),
 ("/higgsfield-ai/soul/cinema", {"prompt": P, "image_urls": [ref], "input_images": [ref], "aspect_ratio": "16:9", "resolution": "1080p", "batch_size": 1}),
]
for path, body in C:
    try:
        s = run(path, body, 600)
        print("결과", path, json.dumps(s, ensure_ascii=False)[:400], flush=True)
        if s.get("status") == "completed":
            u = (s.get("images") or [{}])[0].get("url")
            if u: fetch(u, out); print("성공", path, out); break
    except Exception as e:
        print("오류", path, str(e)[:300], flush=True)
