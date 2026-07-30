from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import urllib.request
import json

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            ip_address TEXT,
            device_info TEXT,
            location TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_location(ip):
    try:
        # Pake API gratisan buat dapet lokasi dari IP
        if ip == '127.0.0.1' or ip.startswith('10.') or ip.startswith('192.168.'):
            return "Lokal / Network Sendiri"
        url = f"http://ip-api.com/json/{ip}"
        req = urllib.request.urlopen(url)
        data = json.loads(req.read().decode())
        if data.get('status') == 'success':
            city = data.get('city', '')
            region = data.get('regionName', '')
            country = data.get('country', '')
            return f"{city}, {region} ({country})"
        return "Lokasi Tidak Terdeteksi"
    except Exception:
        return "Lokasi Tidak Terdeteksi"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        message = request.form.get('message')
        if message:
            # Ambil IP asli pengirim (termasuk kalau lewat proxy/Cloudflare)
            if request.headers.getlist("X-Forwarded-For"):
                ip = request.headers.getlist("X-Forwarded-For")[0].split(',')[0]
            else:
                ip = request.remote_addr

            user_agent = request.headers.get('User-Agent', 'Unknown Device')
            location = get_location(ip)

            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO messages (content, ip_address, device_info, location) 
                VALUES (?, ?, ?, ?)
            ''', (message, ip, user_agent, location))
            conn.commit()
            conn.close()
            return redirect(url_for('success'))
    return render_template('index.html')

@app.route('/success')
def success():
    return "<h3>Pesan rahasia berhasil terkirim! 🤫</h3><a href='/'>Kirim pesan lagi</a>"

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT content, ip_address, device_info, location, created_at FROM messages ORDER BY id DESC')
    messages = cursor.fetchall()
    conn.close()

    # Buat tampilan HTML simpel & rapi buat dashboard
    html_content = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard Pesan Rahasia</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 20px; color: #333; }
            h2 { color: #2c3e50; text-align: center; }
            .card { background: white; padding: 15px; margin-bottom: 15px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            .msg { font-size: 1.2em; font-weight: bold; color: #e74c3c; margin-bottom: 10px; }
            .meta { font-size: 0.85em; color: #7f8c8d; line-height: 1.6; }
            .badge { background: #3498db; color: white; padding: 2px 6px; border-radius: 4px; }
        </style>
    </head>
    <body>
        <h2>📥 Inbox Pesan & Clue Pengirim</h2>
        {% for msg in messages %}
        <div class="card">
            <div class="msg">"{{ msg[0] }}"</div>
            <div class="meta">
                📍 <b>Lokasi:</b> <span class="badge">{{ msg[3] }}</span><br>
                📱 <b>Perangkat:</b> {{ msg[2] }}<br>
                🌐 <b>IP Address:</b> {{ msg[1] }}<br>
                ⏰ <b>Waktu:</b> {{ msg[4] }}
            </div>
        </div>
        {% else %}
        <p style="text-align:center;">Belum ada pesan masuk nih, bro!</p>
        {% endfor %}
    </body>
    </html>
    '''
    return render_template_string(html_content, messages=messages)

from flask import render_template_string

if __name__ == '__main__':
    app.run(debug=True)
