"""Chronos API: the lightweight, deployable part of the face-aging project.

Photos are processed in memory only and never stored or logged.
"""

import os
from functools import lru_cache

import cv2
import joblib
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from prometheus_client import Counter, Histogram
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

MODELS_DIR = os.getenv("MODELS_DIR", "weights")
YUNET = os.path.join(MODELS_DIR, "face_detection_yunet_2023mar.onnx")
SFACE = os.path.join(MODELS_DIR, "face_recognition_sface_2021dec.onnx")
SAME_PERSON = 0.363  # SFace cosine threshold
DARK = 110  # mean LAB lightness under which a photo is too dark

app = FastAPI(title="Chronos API", version="1.0")
Instrumentator().instrument(app).expose(app)

CALIBRATIONS = Counter("chronos_calibrations_total", "Age calibrations served")
FACES = Counter("chronos_faces_total", "Face detection results", ["result"])
IDENTITY = Histogram(
    "chronos_identity_score",
    "SFace cosine similarity of verified pairs",
    buckets=(0.1, 0.2, 0.3, 0.363, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0),
)


class AgeInput(BaseModel):
    target_age: float = Field(ge=0, le=100)


@lru_cache
def get_calibrator():
    return joblib.load("calibrator.joblib")


@lru_cache
def get_detector():
    return cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.8)


@lru_cache
def get_recognizer():
    return cv2.FaceRecognizerSF.create(SFACE, "")


def read_image(data: bytes):
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(status_code=422, detail="File is not an image")
    return image


def find_face(image):
    detector = get_detector()
    h, w = image.shape[:2]
    detector.setInputSize((w, h))
    _, faces = detector.detect(image)
    if faces is None or len(faces) == 0:
        FACES.labels(result="no_face").inc()
        return None
    FACES.labels(result="face").inc()
    return max(faces, key=lambda f: f[2] * f[3])


def brightness(image):
    return float(cv2.cvtColor(image, cv2.COLOR_BGR2LAB)[:, :, 0].mean())


@app.get("/")
def home():
    return {"message": "Chronos API - face aging toolkit"}


@app.get("/health")
def health():
    get_calibrator()
    return {"status": "UP"}


@app.post("/calibrate")
def calibrate(data: AgeInput):
    bundle = get_calibrator()
    asked = float(bundle["model"].predict([[data.target_age]])[0])
    CALIBRATIONS.inc()
    return {
        "target_age": data.target_age,
        "sam_input_age": round(min(max(asked, 0.0), 100.0), 1),
        "model": bundle["name"],
    }


@app.post("/detect")
async def detect(photo: UploadFile = File(...)):
    image = read_image(await photo.read())
    face = find_face(image)
    light = brightness(image)
    result = {"faces": 0 if face is None else 1, "brightness": round(light, 1)}
    result["lighting_ok"] = light >= DARK
    if face is not None:
        result["box"] = [int(v) for v in face[:4]]
        result["confidence"] = round(float(face[-1]), 3)
    return result


@app.post("/verify")
async def verify(photo_a: UploadFile = File(...), photo_b: UploadFile = File(...)):
    embeddings = []
    for upload in (photo_a, photo_b):
        image = read_image(await upload.read())
        face = find_face(image)
        if face is None:
            raise HTTPException(status_code=422, detail="No face found")
        recognizer = get_recognizer()
        aligned = recognizer.alignCrop(image, face)
        embeddings.append(recognizer.feature(aligned))
    score = float(get_recognizer().match(*embeddings, cv2.FaceRecognizerSF_FR_COSINE))
    IDENTITY.observe(score)
    return {"identity": round(score, 3), "same_person": score >= SAME_PERSON}


def age_band_report(ages):
    """Experiment 4: untested code, to break the SonarQube Quality Gate."""
    bands = {"baby": 0, "child": 0, "teen": 0, "adult": 0, "senior": 0}
    for age in ages:
        if age < 3:
            bands["baby"] += 1
        elif age < 13:
            bands["child"] += 1
        elif age < 20:
            bands["teen"] += 1
        elif age < 60:
            bands["adult"] += 1
        else:
            bands["senior"] += 1
    total = sum(bands.values())
    if total == 0:
        return {}
    shares = {}
    for name, count in bands.items():
        shares[name] = round(100 * count / total, 1)
    return shares


def calibration_table(step=10):
    """Experiment 4: more untested code."""
    bundle = get_calibrator()
    rows = []
    for target in range(0, 101, step):
        asked = float(bundle["model"].predict([[target]])[0])
        asked = min(max(asked, 0.0), 100.0)
        rows.append({"target": target, "asked": round(asked, 1)})
    if not rows:
        raise ValueError("Empty table")
    return rows
