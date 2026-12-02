import os
import sys
import time
from argparse import Namespace

import cv2
import numpy as np
import torch
torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
from PIL import Image

SAM_DIR = os.path.join(os.path.dirname(__file__), "..", "third_party", "SAM")
sys.path.insert(0, os.path.abspath(SAM_DIR))
CKPT = "weights/sam_ffhq_aging.pt"
DET = "weights/face_detection_yunet_2023mar.onnx"

_orig_load = torch.load
torch.load = lambda *a, **k: _orig_load(*a, **{**k, "weights_only": False})
from models.psp import pSp  # noqa: E402

_net = None


def load_sam():
    global _net
    if _net is None:
        ck = torch.load(CKPT, map_location="cpu")
        opts = ck["opts"]
        opts["checkpoint_path"] = CKPT
        opts["device"] = "cpu"
        _net = pSp(Namespace(**opts)).eval()
    return _net


def align_ffhq(img_bgr, size=256):
    """FFHQ-style alignment from YuNet's 5 landmarks (eyes + mouth corners)."""
    h, w = img_bgr.shape[:2]
    det = cv2.FaceDetectorYN.create(DET, "", (w, h), 0.6, 0.3, 5000)
    _, faces = det.detect(img_bgr)
    if faces is None or len(faces) == 0:
        return None
    f = max(faces, key=lambda r: r[2] * r[3])
    eyes = sorted([f[4:6], f[6:8]], key=lambda p: p[0])
    mouth = sorted([f[10:12], f[12:14]], key=lambda p: p[0])
    eye_l, eye_r = np.array(eyes[0]), np.array(eyes[1])
    m_l, m_r = np.array(mouth[0]), np.array(mouth[1])

    eye_avg = (eye_l + eye_r) * 0.5
    eye_to_eye = eye_r - eye_l
    mouth_avg = (m_l + m_r) * 0.5
    eye_to_mouth = mouth_avg - eye_avg
    x = eye_to_eye - np.flipud(eye_to_mouth) * [-1, 1]
    x /= np.hypot(*x)
    x *= max(np.hypot(*eye_to_eye) * 2.0, np.hypot(*eye_to_mouth) * 1.8)
    y = np.flipud(x) * [-1, 1]
    c = eye_avg + eye_to_mouth * 0.1
    quad = np.stack([c - x - y, c - x + y, c + x + y, c + x - y])

    pad = int(max(w, h) * 0.6)  # reflect-pad so the crop never goes outside the image
    padded = cv2.copyMakeBorder(img_bgr, pad, pad, pad, pad, cv2.BORDER_REFLECT)
    quad += pad
    pil = Image.fromarray(cv2.cvtColor(padded, cv2.COLOR_BGR2RGB))
    out = pil.transform((1024, 1024), Image.QUAD, (quad + 0.5).flatten(), Image.BILINEAR)
    return out.resize((size, size), Image.LANCZOS)


def _to_tensor(pil):
    a = np.asarray(pil).astype(np.float32) / 255.0
    t = torch.from_numpy(a).permute(2, 0, 1)
    return (t - 0.5) / 0.5


def _to_pil(t):
    a = ((t.clamp(-1, 1) + 1) / 2 * 255).permute(1, 2, 0).cpu().numpy().astype(np.uint8)
    return Image.fromarray(a)


def age_faces(img_bgr, ages):
    """Return (aligned_input, [PIL image per target age]) or (None, [])."""
    aligned = align_ffhq(img_bgr)
    if aligned is None:
        return None, []
    net = load_sam()
    x = _to_tensor(aligned)
    outs = []
    for a in ages:
        inp = torch.cat([x, torch.full((1, 256, 256), a / 100.0)]).unsqueeze(0)
        with torch.no_grad():
            y = net(inp, randomize_noise=False, resize=False)[0]
        outs.append(_to_pil(y))
    return aligned, outs


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/wiam.jpeg"
    ages = [0, 20, 40, 60, 80]
    t0 = time.time()
    aligned, outs = age_faces(cv2.imread(path), ages)
    if aligned is None:
        print("No face found")
        sys.exit()
    strip = Image.new("RGB", (256 * (len(ages) + 1), 256))
    for i, im in enumerate([aligned] + outs):
        strip.paste(im.resize((256, 256)), (256 * i, 0))
    strip.save("outputs/sam_cpu_test.jpg"); outs[-2].save("outputs/sam_cpu_age60_full.jpg", quality=95); outs[-2].save("outputs/sam_cpu_age60_full.jpg", quality=95)
    print(f"Done in {time.time() - t0:.1f}s -> outputs/sam_cpu_test.jpg")
