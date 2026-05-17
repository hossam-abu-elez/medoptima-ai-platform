"""backend/database.py — Patient store seeded with Kaggle disease names"""
import datetime

_patients = [
    {"id":"PT001","name":"Ahmed Hassan","name_ar":"أحمد حسان","age":48,"gender":"M","blood_type":"O+","diagnosis":"Hypertension","status":"Stable","risk":"Medium","ward":"Cardiology","last_visit":"2025-04-14","vitals":{"bp":"142/90","spo2":"97%","hr":76,"temp":36.8},"notes":"On Lisinopril. Follow-up in 2 weeks."},
    {"id":"PT002","name":"Fatima Al-Rashid","name_ar":"فاطمة الراشد","age":35,"gender":"F","blood_type":"A+","diagnosis":"Diabetes","status":"Active","risk":"High","ward":"Endocrinology","last_visit":"2025-04-15","vitals":{"bp":"118/76","spo2":"99%","hr":82,"temp":36.5},"notes":"HbA1c 8.2. Metformin initiated. Polyuria + polydipsia confirmed."},
    {"id":"PT003","name":"Omar Suleiman","name_ar":"عمر سليمان","age":61,"gender":"M","blood_type":"B-","diagnosis":"Tuberculosis","status":"Critical","risk":"High","ward":"Pulmonology","last_visit":"2025-04-16","vitals":{"bp":"110/70","spo2":"91%","hr":105,"temp":38.9},"notes":"AFB sputum positive. RHZE regimen started. Contact tracing initiated."},
    {"id":"PT004","name":"Nour Ibrahim","name_ar":"نور إبراهيم","age":27,"gender":"F","blood_type":"AB+","diagnosis":"Malaria","status":"Active","risk":"High","ward":"Infectious","last_visit":"2025-04-12","vitals":{"bp":"108/68","spo2":"97%","hr":98,"temp":39.4},"notes":"P. falciparum confirmed by RDT. Artemether-Lumefantrine started."},
    {"id":"PT005","name":"Khaled Mansour","name_ar":"خالد منصور","age":41,"gender":"M","blood_type":"O-","diagnosis":"Dengue","status":"Critical","risk":"High","ward":"Infectious","last_visit":"2025-04-16","vitals":{"bp":"96/62","spo2":"96%","hr":112,"temp":39.2},"notes":"Platelets 48K (declining). NS1 antigen positive. IV fluids."},
    {"id":"PT006","name":"Layla Mostafa","name_ar":"ليلى مصطفى","age":53,"gender":"F","blood_type":"A-","diagnosis":"Hypothyroidism","status":"Stable","risk":"Low","ward":"Endocrinology","last_visit":"2025-04-13","vitals":{"bp":"118/76","spo2":"98%","hr":58,"temp":36.2},"notes":"TSH 8.4. Levothyroxine 75mcg started. Follow-up TSH in 6 weeks."},
    {"id":"PT007","name":"Youssef Adel","name_ar":"يوسف عادل","age":26,"gender":"M","blood_type":"B+","diagnosis":"Pneumonia","status":"Active","risk":"Medium","ward":"Respiratory","last_visit":"2025-04-15","vitals":{"bp":"120/80","spo2":"93%","hr":96,"temp":38.8},"notes":"RLL consolidation on CXR. Amoxicillin-Clavulanate IV started."},
    {"id":"PT008","name":"Mariam Khalil","name_ar":"مريم خليل","age":44,"gender":"F","blood_type":"O+","diagnosis":"Migraine","status":"Stable","risk":"Low","ward":"Neurology","last_visit":"2025-04-09","vitals":{"bp":"122/80","spo2":"99%","hr":68,"temp":36.4},"notes":"Sumatriptan PRN. Topiramate for prophylaxis. MRI brain normal."},
    {"id":"PT009","name":"Hassan Nour","name_ar":"حسن نور","age":33,"gender":"M","blood_type":"A+","diagnosis":"Hepatitis B","status":"Active","risk":"Medium","ward":"Hepatology","last_visit":"2025-04-10","vitals":{"bp":"120/78","spo2":"99%","hr":72,"temp":37.1},"notes":"HBsAg positive. HBV DNA 2.4M IU/mL. Tenofovir initiated."},
    {"id":"PT010","name":"Sara Ahmed","name_ar":"سارة أحمد","age":29,"gender":"F","blood_type":"B-","diagnosis":"Urinary tract infection","status":"Stable","risk":"Low","ward":"Urology","last_visit":"2025-04-11","vitals":{"bp":"114/72","spo2":"99%","hr":78,"temp":37.8},"notes":"E. coli UTI. Nitrofurantoin 7-day course. Mid-stream urine culture sent."},
    {"id":"PT011","name":"Ali Mohammed","name_ar":"علي محمد","age":67,"gender":"M","blood_type":"AB-","diagnosis":"Heart attack","status":"Critical","risk":"High","ward":"ICU","last_visit":"2025-04-16","vitals":{"bp":"90/60","spo2":"95%","hr":110,"temp":36.9},"notes":"STEMI anterior wall. Primary PCI performed. Dual antiplatelet + heparin."},
    {"id":"PT012","name":"Rania Hassan","name_ar":"رانيا حسن","age":38,"gender":"F","blood_type":"O+","diagnosis":"Arthritis","status":"Active","risk":"Medium","ward":"Rheumatology","last_visit":"2025-04-08","vitals":{"bp":"118/74","spo2":"99%","hr":74,"temp":37.2},"notes":"RF positive, anti-CCP high. Methotrexate 10mg weekly started. DMARDs."},
]

