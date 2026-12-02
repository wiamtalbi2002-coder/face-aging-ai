import sys

import cv2
import numpy as np
import torch
from PIL import Image
from torchvision.transforms.functional import normalize
from facexlib.parsing import init_parsing_model
from facexlib.utils import img2tensor

from sam_cpu import DET, age_faces

SKIN = [1, 2, 3, 4, 5, 6, 10, 11, 12, 13]  # BiSeNet: skin, brows, eyes, glasses, nose, mouth, lips
_parser = None


def get_parser():
    global _parser
    if _parser is None:
        _parser = init_parsing_model(model_name="bisenet", device="cpu")
    return _parser


def get_quad(img_bgr):
    """Same FFHQ quad as sam_cpu.align_ffhq, in original-image coordinates."""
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
    eye_to_mouth = (m_l + m_r) * 0.5 - eye_avg
    x = eye_to_eye - np.flipud(eye_to_mouth) * [-1, 1]
    x /= np.hypot(*x)
    x *= max(np.hypot(*eye_to_eye) * 2.0, np.hypot(*eye_to_mouth) * 1.8)
    y = np.flipud(x) * [-1, 1]
    c = eye_avg + eye_to_mouth * 0.1
    return np.stack([c - x - y, c - x + y, c + x + y, c + x - y]).astype(np.float32)


def skin_mask(face_bgr):
    s = face_bgr.shape[0]
    img = cv2.resize(face_bgr, (512, 512), interpolation=cv2.INTER_AREA)
    t = img2tensor(img.astype(np.float32) / 255.0, bgr2rgb=True, float32=True)
    normalize(t, (0.485, 0.456, 0.406), (0.229, 0.224, 0.225), inplace=True)
    with torch.no_grad():
        out = get_parser()(t.unsqueeze(0))[0]
    lab = out.argmax(dim=1).squeeze().numpy()
    m = np.isin(lab, SKIN).astype(np.float32)
    return cv2.resize(m, (s, s), interpolation=cv2.INTER_NEAREST)


def color_match(src, ref, mask):
    """Match skin tone inside the mask: L mean only (keeps wrinkle contrast), a/b mean+std."""
    s = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32)
    r = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    m = mask > 0.5
    if m.sum() < 100:
        return src
    s[..., 0] += r[..., 0][m].mean() - s[..., 0][m].mean()
    for c in (1, 2):
        sm, ss = s[..., c][m].mean(), s[..., c][m].std() + 1e-6
        rm, rs = r[..., c][m].mean(), r[..., c][m].std() + 1e-6
        s[..., c] = (s[..., c] - sm) / ss * rs + rm
    return cv2.cvtColor(np.clip(s, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def paste_back(orig_bgr, aged_pil, quad, target_age):
    h, w = orig_bgr.shape[:2]
    S = aged_pil.size[0]
    src = np.float32([[0, 0], [0, S], [S, S], [S, 0]])
    M = cv2.getPerspectiveTransform(src, quad)
    aged = cv2.cvtColor(np.asarray(aged_pil), cv2.COLOR_RGB2BGR)
    orig_crop = cv2.warpPerspective(orig_bgr, np.linalg.inv(M), (S, S), flags=cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_REFLECT)
    if target_age < 10:  # baby/child: head shape changes -> soft oval of the whole face
        mask = np.zeros((S, S), np.float32)
        cv2.ellipse(mask, (S // 2, int(S * 0.55)), (int(S * 0.32), int(S * 0.40)), 0, 0, 360, 1, -1)
    else:
        mask = np.maximum(skin_mask(aged), skin_mask(orig_crop))
        mask = cv2.erode(mask, np.ones((15, 15), np.uint8))
    mask = cv2.GaussianBlur(mask, (0, 0), 12)
    aged = color_match(aged, orig_crop, mask)
    warped = cv2.warpPerspective(aged, M, (w, h), flags=cv2.INTER_LINEAR)
    wmask = cv2.warpPerspective(mask, M, (w, h))[..., None]
    return (wmask * warped + (1 - wmask) * orig_bgr).astype(np.uint8)


def age_in_photo(img_bgr, ages):
    """Returns list of full photos (BGR) with the face aged to each target age, or [] if no face."""
    quad = get_quad(img_bgr)
    aligned, outs = age_faces(img_bgr, ages)
    if quad is None or aligned is None:
        return []
    return [paste_back(img_bgr, o, quad, a) for o, a in zip(outs, ages)]


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/wiam.jpeg"
    img = cv2.imread(path)
    ages = [0, 40, 60, 80]
    photos = age_in_photo(img, ages)
    H = 600
    def fit(im):
        return cv2.resize(im, (int(im.shape[1] * H / im.shape[0]), H), interpolation=cv2.INTER_AREA)
    row = cv2.hconcat([fit(img)] + [fit(p) for p in photos])
    cv2.imwrite("outputs/pasteback_test.jpg", row)
    cv2.imwrite("outputs/pasteback_age60_full.jpg", photos[2])
    print("saved outputs/pasteback_test.jpg (original | 0 | 40 | 60 | 80)")
