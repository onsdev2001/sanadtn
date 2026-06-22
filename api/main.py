from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import numpy as np
import pandas as pd
import shap
import sys
from pathlib import Path

BASE = Path(__file__).parent.parent
sys.path.append(str(BASE))
from db.database import init_db, save_prediction, get_stats
from data.geo.ins_tunisia import get_wilaya_ins, compute_ins_risk_score
from api.auth import create_token, authenticate_user, get_current_user

app = FastAPI(title="Sanad AI API v2", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ensemble  = pickle.load(open(BASE / "model/model_v2.pkl",  "rb"))
rf        = pickle.load(open(BASE / "model/rf_v2.pkl",     "rb"))
scaler    = pickle.load(open(BASE / "model/scaler_v2.pkl", "rb"))
features  = pickle.load(open(BASE / "model/feature_names_v2.pkl", "rb"))
explainer = shap.TreeExplainer(rf)

WILAYA_DATA = {
    "Tunis":      {"stress":0.45,"distance_km":3, "urban":1,"diet":0.60,"pollution":0.65,"poverty":0.12},
    "Sfax":       {"stress":0.50,"distance_km":8, "urban":1,"diet":0.55,"pollution":0.55,"poverty":0.18},
    "Sousse":     {"stress":0.48,"distance_km":6, "urban":1,"diet":0.58,"pollution":0.50,"poverty":0.15},
    "Kairouan":   {"stress":0.65,"distance_km":25,"urban":0,"diet":0.45,"pollution":0.30,"poverty":0.38},
    "Bizerte":    {"stress":0.35,"distance_km":12,"urban":0,"diet":0.52,"pollution":0.45,"poverty":0.22},
    "Gabes":      {"stress":0.72,"distance_km":30,"urban":0,"diet":0.42,"pollution":0.75,"poverty":0.35},
    "Ariana":     {"stress":0.42,"distance_km":4, "urban":1,"diet":0.62,"pollution":0.60,"poverty":0.10},
    "Gafsa":      {"stress":0.80,"distance_km":45,"urban":0,"diet":0.38,"pollution":0.70,"poverty":0.45},
    "Monastir":   {"stress":0.46,"distance_km":7, "urban":1,"diet":0.57,"pollution":0.48,"poverty":0.14},
    "Kasserine":  {"stress":0.75,"distance_km":40,"urban":0,"diet":0.36,"pollution":0.28,"poverty":0.48},
    "Medenine":   {"stress":0.78,"distance_km":50,"urban":0,"diet":0.40,"pollution":0.32,"poverty":0.42},
    "Nabeul":     {"stress":0.40,"distance_km":15,"urban":0,"diet":0.54,"pollution":0.35,"poverty":0.20},
    "Beja":       {"stress":0.38,"distance_km":20,"urban":0,"diet":0.50,"pollution":0.20,"poverty":0.28},
    "Jendouba":   {"stress":0.55,"distance_km":35,"urban":0,"diet":0.44,"pollution":0.22,"poverty":0.40},
    "Le Kef":     {"stress":0.60,"distance_km":38,"urban":0,"diet":0.43,"pollution":0.18,"poverty":0.42},
    "Siliana":    {"stress":0.62,"distance_km":42,"urban":0,"diet":0.41,"pollution":0.15,"poverty":0.44},
    "Zaghouan":   {"stress":0.44,"distance_km":22,"urban":0,"diet":0.51,"pollution":0.28,"poverty":0.25},
    "Mahdia":     {"stress":0.49,"distance_km":18,"urban":0,"diet":0.53,"pollution":0.30,"poverty":0.22},
    "Sidi Bouzid":{"stress":0.70,"distance_km":48,"urban":0,"diet":0.37,"pollution":0.20,"poverty":0.50},
    "Tozeur":     {"stress":0.88,"distance_km":60,"urban":0,"diet":0.33,"pollution":0.15,"poverty":0.52},
    "Kebili":     {"stress":0.85,"distance_km":65,"urban":0,"diet":0.32,"pollution":0.12,"poverty":0.55},
    "Tataouine":  {"stress":0.82,"distance_km":70,"urban":0,"diet":0.31,"pollution":0.10,"poverty":0.58},
    "Manouba":    {"stress":0.43,"distance_km":5, "urban":1,"diet":0.61,"pollution":0.58,"poverty":0.13},
    "Ben Arous":  {"stress":0.44,"distance_km":6, "urban":1,"diet":0.60,"pollution":0.62,"poverty":0.11},
}

ALL_WILAYAS = list(WILAYA_DATA.keys())

class PatientInput(BaseModel):
    age: float
    weight_kg: float
    height_cm: float
    blood_pressure_systolic: float
    blood_pressure_diastolic: float
    glucose: float
    family_history: int
    wilaya: str
    cholesterol: float = 200.0
    max_heart_rate: float = 150.0
    disease_type: str = "Diabetes"

def build_feature_vector(data: PatientInput):
    bmi = data.weight_kg / ((data.height_cm / 100) ** 2)
    w   = WILAYA_DATA.get(data.wilaya, WILAYA_DATA["Tunis"])
    ins       = get_wilaya_ins(data.wilaya)
    ins_score = compute_ins_risk_score(data.wilaya)
    tunisia_risk = (
        w["stress"]                * 0.15 +
        (w["distance_km"] / 100)   * 0.15 +
        w["pollution"]             * 0.15 +
        ins["poverty_rate"]        * 0.20 +
        (1 - ins["health_access"]) * 0.20 +
        ins["climate_risk"]        * 0.15
    )
    base = {
        "Age":                     data.age,
        "BloodPressure":           data.blood_pressure_systolic,
        "BMI":                     bmi,
        "Glucose":                 data.glucose,
        "Cholesterol":             data.cholesterol,
        "MaxHeartRate":            data.max_heart_rate,
        "Pregnancies":             0,
        "Insulin":                 80,
        "SkinThickness":           20,
        "DiabetesPedigreeFunction":0.5 if data.family_history else 0.1,
        "Sex":                     0,
        "EnvironmentalStress":     w["stress"],
        "HospitalDistance":        w["distance_km"],
        "UrbanRural":              w["urban"],
        "DietaryIndex":            w["diet"],
        "PollutionIndex":          w["pollution"],
        "PovertyRate":             w["poverty"],
        "TunisiaRiskScore":        tunisia_risk,
        "INS_PovertyRate":         ins["poverty_rate"],
        "INS_HealthAccess":        ins["health_access"],
        "INS_ClimateRisk":         ins["climate_risk"],
        "INS_Unemployment":        ins["unemployment"],
        "INS_DoctorsPer1000":      ins["doctors_per_1000"],
        "INS_Score":               ins_score,
        "BMI_Cat":                 int(pd.cut([bmi], bins=[0,18.5,25,30,100], labels=[0,1,2,3])[0]),
        "Age_Group":               int(pd.cut([data.age], bins=[0,30,45,60,100], labels=[0,1,2,3])[0]),
        "Glucose_BMI_interact":    data.glucose * bmi / 1000,
        "BP_Age_interact":         data.blood_pressure_systolic * data.age / 1000,
    }
    for w_name in ALL_WILAYAS:
        base[f"W_{w_name}"] = 1 if w_name == data.wilaya else 0
    for dtype in ["Diabetes", "HeartDisease"]:
        base[f"D_{dtype}"] = 1 if dtype == data.disease_type else 0
    row = pd.DataFrame([base])
    for col in features:
        if col not in row.columns:
            row[col] = 0
    return row[features]

def get_shap_values(scaled):
    """Calcule les SHAP values de manière robuste peu importe le format retourné"""
    try:
        sv = explainer.shap_values(scaled)
        # Cas 1 : liste (classification binaire classique) → [classe_0, classe_1]
        if isinstance(sv, list):
            if len(sv) >= 2:
                arr = np.array(sv[1])
            else:
                arr = np.array(sv[0])
        # Cas 2 : array 3D (n_samples, n_features, n_classes)
        elif hasattr(sv, 'ndim') and sv.ndim == 3:
            arr = sv[:, :, 1]
        # Cas 3 : array 2D direct
        else:
            arr = np.array(sv)

        # S'assurer qu'on a un vecteur 1D
        arr = arr.flatten()

        # Vérification taille
        if len(arr) != len(features):
            # Essai alternatif
            sv2 = explainer.shap_values(scaled)
            if isinstance(sv2, list) and len(sv2) > 0:
                arr = np.array(sv2[0]).flatten()

        return arr

    except Exception:
        # Fallback : retourner des zéros
        return np.zeros(len(features))

@app.on_event("startup")
def startup():
    init_db()

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form.username, form.password)
    if not user:
        raise HTTPException(status_code=401, detail="Nom d'utilisateur ou mot de passe incorrect")
    token = create_token({
        "sub":    user["username"],
        "role":   user["role"],
        "wilaya": user["wilaya"]
    })
    return {
        "access_token": token,
        "token_type":   "bearer",
        "role":         user["role"],
        "wilaya":       user["wilaya"],
        "username":     user["username"]
    }

