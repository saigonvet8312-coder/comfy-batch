"""Giao dien nho trong Colab (ipywidgets): dan prompt, chon ti le, bam chay, tai zip.
Khong can tunnel hay link ngoai, chay ngay trong notebook."""
import os, random, shutil, sys, threading

import ipywidgets as W
from IPython.display import display

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as G

OUT_DIR = os.path.join(G.COMFY_DIR, "output")
ZIP_BASE = "/content/output_zip"
_state = {"server": False, "stop": False, "running": False}


def launch(ckpt="sdxl.safetensors"):
    prompts_box = W.Textarea(
        placeholder="Dan prompt vao day, moi dong 1 prompt...",
        layout=W.Layout(width="100%", height="260px"),
    )
    count = W.HTML("<b>0</b> prompt")
    ratio = W.ToggleButtons(options=[("9:16 (doc)", "9:16"), ("16:9 (ngang)", "16:9")], description="Ti le:")
    steps = W.IntSlider(value=25, min=10, max=50, description="Steps:", continuous_update=False)
    negative = W.Text(value="blurry, low quality, watermark, text", description="Negative:",
                      layout=W.Layout(width="100%"))
    run_btn = W.Button(description="Bat dau tao", button_style="success", icon="play")
    stop_btn = W.Button(description="Dung", button_style="danger", icon="stop", disabled=True)
    dl_btn = W.Button(description="Tai zip ve may", button_style="info", icon="download", disabled=True)
    bar = W.IntProgress(min=0, max=1, value=0, layout=W.Layout(width="100%"))
    status = W.HTML("San sang.")
    log = W.Output()

    def lines():
        return [l.strip() for l in prompts_box.value.splitlines() if l.strip()]

    def on_text(_):
        count.value = f"<b>{len(lines())}</b> prompt"

    prompts_box.observe(on_text, names="value")

    def worker(prompts, r, st, ng):
        try:
            if not _state["server"]:
                status.value = "Dang khoi dong ComfyUI (khoang 1-2 phut lan dau)..."
                G.start_server()
                _state["server"] = True
            os.makedirs(OUT_DIR, exist_ok=True)
            for f in os.listdir(OUT_DIR):  # xoa anh cu de zip chi chua dot nay
                p = os.path.join(OUT_DIR, f)
                if os.path.isfile(p):
                    os.remove(p)
            w, h = G.SIZES[r]
            tag = r.replace(":", "x")
            bar.max, bar.value = len(prompts), 0
            for i, p in enumerate(prompts, 1):
                if _state["stop"]:
                    break
                prefix = f"img_{i:03d}_{tag}"
                G.wait(G.queue(G.workflow(p, ng, w, h, random.randint(0, 2**32), ckpt, st, 7, prefix)))
                bar.value = i
                status.value = f"Xong {i}/{len(prompts)} ({r})"
            shutil.make_archive(ZIP_BASE, "zip", OUT_DIR)
            done = bar.value
            status.value = f"{'Da dung' if _state['stop'] else 'Hoan tat'}: {done}/{len(prompts)} anh. Bam 'Tai zip ve may'."
            dl_btn.disabled = False
        except Exception as e:
            status.value = f"Loi: {e}"
        finally:
            _state["running"] = False
            run_btn.disabled = False
            stop_btn.disabled = True

    def on_run(_):
        ps = lines()
        if not ps:
            status.value = "Chua co prompt nao."
            return
        if _state["running"]:
            return
        _state.update(running=True, stop=False)
        run_btn.disabled, stop_btn.disabled, dl_btn.disabled = True, False, True
        threading.Thread(target=worker, args=(ps, ratio.value, steps.value, negative.value), daemon=True).start()

    def on_stop(_):
        _state["stop"] = True
        status.value = "Dang dung sau anh hien tai..."

    def on_dl(_):
        with log:
            log.clear_output()
            from google.colab import files
            files.download(ZIP_BASE + ".zip")

    run_btn.on_click(on_run)
    stop_btn.on_click(on_stop)
    dl_btn.on_click(on_dl)

    display(W.VBox([
        W.HTML("<h3>ComfyUI batch</h3>"),
        prompts_box, count, ratio, steps, negative,
        W.HBox([run_btn, stop_btn, dl_btn]), bar, status, log,
    ]))
