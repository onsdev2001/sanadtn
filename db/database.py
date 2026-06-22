import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json

# Configuration
DB_CONFIG = {
    "host":     "localhost",
    "port":     5433,
    "database": "sanad",
    "user":     "postgres",
    "password": "sanad2026"  
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def init_db():
    """Crée les tables si elles n'existent pas"""
    conn = get_connection()
    cur  = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id              SERIAL PRIMARY KEY,
            created_at      TIMESTAMP DEFAULT NOW(),
            age             FLOAT,
            bmi             FLOAT,
            glucose         FLOAT,
            blood_pressure  FLOAT,
            cholesterol     FLOAT,
            wilaya          VARCHAR(50),
            disease_type    VARCHAR(50),
            risk_score      FLOAT,
            risk_level      VARCHAR(10),
            top_feature_1   VARCHAR(100),
            top_feature_2   VARCHAR(100),
            top_feature_3   VARCHAR(100),
            pollution_index FLOAT,
            poverty_rate    FLOAT
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            SERIAL PRIMARY KEY,
            created_at    TIMESTAMP DEFAULT NOW(),
            username      VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            role          VARCHAR(20) DEFAULT 'nurse',
            wilaya        VARCHAR(50)
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Tables créées : predictions, users")

def save_prediction(data: dict):
    """Sauvegarde une prédiction en base"""
    conn = get_connection()
    cur  = conn.cursor()

    expl = data.get("explanations", [{},{},{}])

    cur.execute("""
        INSERT INTO predictions
            (age, bmi, glucose, blood_pressure, cholesterol,
             wilaya, disease_type, risk_score, risk_level,
             top_feature_1, top_feature_2, top_feature_3,
             pollution_index, poverty_rate)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        data.get("age"),
        data.get("bmi"),
        data.get("glucose"),
        data.get("blood_pressure"),
        data.get("cholesterol"),
        data.get("wilaya"),
        data.get("disease_type"),
        data.get("risk_score"),
        data.get("risk_level"),
        expl[0].get("feature") if len(expl) > 0 else None,
        expl[1].get("feature") if len(expl) > 1 else None,
        expl[2].get("feature") if len(expl) > 2 else None,
        data.get("pollution_index"),
        data.get("poverty_rate"),
    ))

    conn.commit()
    cur.close()
    conn.close()

def get_stats():
    """Statistiques globales pour le dashboard"""
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT
            COUNT(*)                                          AS total,
            SUM(CASE WHEN risk_level='HIGH' THEN 1 ELSE 0 END) AS high_risk,
            ROUND(AVG(risk_score)::numeric, 3)                AS avg_score,
            ROUND(AVG(bmi)::numeric, 1)                       AS avg_bmi,
            ROUND(AVG(glucose)::numeric, 1)                   AS avg_glucose
        FROM predictions;
    """)
    stats = dict(cur.fetchone())

    cur.execute("""
        SELECT wilaya,
               COUNT(*) AS total,
               ROUND(AVG(risk_score)::numeric, 3) AS avg_risk
        FROM predictions
        GROUP BY wilaya
        ORDER BY avg_risk DESC;
    """)
    by_wilaya = [dict(r) for r in cur.fetchall()]

    cur.close()
    conn.close()
    return {"global": stats, "by_wilaya": by_wilaya}

if __name__ == "__main__":
    init_db()