from unittest.mock import patch

import cv2
import numpy as np
from fastapi.testclient import TestClient

from service.main import app

client = TestClient(app)

FACE = np.array([10, 20, 30, 40, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.95], np.float32)


def png(value=200):
    """A synthetic grey image: no real photo is ever used in tests."""
    image = np.full((64, 64, 3), value, np.uint8)
    return cv2.imencode(".png", image)[1].tobytes()


def test_home():
    assert client.get("/").status_code == 200


def test_health():
    with patch("service.main.get_calibrator"):
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_calibrate():
    with patch("service.main.get_calibrator") as calibrator:
        calibrator.return_value = {"name": "Linear", "model": calibrator}
        calibrator.predict.return_value = [33.3]
        response = client.post("/calibrate", json={"target_age": 30})
    assert response.status_code == 200
    assert response.json()["sam_input_age"] == 99.9


def test_calibrate_clips_range():
    with patch("service.main.get_calibrator") as calibrator:
        calibrator.return_value = {"name": "Linear", "model": calibrator}
        calibrator.predict.return_value = [-4.0]
        response = client.post("/calibrate", json={"target_age": 1})
    assert response.json()["sam_input_age"] == 0.0


def test_calibrate_rejects_bad_age():
    assert client.post("/calibrate", json={"target_age": 150}).status_code == 422
    assert client.post("/calibrate", json={}).status_code == 422


def test_detect_no_face():
    with patch("service.main.get_detector") as detector:
        detector.return_value.detect.return_value = (1, None)
        response = client.post("/detect", files={"photo": ("a.png", png())})
    assert response.status_code == 200
    assert response.json()["faces"] == 0
    assert response.json()["lighting_ok"] is True


def test_detect_face_dark_photo():
    with patch("service.main.get_detector") as detector:
        detector.return_value.detect.return_value = (1, np.array([FACE]))
        response = client.post("/detect", files={"photo": ("a.png", png(20))})
    body = response.json()
    assert body["faces"] == 1
    assert body["box"] == [10, 20, 30, 40]
    assert body["lighting_ok"] is False


def test_detect_not_an_image():
    response = client.post("/detect", files={"photo": ("a.txt", b"hello")})
    assert response.status_code == 422


def test_verify_same_person():
    with (
        patch("service.main.get_detector") as detector,
        patch("service.main.get_recognizer") as recognizer,
    ):
        detector.return_value.detect.return_value = (1, np.array([FACE]))
        recognizer.return_value.match.return_value = 0.71
        files = {"photo_a": ("a.png", png()), "photo_b": ("b.png", png())}
        response = client.post("/verify", files=files)
    assert response.status_code == 200
    assert response.json() == {"identity": 0.71, "same_person": True}


def test_verify_no_face():
    with patch("service.main.get_detector") as detector:
        detector.return_value.detect.return_value = (1, None)
        files = {"photo_a": ("a.png", png()), "photo_b": ("b.png", png())}
        response = client.post("/verify", files=files)
    assert response.status_code == 422


def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "chronos_calibrations_total" in response.text
