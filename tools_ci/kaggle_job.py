"""Image -> 3D on a free Kaggle T4 GPU (30 GPU h/week). Runs on GitHub Actions.

Picks the highest-priority figures/jobs/<name>.json that has a concept image but no model.glb,
builds a Kaggle script with the image embedded, pushes it as a GPU kernel, waits, downloads
model.glb into figures/out/<name>/. Geometry only (we print it; colour comes from paint).
Model: Tencent Hunyuan3D-2 shape (DiT v2-0). Env: KAGGLE_USERNAME, KAGGLE_KEY.
"""
import base64, glob, json, os, subprocess, sys, time, shutil

import re
USER = os.environ.get("KAGGLE_OWNER", "aisaasavran").strip()  # real Kaggle handle (secret name may differ)
SLUG = "shiftbots-3d"
REF = f"{USER}/{SLUG}"


def sh(*a, check=True):
    print("+", " ".join(a), flush=True)
    r = subprocess.run(a, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-3000:], flush=True)
    if check and r.returncode:
        raise SystemExit(f"command failed: {a}")
    return r.stdout


def pick():
    jobs = sorted(glob.glob("figures/jobs/*.json"), key=lambda p: (json.load(open(p)).get("priority", 9), p))
    for p in jobs:
        name = os.path.splitext(os.path.basename(p))[0]
        out = os.path.join("figures", "out", name)
        con = glob.glob(os.path.join(out, "concept.*"))
        if con and not os.path.exists(os.path.join(out, "model.glb")):
            return name, json.load(open(p)), con[0], out
    return None


KERNEL = r'''
import base64, io, os, subprocess, sys, time
t0 = time.time()
def run(c):
    print(">>", c, flush=True); subprocess.run(c, shell=True, check=True)
run("git clone --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2 /kaggle/temp/h3d")
os.chdir("/kaggle/temp/h3d")
run("pip install -q diffusers einops omegaconf trimesh pymeshlab pygltflib accelerate rembg onnxruntime opencv-python-headless")
run("pip install -q --no-deps -e .")
sys.path.insert(0, "/kaggle/temp/h3d")
import torch
from PIL import Image
from hy3dgen.rembg import BackgroundRemover
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline, FaceReducer, FloaterRemover, DegenerateFaceRemover
img = Image.open(io.BytesIO(base64.b64decode(IMG_B64))).convert("RGB")
img = BackgroundRemover()(img)
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained("tencent/Hunyuan3D-2", subfolder="hunyuan3d-dit-v2-0", use_safetensors=True)
mesh = pipe(image=img, num_inference_steps=50, octree_resolution=384, num_chunks=20000,
            generator=torch.manual_seed(SEED), output_type="trimesh")[0]
mesh = FloaterRemover()(mesh); mesh = DegenerateFaceRemover()(mesh)
mesh.export("/kaggle/working/model.glb")
print("DONE faces", len(mesh.faces), "sec", int(time.time() - t0), flush=True)
'''


def main():
    job = pick()
    if not job:
        print("no pending job with a concept image"); return
    name, j, con, out = job
    print("job:", name, con)
    from PIL import Image
    im = Image.open(con).convert("RGB"); im.thumbnail((1024, 1024))
    os.makedirs("/tmp/k", exist_ok=True); im.save("/tmp/k/c.png")
    b64 = base64.b64encode(open("/tmp/k/c.png", "rb").read()).decode()
    d = "/tmp/kernel"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    code = f"IMG_B64 = {b64!r}\nSEED = {int(j.get('seed', 7))}\n" + KERNEL
    open(os.path.join(d, "run.py"), "w").write(code)
    json.dump({"id": REF, "title": SLUG, "code_file": "run.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "enable_internet": True,
               "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
    global REF
    if os.environ.get("FETCH_ONLY") != "1":
        o = sh("kaggle", "kernels", "push", "-p", d)
        m = re.search(r"kaggle\.com/code/([^/\s]+)/([^/\s]+)", o)
        if m: REF = m.group(1) + "/" + m.group(2)
    print("kernel:", REF)
    status = ""
    for _ in range(150):  # up to ~75 min
        time.sleep(30)
        status = sh("kaggle", "kernels", "status", REF, check=False).lower()
        if any(s in status for s in ("complete", "error", "cancel")):
            break
    od = "/tmp/kout"; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    sh("kaggle", "kernels", "output", REF, "-p", od, check=False)
    logs = [p for p in glob.glob(od + "/*") if p.endswith((".log", ".txt"))]
    tail = open(logs[0], errors="ignore").read()[-4000:] if logs else ""
    os.makedirs(out, exist_ok=True)
    if os.path.exists(od + "/model.glb"):
        shutil.copy(od + "/model.glb", os.path.join(out, "model.glb"))
        msg = "kaggle hunyuan3d ok"
    else:
        msg = "kaggle FAILED: " + status + "\n" + tail
    open(os.path.join(out, "log.txt"), "w").write(msg)
    print(msg)


if __name__ == "__main__":
    main()
