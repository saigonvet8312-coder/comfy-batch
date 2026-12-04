import argparse, json, os, random, shutil, subprocess, sys, time, urllib.request, uuid

SERVER = "http://127.0.0.1:8188"
COMFY_DIR = "/content/ComfyUI"
SIZES = {"9:16": (768, 1344), "16:9": (1344, 768)}  # hop voi SDXL


def server_alive():
    try:
        urllib.request.urlopen(f"{SERVER}/system_stats", timeout=5)
        return True
    except Exception:
        return False


def start_server():
    proc = subprocess.Popen(
        [sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188"],
        cwd=COMFY_DIR, stdout=open("/content/comfy.log", "w"), stderr=subprocess.STDOUT,
    )
    for _ in range(100):
        if server_alive():
            return
        if proc.poll() is not None:  # ComfyUI thoat som -> bao loi ngay, kem log
            tail = "".join(open("/content/comfy.log", errors="ignore").readlines()[-12:])
            raise RuntimeError("ComfyUI thoat som:\n" + tail)
        time.sleep(3)
    raise RuntimeError("Server ComfyUI khong khoi dong duoc sau 5 phut, xem /content/comfy.log")


def workflow(prompt, negative, w, h, seed, ckpt, steps, cfg, prefix,
             sampler="euler", scheduler="normal", latent="EmptyLatentImage"):
    return {
        "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "5": {"class_type": latent, "inputs": {"width": w, "height": h, "batch_size": 1}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["4", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["4", 1]}},
        "3": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler, "scheduler": scheduler,
            "denoise": 1, "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0],
            "latent_image": ["5", 0]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": prefix, "images": ["8", 0]}},
    }


def queue(wf):
    data = json.dumps({"prompt": wf, "client_id": str(uuid.uuid4())}).encode()
    req = urllib.request.Request(f"{SERVER}/prompt", data=data, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())["prompt_id"]


def wait(pid):
    while True:
        hist = json.loads(urllib.request.urlopen(f"{SERVER}/history/{pid}").read())
        if pid in hist:
            return hist[pid]
        time.sleep(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", choices=SIZES.keys(), required=True, help="9:16 hoac 16:9")
    ap.add_argument("--prompts", default="prompts.txt")
    ap.add_argument("--ckpt", default="sdxl.safetensors")
    ap.add_argument("--steps", type=int, default=25)
    ap.add_argument("--cfg", type=float, default=7)
    ap.add_argument("--negative", default="blurry, low quality, watermark, text")
    ap.add_argument("--out", default="/content/output_zip")
    args = ap.parse_args()

    prompts = [l.strip() for l in open(args.prompts, encoding="utf-8") if l.strip()]
    w, h = SIZES[args.ratio]
    tag = args.ratio.replace(":", "x")

    start_server()
    for i, p in enumerate(prompts, 1):
        prefix = f"img_{i:03d}_{tag}"
        wait(queue(workflow(p, args.negative, w, h, random.randint(0, 2**32), args.ckpt,
                            args.steps, args.cfg, prefix)))
        print(f"Xong {i}/{len(prompts)} ({args.ratio})", flush=True)

    shutil.make_archive(args.out, "zip", os.path.join(COMFY_DIR, "output"))
    print("Da nen:", args.out + ".zip")


if __name__ == "__main__":
    main()
