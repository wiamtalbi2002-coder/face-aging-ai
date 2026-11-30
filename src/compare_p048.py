import csv
import cv2
import torch

from age_estimate import model, processor, device

DET = "weights/face_detection_yunet_2023mar.onnx"
REC = "weights/face_recognition_sface_2021dec.onnx"
EV = "outputs/eval_p048"
rec = cv2.FaceRecognizerSF.create(REC, "")


def load(path):
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(path)
    return img


def age_of(img):
    x = processor(images=[img])["pixel_values"].to(device)
    with torch.no_grad():
        o = model(faces_input=x, body_input=x)
    return o.age_output[0].item()


def embed(img):
    h, w = img.shape[:2]
    det = cv2.FaceDetectorYN.create(DET, "", (w, h), 0.5, 0.3, 5000)
    _, faces = det.detect(img)
    if faces is not None and len(faces):
        face = max(faces, key=lambda f: f[2] * f[3])
        crop = rec.alignCrop(img, face)
    else:  # fallback: image is already a face crop
        crop = cv2.resize(img, (112, 112))
    return rec.feature(crop)


def sim(a, b):
    return rec.match(a, b, cv2.FaceRecognizerSF_FR_COSINE)


rows = []
print(f"{'age':>4} | {'method':<8} | {'pred age':>8} | {'age err':>7} | {'ID vs REAL':>10}")
for a in [0, 30, 50]:
    real = embed(load(f"{EV}/real_age_{a}.jpg"))
    for name, path in [("SAM", f"{EV}/sam_age_{a}.jpg"), ("SelfAge", f"{EV}/selfage_age_{a}.png")]:
        img = load(path)
        p = age_of(img)
        s = sim(real, embed(img))
        rows.append([a, name, round(p, 1), round(abs(p - a), 1), round(s, 3)])
        print(f"{a:>4} | {name:<8} | {p:>8.1f} | {abs(p-a):>7.1f} | {s:>10.3f}")

print("\nAverages:")
for name in ["SAM", "SelfAge"]:
    r = [x for x in rows if x[1] == name]
    print(f"  {name:<8} age error {sum(x[3] for x in r)/len(r):5.1f} | ID vs REAL {sum(x[4] for x in r)/len(r):.3f}")

with open("outputs/p048_comparison.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["target_age", "method", "predicted_age", "age_error", "identity_vs_real"])
    w.writerows(rows)
print("Saved outputs/p048_comparison.csv")
