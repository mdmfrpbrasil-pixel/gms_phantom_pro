# -*- coding: utf-8 -*-
import sys
import requests
import threading
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtCore import QUrl

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000
SERVER_URL = f"http://{SERVER_IP}:{SERVER_PORT}"
CLIENT_ID = "CLIENTE_001"
CHECK_INTERVAL = 500

class SignalEmitter(QObject):
    state_changed = pyqtSignal(dict)

class ClienteGMS(QMainWindow):
    def __init__(self):
        super().__init__()
        self.signal_emitter = SignalEmitter()
        self.signal_emitter.state_changed.connect(self.on_state_changed)
        self.is_locked = False
        self.current_media = None
        self.init_ui()
        self.register_with_server()
        self.start_polling()
    
    def init_ui(self):
        self.setWindowTitle("Phantom GSM - Cliente")
        self.setGeometry(0, 0, 1920, 1080)
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout()
        self.status_label = QLabel("Conectando ao servidor...")
        self.status_label.setFont(QFont("Arial", 14))
        self.status_label.setAlignment(Qt.AlignCenter)
        self.media_container = QWidget()
        self.media_layout = QVBoxLayout()
        self.media_container.setLayout(self.media_layout)
        layout.addWidget(self.media_container)
        layout.addWidget(self.status_label)
        main_widget.setLayout(layout)
        self.setStyleSheet("background-color: black;")
        self.video_widget = None
        self.media_player = None
        self.setFocus()
    
    def register_with_server(self):
        try:
            response = requests.post(f"{SERVER_URL}/api/register-client", json={'client_id': CLIENT_ID}, timeout=5)
            if response.status_code == 200:
                self.status_label.setText(f"✓ Conectado - {CLIENT_ID}")
        except:
            self.status_label.setText("✗ Erro de conexão")
    
    def start_polling(self):
        self.poll_timer = QTimer()
        self.poll_timer.timeout.connect(self.poll_state)
        self.poll_timer.start(CHECK_INTERVAL)
    
    def poll_state(self):
        threading.Thread(target=self._poll_state_thread, daemon=True).start()
    
    def _poll_state_thread(self):
        try:
            response = requests.get(f"{SERVER_URL}/api/get-state/{CLIENT_ID}", timeout=2)
            if response.status_code == 200:
                self.signal_emitter.state_changed.emit(response.json())
        except:
            pass
    
    def on_state_changed(self, state):
        is_locked = state.get('is_locked', False)
        media = state.get('media', None)
        if is_locked != self.is_locked:
            self.is_locked = is_locked
            if self.is_locked:
                self.show_lock_screen(media)
            else:
                self.show_unlock_screen()
    
    def show_lock_screen(self, media):
        for i in reversed(range(self.media_layout.count())): 
            widget = self.media_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        if media and media.get('type') == 'image':
            self.show_image(media.get('path'))
        elif media and media.get('type') == 'video':
            self.show_video(media.get('path'))
        else:
            self.show_black_screen()
    
    def show_black_screen(self):
        label = QLabel()
        label.setStyleSheet("background-color: black;")
        self.media_layout.addWidget(label)
        self.media_container.setStyleSheet("background-color: black;")
    
    def show_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                screen_pixmap = pixmap.scaledToWidth(self.width(), Qt.SmoothTransformation)
                label = QLabel()
                label.setPixmap(screen_pixmap)
                label.setAlignment(Qt.AlignCenter)
                self.media_layout.addWidget(label)
        except:
            self.show_black_screen()
    
    def show_video(self, video_path):
        try:
            if self.video_widget:
                self.media_layout.removeWidget(self.video_widget)
                self.video_widget.deleteLater()
            if self.media_player:
                self.media_player.stop()
            self.video_widget = QVideoWidget()
            self.media_layout.addWidget(self.video_widget)
            self.media_player = QMediaPlayer()
            self.media_player.setVideoOutput(self.video_widget)
            self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(video_path)))
            self.media_player.play()
        except:
            self.show_black_screen()
    
    def show_unlock_screen(self):
        for i in reversed(range(self.media_layout.count())): 
            widget = self.media_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        label = QLabel("DESBLOQUEADO")
        label.setFont(QFont("Arial", 48, QFont.Bold))
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: green; background-color: black;")
        self.media_layout.addWidget(label)
    
    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()
        if (modifiers == Qt.AltModifier and key == Qt.Key_Tab) or key == Qt.Key_Escape or (modifiers == Qt.AltModifier and key == Qt.Key_F4) or key == Qt.Key_Super_L or key == Qt.Key_Super_R:
            event.ignore()
            return
        super().keyPressEvent(event)
    
    def mousePressEvent(self, event):
        if self.is_locked:
            event.ignore()
        else:
            super().mousePressEvent(event)
    
    def closeEvent(self, event):
        if self.poll_timer:
            self.poll_timer.stop()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    cliente = ClienteGMS()
    cliente.showFullScreen()
    sys.exit(app.exec_())