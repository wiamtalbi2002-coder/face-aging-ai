import csv
import sys
import cv2

DET = "weights/face_detection_yunet_2023mar.onnx"
REC = "weights/face_recognition_sface_2021dec.onnx"
SAME_PERSON = 0.363  # SFace official cosine threshold

recognizer = cv2.FaceRecognizerSF.create(REC, "")


def embed(path):
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(path)
    h, w = img.shape[:2]
    det = cv2.FaceDetectorYN.create(DET, "", (w, h), 0.6, 0.3, 5000)
    _, faces = det.detect(img)
    if faces is None:
        return None
    face = max(faces, key=lambda f: f[2] * f[3])
    aligned = recognizer.alignCrop(img, face)
    return recognizer.feature(aligned)


original = sys.argv[1] if len(sys.argv) > 1 else "data/wiam.jpeg"
folder = sys.argv[2] if len(sys.argv) > 2 else "outputs/sam/outputs"
ages = [0, 5, 10, 20, 30, 40, 50, 60, 70, 80]

ref = embed(original)
rows, scores = [], []
print(f"{'age':>4} | similarity | same person?")
for a in ages:
    e = embed(f"{folder}/sam_age_{a}.jpg")
    if e is None:
        print(f"{a:>4} |    no face |")
        continue
    s = recognizer.match(ref, e, cv2.FaceRecognizerSF_FR_COSINE)
    scores.append(s)
    ok = "yes" if s >= SAME_PERSON else "NO"
    rows.append([a, round(s, 3), ok])
    print(f"{a:>4} |   {s:8.3f} | {ok}")

print(f"\nMean identity similarity: {sum(scores)/len(scores):.3f}")
with open("outputs/sam_identity_check.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["target_age", "cosine_similarity", "same_person"])
    w.writerows(rows)
print("Saved outputs/sam_identity_check.csv")
