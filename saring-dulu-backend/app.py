# app.py (Versi Replicate - Lebih Simpel)

import os
import replicate
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from flask_cors import CORS
import re

# Muat environment variable dari file .env
# Library Replicate akan otomatis mencari REPLICATE_API_TOKEN
load_dotenv() 

# Inisialisasi aplikasi Flask
app = Flask(__name__)
CORS(app)

# Fungsi parsing ini tetap sama, karena outputnya tetap blok teks
def parse_granite_response(text_block):
    """
    Fungsi parsing definitif yang memecah blok teks menggunakan re.split.
    Sangat andal dalam menangani format AI yang tidak konsisten.
    """
    # Kunci untuk dictionary final kita
    response_map = {
        "ringkasan netral": "summary",
        "analisis nada bahasa": "tone_analysis",
        "identifikasi kata kunci pemicu": "trigger_words",
        "evaluasi sumber informasi": "source_evaluation",
        "evaluasi sourcing informasi": "source_evaluation", # Alias untuk kata "sourcing"
        "rekomendasi langkah kritis": "recommendations"
    }
    
    # Inisialisasi dictionary hasil dengan nilai default
    result_dict = {v: "Tidak dapat diproses." for v in response_map.values()}

    # Pola Regex utama yang menangkap salah satu dari judul sebagai grup.
    # Ini akan menjadi "pemisah" kita.
    pattern = r"\[?(Ringkasan Netral|Analisis Nada Bahasa|Identifikasi Kata Kunci Pemicu|Evaluasi S(?:umber|ourcing) Informasi|Rekomendasi Langkah Kritis)\]?:?"

    # Memecah seluruh blok teks berdasarkan pola di atas.
    # Hasilnya adalah list seperti: [teks_awal, judul1, konten1, judul2, konten2, ...]
    parts = re.split(pattern, text_block, flags=re.IGNORECASE)

    # Jika pemecahan berhasil, list akan memiliki lebih dari 1 elemen.
    if len(parts) > 1:
        # Kita loop melalui hasil pemecahan, melompat 2 elemen setiap kali (judul, konten)
        i = 1
        while i < len(parts):
            # Normalisasi judul yang ditemukan (hapus spasi, buat huruf kecil)
            header = parts[i].strip().lower()
            # Konten adalah elemen berikutnya dalam list
            content = parts[i+1].strip()
            
            # Cari kunci dictionary yang sesuai dari header yang ditemukan
            dict_key = response_map.get(header)
            
            # Jika kunci ditemukan, masukkan kontennya
            if dict_key:
                result_dict[dict_key] = content
            
            i += 2

    return result_dict

@app.route('/analyze', methods=['POST'])
def analyze_text():
    data = request.get_json()
    if not data or 'text_to_analyze' not in data:
        return jsonify({"error": "Data tidak valid."}), 400

    user_text = data['text_to_analyze']
    print(f"Menganalisis teks via Replicate: {user_text[:50]}...")

    # Bangun Prompt yang sama persis seperti sebelumnya
    prompt = f"""
    [PERINTAH]
Analisis teks yang ada di bagian [TEKS] untuk menemukan ciri-ciri misinformasi.

[ATURAN]
- JANGAN memberi label HOAX atau FAKTA.
- JANGAN jelaskan cara kerja Anda. Langsung berikan hasil analisis.
- WAJIB hasilkan output dalam format yang ditentukan di bagian [FORMAT OUTPUT].

[TEKS]

{user_text}


[FORMAT OUTPUT]
Ringkasan Netral:
Analisis Nada Bahasa:
Identifikasi Kata Kunci Pemicu:
Evaluasi Sumber Informasi:
Rekomendasi Langkah Kritis:
    """

    try:
        # --- INI BAGIAN AJAIB DARI REPLICATE ---
        # Memanggil model canggih hanya dengan satu baris ini!
        model_identifier = "ibm-granite/granite-3.3-8b-instruct" # Ganti dengan model/versi terbaru dari web Replicate

        output_iterator = replicate.run(
            model_identifier,
            input={"prompt": prompt, "max_tokens": 1024}
        )

        # Replicate mengembalikan iterator, kita gabungkan hasilnya menjadi satu string
        full_response = "".join(output_iterator)
        print("Menerima respons dari Replicate.")

        final_response = parse_granite_response(full_response)
        return jsonify(final_response)

    except Exception as e:
        print(f"Error saat menghubungi API Replicate: {e}")
        return jsonify({"error": f"Gagal terhubung ke layanan Replicate AI. Detail: {str(e)}"}), 503

if __name__ == '__main__':
    app.run(debug=True, port=5000)