# -*- coding: utf-8 -*-
import os
import json
import hashlib
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from threading import Lock
from datetime import datetime

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

state_lock = Lock()
client_states = {}
current_media = None
is_locked = False

ADMIN_USER = "phantom"
ADMIN_PASS_HASH = hashlib.sha256("Alice2026".encode()).hexdigest()

def verify_password(password):
    return hashlib.sha256(password.encode()).hexdigest() == ADMIN_PASS_HASH

@app.route('/api/register-client', methods=['POST'])
def register_client():
    data = request.json
    client_id = data.get('client_id', 'unknown')
    with state_lock:
        client_states[client_id] = {'registered': True, 'timestamp': datetime.now().isoformat(), 'ip': request.remote_addr}
    return jsonify({'status': 'success', 'message': f'Cliente {client_id} registrado', 'client_id': client_id})

@app.route('/api/get-state/<client_id>', methods=['GET'])
def get_state(client_id):
    global current_media, is_locked
    with state_lock:
        return jsonify({'is_locked': is_locked, 'media': current_media, 'timestamp': datetime.now().isoformat()})

@app.route('/api/lock', methods=['POST'])
def lock_screen():
    global is_locked
    data = request.json
    password = data.get('password', '')
    if not verify_password(password):
        return jsonify({'status': 'error', 'message': 'Senha incorreta'}), 401
    with state_lock:
        is_locked = True
    return jsonify({'status': 'success', 'message': 'Tela bloqueada'})

@app.route('/api/unlock', methods=['POST'])
def unlock_screen():
    global is_locked
    data = request.json
    password = data.get('password', '')
    if not verify_password(password):
        return jsonify({'status': 'error', 'message': 'Senha incorreta'}), 401
    with state_lock:
        is_locked = False
    return jsonify({'status': 'success', 'message': 'Tela desbloqueada'})

@app.route('/api/set-media', methods=['POST'])
def set_media():
    global current_media, is_locked
    data = request.json
    password = data.get('password', '')
    media_type = data.get('type', 'black')
    media_path = data.get('path', '')
    if not verify_password(password):
        return jsonify({'status': 'error', 'message': 'Senha incorreta'}), 401
    with state_lock:
        is_locked = True
        current_media = {'type': media_type, 'path': media_path, 'timestamp': datetime.now().isoformat()}
    return jsonify({'status': 'success', 'message': 'Mídia atualizada'})

@app.route('/api/upload-media', methods=['POST'])
def upload_media():
    data = request.form
    password = data.get('password', '')
    if not verify_password(password):
        return jsonify({'status': 'error', 'message': 'Senha incorreta'}), 401
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'Nenhum arquivo enviado'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'Arquivo vazio'}), 400
    filename = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filename)
    global current_media, is_locked
    with state_lock:
        is_locked = True
        ext = os.path.splitext(file.filename)[1].lower()
        media_type = 'video' if ext in ['.mp4', '.avi', '.mov', '.webm', '.mkv'] else 'image'
        current_media = {'type': media_type, 'path': filename, 'filename': file.filename, 'timestamp': datetime.now().isoformat()}
    return jsonify({'status': 'success', 'message': 'Arquivo enviado', 'media': current_media})

@app.route('/api/media/<filename>', methods=['GET'])
def get_media(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(file_path):
        return send_file(file_path)
    return jsonify({'status': 'error', 'message': 'Arquivo não encontrado'}), 404

@app.route('/api/status', methods=['GET'])
def get_status():
    global is_locked, current_media
    with state_lock:
        return jsonify({'is_locked': is_locked, 'media': current_media, 'connected_clients': len(client_states), 'clients': list(client_states.keys())})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
