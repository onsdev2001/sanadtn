import { useState } from "react";
import axios from "axios";
import { FaHeartbeat, FaUserMd, FaUser, FaMapMarkerAlt, FaWeight, FaRuler, FaTint, FaBrain, FaShieldAlt, FaSignOutAlt } from "react-icons/fa";

const API = "http://127.0.0.1:8000";

const WILAYAS = [
  "Ariana","Beja","Ben Arous","Bizerte","Gabes","Gafsa","Jendouba",
  "Kairouan","Kasserine","Kebili","Le Kef","Mahdia","Manouba","Medenine",
  "Monastir","Nabeul","Sfax","Sidi Bouzid","Siliana","Sousse","Tataouine",
  "Tozeur","Tunis","Zaghouan"
];

// ─── LOGIN PAGE ───────────────────────────────────────────────────────────────
function LoginPage({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);

  const ACCOUNTS = [
    { user:"infirmier", pass:"infirmier123", emoji:"👩‍⚕️", label:"Utilisateur", color:"#059669" },
  
  ];

  const fillDemo = (acc) => { setUsername(acc.user); setPassword(acc.pass); setError(null); };

  const submit = async () => {
    if (!username || !password) return setError("Veuillez remplir tous les champs.");
    setLoading(true); setError(null);
    try {
      const body = new URLSearchParams({ username, password });
      const res  = await axios.post(`${API}/login`, body, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" }
      });
      onLogin(res.data);
    } catch (e) {
      setError(e.response?.status === 401 ? "Identifiants incorrects." : "API non disponible. Lancez uvicorn d'abord.");
    }
    setLoading(false);
  };

  return (
    <div style={{ minHeight:"100vh", background:"linear-gradient(135deg,#1a56db 0%,#0e9f6e 100%)", display:"flex", alignItems:"center", justifyContent:"center", padding:16 }}>
      <div style={{ background:"#fff", borderRadius:20, padding:"40px 36px", width:"100%", maxWidth:400, boxShadow:"0 20px 60px rgba(0,0,0,0.2)" }}>

        <div style={{ textAlign:"center", marginBottom:28 }}>
          <FaHeartbeat style={{ fontSize:48, color:"#1a56db" }} />
          <h1 style={{ fontSize:26, fontWeight:700, color:"#1a56db", margin:"8px 0 4px" }}>Sanad AI — سند</h1>
          <p style={{ fontSize:13, color:"#64748b", margin:0 }}>Système National de Santé Préventive — Tunisie</p>
        </div>

        <p style={{ fontSize:12, fontWeight:600, color:"#64748b", marginBottom:8 }}>Connexion rapide :</p>
        <div style={{ display:"grid", gridTemplateColumns:"1fr", gap:8, marginBottom:20 }}>
          {ACCOUNTS.map(acc => (
            <div key={acc.user} onClick={() => fillDemo(acc)}
              style={{ borderRadius:10, padding:"10px 6px", textAlign:"center", cursor:"pointer",
                border: username===acc.user ? `2px solid ${acc.color}` : "2px solid #E2E8F0",
                background: username===acc.user ? "#EBF5FF" : "#fff" }}>
              <div style={{ fontSize:22 }}>{acc.emoji}</div>
              <div style={{ fontSize:10, fontWeight:700, color:acc.color, marginTop:3 }}>{acc.label}</div>
            </div>
          ))}
        </div>

        {error && <div style={{ background:"#FFF5F5", color:"#c53030", border:"1px solid #FEB2B2", borderRadius:10, padding:"10px 14px", marginBottom:14, fontSize:13, textAlign:"center" }}>{error}</div>}

        <label style={{ display:"block", fontSize:13, fontWeight:600, color:"#374151", marginBottom:5 }}>Nom d'utilisateur</label>
        <input style={{ width:"100%", padding:"11px 14px", borderRadius:10, fontSize:14, border:"1.5px solid #E2E8F0", outline:"none", boxSizing:"border-box", background:"#FAFAFA", color:"#1e293b", marginBottom:14 }}
          value={username} onChange={e => setUsername(e.target.value)}
          placeholder="infirmier"
          onKeyDown={e => e.key==="Enter" && submit()} />

        <label style={{ display:"block", fontSize:13, fontWeight:600, color:"#374151", marginBottom:5 }}>Mot de passe</label>
        <input style={{ width:"100%", padding:"11px 14px", borderRadius:10, fontSize:14, border:"1.5px solid #E2E8F0", outline:"none", boxSizing:"border-box", background:"#FAFAFA", color:"#1e293b", marginBottom:14 }}
          type="password" value={password} onChange={e => setPassword(e.target.value)}
          placeholder="••••••••"
          onKeyDown={e => e.key==="Enter" && submit()} />

        <button style={{ width:"100%", padding:13, borderRadius:12, fontSize:15, fontWeight:700, border:"none", cursor:"pointer", background:"linear-gradient(135deg,#1a56db,#0e9f6e)", color:"#fff", opacity:loading?0.7:1 }}
          onClick={submit} disabled={loading}>
          {loading ? "⏳ Connexion..." : "🔐 Se connecter"}
        </button>

        <p style={{ textAlign:"center", fontSize:11, color:"#94a3b8", marginTop:16 }}>
          <FaShieldAlt style={{ marginRight:4 }} /> Authentification sécurisée JWT — Sanad
        </p>
      </div>
    </div>
  );
}

