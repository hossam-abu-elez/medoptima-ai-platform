"""
backend/server.py — MedOptima v4 Full-Stack Server
الـ API الكاملة مبنية على Kaggle Disease-Symptom Dataset
Run: python backend/server.py
"""
import json, sys, re
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from backend.engines.kbs_engine import run_kbs
from backend.engines.nn_model   import run_nn, get_model_info
from backend.engines.optimizer  import run_ga
import backend.database as db

FRONTEND = ROOT / "frontend"
KAGGLE   = ROOT / "data" / "kaggle"

with open(KAGGLE / "metadata.json") as f:
    META = json.load(f)

DISEASES = META["diseases"]
SYMPTOMS = META["symptoms"]

MIME = {".html":"text/html;charset=utf-8",".css":"text/css",".js":"application/javascript",
        ".json":"application/json",".png":"image/png",".svg":"image/svg+xml"}

# Drug interactions database
INTERACTIONS = [
    (["Aspirin","Clopidogrel"],    "danger","Dual antiplatelet: major GI bleed risk. Confirm ACS indication."),
    (["Metformin","SGLT2"],        "safe",  "Additive glucose-lowering. Monitor for hypoglycaemia during fasting."),
    (["Lisinopril","SGLT2"],       "warn",  "Additive hypotensive effect. Monitor eGFR and potassium closely."),
    (["Warfarin","Aspirin"],        "danger","Major: greatly increased bleeding. Avoid unless INR monitored."),
    (["Rifampicin","Warfarin"],     "warn",  "Rifampicin induces CYP2C9 — reduces warfarin effect significantly."),
    (["Metronidazole","Alcohol"],   "danger","Disulfiram-like reaction. Absolute contraindication."),
    (["Ciprofloxacin","Antacid"],   "warn",  "Antacids chelate ciprofloxacin — give 2hr apart."),
    (["Methotrexate","NSAIDs"],     "warn",  "NSAIDs reduce MTX clearance — increased toxicity risk."),
    (["Levothyroxine","Calcium"],   "warn",  "Calcium reduces T4 absorption — separate by ≥4 hours."),
    (["Amlodipine","Simvastatin"],  "warn",  "Amlodipine raises simvastatin exposure — max 20mg simvastatin."),
]

def check_interactions(drug_names):
    results = []
    names_lower = [n.lower() for n in drug_names]
    for pair, level, msg in INTERACTIONS:
        if all(any(k.lower() in n for n in names_lower) for k in pair):
            results.append({"drugs": pair, "level": level, "message": msg})
    if not results:
        results.append({"drugs": drug_names[:2] if len(drug_names)>=2 else drug_names,
                        "level":"safe","message":"No clinically significant interactions detected between selected agents."})
    return results

