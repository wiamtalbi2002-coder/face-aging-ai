import glob
import os

import cv2
import gradio as gr
import torch

torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))

from age_estimate import estimate_age
from pasteback import get_quad, paste_back
from sam_cpu import DET, age_faces, load_sam
from ui_content import (AGES, BENTO, BRAND, CSS, HEAD, IDLE_VERIFY, LANDING, STAGE_NAMES, TRUST_BODY,
                        TRUST_HEAD, results_html, stage_html, verify_html)

theme = gr.themes.Base(primary_hue="amber", secondary_hue="indigo", neutral_hue="zinc", radius_size="lg",
                       font=[gr.themes.GoogleFont("Inter"), "Segoe UI", "system-ui", "sans-serif"],
                       font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "Consolas", "monospace"]).set(
    body_background_fill="#0c0c10", body_background_fill_dark="#0c0c10",
    block_border_color_dark="#23232c",
    input_background_fill_dark="#1c1c24", block_label_background_fill_dark="#1c1c24",
    slider_color="#f5a524", slider_color_dark="#f5a524",
    background_fill_primary="#0c0c10", background_fill_primary_dark="#0c0c10",
    background_fill_secondary="#0c0c10", background_fill_secondary_dark="#0c0c10",
    block_background_fill="transparent", block_background_fill_dark="transparent",
    block_border_width="0px", block_padding="0px", block_shadow="none", block_shadow_dark="none",
    checkbox_background_color_selected_dark="#f5a524", checkbox_border_color_selected_dark="#f5a524",
)

CSS_FIX = """
.gradio-container, .gradio-container .main, .gradio-container .wrap, .gradio-container .contain, .app {background:#0c0c10 !important;}
.prose, .prose * {max-width:none !important;}
.hero {flex-wrap:nowrap !important;}
@media (max-width:1000px) {.hero {flex-wrap:wrap !important;}}
.hero h1 {font-size:clamp(44px,5.4vw,78px) !important; line-height:1.02 !important; margin:20px 0 0 !important; font-weight:800 !important; letter-spacing:-.045em !important;}
.thead h1, .rtitle h1 {font-weight:800 !important; letter-spacing:-.04em !important;}
#nav-tabs .tab-wrapper, #nav-tabs > div:first-child {border-bottom:1px solid #23232c !important; padding-bottom:10px !important; margin-bottom:8px !important;}
#nav-tabs .tab-container, #nav-tabs [role="tablist"] {justify-content:center !important; gap:6px !important; border:0 !important;}
#nav-tabs .tab-container button, #nav-tabs [role="tablist"] button {border:0 !important; border-radius:999px !important;
  padding:8px 18px !important; color:#a3a3ad !important; background:transparent !important; font-size:15px !important;}
#nav-tabs .tab-container button.selected, #nav-tabs [role="tablist"] button[aria-selected="true"] {background:#1c1c24 !important; color:#f4f4f6 !important;}
#nav-tabs button::after, #nav-tabs button.selected::after {display:none !important; height:0 !important;}
"""

FORCE_DARK = """() => { const u = new URL(window.location);
  if (u.searchParams.get('__theme') !== 'dark') { u.searchParams.set('__theme', 'dark'); window.location.href = u.href; } }"""

REC = cv2.FaceRecognizerSF.create("weights/face_recognition_sface_2021dec.onnx", "")


def embed(bgr):
    h, w = bgr.shape[:2]
    det = cv2.FaceDetectorYN.create(DET, "", (w, h), 0.5, 0.3, 5000)
    _, faces = det.detect(bgr)
    if faces is None or len(faces) == 0:
        return None
    return REC.feature(REC.alignCrop(bgr, max(faces, key=lambda f: f[2] * f[3])))


def identity(e1, e2):
    if e1 is None or e2 is None:
        return 0.0
    return float(REC.match(e1, e2, cv2.FaceRecognizerSF_FR_COSINE))


def chips(est_now, target):
    t = "child" if target < 10 else str(target)
    return (f'<div class="chips"><span class="chip">NOW · {est_now:.0f} ± 5</span><span class="chip then">THEN · {t}</span>'
            f'<span class="ai" style="align-self:center">AI-generated · plausible, not a prediction</span></div>')


