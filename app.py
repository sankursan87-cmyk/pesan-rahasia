from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = 'san_san_secret_key'

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            pesan TEXT NOT NULL,
            jawaban TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html', username="sansan")

# API Kirim Pesan (AJAX)
@app.route('/api/kirim', methods=['POST'])
def api_kirim():
    pesan = request.form.get('pesan')
    if pesan:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO messages (username, pesan) VALUES (?, ?)', ("sansan", pesan))
        pesan_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'pesan_id': pesan_id, 'pesan': pesan})
    return jsonify({'success': False}), 400

# API Cek Balasan
@app.route('/api/cek/<int:pesan_id>')
def api_cek(pesan_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT jawaban FROM messages WHERE id = ?', (pesan_id,))
    msg = cursor.fetchone()
    conn.close()
    if msg:
        return jsonify({'success': True, 'jawaban': msg[0]})
    return jsonify({'success': False}), 404

# Route opsional kalau orang lain ngebuka langsung link-nya via URL
@app.route('/pesan/<int:pesan_id>')
def lihat_pesan(pesan_id):
    # Langsung lempar ke index utama dengan membawa ID (bisa dideteksi JS) atau render template khusus
    return render_template('index.html', username="sansan")

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        pesan_id = request.form.get('pesan_id')
        jawaban = request.form.get('jawaban')
        cursor.execute('UPDATE messages SET jawaban = ? WHERE id = ?', (jawaban, pesan_id))
        conn.commit()

    cursor.execute('SELECT id, pesan, jawaban, created_at FROM messages ORDER BY id DESC')
    pesan_list = cursor.fetchall()
    conn.close()
    return render_template('dashboard.html', messages=pesan_list)

if __name__ == '__main__':
    app.run(debug=True)