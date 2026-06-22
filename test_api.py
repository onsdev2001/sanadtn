import urllib.request, json

data = json.dumps({
    "age": 30,
    "weight_kg": 65,
    "height_cm": 165,
    "blood_pressure_systolic": 110,
    "blood_pressure_diastolic": 70,
    "glucose": 95,
    "family_history": 0,
    "wilaya": "Sousse"
}).encode()

req = urllib.request.Request(
    "http://127.0.0.1:8000/predict",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    res = urllib.request.urlopen(req)
    print(json.dumps(json.loads(res.read()), indent=2))
except urllib.error.HTTPError as e:
    print("ERREUR:", e.code)
    print(json.dumps(json.loads(e.read()), indent=2))