def get_all():     return list(_patients)
def get_by_id(pid): return next((p for p in _patients if p["id"]==pid), None)

def create(data):
    new_id = f"PT{str(len(_patients)+1).zfill(3)}"
    p = {"id":new_id,"name":data.get("name","Unknown"),"name_ar":data.get("name_ar",""),
        "age":data.get("age",30),"gender":data.get("gender","M"),"blood_type":data.get("blood_type","O+"),
        "diagnosis":data.get("diagnosis","Unknown"),"status":data.get("status","Active"),
        "risk":data.get("risk","Low"),"ward":data.get("ward","General"),
        "last_visit":datetime.date.today().isoformat(),
        "vitals":data.get("vitals",{"bp":"120/80","spo2":"98%","hr":72,"temp":36.6}),
        "notes":data.get("notes","")}
    _patients.append(p); return p

def update(pid, data):
    p = get_by_id(pid)
    if not p: return None
    p.update(data); p["last_visit"]=datetime.date.today().isoformat(); return p

def delete(pid):
    global _patients
    before=len(_patients); _patients=[p for p in _patients if p["id"]!=pid]
    return len(_patients)<before

def analytics():
    total=len(_patients)
    return {
        "total":total,"active":sum(1 for p in _patients if p["status"]=="Active"),
        "critical":sum(1 for p in _patients if p["status"]=="Critical"),
        "stable":sum(1 for p in _patients if p["status"]=="Stable"),
        "high_risk":sum(1 for p in _patients if p["risk"]=="High"),
        "wards":{w:sum(1 for p in _patients if p["ward"]==w) for w in set(p["ward"] for p in _patients)},
        "diagnoses":{d:sum(1 for p in _patients if p["diagnosis"]==d) for d in set(p["diagnosis"] for p in _patients)},
        "gender_dist":{"M":sum(1 for p in _patients if p["gender"]=="M"),"F":sum(1 for p in _patients if p["gender"]=="F")},
        "avg_age":round(sum(p["age"] for p in _patients)/max(total,1),1),
        "risk_dist":{"Low":sum(1 for p in _patients if p["risk"]=="Low"),"Medium":sum(1 for p in _patients if p["risk"]=="Medium"),"High":sum(1 for p in _patients if p["risk"]=="High")},
    }
