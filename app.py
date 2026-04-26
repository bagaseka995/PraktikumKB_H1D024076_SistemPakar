from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Data gejala
gejala_list = {
    "F00": "Jenis kelamin",  # NEW
    "F01": "Umur kurang dari 20 tahun",
    "F02": "Umur antara 0–14 tahun",
    "F03": "Kurus (berdasarkan BMI)",
    "F04": "Riwayat keluarga diabetes",
    "F05": "Riwayat melahirkan bayi ≥ 4kg",
    "G01": "Sering merasa haus (Polidipsi)",
    "G02": "Sering merasa lapar (Polifagi)",
    "G03": "Sering buang air kecil (Poliuri)",
    "G04": "Suka Mual dan muntah",
    "G05": "Punya Gangguan penglihatan / Mata kabur",
    "G06": "Suka merasa Pusing",
    "G07": "Mudah lelah / Rasa lelah",
    "G08": "Suka mengalami Kesemutan",
    "G09": "mengalami Gatal-gatal seluruh tubuh tanpa sebab",
    "G10": "punya Bisul / Luka yang lama sembuh",
    "G11": "mengalami Infeksi kulit berulang",
    "G12": "mengalami Penurunan berat badan",
    "G15": "Sering mengantuk",
    "G16": "ada Gangguan pada gusi",
    "G17": "Sering merasa gelisah",
    "G18": "punya Air seni yang dikerubuti semut",
    "G19": "mengalami Batuk pilek berulang",
    "G20": "Impotensi / Keputihan",
    "G21": "Penglihatannya menurun",
    "G22": "ada Bercak hitam pada penglihatan",
    "G23": "mengalami Nyeri pada mata",
    "G24": "Hilang nafsu makan",
    "G25": "Insomnia",
    "G26": "Lemas",
    "G27": "punya Keringat yang berlebihan",
    "G28": "punya Gangguan keseimbangan",
    "G29": "sering Gemetar",
    "G30": "Sulit berkonsentrasi",
    "G31": "punya Gula darah tinggi",
    "G32": "punya Nafas cepat dan berbau keton",
    "G33": "Penurunan libido",
    "G34": "mengalami Sembelit",
    "G35": "mengalami Sesak nafas",
    "G36": "sering Mati rasa / kelemahan pada kaki",
    "G37": "Tidak ada nadi di kaki",
    "G38": "punya Kelumpuhan pada anggota tubuh",
    "G39": "Sulit berbicara",
    "G40": "Sulit untuk melihat",
    "G41": "Kesulitan menelan"
}

# Kategori diagnosis steps
diagnosis_steps = [
    {
        "id": "faktor-risiko",
        "title": "Faktor Risiko",
        "description": "Mohon isi informasi faktor risiko Anda",
        "gejala": ["F00", "F01", "F02", "F03", "F04", "F05"],
        "next": "gejala-umum"
    },
    {
        "id": "gejala-umum",
        "title": "Gejala Umum",
        "description": "Apakah Anda mengalami gejala-gejala berikut?",
        "gejala": ["G01", "G02", "G03", "G04", "G05", "G06", "G07", "G08", "G09", "G10", "G11", "G12"],
        "next": "gejala-neurologis"
    },
    {
        "id": "gejala-neurologis",
        "title": "Gejala Neurologis",
        "description": "Apakah Anda mengalami gejala-gejala berikut?",
        "gejala": ["G15", "G17", "G27", "G28", "G29", "G30", "G36", "G38", "G39"],
        "next": "gejala-mata"
    },
    {
        "id": "gejala-mata",
        "title": "Gejala Mata",
        "description": "Apakah Anda mengalami gejala-gejala berikut?",
        "gejala": ["G21", "G22", "G23", "G40"],
        "next": "gejala-lainnya"
    },
    {
        "id": "gejala-lainnya",
        "title": "Gejala Lainnya",
        "description": "Apakah Anda mengalami gejala-gejala berikut?",
        "gejala": ["G16", "G18", "G19", "G20", "G24", "G25", "G26", "G31", "G32", "G33", "G34", "G35", "G37", "G41"],
        "next": "hasil"
    }
]

# Rule base
rules = {
    "DM": [
        (["F04", "F05", "G04"], 0.8),
        (["G16", "G05"], 0.7),
        (["G15", "G02"], 0.6),
        (["F05", "G03", "G05"], 0.85),
        (["F05", "G15", "G03"], 0.8),
        (["G06", "G01", "G03"], 0.75)
    ],
    "DM1": [
        (["F01", "F03", "G03", "G01", "G02", "G18"], 0.9),
        (["G01", "G02", "G03", "G12", "F02", "G07", "G05", "G08", "G09", "G10", "G20", "G11"], 0.95)
    ],
    "DM2": [
        (["G01", "G02", "G03", "G12", "F04", "G07", "G05", "G08", "G09", "G10", "G20", "G11"], 0.9)
    ],
    "KM1": [
        (["G06", "G02", "G27", "G17", "G07", "G29", "G05", "G30"], 0.85)
    ],
    "KM2": [
        (["G03", "G02", "G01", "G31"], 0.9)
    ],
    "KM3": [
        (["G03", "G04", "G07", "G01", "G32"], 0.9)
    ],
    "KM4": [
        (["G21", "G22", "G23"], 0.85)
    ],
    "KM5": [
        (["G03", "G04", "G09", "G24", "G25", "G26"], 0.8)
    ],
    "KM6": [
        (["G27", "G28", "G20", "G33", "G34"], 0.8)
    ],
    "KM7": [
        (["G04", "G17", "G35"], 0.85)
    ],
    "KM8": [
        (["G03", "G20", "G10", "G36", "G37"], 0.85)
    ],
    "KM9": [
        (["G03", "G06", "G28", "G38", "G39", "G40", "G41"], 0.85)
    ]
}