// ─── TON APP ORIGINAL — RIEN N'A CHANGÉ ──────────────────────────────────────
function MainApp({ user, onLogout }) {
  const [mode, setMode]       = useState("citizen");
  const [form, setForm]       = useState({
    age: "", weight_kg: "", height_cm: "",
    glucose: "", blood_pressure_systolic: "",
    blood_pressure_diastolic: "", wilaya: "Tunis", family_history: 0
  });
  const [result, setResult]   = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);

  const update = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const submit = async () => {
    setLoading(true); setError(null); setResult(null);
    try {
      const payload = {
        age: parseFloat(form.age),
        weight_kg: parseFloat(form.weight_kg),
        height_cm: parseFloat(form.height_cm),
        glucose: parseFloat(form.glucose),
        blood_pressure_systolic: parseFloat(form.blood_pressure_systolic),
        blood_pressure_diastolic: parseFloat(form.blood_pressure_diastolic),
        wilaya: form.wilaya,
        family_history: form.family_history
      };
      const res = await axios.post("http://127.0.0.1:8000/predict", payload);
      setResult(res.data);
    } catch (e) {
      setError("Erreur de connexion à l'API. Vérifiez que le serveur est démarré.");
    }
    setLoading(false);
  };

  const isHigh = result?.risk_level === "HIGH";

  return (
    <div style={styles.page}>

      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <FaHeartbeat style={{ fontSize: 28, color: "#fff", marginRight: 12 }} />
          <div>
            <div style={styles.headerTitle}>Sanad AI — سند</div>
            <div style={styles.headerSub}>Système National de Santé Préventive</div>
          </div>
        </div>

        <div style={{ display:"flex", alignItems:"center", gap:12 }}>
          <div style={styles.toggle}>
            <button style={{ ...styles.toggleBtn, ...(mode === "citizen" ? styles.toggleActive : {}) }} onClick={() => setMode("citizen")}>
              <FaUser style={{ marginRight: 6 }} /> Citoyen
            </button>
            <button style={{ ...styles.toggleBtn, ...(mode === "nurse" ? styles.toggleActive : {}) }} onClick={() => setMode("nurse")}>
              <FaUserMd style={{ marginRight: 6 }} /> Infirmier(e)
            </button>
          </div>


            <div style={{ color:"rgba(255,255,255,0.75)", fontSize:11 }}>
              
            
          </div>
          <button onClick={onLogout} style={{ display:"flex", alignItems:"center", gap:6, padding:"7px 12px", border:"none", borderRadius:8, cursor:"pointer", background:"rgba(255,255,255,0.2)", color:"#fff", fontSize:13, fontWeight:600 }}>
            <FaSignOutAlt /> Déconnexion
          </button>
        </div>
      </div>

      <div style={styles.container}>

        <div style={mode === "nurse" ? styles.badgeNurse : styles.badgeCitizen}>
          {mode === "nurse" ? "👩‍⚕️ Mode Infirmier — Saisie clinique" : "👤 Mode Citoyen — Auto-évaluation"}
        </div>

        <div style={styles.card}>
          <div style={styles.cardTitle}>
            <FaBrain style={{ marginRight: 8, color: "#1a56db" }} />
            {mode === "nurse" ? "Données cliniques du patient" : "Vos informations de santé"}
          </div>

          <div style={styles.grid}>
            <Field icon={<FaUser />} label="Âge (ans)" value={form.age} onChange={v => update("age", v)} placeholder="Ex: 45" />
            <Field icon={<FaWeight />} label="Poids (kg)" value={form.weight_kg} onChange={v => update("weight_kg", v)} placeholder="Ex: 80" />
            <Field icon={<FaRuler />} label="Taille (cm)" value={form.height_cm} onChange={v => update("height_cm", v)} placeholder="Ex: 170" />
            <Field icon={<FaTint />} label="Glycémie (mg/dL)" value={form.glucose} onChange={v => update("glucose", v)} placeholder="Ex: 120" highlight={mode === "nurse"} />
            <Field label={mode === "nurse" ? "Tension systolique (mmHg)" : "Tension haute (mmHg)"} value={form.blood_pressure_systolic} onChange={v => update("blood_pressure_systolic", v)} placeholder="Ex: 120" />
            <Field label={mode === "nurse" ? "Tension diastolique (mmHg)" : "Tension basse (mmHg)"} value={form.blood_pressure_diastolic} onChange={v => update("blood_pressure_diastolic", v)} placeholder="Ex: 80" />
          </div>

          <div style={styles.fieldWrap}>
            <label style={styles.label}><FaMapMarkerAlt style={{ marginRight: 6, color: "#1a56db" }} />Gouvernorat (Wilaya)</label>
            <select style={styles.select} value={form.wilaya} onChange={e => update("wilaya", e.target.value)}>
              {WILAYAS.map(w => <option key={w}>{w}</option>)}
            </select>
          </div>

          <div style={styles.fieldWrap}>
            <label style={styles.label}>Antécédents familiaux de diabète</label>
            <div style={styles.radioGroup}>
              {["Non", "Oui"].map((opt, i) => (
                <button key={opt} style={{ ...styles.radioBtn, ...(form.family_history === i ? styles.radioBtnActive : {}) }} onClick={() => update("family_history", i)}>
                  {opt}
                </button>
              ))}
            </div>
          </div>

          <button style={{ ...styles.submitBtn, opacity: loading ? 0.7 : 1 }} onClick={submit} disabled={loading}>
            {loading ? "⏳ Analyse en cours..." : "🔍 Analyser mon risque"}
          </button>

          {error && <div style={styles.errorBox}>{error}</div>}
        </div>

        {result && (
          <div style={{ ...styles.resultCard, borderLeftColor: isHigh ? "#e53e3e" : "#059669" }}>
            <div style={styles.verdictRow}>
              <div style={{ ...styles.verdictIcon, background: isHigh ? "#FFF5F5" : "#F0FFF4" }}>{isHigh ? "🔴" : "🟢"}</div>
              <div>
                <div style={{ ...styles.verdictTitle, color: isHigh ? "#e53e3e" : "#059669" }}>
                  {isHigh ? "Risque Élevé — Consultation recommandée" : "Risque Faible"}
                </div>
                <div style={styles.verdictSub}>
                  Score : <b>{(result.risk_score * 100).toFixed(1)}%</b>&nbsp;|&nbsp;IMC : <b>{result.bmi}</b>&nbsp;|&nbsp;{result.wilaya}
                </div>
              </div>
            </div>

            <div style={styles.barWrap}>
              <div style={styles.barBg}>
                <div style={{ ...styles.barFill, width: `${result.risk_score * 100}%`, background: isHigh ? "linear-gradient(90deg,#f6ad55,#e53e3e)" : "linear-gradient(90deg,#68d391,#059669)" }} />
              </div>
              <span style={styles.barLabel}>{(result.risk_score * 100).toFixed(1)}%</span>
            </div>

            <div style={styles.shapTitle}>🧠 Facteurs déterminants (Intelligence Artificielle)</div>
            <div style={styles.shapGrid}>
              {result.explanations.map((exp, i) => (
                <div key={i} style={styles.shapCard}>
                  <div style={styles.shapFeature}>{exp.feature}</div>
                  <div style={{ ...styles.shapDir, color: exp.direction === "augmente" ? "#e53e3e" : "#059669" }}>
                    {exp.direction === "augmente" ? "⬆️ Augmente le risque" : "⬇️ Réduit le risque"}
                  </div>
                  <div style={styles.shapImpact}>Impact : {exp.impact}</div>
                </div>
              ))}
            </div>

            <div style={{ ...styles.messageBox, background: isHigh ? "#FFF5F5" : "#F0FFF4", color: isHigh ? "#c53030" : "#276749" }}>
              {isHigh ? "⚠️ Ce résultat est indicatif. Consultez un médecin pour un diagnostic complet." : "✅ Continuez à maintenir un mode de vie sain et effectuez des bilans réguliers."}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function Field({ icon, label, value, onChange, placeholder, highlight }) {
  return (
    <div style={styles.fieldWrap}>
      <label style={styles.label}>
        {icon && <span style={{ marginRight: 6, color: "#1a56db" }}>{icon}</span>}
        {label}
      </label>
      <input type="number" style={{ ...styles.input, ...(highlight ? styles.inputHighlight : {}) }}
        value={value} onChange={e => onChange(e.target.value)} placeholder={placeholder} />
    </div>
  );
}

const styles = {
  page: { minHeight: "100vh", background: "#F7F9FC", fontFamily: "'Segoe UI', sans-serif" },
  header: { background: "linear-gradient(135deg, #1a56db 0%, #0e9f6e 100%)", padding: "18px 32px", display: "flex", alignItems: "center", justifyContent: "space-between" },
  headerLeft:  { display: "flex", alignItems: "center" },
  headerTitle: { color: "#fff", fontSize: 22, fontWeight: 700 },
  headerSub:   { color: "rgba(255,255,255,0.8)", fontSize: 13 },
  toggle: { display: "flex", background: "rgba(255,255,255,0.15)", borderRadius: 10, padding: 4 },
  toggleBtn: { display: "flex", alignItems: "center", padding: "8px 18px", border: "none", borderRadius: 8, cursor: "pointer", background: "transparent", color: "#fff", fontSize: 14, fontWeight: 600 },
  toggleActive: { background: "#fff", color: "#1a56db" },
  container: { maxWidth: 860, margin: "0 auto", padding: "32px 16px" },
  badgeNurse:   { background: "#EBF5FF", color: "#1a56db", borderRadius: 8, padding: "10px 18px", fontWeight: 600, fontSize: 14, marginBottom: 20, display: "inline-block", border: "1px solid #BFDBFE" },
  badgeCitizen: { background: "#F0FFF4", color: "#059669", borderRadius: 8, padding: "10px 18px", fontWeight: 600, fontSize: 14, marginBottom: 20, display: "inline-block", border: "1px solid #A7F3D0" },
  card: { background: "#fff", borderRadius: 16, padding: 32, boxShadow: "0 4px 20px rgba(0,0,0,0.08)", border: "1px solid #E2E8F0", marginBottom: 24 },
  cardTitle: { fontSize: 18, fontWeight: 700, color: "#1e293b", marginBottom: 24, display: "flex", alignItems: "center" },
  grid: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 16 },
  fieldWrap: { marginBottom: 16 },
  label: { display: "block", fontSize: 13, fontWeight: 600, color: "#374151", marginBottom: 6 },
  input: { width: "100%", padding: "11px 14px", borderRadius: 10, fontSize: 15, border: "1.5px solid #E2E8F0", outline: "none", boxSizing: "border-box", background: "#FAFAFA", color: "#1e293b" },
  inputHighlight: { border: "1.5px solid #1a56db", background: "#EBF5FF" },
  select: { width: "100%", padding: "11px 14px", borderRadius: 10, fontSize: 15, border: "1.5px solid #E2E8F0", outline: "none", background: "#FAFAFA", color: "#1e293b", cursor: "pointer" },
  radioGroup: { display: "flex", gap: 12 },
  radioBtn: { flex: 1, padding: "11px", borderRadius: 10, fontSize: 15, border: "1.5px solid #E2E8F0", cursor: "pointer", background: "#FAFAFA", color: "#374151", fontWeight: 600 },
  radioBtnActive: { background: "#1a56db", color: "#fff", border: "1.5px solid #1a56db" },
  submitBtn: { width: "100%", padding: "14px", borderRadius: 12, fontSize: 16, fontWeight: 700, border: "none", cursor: "pointer", marginTop: 8, background: "linear-gradient(135deg, #1a56db, #0e9f6e)", color: "#fff", letterSpacing: 0.3 },
  errorBox: { background: "#FFF5F5", color: "#c53030", border: "1px solid #FEB2B2", borderRadius: 10, padding: "12px 16px", marginTop: 12, fontSize: 14 },
  resultCard: { background: "#fff", borderRadius: 16, padding: 32, boxShadow: "0 4px 20px rgba(0,0,0,0.08)", border: "1px solid #E2E8F0", borderLeft: "6px solid" },
  verdictRow:  { display: "flex", alignItems: "center", gap: 16, marginBottom: 20 },
  verdictIcon: { fontSize: 36, borderRadius: 12, padding: 12 },
  verdictTitle:{ fontSize: 20, fontWeight: 700 },
  verdictSub:  { fontSize: 14, color: "#64748b", marginTop: 4 },
  barWrap:  { display: "flex", alignItems: "center", gap: 12, marginBottom: 24 },
  barBg:    { flex: 1, height: 12, background: "#E2E8F0", borderRadius: 99, overflow: "hidden" },
  barFill:  { height: "100%", borderRadius: 99, transition: "width 0.8s ease" },
  barLabel: { fontSize: 15, fontWeight: 700, color: "#1e293b", minWidth: 44 },
  shapTitle: { fontSize: 15, fontWeight: 700, color: "#1e293b", marginBottom: 14 },
  shapGrid:  { display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 14, marginBottom: 20 },
  shapCard:  { background: "#F8FAFC", borderRadius: 12, padding: 16, border: "1px solid #E2E8F0", textAlign: "center" },
  shapFeature: { fontSize: 12, color: "#64748b", marginBottom: 8, fontWeight: 600 },
  shapDir:     { fontSize: 14, fontWeight: 700, marginBottom: 4 },
  shapImpact:  { fontSize: 13, color: "#374151" },
  messageBox: { borderRadius: 10, padding: "14px 18px", fontSize: 14, fontWeight: 500 },
};

// ─── ROOT ─────────────────────────────────────────────────────────────────────
export default function App() {
  const [user, setUser] = useState(() => {
    try { const s = localStorage.getItem("sanad_user"); return s ? JSON.parse(s) : null; }
    catch { return null; }
  });

  const handleLogin  = (data) => { localStorage.setItem("sanad_user", JSON.stringify(data)); setUser(data); };
  const handleLogout = ()     => { localStorage.removeItem("sanad_user"); setUser(null); };

  if (!user) return <LoginPage onLogin={handleLogin} />;
  return <MainApp user={user} onLogout={handleLogout} />;
}
