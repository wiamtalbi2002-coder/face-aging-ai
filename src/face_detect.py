import cv2
import numpy as np

MODEL_PATH = "weights/face_detection_yunet_2023mar.onnx"


def detect_face(image_bgr, margin=0.4):
    """Return (face_crop_bgr, box) for the largest face, or (None, None)."""
    h, w = image_bgr.shape[:2]
    detector = cv2.FaceDetectorYN.create(MODEL_PATH, "", (w, h), 0.8, 0.3, 5000)
    _, faces = detector.detect(image_bgr)
    if faces is None or len(faces) == 0:
        return None, None

    # pick the largest face
    x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])[:4].astype(int)

    # add margin around the face (age models work better with some head context)
    mx, my = int(fw * margin), int(fh * margin)
    x1, y1 = max(0, x - mx), max(0, y - my)
    x2, y2 = min(w, x + fw + mx), min(h, y + fh + my)
    return image_bgr[y1:y2, x1:x2], (x1, y1, x2, y2)


if __name__ == "__main__":
    import sys
    img = cv2.imread(sys.argv[1])
    crop, box = detect_face(img)
    if crop is None:
        print("No face found")
    else:
        cv2.imwrite("outputs/face_crop.jpg", crop)
        print("Face found at", box, "-> saved outputs/face_crop.jpg")