def triage(top_prob, disease):
    CRITICAL = {"Heart attack","Tuberculosis","AIDS","Paralysis (brain hemorrhage)","Dengue"}
    HIGH     = {"Malaria","Typhoid","Pneumonia","Hepatitis B","Hepatitis C","Hepatitis D","Hepatitis E","Bronchial Asthma"}
    if top_prob > 0.65 or disease in CRITICAL: return "Critical","red"
    if top_prob > 0.45 or disease in HIGH:     return "High","orange"
    if top_prob > 0.28:                         return "Medium","yellow"
    return "Low","green"

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",len(body))
        self.send_header("Access-Control-Allow-Origin","*")
        self.end_headers(); self.wfile.write(body)

    def send_file(self, path: Path):
        ext  = path.suffix.lower()
        mime = MIME.get(ext,"application/octet-stream")
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",len(data))
        self.end_headers(); self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Access-Control-Allow-Methods","GET,POST,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers","Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        # Static
        if path == "/" or path == "/index.html": return self.send_file(FRONTEND/"index.html")
        for a in [FRONTEND/path.lstrip("/"), FRONTEND/(path.lstrip("/")+".html")]:
            if a.exists() and a.is_file(): return self.send_file(a)
        # API
        if path == "/api/health":
            info = get_model_info()
            arch = info["architecture"]
            return self.send_json({"status":"ok","model":f"{arch.get('n_in',117)}→{arch.get('h1',256)}→{arch.get('h2',128)}→{arch.get('h3',64)}→{arch.get('n_out',41)}","val_accuracy":info["val_accuracy"],"test_accuracy":info["test_accuracy"],"patients":len(db.get_all()),"dataset":"Kaggle Disease-Symptom"})
        if path == "/api/patients":    return self.send_json(db.get_all())
        if path == "/api/analytics":   return self.send_json(db.analytics())
        if path == "/api/nn/status":   return self.send_json(get_model_info())
        if path == "/api/diseases":    return self.send_json([{"id":d,"name":d,"symptoms":META["disease_symptom_map"].get(d,[])} for d in DISEASES])
        if path == "/api/symptoms":    return self.send_json([{"id":s,"label":s.replace("_"," ").title()} for s in SYMPTOMS])
        if path == "/api/kaggle/meta": return self.send_json(META)
        m = re.match(r"^/api/patients/([^/]+)$", path)
        if m:
            p = db.get_by_id(m.group(1))
            return self.send_json(p) if p else self.send_json({"error":"not found"},404)
        self.send_json({"error":"not found"},404)

    def do_POST(self):
        path   = urlparse(self.path).path.rstrip("/")
        length = int(self.headers.get("Content-Length",0))
        body   = json.loads(self.rfile.read(length) or b"{}") if length else {}

        if path == "/api/patients":
            return self.send_json(db.create(body), 201)

        if path == "/api/analyze":
            present_syms = body.get("symptoms", [])   # list of symptom IDs
            budget       = int(body.get("budget", 300))

            # ── KBS (Kaggle rules) ──────────────────────────────────────────
            kbs_result = run_kbs(present_syms)

            # ── Neural Network (Kaggle-trained weights) ────────────────────
            nn_result = run_nn(present_syms)

            # ── Dynamic fusion: α = 0.10 + (1−conf)×0.50 ──────────────────
            conf  = nn_result["confidence"]
            alpha = 0.10 + (1 - conf) * 0.50

            nn_probs  = nn_result["probabilities"]
            kbs_scores= kbs_result["scores"]
            all_ids   = list(set(list(nn_probs)+list(kbs_scores)))

            fused = {}
            for did in all_ids:
                fused[did] = round((1-alpha)*nn_probs.get(did,0) + alpha*kbs_scores.get(did,0), 8)

            total = sum(fused.values())
            if total > 0:
                fused = {k: round(v/total,8) for k,v in fused.items()}

            sorted_dx = sorted(fused.items(), key=lambda x: x[1], reverse=True)
            top_disease, top_prob = sorted_dx[0]

            risk_label, risk_color = triage(top_prob, top_disease)

            # ── GA Optimizer ───────────────────────────────────────────────
            ga_result = run_ga(top_disease, budget)

            # Drug interactions
            all_drugs = []
            for plan in ga_result["plans"]:
                all_drugs += [d["name"] for d in plan["drugs"]]
            interactions = check_interactions(all_drugs[:6])

            # Differential
            diff = []
            for did, prob in sorted_dx[:10]:
                diff.append({
                    "id": did, "name": did,
                    "probability": round(prob*100, 2),
                    "nn_prob":     round(nn_probs.get(did,0)*100, 2),
                    "kbs_prob":    round(kbs_scores.get(did,0)*100, 2),
                    "symptoms":    META["disease_symptom_map"].get(did, []),
                })

            # Which Kaggle symptoms matched
            ds_syms = META["disease_symptom_map"].get(top_disease, [])
            matched = [s for s in present_syms if s in ds_syms]
            missing = [s for s in ds_syms if s not in present_syms]

            return self.send_json({
                "triage":              {"risk": risk_label, "color": risk_color},
                "primary_diagnosis":   {"name": top_disease, "probability": round(top_prob*100, 2)},
                "differential":        diff,
                "neural_network":      {"confidence": round(conf*100,2), "entropy": nn_result["entropy"], "alpha_fusion": round(alpha,3), "nn_weight_pct": round((1-alpha)*100,1), "kbs_weight_pct": round(alpha*100,1)},
                "kbs":                 {"fired_rules": kbs_result["fired_rules"], "rules_count": len(kbs_result["fired_rules"])},
                "symptom_analysis":    {"matched_to_disease": matched, "missing_from_disease": missing[:5], "total_present": len(present_syms)},
                "treatment":           ga_result,
                "drug_interactions":   interactions,
            })

        self.send_json({"error":"not found"},404)

    def do_PUT(self):
        path   = urlparse(self.path).path.rstrip("/")
        length = int(self.headers.get("Content-Length",0))
        body   = json.loads(self.rfile.read(length) or b"{}")
        m = re.match(r"^/api/patients/([^/]+)$", path)
        if m:
            u = db.update(m.group(1), body)
            return self.send_json(u) if u else self.send_json({"error":"not found"},404)
        self.send_json({"error":"not found"},404)

    def do_DELETE(self):
        path = urlparse(self.path).path.rstrip("/")
        m = re.match(r"^/api/patients/([^/]+)$", path)
        if m:
            return self.send_json({"deleted": db.delete(m.group(1))})
        self.send_json({"error":"not found"},404)

if __name__ == "__main__":
    port = 8000
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║       MedOptima AI Platform v4 — Kaggle Edition              ║
╠══════════════════════════════════════════════════════════════╣
║  Dataset  : Kaggle Disease-Symptom (41 diseases, 117 syms)   ║
║  NN Acc   : 99.46% Test | 99.6% Val | 117→256→128→64→41     ║
║  URL      : http://localhost:{port}                              ║
║  Patients : http://localhost:{port}/patients                     ║
║  Checker  : http://localhost:{port}/checker                      ║
║  Analytics: http://localhost:{port}/analytics                    ║
╚══════════════════════════════════════════════════════════════╝
""")
    server = HTTPServer(("",port), Handler)
    try:    server.serve_forever()
    except KeyboardInterrupt: print("\n✓ Server stopped.")
