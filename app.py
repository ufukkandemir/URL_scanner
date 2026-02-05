from flask import Flask, render_template_string, request
import requests
import base64

app = Flask(__name__)

# --- AYARLAR ---
import os
API_KEY = os.environ.get("VT_API_KEY")

# --- WEB ARAYÜZÜ (HTML + CSS + JS) ---
HTML_SABLON = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cyber-Shield URL Scanner</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            background-color: #000;
            color: #00ff41;
            font-family: 'Courier New', Courier, monospace;
            overflow: hidden;
        }

        #matrix-canvas {
            position: fixed;
            top: 0;
            left: 0;
            z-index: -1;
        }

        .container {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(0, 0, 0, 0.9);
            padding: 40px;
            border: 2px solid #00ff41;
            box-shadow: 0 0 25px #00ff41;
            border-radius: 15px;
            text-align: center;
            width: 450px;
            z-index: 1;
        }

        h1 { 
            font-size: 28px; 
            text-transform: uppercase; 
            letter-spacing: 5px; 
            margin-bottom: 10px;
            text-shadow: 0 0 10px #00ff41;
        }

        p { color: #888; font-size: 14px; margin-bottom: 30px; }

        input[type="text"] {
            width: 85%;
            padding: 15px;
            background: #050505;
            border: 1px solid #00ff41;
            color: #00ff41;
            margin-bottom: 25px;
            outline: none;
            font-size: 16px;
            text-align: center;
        }

        button {
            background: #00ff41;
            color: #000;
            padding: 15px 35px;
            border: none;
            font-weight: bold;
            cursor: pointer;
            text-transform: uppercase;
            transition: all 0.4s;
            letter-spacing: 2px;
        }

        button:hover {
            background: #000;
            color: #00ff41;
            box-shadow: 0 0 20px #00ff41;
            border: 1px solid #00ff41;
        }

        .result-box {
            margin-top: 30px;
            padding: 15px;
            border: 1px dashed #00ff41;
            background: rgba(0, 255, 65, 0.1);
            animation: fadeIn 1s;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        .danger { color: #ff3131; text-shadow: 0 0 5px #ff3131; }
        .safe { color: #00ff41; }
    </style>
</head>
<body>

    <canvas id="matrix-canvas"></canvas>

    <div class="container">
        <h1>🛡️ CYBER-SCAN</h1>
        <p>[ SISTEM DURUMU: AKTIF ]</p>
        
        <form method="POST">
            <input type="text" name="url" placeholder="https://target-link.com" required>
            <br>
            <button type="submit">ANALIZI BASLAT</button>
        </form>

        {% if sonuc %}
            <div class="result-box">
                <span style="color: #888;">> SORGULAMA SONUCU:</span><br><br>
                <div style="font-size: 18px;">{{ sonuc | safe }}</div>
            </div>
        {% endif %}
    </div>

    <script>
        const canvas = document.getElementById('matrix-canvas');
        const ctx = canvas.getContext('2d');

        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const alphabet = "0101101100110101";
        const fontSize = 16;
        const columns = canvas.width / fontSize;
        const rainDrops = Array.from({ length: columns }).fill(1);

        const draw = () => {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#00ff41';
            ctx.font = fontSize + 'px monospace';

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

# --- ÇALIŞMA PRENSİBİ (BACKEND) ---
@app.route("/", methods=["GET", "POST"])
def index():
    sonuc = None
    if request.method == "POST":
        hedef_url = request.form.get("url").strip()
        
        try:
            # URL'yi VirusTotal'in kabul ettiği base64 formatına çeviriyoruz
            url_id = base64.urlsafe_b64encode(hedef_url.encode()).decode().strip("=")
            vt_url = f"https://www.virustotal.com/api/v3/urls/{url_id}"
            headers = {"x-apikey": API_KEY}
            
            response = requests.get(vt_url, headers=headers)
            
            if response.status_code == 200:
                stats = response.json()['data']['attributes']['last_analysis_stats']
                zararli = stats['malicious']
                temiz = stats['harmless']
                
                if zararli > 0:
                    sonuc = f'<span class="danger">TEHLIKE! {zararli} Antivirüs bu linki zararlı buldu.</span>'
                else:
                    sonuc = f'<span class="safe">TEMIZ. {temiz} Antivirüs taramasından başarıyla geçti.</span>'
            else:
                sonuc = "Hata: Veri alınamadı. (Link taranmamış olabilir)"
                
        except Exception as e:
            sonuc = f"Sistem Hatası: {str(e)}"
            
    return render_template_string(HTML_SABLON, sonuc=sonuc)

if __name__ == "__main__":
    app.run(debug=True)
