#  Sanad AI — سند

> **National Preventive Health System for Tunisia** — An intelligent platform for early detection of chronic diseases (diabetes, cardiovascular disease), adapted to the Tunisian context by integrating socio-environmental INS data for each governorate (wilaya).

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B.svg)](https://streamlit.io/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 Features

-  **ML Model** — Random Forest + XGBoost ensemble (81.5% recall on positive class)
-  **Tunisia Layer** — 12 real INS indicators across all 24 wilayas
-  **SHAP Explainability** — top 3 determining risk factors per prediction
-  **Ministry Dashboard** — interactive choropleth risk map of Tunisia
-  **React Interface** — citizen and nurse modes
- **JWT Authentication** — 3 roles (nurse, minister, admin)
- **PostgreSQL** — persistent storage of predictions

---

##  Screenshots

### Ministry Dashboard — National KPIs
![Dashboard KPIs](screenshots/01-dashboard-kpis.png)

### Interactive Risk Map by Wilaya
![Risk Map](screenshots/02-risk-map.png)

### Patient Risk Simulator
![Patient Simulator](screenshots/03-patient-simulator.png)

### SHAP Explainability — Top Risk Factors
![SHAP Explanation](screenshots/04-shap-explanation.png)

### Secure JWT Login
![Login](screenshots/05-login-jwt.png)

### React Interface — Citizen Mode
![Citizen Mode](screenshots/06-citizen-mode.png)

### React Interface — Nurse Mode
![Nurse Mode](screenshots/07-nurse-mode.png)

---

##  Architecture
```
sanad/
├── api/          → FastAPI backend (/predict, /heatmap, /login)
├── dashboard/    → Streamlit Ministry dashboard
├── data/geo/     → Tunisia INS data (ins_tunisia.py)
├── db/           → PostgreSQL schema and functions
├── frontend/     → React interface (citizen + nurse)
├── model/        → Trained models (.pkl)
├── notebooks/    → Jupyter notebooks (Sprint 1, 2, 3)
└── docs/         → Project report (PDF) +presentation
```

---

##  How It Works
```
┌──────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  Patient     │────▶│  Feature Vector  │────▶│  RF + XGBoost    │
│  Input       │     │  + Tunisia Layer │     │  Ensemble        │
└──────────────┘     │  + INS Data      │     └────────┬─────────┘
                     └─────────────────┘              │
                                                       ▼
                          ┌────────────────┐    ┌──────────────┐
                          │  SHAP          │◀───│  Risk Score  │
                          │  Explanation   │    │  + Level     │
                          └────────────────┘    └──────────────┘
```

The model combines standard clinical features (age, BMI, glucose, blood pressure, family history) with a **Tunisia-specific socio-environmental layer** — poverty rate, healthcare access, pollution, climate risk, and doctors per 1,000 inhabitants — sourced from the Tunisian National Institute of Statistics (INS).

---

##  Quick Start

### 1. Clone and set up the Python environment

```bash
git clone https://github.com/YOUR_USERNAME/sanadtn.git
cd sanadtn

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env and fill in your database password and JWT secret
```

### 3. Set up PostgreSQL

```bash
# Create the database (default port 5433)
psql -U postgres -p 5433 -c "CREATE DATABASE sanad;"

# Initialize schema and seed authentication users
python db/database.py
python api/auth.py
```

### 4. Launch the API

```bash
uvicorn api.main:app --reload
```
API available at **http://127.0.0.1:8000** · Docs at **http://127.0.0.1:8000/docs**

### 5. Launch the Ministry Dashboard

```bash
streamlit run dashboard/app.py
```

### 6. Launch the React interface

```bash
cd frontend
npm install
npm start
```

---

##  Model Performance

| Metric | Score |
|--------|-------|
| Recall (positive class) | **81.5%** |
| AUC-ROC | **0.815** |
| F1-Score | 0.714 |
| Wilayas covered | 24 / 24 |

**Training datasets:** Pima Indians Diabetes (UCI), Heart Disease Cleveland (UCI), and INS Tunisia socio-economic indicators.

---

##  API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/predict` | Predict patient chronic disease risk + SHAP explanation |
| `GET`  | `/heatmap` | Risk scores for all 24 wilayas |
| `GET`  | `/ins/{wilaya}` | INS data for a specific wilaya |
| `POST` | `/login` | Authenticate and receive a JWT |
| `GET`  | `/me` | Current authenticated user info |
| `GET`  | `/stats` | Model metadata and metrics |
| `GET`  | `/db/stats` | Prediction database statistics |

---

##  Authentication

The system uses JWT with three roles:

| Role | Access |
|------|--------|
| **Nurse** | Patient risk simulator |
| **Minister** | National dashboard + analytics |
| **Admin** | Full system access |

> ⚠️ Default seed accounts are created by `api/auth.py`. **Change all default passwords before any deployment.**

---

##  Tech Stack

**Machine Learning:**
- Python · scikit-learn · XGBoost · SHAP · SMOTE · imbalanced-learn

**Backend:**
- FastAPI · Uvicorn · Pydantic · JWT (python-jose) · PostgreSQL 16

**Frontend:**
- React 18 · Axios

**Dashboard:**
- Streamlit · Folium · Pandas

---

##  Notebooks
The `notebooks/` folder contains the ML development sprints:
- **Sprint 1** — Baseline model and data exploration
- **Sprint 2** — Tunisia layer integration and feature engineering
- **Sprint 3** — Ensemble model, SHAP, and final evaluation

---

## 📄 Documentation

The full technical report is available in the [`docs/`](docs/) folder:
 **[Download the project report (PDF)](docs/Sanad_Report.pdf)**
---


- **Khdimallah Ons** — ING BI BD 2_1

Supervised by **Mme Noussaiba** — iTeam University, 2025–2026

---

##  License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

##  Disclaimer

Sanad AI is a **decision-support and educational tool**, not a certified medical device. Predictions should never replace professional medical diagnosis. Always consult a qualified healthcare provider.
