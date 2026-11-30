import csv
import sys
import cv2
import torch

from age_estimate import model, processor, device

folder = sys.argv[1] if len(sys.argv) > 1 else "outputs/sam/outputs"
ages = [0, 5, 10, 20, 30, 40, 50, 60, 70, 80]


def predict_age_crop(bgr):
    # generated images are already face crops -> use them as face and body input
    x = processor(images=[bgr])["pixel_values"].to(device)
    with torch.no_grad():
        o = model(faces_input=x, body_input=x)
    return o.age_output[0].item()


rows, errs = [], []
print(f"{'target':>7} | {'predicted':>9} | error")
for a in ages:
    p = predict_age_crop(cv2.imread(f"{folder}/sam_age_{a}.jpg"))
    e = abs(p - a)
    errs.append(e)
    rows.append([a, round(p, 1), round(e, 1)])
    print(f"{a:>7} | {p:>9.1f} | {e:.1f}")

mae = sum(errs) / len(errs)
print(f"\nMean age error (MAE): {mae:.1f} years")

with open("outputs/sam_age_check.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["target_age", "predicted_age", "abs_error"])
    w.writerows(rows)
    w.writerow(["MAE", "", round(mae, 1)])
print("Saved outputs/sam_age_check.csv")
