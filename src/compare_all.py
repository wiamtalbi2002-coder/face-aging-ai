import csv
import glob
import os
import re
import cv2
import torch

from age_estimate import model, processor, device

DET = "weights/face_detection_yunet_2023mar.onnx"
REC = "weights/face_recognition_sface_2021dec.onnx"
ROOT = "outputs/eval_all"
rec = cv2.FaceRecognizerSF.create(REC, "")


def load(p):
    img = cv2.imread(p)
    if img is None:
        raise FileNotFoundError(p)
    return img


def age_of(img):
    x = processor(images=[img])["pixel_values"].to(device)
    with torch.no_grad():
        return model(faces_input=x, body_input=x).age_output[0].item()


def embed(img):
    h, w = img.shape[:2]
    det = cv2.FaceDetectorYN.create(DET, "", (w, h), 0.5, 0.3, 5000)
    _, faces = det.detect(img)
    if faces is not None and len(faces):
        crop = rec.alignCrop(img, max(faces, key=lambda f: f[2] * f[3]))
    else:
        crop = cv2.resize(img, (112, 112))
    return rec.feature(crop)


rows = []
for person in sorted(os.listdir(ROOT)):
    d = f"{ROOT}/{person}"
    for real_path in sorted(glob.glob(f"{d}/real_age_*.jpg")):
        a = int(re.search(r"real_age_(\d+)", real_path).group(1))
        real = embed(load(real_path))
        for method, path in [("SAM", f"{d}/sam_age_{a}.jpg"), ("SelfAge", f"{d}/selfage_age_{a}.png")]:
            if not os.path.exists(path):
                continue
            img = load(path)
            p = age_of(img)
            s = rec.match(real, embed(img), cv2.FaceRecognizerSF_FR_COSINE)
            rows.append([person, a, method, round(p, 1), round(abs(p - a), 1), round(s, 3)])
            print(f"{person} | age {a:>2} | {method:<7} | pred {p:5.1f} | err {abs(p-a):5.1f} | ID {s:.3f}")

print("\n=== OVERALL ===")
for m in ["SAM", "SelfAge"]:
    r = [x for x in rows if x[2] == m]
    if r:
        same = sum(1 for x in r if x[5] >= 0.363)
        print(f"{m:<8} n={len(r):>2} | age error {sum(x[4] for x in r)/len(r):5.2f} | "
              f"ID vs REAL {sum(x[5] for x in r)/len(r):.3f} | same-person rate {same}/{len(r)}")

with open("outputs/all_comparison.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["person", "target_age", "method", "predicted_age", "age_error", "identity_vs_real"])
    w.writerows(rows)
print("Saved outputs/all_comparison.csv")
