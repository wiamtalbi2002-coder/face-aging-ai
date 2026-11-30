import sys
import cv2
import torch
from transformers import AutoConfig, AutoImageProcessor, AutoModelForImageClassification

from face_detect import detect_face

MODEL_ID = "iitolstykh/mivolo_v2"
device = "cuda" if torch.cuda.is_available() else "cpu"

print("Loading MiVOLO v2 (first time downloads ~110 MB)...")
config = AutoConfig.from_pretrained(MODEL_ID, trust_remote_code=True)
model = AutoModelForImageClassification.from_pretrained(
    MODEL_ID, trust_remote_code=True, torch_dtype=torch.float32
).to(device).eval()
processor = AutoImageProcessor.from_pretrained(MODEL_ID, trust_remote_code=True)


def estimate_age(image_bgr):
    face, box = detect_face(image_bgr)
    if face is None:
        return None, None
    faces_input = processor(images=[face])["pixel_values"].to(device)
    body_input = processor(images=[image_bgr])["pixel_values"].to(device)
    with torch.no_grad():
        out = model(faces_input=faces_input, body_input=body_input)
    age = out.age_output[0].item()
    gender = config.gender_id2label[out.gender_class_idx[0].item()]
    return age, gender


if __name__ == "__main__":
    img = cv2.imread(sys.argv[1])
    age, gender = estimate_age(img)
    if age is None:
        print("No face found")
    else:
        print(f"Estimated age: {age:.1f} years | gender: {gender}")