@app.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {
        "username": user["username"],
        "role":     user["role"],
        "wilaya":   user["wilaya"]
    }

@app.post("/predict")
def predict(patient: PatientInput):
    try:
        row    = build_feature_vector(patient)
        scaled = scaler.transform(row)
        prob   = float(ensemble.predict_proba(scaled)[0][1])
        risk   = "HIGH" if prob >= 0.35 else "LOW"

        # SHAP — robuste
        shap_vals = get_shap_values(scaled)
        top3_idx  = [int(i) for i in np.argsort(np.abs(shap_vals))[::-1][:3]]
        explanations = [
            {
                "feature":   str(features[i]),
                "impact":    round(float(shap_vals[i]), 3),
                "direction": "augmente" if float(shap_vals[i]) > 0 else "reduit"
            }
            for i in top3_idx
        ]

        bmi       = patient.weight_kg / ((patient.height_cm / 100) ** 2)
        w         = WILAYA_DATA.get(patient.wilaya, {})
        ins       = get_wilaya_ins(patient.wilaya)
        ins_score = compute_ins_risk_score(patient.wilaya)

        result = {
            "risk_score":      round(prob, 4),
            "risk_level":      risk,
            "bmi":             round(bmi, 1),
            "wilaya":          patient.wilaya,
            "disease_type":    patient.disease_type,
            "tunisia_stress":  w.get("stress"),
            "pollution_index": w.get("pollution"),
            "poverty_rate":    w.get("poverty"),
            "explanations":    explanations,
            "ins_data": {
                "poverty_rate":     ins["poverty_rate"],
                "health_access":    ins["health_access"],
                "doctors_per_1000": ins["doctors_per_1000"],
                "climate_risk":     ins["climate_risk"],
                "unemployment":     ins["unemployment"],
                "diabetes_prev":    ins["diabetes_prev"],
                "avg_income_tnd":   ins["avg_income_tnd"],
                "ins_risk_score":   ins_score,
            },
            "message": f"Score: {prob*100:.1f}%. Consultation recommandee." if risk == "HIGH" else f"Score: {prob*100:.1f}%. Risque faible."
        }

        save_prediction({
            "age":            patient.age,
            "bmi":            round(bmi, 1),
            "glucose":        patient.glucose,
            "blood_pressure": patient.blood_pressure_systolic,
            "cholesterol":    patient.cholesterol,
            "wilaya":         patient.wilaya,
            "disease_type":   patient.disease_type,
            "risk_score":     round(prob, 4),
            "risk_level":     risk,
            "explanations":   explanations,
            "pollution_index":w.get("pollution"),
            "poverty_rate":   w.get("poverty"),
        })

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/heatmap")
def heatmap():
    data = []
    for wilaya, w in WILAYA_DATA.items():
        ins       = get_wilaya_ins(wilaya)
        ins_score = compute_ins_risk_score(wilaya)
        risk = round(
            w["stress"]                * 0.15 +
            (w["distance_km"] / 100)   * 0.15 +
            w["pollution"]             * 0.15 +
            ins["poverty_rate"]        * 0.20 +
            (1 - ins["health_access"]) * 0.20 +
            ins["climate_risk"]        * 0.15, 3
        )
        data.append({
            "wilaya":               wilaya,
            "avg_risk_score":       min(risk, 0.95),
            "urban":                w["urban"],
            "hospital_distance_km": w["distance_km"],
            "stress_score":         w["stress"],
            "pollution_index":      w["pollution"],
            "poverty_rate":         ins["poverty_rate"],
            "health_access":        ins["health_access"],
            "doctors_per_1000":     ins["doctors_per_1000"],
            "ins_risk_score":       ins_score,
            "diabetes_prev":        ins["diabetes_prev"],
            "population":           ins.get("population", 0),
        })
    return {"wilayas": data}

@app.get("/ins/{wilaya}")
def ins_wilaya(wilaya: str):
    ins       = get_wilaya_ins(wilaya)
    ins_score = compute_ins_risk_score(wilaya)
    return {"wilaya": wilaya, "ins_data": ins, "ins_risk_score": ins_score}

@app.get("/db/stats")
def db_stats():
    try:
        return get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
def stats():
    return {
        "model":    "Ensemble RF + XGBoost v2",
        "datasets": ["Pima Indians Diabetes", "UCI Heart Disease Cleveland"],
        "recall":   0.815,
        "auc_roc":  0.815,
        "features": len(features),
        "tunisia_layer": {
            "wilayas":  len(WILAYA_DATA),
            "features": ["stress","distance_km","urban","diet",
                        "pollution","poverty","TunisiaRiskScore",
                        "INS_PovertyRate","INS_HealthAccess",
                        "INS_ClimateRisk","INS_Unemployment",
                        "INS_DoctorsPer1000","INS_Score"]
        }
    }

@app.get("/")
def root():
    return {
        "status": "Sanad AI API v2 running",
        "model":  "Ensemble RF+XGBoost",
        "recall": 0.815,
        "ins":    "INS Tunisia data integrated",
        "auth":   "JWT enabled"
    }