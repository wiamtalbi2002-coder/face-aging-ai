import glob
import os

import cv2
import gradio as gr

from age_estimate import estimate_age
from sam_cpu import age_faces, load_sam

AGES = [0, 5, 10, 20, 30, 40, 50, 60, 70, 80]
DISCLAIMER = ("⚠️ **AI-generated images.** They show a *plausible* appearance, not a prediction of how "
              "this person really looked or will look. Photos are processed in memory and never stored.")


def run(image_rgb, ages):
    if image_rgb is None:
        return "Please upload a photo.", []
    if not ages:
        return "Pick at least one target age.", []
    bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    age, gender = estimate_age(bgr)
    if age is None:
        return "No face found. Try a clear, front-facing photo.", []
    ages = sorted(int(a) for a in ages)
    aligned, outs = age_faces(bgr, ages)
    if aligned is None:
        return f"Estimated age: **{age:.1f}** ({gender}) — but the face could not be aligned for aging.", []
    gallery = [(aligned, f"input (≈{age:.0f})")] + [(im, f"age {a}") for im, a in zip(outs, ages)]
    return f"### Estimated age: **{age:.1f} years** ({gender})\n\n{DISCLAIMER}", gallery


RESULTS_MD = """
### Generic (SAM) vs personalized (SelfAge) — compared with the person's REAL photos

5 people from the FG-NET dataset · 24 target ages · same cleaned input photo for both methods

| | SAM (generic) | SelfAge (personalized) |
|---|---|---|
| Identity vs real photo (SFace cosine) | 0.249 | **0.381** |
| Recognised as the same person | 4 / 24 | **14 / 24** |
| Age error (MiVOLO) | **3.78 years** | 6.57 years |

- Personalization improves identity in **21 / 24** cases — permutation test **p = 0.0002**
- The higher age error is **not statistically significant** (p = 0.094)
- Input photo quality matters: cleaning 2 bad photos cut SelfAge's age error from 9.95 to 6.57 years
"""

with gr.Blocks(title="Personalized Face Aging") as demo:
    gr.Markdown("# 🧓👶 Personalized Face Aging\nEstimate a person's age and see their face across a lifetime.")

    with gr.Tab("Age me"):
        with gr.Row():
            with gr.Column(scale=1):
                img = gr.Image(label="Photo (one face, front-facing)", type="numpy")
                ages = gr.CheckboxGroup([str(a) for a in AGES], value=["0", "20", "40", "60", "80"],
                                        label="Target ages")
                btn = gr.Button("Generate", variant="primary")
            with gr.Column(scale=2):
                info = gr.Markdown()
                gal = gr.Gallery(label="Results", columns=6, height="auto")
        btn.click(run, [img, ages], [info, gal])

    with gr.Tab("Personalized vs generic"):
        gr.Markdown(RESULTS_MD)
        grids = sorted(glob.glob("outputs/grid_p*.jpg"))
        if grids:
            gr.Gallery([(g, os.path.basename(g)[5:-4]) for g in grids], label="Rows: SAM · SelfAge · REAL",
                       columns=1, height="auto")

if __name__ == "__main__":
    print("Loading models...")
    load_sam()
    demo.launch(inbrowser=True)
