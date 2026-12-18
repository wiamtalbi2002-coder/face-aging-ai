"""Train the SAM age calibrator.

SAM is asked for an age (requested_age) and MiVOLO measures how old the
result looks (looks_age). The calibrator learns the inverse mapping:
"to make a face LOOK age X, which age should we ask SAM for?"
"""

import csv

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

DATA = "service/calib/sam_calibration.csv"
MAX_MAE = 3.0  # validation gate, in years


def load_data(path=DATA):
    with open(path, encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    looks = np.array([float(r["looks_age"]) for r in rows]).reshape(-1, 1)
    requested = np.array([float(r["requested_age"]) for r in rows])
    return looks, requested


def candidates():
    return {
        "LinearRegression": LinearRegression(),
        "Polynomial3": make_pipeline(PolynomialFeatures(3), LinearRegression()),
        "Isotonic": IsotonicRegression(out_of_bounds="clip"),
    }


def train():
    X, y = load_data()

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("Chronos-SAM-calibration")

    best_mae, best_model, best_name = float("inf"), None, None

    for name, model in candidates().items():
        with mlflow.start_run(run_name=name):
            # Few points: leave-one-out gives an honest error estimate.
            preds = cross_val_predict(model, X, y, cv=LeaveOneOut())
            mae = mean_absolute_error(y, preds)

            model.fit(X, y)

            mlflow.log_param("model_type", name)
            mlflow.log_param("n_points", len(y))
            mlflow.log_metric("loo_mae_years", mae)
            mlflow.sklearn.log_model(model, name="model")

            print(f"{name}: LOO MAE = {mae:.2f} years")
            if mae < best_mae:
                best_mae, best_model, best_name = mae, model, name

    print("Best model:", best_name)
    print("LOO MAE:", round(best_mae, 2))

    if best_mae > MAX_MAE:
        raise ValueError("Model validation failed")

    joblib.dump({"name": best_name, "model": best_model}, "calibrator.joblib")


if __name__ == "__main__":
    train()
