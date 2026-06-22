import streamlit as st
import requests
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Sanad AI — Ministère de la Santé",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    /* Global white clean */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #F7F9FC;
        font-family: 'Segoe UI', sans-serif;
    }
    [data-testid="stHeader"] { background: #FFFFFF; border-bottom: 1px solid #E2E8F0; }

    /* Header banner */
    .header-banner {
        background: linear-gradient(135deg, #1a56db 0%, #0e9f6e 100%);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 24px;
        color: white;
    }
    .header-banner h1 { color: white; font-size: 28px; margin: 0; font-weight: 700; }
    .header-banner p  { color: rgba(255,255,255,0.85); margin: 4px 0 0; font-size: 14px; }

    /* KPI cards */
    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 20px 24px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        text-align: center;
    }
    .kpi-value { font-size: 36px; font-weight: 700; margin: 8px 0 4px; }
    .kpi-label { font-size: 13px; color: #64748b; font-weight: 500; }
    .kpi-red   { color: #e53e3e; }
    .kpi-orange{ color: #d97706; }
    .kpi-green { color: #059669; }
    .kpi-blue  { color: #1a56db; }

    /* Section titles */
    .section-title {
        font-size: 17px;
        font-weight: 700;
        color: #1e293b;
        margin: 24px 0 12px;
        padding-bottom: 8px;
        border-bottom: 2px solid #E2E8F0;
    }

    /* Risk result card */
    .result-high {
        background: #FFF5F5;
        border-left: 5px solid #e53e3e;
        border-radius: 12px;
        padding: 20px 24px;
        margin-top: 16px;
    }
    .result-low {
        background: #F0FFF4;
        border-left: 5px solid #059669;
        border-radius: 12px;
        padding: 20px 24px;
        margin-top: 16px;
    }
    .result-title-high { color: #e53e3e; font-size: 22px; font-weight: 700; margin: 0; }
    .result-title-low  { color: #059669; font-size: 22px; font-weight: 700; margin: 0; }
    .result-score { font-size: 15px; color: #374151; margin: 8px 0 4px; }

    /* Form styling */
    [data-testid="stForm"] {
        background: #FFFFFF;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        padding: 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }

    /* Streamlit elements */
    div[data-testid="metric-container"] {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }
    .stButton button {
        background: #1a56db;
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        padding: 12px 24px;
        font-size: 15px;
        width: 100%;
    }
    .stButton button:hover { background: #1e429f; }

    /* Hide streamlit branding */
    #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── HEADER ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-banner">
    <h1>🏥 Sanad AI &nbsp;|&nbsp; Système National de Santé Préventive</h1>
    <p>Tableau de bord Ministère de la Santé — Détection précoce des maladies chroniques en Tunisie</p>
</div>
""", unsafe_allow_html=True)

# ── DONNÉES API ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def load_data():
    try:
        r = requests.get("http://127.0.0.1:8000/heatmap", timeout=5)
        return r.json()["wilayas"]
    except:
        return []

data = load_data()

if not data:
    st.error("⚠️ API non disponible. Lancez uvicorn dans un terminal séparé.")
    st.code("uvicorn api.main:app --reload")
    st.stop()

df = pd.DataFrame(data)

high_risk    = df[df["avg_risk_score"] >= 0.6]
med_risk     = df[(df["avg_risk_score"] >= 0.4) & (df["avg_risk_score"] < 0.6)]
low_risk     = df[df["avg_risk_score"] < 0.4]
avg_national = df["avg_risk_score"].mean()

# ── KPI CARDS ────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">🇹🇳 Wilayas analysées</div>
        <div class="kpi-value kpi-blue">{len(df)}</div>
    </div>""", unsafe_allow_html=True)

with k2:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">🔴 Risque élevé (&gt;60%)</div>
        <div class="kpi-value kpi-red">{len(high_risk)}</div>
    </div>""", unsafe_allow_html=True)

with k3:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">🟡 Risque modéré (40-60%)</div>
        <div class="kpi-value kpi-orange">{len(med_risk)}</div>
    </div>""", unsafe_allow_html=True)

with k4:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">📊 Risque moyen national</div>
        <div class="kpi-value kpi-blue">{avg_national*100:.1f}%</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── CARTE + TABLEAU ──────────────────────────────────────────────────────────
COORDS = {
    "Tunis":      [36.8190, 10.1658], "Ariana":     [36.8625, 10.1956],
    "Ben Arous":  [36.7533, 10.2283], "Manouba":    [36.8100, 10.0969],
    "Nabeul":     [36.4561, 10.7376], "Zaghouan":   [36.4029, 10.1427],
    "Bizerte":    [37.2744,  9.8739], "Beja":       [36.7256,  9.1817],
    "Jendouba":   [36.5012,  8.7757], "Le Kef":     [36.1826,  8.7149],
    "Siliana":    [36.0851,  9.3708], "Sousse":     [35.8254, 10.6360],
    "Monastir":   [35.7643, 10.8113], "Mahdia":     [35.5047, 11.0622],
    "Sfax":       [34.7406, 10.7603], "Kairouan":   [35.6781, 10.0963],
    "Kasserine":  [35.1676,  8.8365], "Sidi Bouzid":[35.0382,  9.4849],
    "Gabes":      [33.8814, 10.0982], "Medenine":   [33.3549, 10.5055],
    "Tataouine":  [32.9211, 10.4518], "Gafsa":      [34.4250,  8.7842],
    "Tozeur":     [33.9197,  8.1335], "Kebili":     [33.7050,  8.9716],
}

def risk_color(score):
    if score >= 0.6: return "#e53e3e"
    if score >= 0.4: return "#d97706"
    return "#059669"

col_map, col_table = st.columns([3, 2], gap="large")

with col_map:
    st.markdown('<div class="section-title">🗺️ Carte des risques par wilaya</div>', unsafe_allow_html=True)

    m = folium.Map(
        location=[34.5, 9.2],
        zoom_start=6,
        tiles="CartoDB positron",   # Fond blanc clair
        width="100%"
    )

    for _, row in df.iterrows():
        wilaya = row["wilaya"]
        score  = row["avg_risk_score"]
        coords = COORDS.get(wilaya, [34.0, 9.0])
        color  = risk_color(score)
        niveau = "Élevé" if score >= 0.6 else ("Modéré" if score >= 0.4 else "Faible")

        folium.CircleMarker(
            location=coords,
            radius=10 + score * 18,
            color=color,
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.75,
            popup=folium.Popup(f"""
                <div style='font-family:Segoe UI;min-width:160px'>
                    <b style='font-size:15px'>{wilaya}</b><br>
                    <span style='color:{color};font-weight:700;font-size:18px'>{score*100:.1f}%</span>
                    &nbsp;<span style='color:#666'>{niveau}</span><br><br>
                    <span style='color:#555'>🌡️ Stress env. : {row['stress_score']:.2f}</span><br>
                    <span style='color:#555'>🏥 Hôpital : {row['hospital_distance_km']} km</span>
                </div>""",
                max_width=220
            ),
            tooltip=folium.Tooltip(
                f"<b>{wilaya}</b> — {score*100:.1f}% ({niveau})",
                style="font-family:Segoe UI;font-size:13px"
            )
        ).add_to(m)

    # Légende
    legend = """
    <div style='position:fixed;bottom:30px;left:30px;background:white;
                padding:12px 16px;border-radius:10px;border:1px solid #ddd;
                font-family:Segoe UI;font-size:13px;z-index:1000;box-shadow:0 2px 8px rgba(0,0,0,0.1)'>
        <b>Niveau de risque</b><br>
        <span style='color:#e53e3e'>●</span> Élevé (&gt;60%)<br>
        <span style='color:#d97706'>●</span> Modéré (40-60%)<br>
        <span style='color:#059669'>●</span> Faible (&lt;40%)
    </div>"""
    m.get_root().html.add_child(folium.Element(legend))

    st_folium(m, width=None, height=520, returned_objects=[])

with col_table:
    st.markdown('<div class="section-title">📊 Classement des wilayas</div>', unsafe_allow_html=True)

    df_sorted = df.sort_values("avg_risk_score", ascending=False).reset_index(drop=True)
    df_sorted.index += 1
    df_sorted["Risque"] = (df_sorted["avg_risk_score"] * 100).round(1)
    df_sorted["Niveau"] = df_sorted["avg_risk_score"].apply(
        lambda x: "🔴 Élevé" if x >= 0.6 else ("🟡 Modéré" if x >= 0.4 else "🟢 Faible")
    )
    df_sorted["Stress"] = df_sorted["stress_score"].round(2)
    df_sorted["Hôpital"] = df_sorted["hospital_distance_km"].astype(int).astype(str) + " km"

    st.dataframe(
        df_sorted[["wilaya", "Risque", "Niveau", "Stress", "Hôpital"]],
        use_container_width=True,
        height=520,
        column_config={
            "wilaya":  st.column_config.TextColumn("Wilaya"),
            "Risque":  st.column_config.ProgressColumn("Risque %", min_value=0, max_value=100, format="%.1f%%"),
            "Niveau":  st.column_config.TextColumn("Niveau"),
            "Stress":  st.column_config.NumberColumn("Stress env.", format="%.2f"),
            "Hôpital": st.column_config.TextColumn("Dist. hôpital"),
        }
    )

# ── SIMULATEUR PATIENT ───────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title">🩺 Simulateur de risque patient</div>', unsafe_allow_html=True)

with st.form("patient_form"):
    c1, c2, c3 = st.columns(3)
    with c1:
        age    = st.number_input("Âge (ans)", 18, 100, 45)
        weight = st.number_input("Poids (kg)", 40, 200, 80)
        height = st.number_input("Taille (cm)", 140, 210, 170)
    with c2:
        glucose = st.number_input("Glycémie (mg/dL)", 50, 400, 120)
        bp_sys  = st.number_input("Tension systolique (mmHg)", 80, 200, 120)
        bp_dia  = st.number_input("Tension diastolique (mmHg)", 50, 130, 80)
    with c3:
        wilaya    = st.selectbox("Wilaya", sorted(COORDS.keys()))
        family_hx = st.radio("Antécédents familiaux diabète", ["Non", "Oui"])
        st.markdown("<br>", unsafe_allow_html=True)

    submitted = st.form_submit_button("🔍 Analyser le risque", use_container_width=True)

if submitted:
    payload = {
        "age": age, "weight_kg": weight, "height_cm": height,
        "blood_pressure_systolic": bp_sys, "blood_pressure_diastolic": bp_dia,
        "glucose": glucose,
        "family_history": 1 if family_hx == "Oui" else 0,
        "wilaya": wilaya
    }
    with st.spinner("Analyse IA en cours..."):
        try:
            r   = requests.post("http://127.0.0.1:8000/predict", json=payload, timeout=10)
            res = r.json()
            score = res["risk_score"]
            level = res["risk_level"]
            is_high = level == "HIGH"

            css_class    = "result-high"    if is_high else "result-low"
            title_class  = "result-title-high" if is_high else "result-title-low"
            icon         = "🔴" if is_high else "🟢"
            verdict      = "RISQUE ÉLEVÉ — Consultation recommandée" if is_high else "RISQUE FAIBLE"

            st.markdown(f"""
            <div class="{css_class}">
                <p class="{title_class}">{icon} {verdict}</p>
                <p class="result-score">
                    Score de risque : <b>{score*100:.1f}%</b> &nbsp;|&nbsp;
                    IMC : <b>{res['bmi']}</b> &nbsp;|&nbsp;
                    Wilaya : <b>{res['wilaya']}</b>
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>**Top 3 facteurs déterminants (SHAP) :**", unsafe_allow_html=True)
            cols = st.columns(3)
            for i, exp in enumerate(res["explanations"]):
                with cols[i]:
                    arrow = "⬆️ Augmente" if exp["direction"] == "augmente" else "⬇️ Réduit"
                    color = "#e53e3e" if exp["direction"] == "augmente" else "#059669"
                    st.markdown(f"""
                    <div style='background:white;border:1px solid #E2E8F0;border-radius:10px;
                                padding:14px;text-align:center;box-shadow:0 2px 6px rgba(0,0,0,0.05)'>
                        <div style='font-size:12px;color:#64748b;margin-bottom:4px'>{exp['feature']}</div>
                        <div style='font-size:16px;font-weight:700;color:{color}'>{arrow}</div>
                        <div style='font-size:13px;color:#374151'>Impact : {exp['impact']}</div>
                    </div>""", unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Erreur API : {e}")