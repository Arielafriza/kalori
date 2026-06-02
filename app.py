from flask import Flask, render_template, request
import requests
import base64

app = Flask(__name__)

# Otak Kalori
kalori_db = {
    "Gado-Gado": 295,
    "Nasi Goreng": 333,
    "Nasi Padang": 664,
    "Rawon": 330,
    "Rendang": 468,
    "Sate": 350,
    "Soto": 312
}

# Kunci API Roboflow
API_KEY = "R6CClfViB4Asa4sNvs35"
MODEL_ID = "indonesian-food-calorie-estimato/1"

@app.route('/', methods=['GET', 'POST'])
def index():
    hasil = None
    if request.method == 'POST':
        # Menggunakan .get() agar tidak error jika input kosong
        file = request.files.get('file')
        
        if file and file.filename != '':
            image_base64 = base64.b64encode(file.read()).decode("utf-8")
            
            url = f"https://classify.roboflow.com/{MODEL_ID}?api_key={API_KEY}"
            response = requests.post(url, data=image_base64, headers={"Content-Type": "application/x-www-form-urlencoded"})
            
            if response.status_code == 200:
                data = response.json()
                
                # Jaring Pengaman (Mencegah IndexError)
                if data.get('predictions') and len(data['predictions']) > 0:
                    prediksi_makanan = data['predictions'][0]['class']
                    confidence = round(data['predictions'][0]['confidence'] * 100, 2)
                    estimasi_kalori = kalori_db.get(prediksi_makanan, "Tidak diketahui")
                
                    hasil = {
                        "makanan": prediksi_makanan,
                        "confidence": confidence,
                        "kalori": estimasi_kalori
                    }
                else:
                    hasil = {
                        "makanan": "Tidak ada makanan yang terdeteksi",
                        "confidence": 0,
                        "kalori": "-"
                    }
            else:
                # Tambahan: handle jika request ke API Roboflow gagal/error
                hasil = {
                    "makanan": "Gagal terhubung ke server klasifikasi",
                    "confidence": 0,
                    "kalori": "-"
                }
                
    return render_template('index.html', hasil=hasil)

# Menambahkan isi blok biar tidak IndentationError
if __name__ == '__main__':
    app.run(debug=True)