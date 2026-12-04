"""Giao dien nho trong Colab (ipywidgets): dan prompt, chon phong cach/ti le, bam chay, tai zip.
Chay dong bo trong ham bam nut de thanh tien trinh cap nhat duoc trong Colab.
Muon dung giua chung: bam nut Stop cua o code (se nen zip nhung anh da tao)."""
import os, random, shutil, subprocess, sys, time

import ipywidgets as W
from IPython.display import display

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as G
from download import fetch
from models import MODELS
from naming import STYLES, build_name, parse_line, safe_project

OUT_DIR = os.path.join(G.COMFY_DIR, "output")
ZIP_BASE = "/content/output_zip"


def launch():
    prompts_box = W.Textarea(
        placeholder="Dan prompt vao day, moi dong 1 prompt...",
        layout=W.Layout(width="100%", height="260px"),
    )
    count = W.HTML("<b>0</b> prompt")
    project = W.Text(value="H1", description="Ten project:", layout=W.Layout(width="320px"))
    style = W.Dropdown(options=list(STYLES), value="Không thêm", description="Phong cach:",
                       layout=W.Layout(width="320px"))
    model = W.Dropdown(options=list(MODELS), description="Model:", layout=W.Layout(width="520px"))
    ratio = W.ToggleButtons(options=[("9:16 (doc)", "9:16"), ("16:9 (ngang)", "16:9")], description="Ti le:")
    steps = W.IntSlider(value=25, min=1, max=50, description="Steps:", continuous_update=False)
    negative = W.Text(value="blurry, low quality, watermark, text", description="Negative:",
                      layout=W.Layout(width="100%"))
    run_btn = W.Button(description="Bat dau tao", button_style="success", icon="play")
    dl_btn = W.Button(description="Tai zip ve may", button_style="info", icon="download", disabled=True)
    clear_btn = W.Button(description="Xoa lich su", button_style="warning", icon="trash")
    confirm_btn = W.Button(description="Xac nhan xoa prompt + anh (anh chua tai se mat)",
                           button_style="danger", icon="check", layout=W.Layout(display="none", width="auto"))
    cancel_btn = W.Button(description="Huy", icon="times", layout=W.Layout(display="none"))
    bar = W.IntProgress(min=0, max=1, value=0, layout=W.Layout(width="100%"))
    status = W.HTML("San sang.")
    log = W.Output()

    def entries():
        """[(so_thu_tu, bat_dau, ket_thuc, noi_dung), ...]"""
        out = []
        for l in prompts_box.value.splitlines():
            if not l.strip():
                continue
            num, t0, t1, text = parse_line(l)
            if text:
                out.append((num or len(out) + 1, t0, t1, text))
        return out

    def on_text(_):
        count.value = f"<b>{len(entries())}</b> prompt"

    prompts_box.observe(on_text, names="value")

    def on_model(_):
        steps.value = MODELS[model.value]["steps"]  # moi model co so steps khuyen nghi rieng

    model.observe(on_model, names="value")

    def say(msg):
        status.value = msg
        with log:
            print(msg, flush=True)

    def ensure_server():
        if G.server_alive():  # da co server dang chay tot -> dung lai
            return
        say("Dang khoi dong ComfyUI (khoang 1-2 phut lan dau)...")
        # tat server cu bi treo (neu co) de tranh trung cong 8188
        subprocess.run(["pkill", "-f", "main.py --listen 127.0.0.1 --port 8188"])
        time.sleep(4)
        G.start_server()

    def ensure_model(m):
        path = os.path.join(G.COMFY_DIR, "models", "checkpoints", m["file"])
        if os.path.exists(path) and os.path.getsize(path) >= m["min_bytes"]:
            return
        if shutil.disk_usage("/content").free < m["min_bytes"] * 1.2:
            raise RuntimeError("Khong du dung luong dia de tai model nay")
        say(f"Dang tai model {m['file']} (~{m['min_bytes'] / 1e9:.0f}GB), mat vai phut...")
        tmp = path + ".tmp"
        if os.path.exists(path):
            os.remove(path)
        ok = fetch(m["url"], tmp, lambda t: setattr(status, "value", f"Dang tai model {m['file']}: {t}"))
        if not ok or not os.path.exists(tmp) or os.path.getsize(tmp) < m["min_bytes"]:
            raise RuntimeError("Tai model that bai, thu bam Bat dau tao lai")
        os.replace(tmp, path)

    def on_run(_):
        es = entries()
        if not es:
            say("Chua co prompt nao.")
            return
        run_btn.disabled, dl_btn.disabled, clear_btn.disabled = True, True, True
        r, st, ng = ratio.value, steps.value, negative.value
        m = MODELS[model.value]
        style_text = STYLES[style.value]
        proj = safe_project(project.value)
        done = 0
        try:
            ensure_model(m)
            ensure_server()
            os.makedirs(OUT_DIR, exist_ok=True)
            for f in os.listdir(OUT_DIR):  # xoa anh cu de zip chi chua dot nay
                p = os.path.join(OUT_DIR, f)
                if os.path.isfile(p):
                    os.remove(p)
            w, h = G.SIZES[r]
            bar.max, bar.value = len(es), 0
            for n, (idx, t0, t1, text) in enumerate(es, 1):
                full = f"{style_text}, {text}" if style_text else text
                info = G.wait(G.queue(G.workflow(full, ng, w, h, random.randint(0, 2**32),
                                                 m["file"], st, m["cfg"], f"tmp_{n:03d}",
                                                 m["sampler"], m["scheduler"], m["latent"])))
                imgs = info.get("outputs", {}).get("9", {}).get("images", [])
                if not imgs:
                    raise RuntimeError("ComfyUI khong tra ve anh, xem /content/comfy.log")
                src = os.path.join(OUT_DIR, imgs[0].get("subfolder", ""), imgs[0]["filename"])
                name = build_name(proj, idx, t0, t1)
                os.replace(src, os.path.join(OUT_DIR, name))
                done = n
                bar.value = n
                say(f"Xong {n}/{len(es)}: {name}")
            say(f"Hoan tat {done}/{len(es)} anh. Bam 'Tai zip ve may'.")
        except KeyboardInterrupt:
            say(f"Da dung: {done}/{len(es)} anh. Bam 'Tai zip ve may'.")
        except Exception as e:
            say(f"Loi: {e}")
        finally:
            if os.path.isdir(OUT_DIR):
                shutil.make_archive(ZIP_BASE, "zip", OUT_DIR)
                dl_btn.disabled = False
            run_btn.disabled = False
            clear_btn.disabled = False

    def on_dl(_):
        with log:
            from google.colab import files
            files.download(ZIP_BASE + ".zip")

    def show_confirm(show):
        confirm_btn.layout.display = None if show else "none"
        cancel_btn.layout.display = None if show else "none"
        clear_btn.layout.display = "none" if show else None

    def on_clear(_):
        show_confirm(True)

    def on_cancel(_):
        show_confirm(False)

    def on_confirm(_):
        show_confirm(False)
        removed = 0
        if os.path.isdir(OUT_DIR):
            for f in os.listdir(OUT_DIR):
                p = os.path.join(OUT_DIR, f)
                if os.path.isfile(p):
                    os.remove(p)
                    removed += 1
        if os.path.exists(ZIP_BASE + ".zip"):
            os.remove(ZIP_BASE + ".zip")
        prompts_box.value = ""  # cap nhat luon o dem prompt
        bar.value = 0
        dl_btn.disabled = True
        log.clear_output()
        status.value = f"Da xoa prompt va {removed} anh. Cac cai dat khac giu nguyen."

    clear_btn.on_click(on_clear)
    confirm_btn.on_click(on_confirm)
    cancel_btn.on_click(on_cancel)
    run_btn.on_click(on_run)
    dl_btn.on_click(on_dl)

    display(W.VBox([
        W.HTML("<h3>ComfyUI batch</h3>"),
        prompts_box, count,
        W.HBox([project, style]),
        model,
        ratio, steps, negative,
        W.HBox([run_btn, dl_btn, clear_btn, confirm_btn, cancel_btn]), bar, status, log,
    ]))
