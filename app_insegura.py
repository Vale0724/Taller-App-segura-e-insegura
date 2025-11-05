from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3

app = Flask(__name__)
DATABASE = 'users.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    courses = [
        {'title': '¿Qué es un Ataque DDoS?', 'url': 'https://www.youtube.com/watch?v=0hnonYySNN0'},
        {'title': 'Introducción a SQL Injection', 'url': 'https://www.youtube.com/watch?v=ciNHn38EyRc'},
        {'title': '¿Qué es XSS (Cross-Site Scripting)?', 'url': 'https://www.youtube.com/watch?v=E-1_J--S-bE'}
    ]
    return render_template('index.html', courses=courses)

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        try:
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            db.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            error = f"Error: El usuario {username} ya existe."
        # VULNERABILIDAD XSS
        return render_template('register.html', error=error)
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()

        # !! VULNERABILIDAD DE SQL INJECTION !!
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        print(f"DEBUG: Ejecutando consulta INSEGURA: {query}") 

        cursor = db.execute(query)
        user = cursor.fetchone()

        if user:
            return redirect(url_for('index'))
        else:
            error = 'Usuario o contraseña inválidos.'
    return render_template('login.html', error=error)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
