"""Lists public Hugging Face Spaces for image->3D and FLUX with their hardware, so we can use
ones that do not run on ZeroGPU (no per-user daily quota). Writes figures/out/_hfscan.json."""
import json, os, requests
H = {"Authorization": "Bearer " + os.environ["HF_TOKEN"]} if os.environ.get("HF_TOKEN") else {}
res = {}
for q in ["TRELLIS", "image-to-3d", "image to 3D", "FLUX.1-schnell", "Hunyuan3D", "TripoSR", "3D generation"]:
    r = requests.get("https://huggingface.co/api/spaces", params={"search": q, "sort": "likes", "limit": 60, "full": "true"}, headers=H, timeout=60)
    for s in r.json():
        rt = s.get("runtime") or {}
        hw = (rt.get("hardware") or {}).get("current")
        res[s["id"]] = {"q": q, "likes": s.get("likes"), "stage": rt.get("stage"), "hw": hw, "sdk": s.get("sdk"),
                        "license": (s.get("cardData") or {}).get("license")}
os.makedirs("figures/out", exist_ok=True)
json.dump(res, open("figures/out/_hfscan.json", "w"), indent=1)
print(len(res))
