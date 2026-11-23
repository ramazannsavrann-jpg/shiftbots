"""Runs on GitHub Actions. For every figures/jobs/<name>.json without figures/out/<name>/model.glb:
1) concept image with FLUX.1-schnell (or use 'image' path given in the job)
2) image -> 3D GLB with TRELLIS.2 (fallback: trellis-community/TRELLIS)
HF token comes from the HF_TOKEN repository secret; it is never written anywhere."""
import glob, json, os, shutil, sys, traceback
from gradio_client import Client, handle_file

TOK = os.environ.get("HF_TOKEN")
TRIPO = os.environ.get("TRIPO_API_KEY")
if not TOK and not TRIPO:
    sys.exit("no HF_TOKEN / TRIPO_API_KEY secret")


def to3d_tripo(img, out):
    """Tripo OpenAPI: upload image -> image_to_model task -> poll -> download GLB."""
    import time, requests
    H = {"Authorization": f"Bearer {TRIPO}"}
    from PIL import Image
    png = os.path.join(out, "_input.png"); Image.open(img).convert("RGB").save(png); img = png; ext = "png"
    with open(img, "rb") as f:
        up = requests.post("https://api.tripo3d.ai/v2/openapi/upload", headers=H, files={"file": (os.path.basename(img), f, f"image/{ext}")}).json()
    if "data" not in up:
        raise RuntimeError("tripo upload error: " + json.dumps(up)[:500])
    tok = up["data"]["image_token"]
    body = {"type": "image_to_model", "file": {"type": "png", "file_token": tok}}
    task = requests.post("https://api.tripo3d.ai/v2/openapi/task", headers={**H, "Content-Type": "application/json"}, json=body).json()
    if "data" not in task:
        raise RuntimeError("tripo task error: " + json.dumps(task)[:500])
    tid = task["data"]["task_id"]
    for _ in range(120):
        time.sleep(10)
        st = requests.get(f"https://api.tripo3d.ai/v2/openapi/task/{tid}", headers=H).json()["data"]
        if st["status"] in ("success", "failed", "cancelled", "banned", "expired"):
            break
    if st["status"] != "success":
        raise RuntimeError("tripo " + st["status"])
    o = st.get("output", {})
    url = o.get("pbr_model") or o.get("model") or o.get("base_model")
    r = requests.get(url, timeout=300); open(os.path.join(out, "model.glb"), "wb").write(r.content)


def concept(prompt, seed, out):
    c = Client("black-forest-labs/FLUX.1-schnell", token=TOK, verbose=False)
    r, _ = c.predict(prompt=prompt, seed=seed, randomize_seed=False, width=1024, height=1024,
                     num_inference_steps=4, api_name="/infer")
    src = r if isinstance(r, str) else r["path"]
    dst = os.path.join(out, "concept" + os.path.splitext(src)[1]); shutil.copy(src, dst); return dst


def to3d_v2(img, seed, out):
    c = Client("microsoft/TRELLIS.2", token=TOK, verbose=False)
    c.predict(api_name="/start_session")
    pre = c.predict(handle_file(img), api_name="/preprocess_image")
    c.predict(image=handle_file(pre if isinstance(pre, str) else pre["path"]), seed=seed, api_name="/image_to_3d")
    glb, dl = c.predict(decimation_target=300000, texture_size=2048, api_name="/extract_glb")
    src = dl if isinstance(dl, str) else (dl or {}).get("path") or glb
    shutil.copy(src, os.path.join(out, "model.glb"))


def to3d_v1(img, seed, out):
    c = Client("trellis-community/TRELLIS", token=TOK, verbose=False)
    c.predict(api_name="/start_session")
    res = c.predict(image=handle_file(img), multiimages=[], seed=seed, ss_guidance_strength=7.5, ss_sampling_steps=12,
                    slat_guidance_strength=3.0, slat_sampling_steps=12, multiimage_algo="stochastic",
                    mesh_simplify=0.9, texture_size=1024, api_name="/generate_and_extract_glb")
    paths = [r if isinstance(r, str) else (r or {}).get("path") for r in (res if isinstance(res, (list, tuple)) else [res])]
    glb = [p for p in paths if p and p.endswith(".glb")][0]
    shutil.copy(glb, os.path.join(out, "model.glb"))


# One 3D attempt per run: the free ZeroGPU quota only covers ~1 model a day.
# Lower "priority" runs first (default 9), then by name.
_jobs = sorted(glob.glob("figures/jobs/*.json"), key=lambda p: (json.load(open(p)).get("priority", 9), p))
for job in _jobs:
    name = os.path.splitext(os.path.basename(job))[0]
    out = os.path.join("figures", "out", name); os.makedirs(out, exist_ok=True)
    j = json.load(open(job)); seed = int(j.get("seed", 7)); log = []
    if os.path.exists(os.path.join(out, "model.glb")):
        continue
    if j.get("concept_only") and glob.glob(os.path.join(out, "concept.*")):
        continue
    if j.get("concept_only") and not TOK:
        continue
    if not j.get("image") and glob.glob(os.path.join(out, "concept.*")):
        j["image"] = glob.glob(os.path.join(out, "concept.*"))[0]
    try:
        img = j.get("image") or concept(j["prompt"], seed, out)
        if j.get("concept_only"):
            print(name, "concept only"); continue
        engine = j.get("engine", "tripo" if TRIPO else "trellis")
        if engine == "tripo" and TRIPO:
            to3d_tripo(img, out); log.append("tripo ok")
        else:
            try:
                to3d_v2(img, seed, out); log.append("trellis2 ok")
            except Exception as e:
                log.append("trellis2 failed: " + repr(e)[:400]); to3d_v1(img, seed, out); log.append("trellis1 ok")
    except Exception as e:
        log.append("FAILED: " + traceback.format_exc()[-1500:])
    open(os.path.join(out, "log.txt"), "w").write("\n".join(log)); print(name, log)
    if not j.get("concept_only"):
        break  # quota spent on this job; others wait for the next run
