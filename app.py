import requests
import base64
from flask import Flask, render_template_string, request

app = Flask(__name__)

# --- AYARLAR ---
API_KEY = "SENİN_API_ANAHTARIN_BURAYA".strip()

def phishing_veritabanı_kontrol(url):
    """Canlı phishing listelerinden hızlı kontrol yapar."""
    try:
        # OpenPhish'ten en güncel zararlı linkleri çekiyoruz
        istek = requests.get("https://openphish.com/feed.txt", timeout=5)
        if istek.status_code == 200:
            kotu_linkler = istek.text.split('\n')
            # URL listede var mı kontrol et
            if url in kotu_linkler:
                return True
        return False
    except Exception:
        return False

# --- WEB ARAYÜZÜ (MATRIX TEMASI) ---
HTML_SABLON = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>Cyber-Shield Pro v2.5</title>
    <style>
        body { margin: 0; padding: 0; background-color: #000; color: #00ff41; font-family: 'Courier New', monospace; overflow: hidden; }
        #matrix-canvas { position: fixed; top: 0; left: 0; z-index: -1; }
        .container { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); background: rgba(0, 0, 0, 0.9); padding: 40px; border: 2px solid #00ff41; box-shadow: 0 0 25px #00ff41; border-radius: 15px; text-align: center; width: 500px; }
        input[type="text"] { width: 85%; padding: 15px; background: #050505; border: 1px solid #00ff41; color: #00ff41; margin-bottom: 25px; outline: none; text-align: center; }
        button { background: #00ff41; color: #000; padding: 15px 35px; border: none; font-weight: bold; cursor: pointer; text-transform: uppercase; letter-spacing: 2px; }
        .result-box { margin-top: 30px; padding: 15px; border: 1px dashed #00ff41; animation: fadeIn 1s; }
        .danger { color: #ff3131; font-weight: bold; text-shadow: 0 0 10px #ff3131; }
        .safe { color: #00ff41; font-weight: bold; }
        .info { color: #3498db; font-size: 0.9em; margin-bottom: 10px; }
    </style>
</head>
<body>
    <canvas id="matrix-canvas"></canvas>
    <div class="container">
        <h1>🛡️ CYBER-SCAN PRO</h1>
        <p class="info">[ VERİTABANI + API AKTİF ]</p>
        <form method="POST">
            <input type="text" name="url" placeholder="Analiz edilecek URL..." required>
            <br>
            <button type="submit">SİSTEMİ ÇALIŞTIR</button>
        </form>
        {% if sonuc %}
            <div class="result-box">
                {{ sonuc | safe }}
            </div>
        {% endif %}
    </div>
    <script>
        const canvas = document.getElementById('matrix-canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth; canvas.height = window.innerHeight;
        const alphabet = "0101101100110101";
        const fontSize = 16;
        const columns = canvas.width / fontSize;
        const rainDrops = Array.from({ length: columns }).fill(1);
        const draw = () => {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.05)'; ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#00ff41'; ctx.font = fontSize + 'px monospace';
            for(let i = 0; i < rainDrops.length; i++) {
                const text = alphabet.charAt(Math.floor(Math.random() * alphabet.length));
                ctx.fillText(text, i * fontSize, rainDrops[i] * fontSize);
                if(rainDrops[i] * fontSize > canvas.height && Math.random() > 0.975) rainDrops[i] = 0;
                rainDrops[i]++;
            }
        };
        setInterval(draw, 35);
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    sonuc = None
    if request.method == "POST":
        hedef_url = request.form.get("url").strip()
        
        # 1. ADIM: Tehdit İstihbaratı (Veritabanı) Kontrolü
        if phishing_veritabanı_kontrol(hedef_url):
            sonuc = f'<span class="danger">KRİTİK UYARI!</span><br>Bu URL bilinen aktif bir oltalama (phishing) sitesidir!'
        else:
            # 2. ADIM: VirusTotal API Kontrolü
            try:
                url_id = base64.urlsafe_b64encode(hedef_url.encode()).decode().strip("=")
                vt_url = f"https://www.virustotal.com/api/v3/urls/{url_id}"
                headers = {"x-apikey": API_KEY}
                response = requests.get(vt_url, headers=headers)
                
                if response.status_code == 200:
                    stats = response.json()['data']['attributes']['last_analysis_stats']
                    zararli = stats['malicious']
                    if zararli > 0:
                        sonuc = f'<span class="danger">TEHLİKE!</span><br>{zararli} Antivirüs motoru bu bağlantıyı zararlı buldu.'
                    else:
                        sonuc = f'<span class="safe">GÜVENLİ.</span><br>Bağlantı üzerinde herhangi bir tehdit bulunamadı.'
                else:
                    sonuc = "Link veritabanında bulunamadı. Lütfen URL'yi doğru girdiğinizden emin olun."
            except Exception as e:
                sonuc = f"Hata oluştu: {str(e)}"
                
    return render_template_string(HTML_SABLON, sonuc=sonuc)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
