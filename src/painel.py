# -*- coding: utf-8 -*-
import sys
import os
import requests
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QMessageBox, QFileDialog, QTextEdit)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QFont

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000
SERVER_URL = f"http://{SERVER_IP}:{SERVER_PORT}"
ADMIN_USER = "phantom"
ADMIN_PASS = "Alice2026"

class SignalEmitter(QObject):
    status_updated = pyqtSignal(str)

class PainelGMS(QMainWindow):
    def __init__(self):
        super().__init__()
        self.signal_emitter = SignalEmitter()
        self.signal_emitter.status_updated.connect(self.on_status_updated)
        self.authenticated = False
        self.init_ui()
        self.check_server_connection()
    
    def init_ui(self):
        self.setWindowTitle("Phantom GSM - Painel de Controle")
        self.setGeometry(100, 100, 1000, 700)
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        
        login_layout = QHBoxLayout()
        login_layout.addWidget(QLabel("Usuário:"))
        self.username_input = QLineEdit()
        self.username_input.setText(ADMIN_USER)
        self.username_input.setMaximumWidth(150)
        login_layout.addWidget(self.username_input)
        login_layout.addWidget(QLabel("Senha:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText(ADMIN_PASS)
        self.password_input.setMaximumWidth(150)
        self.password_input.returnPressed.connect(self.login)
        login_layout.addWidget(self.password_input)
        
        self.login_btn = QPushButton("LOGIN")
        self.login_btn.setMaximumWidth(100)
        self.login_btn.clicked.connect(self.login)
        login_layout.addWidget(self.login_btn)
        
        self.logout_btn = QPushButton("LOGOUT")
        self.logout_btn.setMaximumWidth(100)
        self.logout_btn.setEnabled(False)
        self.logout_btn.clicked.connect(self.logout)
        login_layout.addWidget(self.logout_btn)
        
        self.status_indicator = QLabel("● Desconectado")
        self.status_indicator.setStyleSheet("color: red; font-weight: bold;")
        login_layout.addStretch()
        login_layout.addWidget(self.status_indicator)
        main_layout.addLayout(login_layout)
        
        self.control_widget = QWidget()
        control_layout = QVBoxLayout()
        
        buttons_layout = QHBoxLayout()
        self.lock_btn = QPushButton("🔒 ATIVAR BLOQUEIO")
        self.lock_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.lock_btn.setMinimumHeight(50)
        self.lock_btn.setStyleSheet("QPushButton { background-color: #d9534f; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #c9302c; }")
        self.lock_btn.clicked.connect(self.lock_screen)
        buttons_layout.addWidget(self.lock_btn)
        
        self.unlock_btn = QPushButton("🔓 DESATIVAR BLOQUEIO")
        self.unlock_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.unlock_btn.setMinimumHeight(50)
        self.unlock_btn.setStyleSheet("QPushButton { background-color: #5cb85c; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #449d44; }")
        self.unlock_btn.clicked.connect(self.unlock_screen)
        buttons_layout.addWidget(self.unlock_btn)
        
        self.black_btn = QPushButton("⬛ TELA PRETA")
        self.black_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.black_btn.setMinimumHeight(50)
        self.black_btn.setStyleSheet("QPushButton { background-color: #000000; color: white; border: 2px solid #444; border-radius: 5px; } QPushButton:hover { background-color: #222; }")
        self.black_btn.clicked.connect(self.show_black_screen)
        buttons_layout.addWidget(self.black_btn)
        control_layout.addLayout(buttons_layout)
        
        media_layout = QHBoxLayout()
        self.image_btn = QPushButton("🖼️ IMAGEM")
        self.image_btn.setMinimumHeight(40)
        self.image_btn.setStyleSheet("QPushButton { background-color: #5bc0de; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #46b8da; }")
        self.image_btn.clicked.connect(self.upload_image)
        media_layout.addWidget(self.image_btn)
        
        self.gif_btn = QPushButton("🎞️ GIF")
        self.gif_btn.setMinimumHeight(40)
        self.gif_btn.setStyleSheet("QPushButton { background-color: #5bc0de; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #46b8da; }")
        self.gif_btn.clicked.connect(self.upload_gif)
        media_layout.addWidget(self.gif_btn)
        
        self.video_btn = QPushButton("🎥 VÍDEO")
        self.video_btn.setMinimumHeight(40)
        self.video_btn.setStyleSheet("QPushButton { background-color: #f0ad4e; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #ec971f; }")
        self.video_btn.clicked.connect(self.upload_video)
        media_layout.addWidget(self.video_btn)
        
        self.status_btn = QPushButton("📊 STATUS")
        self.status_btn.setMinimumHeight(40)
        self.status_btn.setStyleSheet("QPushButton { background-color: #9b59b6; color: white; border: none; border-radius: 5px; } QPushButton:hover { background-color: #8e44ad; }")
        self.status_btn.clicked.connect(self.show_status)
        media_layout.addWidget(self.status_btn)
        control_layout.addLayout(media_layout)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        control_layout.addWidget(QLabel("LOG:"))
        control_layout.addWidget(self.log_text)
        
        self.control_widget.setLayout(control_layout)
        self.control_widget.setEnabled(False)
        main_layout.addWidget(self.control_widget)
        main_widget.setLayout(main_layout)
        
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(2000)
    
    def log(self, message):
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())
    
    def check_server_connection(self):
        threading.Thread(target=self._check_server_thread, daemon=True).start()
    
    def _check_server_thread(self):
        try:
            response = requests.get(f"{SERVER_URL}/api/health", timeout=2)
            if response.status_code == 200:
                self.signal_emitter.status_updated.emit("● Online")
        except:
            self.signal_emitter.status_updated.emit("● Offline")
    
    def on_status_updated(self, message):
        if "Online" in message:
            self.status_indicator.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_indicator.setStyleSheet("color: red; font-weight: bold;")
        self.status_indicator.setText(message)
    
    def login(self):
        if self.username_input.text() == ADMIN_USER and self.password_input.text() == ADMIN_PASS:
            self.authenticated = True
            self.login_btn.setEnabled(False)
            self.logout_btn.setEnabled(True)
            self.username_input.setEnabled(False)
            self.password_input.setEnabled(False)
            self.control_widget.setEnabled(True)
            self.log("✓ Login realizado!")
            QMessageBox.information(self, "Sucesso", "Login realizado!")
        else:
            QMessageBox.warning(self, "Erro", "Credenciais incorretas!")
            self.log("✗ Login falhou")
    
    def logout(self):
        self.authenticated = False
        self.login_btn.setEnabled(True)
        self.logout_btn.setEnabled(False)
        self.username_input.setEnabled(True)
        self.password_input.setEnabled(True)
        self.control_widget.setEnabled(False)
        self.log("✓ Logout realizado")
    
    def lock_screen(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        threading.Thread(target=self._lock_screen_thread, daemon=True).start()
    
    def _lock_screen_thread(self):
        try:
            response = requests.post(f"{SERVER_URL}/api/lock", json={'password': ADMIN_PASS}, timeout=5)
            if response.status_code == 200:
                self.log("✓ Tela bloqueada")
        except Exception as e:
            self.log(f"✗ Erro: {e}")
    
    def unlock_screen(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        threading.Thread(target=self._unlock_screen_thread, daemon=True).start()
    
    def _unlock_screen_thread(self):
        try:
            response = requests.post(f"{SERVER_URL}/api/unlock", json={'password': ADMIN_PASS}, timeout=5)
            if response.status_code == 200:
                self.log("✓ Tela desbloqueada")
        except Exception as e:
            self.log(f"✗ Erro: {e}")
    
    def show_black_screen(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        threading.Thread(target=self._set_black_screen_thread, daemon=True).start()
    
    def _set_black_screen_thread(self):
        try:
            response = requests.post(f"{SERVER_URL}/api/set-media", json={'password': ADMIN_PASS, 'type': 'black', 'path': ''}, timeout=5)
            if response.status_code == 200:
                self.log("✓ Tela preta")
        except Exception as e:
            self.log(f"✗ Erro: {e}")
    
    def upload_image(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        file_path, _ = QFileDialog.getOpenFileName(self, "Imagem", "", "Imagens (*.png *.jpg *.jpeg *.bmp *.gif)")
        if file_path:
            threading.Thread(target=self._upload_file_thread, args=(file_path, 'image'), daemon=True).start()
    
    def upload_gif(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        file_path, _ = QFileDialog.getOpenFileName(self, "GIF", "", "GIF (*.gif)")
        if file_path:
            threading.Thread(target=self._upload_file_thread, args=(file_path, 'image'), daemon=True).start()
    
    def upload_video(self):
        if not self.authenticated:
            QMessageBox.warning(self, "Erro", "Faça login primeiro!")
            return
        file_path, _ = QFileDialog.getOpenFileName(self, "Vídeo", "", "Vídeos (*.mp4 *.avi *.mov *.mkv *.webm)")
        if file_path:
            threading.Thread(target=self._upload_file_thread, args=(file_path, 'video'), daemon=True).start()
    
    def _upload_file_thread(self, file_path, media_type):
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {'password': ADMIN_PASS}
                response = requests.post(f"{SERVER_URL}/api/upload-media", files=files, data=data, timeout=30)
                if response.status_code == 200:
                    self.log(f"✓ {media_type.upper()} enviado: {os.path.basename(file_path)}")
        except Exception as e:
            self.log(f"✗ Erro: {e}")
    
    def update_status(self):
        if self.authenticated:
            threading.Thread(target=self._update_status_thread, daemon=True).start()
    
    def _update_status_thread(self):
        try:
            response = requests.get(f"{SERVER_URL}/api/status", timeout=2)
            if response.status_code == 200:
                status = response.json()
                connected = status.get('connected_clients', 0)
                if connected > 0:
                    self.signal_emitter.status_updated.emit(f"● {connected} Cliente(s)")
        except:
            pass
    
    def show_status(self):
        threading.Thread(target=self._show_status_thread, daemon=True).start()
    
    def _show_status_thread(self):
        try:
            response = requests.get(f"{SERVER_URL}/api/status", timeout=2)
            if response.status_code == 200:
                status = response.json()
                is_locked = status.get('is_locked', False)
                clients = status.get('clients', [])
                message = f"Bloqueio: {'ATIVO' if is_locked else 'INATIVO'}\nClientes: {len(clients)}\n{', '.join(clients) if clients else 'Nenhum'}"
                QMessageBox.information(self, "Status", message)
                self.log(f"Status: {len(clients)} cliente(s)")
        except Exception as e:
            self.log(f"Erro: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    painel = PainelGMS()
    painel.show()
    sys.exit(app.exec_())