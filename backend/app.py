from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / 'database.sqlite'

app = Flask(__name__)
CORS(app)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        '''
    )

    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        '''
    )

    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS curriculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            nome TEXT NOT NULL,
            email TEXT NOT NULL,
            telefone TEXT,
            resumo TEXT,
            experiencia TEXT,
            educacao TEXT,
            habilidades TEXT,
            linkedin TEXT,
            github TEXT,
            updated_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        '''
    )

    conn.commit()
    conn.close()


def now_iso():
    return datetime.utcnow().isoformat(timespec='seconds') + 'Z'


def auth_user():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None

    token = auth_header.replace('Bearer ', '', 1).strip()
    if not token:
        return None

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        '''
        SELECT users.id, users.name, users.email
        FROM sessions
        JOIN users ON users.id = sessions.user_id
        WHERE sessions.token = ?
        ''',
        (token,)
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    return {
        'id': row['id'],
        'name': row['name'],
        'email': row['email'],
        'token': token,
    }


def require_auth():
    user = auth_user()
    if not user:
        return None, jsonify({'error': 'Não autenticado'}), 401
    return user, None, None


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    # Valida dados recebidos
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not name or not email or not password:
        return jsonify({'error': 'Nome, email e senha são obrigatórios'}), 400

    password_hash = generate_password_hash(password)
    created_at = now_iso()

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)',
            (name, email, password_hash, created_at)
        )
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email já cadastrado'}), 409

    return jsonify({'message': 'Cadastro realizado com sucesso'})


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    # Valida dados recebidos
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not email or not password:
        return jsonify({'error': 'Email e senha são obrigatórios'}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT id, name, email, password_hash FROM users WHERE email = ?', (email,))
    row = cur.fetchone()

    if not row or not check_password_hash(row['password_hash'], password):
        conn.close()
        return jsonify({'error': 'Credenciais inválidas'}), 401

    token = str(uuid.uuid4())
    cur.execute(
        'INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)',
        (token, row['id'], now_iso())
    )
    conn.commit()
    conn.close()

    return jsonify({
        'token': token,
        'user': {
            'id': row['id'],
            'name': row['name'],
            'email': row['email'],
        }
    })


@app.route('/api/logout', methods=['POST'])
def logout():
    user = auth_user()
    if not user:
        return jsonify({'message': 'ok'})

    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM sessions WHERE token = ?', (user['token'],))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Sessão encerrada'})


@app.route('/api/me', methods=['GET'])
def me():
    user, error, status = require_auth()
    if error:
        return error, status

    return jsonify({
        'id': user['id'],
        'name': user['name'],
        'email': user['email'],
    })


@app.route('/api/curriculos', methods=['GET'])
def list_curriculos():
    user, error, status = require_auth()
    if error:
        return error, status

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        '''
        SELECT * FROM curriculos
        WHERE user_id = ?
        ORDER BY updated_at DESC
        ''',
        (user['id'],)
    )
    rows = cur.fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows])


@app.route('/api/curriculos', methods=['POST'])
def create_curriculo():
    user, error, status = require_auth()
    if error:
        return error, status

    data = request.get_json(silent=True) or {}
    # Valida dados recebidos
    title = (data.get('title') or '').strip()
    nome = (data.get('nome') or '').strip()
    email = (data.get('email') or '').strip()

    if not title or not nome or not email:
        return jsonify({'error': 'Título, nome e email são obrigatórios'}), 400

    payload = (
        user['id'],
        title,
        nome,
        email,
        (data.get('telefone') or '').strip(),
        (data.get('resumo') or '').strip(),
        (data.get('experiencia') or '').strip(),
        (data.get('educacao') or '').strip(),
        (data.get('habilidades') or '').strip(),
        (data.get('linkedin') or '').strip(),
        (data.get('github') or '').strip(),
        now_iso(),
        now_iso(),
    )

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        '''
        INSERT INTO curriculos (
            user_id, title, nome, email, telefone, resumo, experiencia,
            educacao, habilidades, linkedin, github, updated_at, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        payload
    )
    conn.commit()
    curriculo_id = cur.lastrowid
    conn.close()

    return jsonify({'id': curriculo_id}), 201


@app.route('/api/curriculos/<int:curriculo_id>', methods=['GET'])
def get_curriculo(curriculo_id):
    user, error, status = require_auth()
    if error:
        return error, status

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        'SELECT * FROM curriculos WHERE id = ? AND user_id = ?',
        (curriculo_id, user['id'])
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({'error': 'Currículo não encontrado'}), 404

    return jsonify(dict(row))


@app.route('/api/curriculos/<int:curriculo_id>', methods=['PUT'])
def update_curriculo(curriculo_id):
    user, error, status = require_auth()
    if error:
        return error, status

    data = request.get_json(silent=True) or {}
    # Valida dados recebidos
    title = (data.get('title') or '').strip()
    nome = (data.get('nome') or '').strip()
    email = (data.get('email') or '').strip()

    if not title or not nome or not email:
        return jsonify({'error': 'Título, nome e email são obrigatórios'}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        '''
        UPDATE curriculos SET
            title = ?,
            nome = ?,
            email = ?,
            telefone = ?,
            resumo = ?,
            experiencia = ?,
            educacao = ?,
            habilidades = ?,
            linkedin = ?,
            github = ?,
            updated_at = ?
        WHERE id = ? AND user_id = ?
        ''',
        (
            title,
            nome,
            email,
            (data.get('telefone') or '').strip(),
            (data.get('resumo') or '').strip(),
            (data.get('experiencia') or '').strip(),
            (data.get('educacao') or '').strip(),
            (data.get('habilidades') or '').strip(),
            (data.get('linkedin') or '').strip(),
            (data.get('github') or '').strip(),
            now_iso(),
            curriculo_id,
            user['id'],
        )
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()

    if updated == 0:
        return jsonify({'error': 'Currículo não encontrado'}), 404

    return jsonify({'message': 'Atualizado'})


@app.route('/api/curriculos/<int:curriculo_id>', methods=['DELETE'])
def delete_curriculo(curriculo_id):
    user, error, status = require_auth()
    if error:
        return error, status

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        'DELETE FROM curriculos WHERE id = ? AND user_id = ?',
        (curriculo_id, user['id'])
    )
    conn.commit()
    deleted = cur.rowcount
    conn.close()

    if deleted == 0:
        return jsonify({'error': 'Currículo não encontrado'}), 404

    return jsonify({'message': 'Removido'})


if __name__ == '__main__':
    init_db()
    app.run(debug=True)