def travel(image_rgb, consent, calibrate, progress=gr.Progress()):
    if image_rgb is None:
        raise gr.Error("Upload a photo or take one with the webcam first.")
    if not consent:
        raise gr.Error("Please confirm you have the consent of the person in the photo.")
    bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    scale = 1280 / max(bgr.shape[:2])
    if scale < 1:
        bgr = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    if lab[..., 0].mean() < 110:
        l, a_, b_ = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(l)
        bgr = cv2.convertScaleAbs(cv2.cvtColor(cv2.merge([l, a_, b_]), cv2.COLOR_LAB2BGR), alpha=1.1, beta=15)
        gr.Info("Dark photo detected: lighting corrected automatically. Tip: face the light.")
    orig = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    est_now, _ = estimate_age(bgr)
    quad = get_quad(bgr)
    if est_now is None or quad is None:
        raise gr.Error("No face found. Try a clear, front-facing photo.")
    ref = embed(bgr)
    cache = {"orig": orig, "now": est_now, "frames": {}}
    strip, rows = [], []

    def gen(a_in, a):
        _, outs = age_faces(bgr, [a_in])
        return paste_back(bgr, outs[0], quad, a)

    for a in progress.tqdm(AGES, desc="Travelling through time"):
        photo = gen(a, a)
        est, _ = estimate_age(photo)
        if calibrate and a >= 20 and est is not None and abs(est - a) > 4:
            photo2 = gen(max(0, a - (est - a)), a)
            est2, _ = estimate_age(photo2)
            if est2 is not None and abs(est2 - a) < abs(est - a):
                photo, est = photo2, est2
        est = est if est is not None else float(a)
        ident = identity(ref, embed(photo))
        rgb = cv2.cvtColor(photo, cv2.COLOR_BGR2RGB)
        cache["frames"][a] = (rgb, est, ident)
        rows.append((a, est))
        x0, y0 = quad.min(axis=0).astype(int)
        x1, y1 = quad.max(axis=0).astype(int)
        H, W = rgb.shape[:2]
        thumb = rgb[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]
        strip.append((thumb, ("childhood" if a < 10 else f"{a} · looks {est:.0f}")))
        yield (strip, cache, gr.update(value=a), (orig, rgb),
               verify_html(a, est, ident, rows, est_now), chips(est_now, a))


def slide(age, cache):
    if not cache or not cache.get("frames"):
        return gr.update(), gr.update(), gr.update()
    ready = sorted(cache["frames"])
    a = min(ready, key=lambda x: abs(x - age))
    rgb, est, ident = cache["frames"][a]
    rows = [(x, cache["frames"][x][1]) for x in ready]
    return (cache["orig"], rgb), verify_html(a, est, ident, rows, cache["now"]), chips(cache["now"], a)


with gr.Blocks(theme=theme, css=CSS + CSS_FIX, js=FORCE_DARK, head=HEAD, title="Chronos · your face through time") as demo:
    gr.HTML(BRAND)
    cache = gr.State({})
    with gr.Tabs(elem_id="nav-tabs") as tabs:

        with gr.Tab("Overview", id="home"):
            gr.HTML(LANDING)
            with gr.Row():
                cta = gr.Button("Start ageing a photo  →", elem_id="cta", size="lg", scale=0)
            gr.HTML(BENTO)

        with gr.Tab("Studio", id="studio"):
            with gr.Row(equal_height=False):
                with gr.Column(scale=3, min_width=260, elem_classes="panel"):
                    gr.HTML('<p class="step"><b>01</b> · PHOTO</p>')
                    img = gr.Image(show_label=False, type="numpy", sources=["upload", "webcam", "clipboard"], height=260)
                    gr.HTML('<p class="step"><b>02</b> · CONSENT</p>')
                    consent = gr.Checkbox(label="I am this person, or I have their permission. Nothing is stored.")
                    gr.HTML('<p class="step"><b>03</b> · OPTIONS</p>')
                    calibrate = gr.Checkbox(value=True, label="Self-correcting ages (about 2× slower)")
                    go = gr.Button("Travel through time", elem_id="go", size="lg")
                with gr.Column(scale=6, min_width=420, elem_classes="panel"):
                    chip_bar = gr.HTML(chips(0, 60).replace("NOW · 0 ± 5", "NOW · --"))
                    compare = gr.ImageSlider(show_label=False, type="numpy", height=440)
                    age_slider = gr.Slider(0, 80, value=60, step=10, label="Timeline · drag through a lifetime")
                    strip = gr.Gallery(show_label=False, columns=9, height=170, object_fit="cover", elem_id="strip")
                with gr.Column(scale=3, min_width=280, elem_classes="panel"):
                    verify = gr.HTML(IDLE_VERIFY)
            go.click(travel, [img, consent, calibrate], [strip, cache, age_slider, compare, verify, chip_bar])
            age_slider.change(slide, [age_slider, cache], [compare, verify, chip_bar])

        with gr.Tab("Results", id="results"):
            with gr.Column(elem_id="results-screen"):
                metric = gr.Radio(["Identity ↑", "Age error ↓"], value="Identity ↑", show_label=False, elem_id="metric")
                res = gr.HTML(results_html())
                grids = [g for g in sorted(glob.glob("outputs/grid_p*.jpg"))
                         if os.path.basename(g)[5:-4] in ("p048", "p047", "p062", "p039c", "p013c")]
                if grids:
                    gr.Gallery([(g, "rows: SAM · SelfAge · REAL · " + os.path.basename(g)[5:-4]) for g in grids],
                               show_label=False, columns=1, height="auto", object_fit="contain", elem_id="grids")
            metric.change(results_html, metric, res)

        with gr.Tab("Method & trust", id="trust"):
            gr.HTML(TRUST_HEAD)
            stage = gr.Radio(STAGE_NAMES, value=STAGE_NAMES[2], show_label=False, elem_id="stages")
            detail = gr.HTML(stage_html(STAGE_NAMES[2]))
            gr.HTML(TRUST_BODY)
            stage.change(stage_html, stage, detail)

    cta.click(lambda: gr.Tabs(selected="studio"), None, tabs)

if __name__ == "__main__":
    print("Loading models...")
    load_sam()
    demo.launch(inbrowser=True)