# Nama penyakit
nama_penyakit = {
    "DM": "Diabetes Melitus",
    "DM1": "Diabetes Melitus Tipe 1",
    "DM2": "Diabetes Melitus Tipe 2",
    "KM1": "Hipoglikemia",
    "KM2": "Hiperglikemia",
    "KM3": "Ketoasidosis Diabetik",
    "KM4": "Retinopati Diabetik",
    "KM5": "Nefropati Diabetik",
    "KM6": "Neuropati Diabetik",
    "KM7": "Penyakit Jantung Koroner",
    "KM8": "Penyakit Pembuluh Darah Tepi",
    "KM9": "Penyakit Pembuluh Darah Otak"
}

def hitung_cf(rule_gejala, cf_rule, cf_user):
    nilai_cf = []
    for g in rule_gejala:
        nilai_cf.append(cf_user.get(g, 0))
    cf_evidence = min(nilai_cf)
    return cf_evidence * cf_rule

def diagnosis(cf_user):
    hasil = {}
    
    for penyakit, rule_set in rules.items():
        cf_combine = 0
        
        for gejala, cf_rule in rule_set:
            cf_total = hitung_cf(gejala, cf_rule, cf_user)
            cf_combine = cf_combine + cf_total * (1 - cf_combine)
        
        hasil[penyakit] = round(cf_combine, 3)
    
    return hasil

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/diagnosis/start')
def start_diagnosis():
    # Reset session
    session.clear()
    session['diagnosis_data'] = {}
    session['current_step'] = 0
    return redirect(url_for('diagnosis_step', step_id=diagnosis_steps[0]['id']))

@app.route('/diagnosis/<step_id>', methods=['GET', 'POST'])
def diagnosis_step(step_id):
    # Find current step
    current_step_index = next((i for i, s in enumerate(diagnosis_steps) if s['id'] == step_id), None)
    
    if current_step_index is None:
        return redirect(url_for('start_diagnosis'))
    
    current_step = diagnosis_steps[current_step_index]
    
    if request.method == 'POST':
        # Save data from current step
        data = request.get_json()
        
        if 'diagnosis_data' not in session:
            session['diagnosis_data'] = {}
        
        diagnosis_data = session['diagnosis_data']
        diagnosis_data.update(data.get('symptoms', {}))
        session['diagnosis_data'] = diagnosis_data
        
        # Go to next step
        if current_step['next'] == 'hasil':
            return jsonify({'next': url_for('hasil_diagnosis')})
        else:
            next_step = next((s for s in diagnosis_steps if s['id'] == current_step['next']), None)
            if next_step:
                return jsonify({'next': url_for('diagnosis_step', step_id=next_step['id'])})
    
    # Calculate progress
    total_steps = len(diagnosis_steps)
    progress = int(((current_step_index + 1) / total_steps) * 100)
    
    return render_template('diagnosis_step.html',
                         step=current_step,
                         gejala_list=gejala_list,
                         step_number=current_step_index + 1,
                         total_steps=total_steps,
                         progress=progress)

@app.route('/diagnosis/hasil')
def hasil_diagnosis():
    if 'diagnosis_data' not in session:
        return redirect(url_for('start_diagnosis'))
    
    cf_user = session['diagnosis_data']
    
    # Filter out gender data and convert to float
    cf_user_filtered = {}
    for k, v in cf_user.items():
        # Skip F00 (gender) as it's not used in diagnosis calculation
        if k == 'F00':
            continue
        # Only include numeric values > 0
        try:
            float_val = float(v)
            if float_val > 0:
                cf_user_filtered[k] = float_val
        except (ValueError, TypeError):
            # Skip non-numeric values
            continue
    
    hasil = diagnosis(cf_user_filtered)
    
    sorted_hasil = sorted(hasil.items(), key=lambda x: x[1], reverse=True)
    top_diagnosis = sorted_hasil[0] if sorted_hasil and sorted_hasil[0][1] > 0 else None
    
    results = [{
        'kode': k,
        'nama': nama_penyakit[k],
        'cf': v,
        'percentage': round(v * 100, 1)
    } for k, v in sorted_hasil if v > 0]
    
    # Get selected symptoms (exclude gender)
    gejala_terpilih = [gejala_list[k] for k in cf_user_filtered.keys() if k in gejala_list]
    
    return render_template('hasil.html',
                         results=results,
                         top_diagnosis=top_diagnosis,
                         nama_penyakit=nama_penyakit,
                         gejala_terpilih=gejala_terpilih)

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    # Tambahkan port=8000 (atau port lain) agar tidak bentrok
    app.run(debug=True, port=8000)