from pathlib import Path
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QMovie, QPixmap
from PyQt6.QtWidgets import QApplication, QLabel, QWidget
import config
import pygame

class AvatarOverlay(QWidget):
    play_requested = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.avatar_size = QSize(250, 250)
        self.init_ui()

        self.play_requested.connect(self.play_commentary)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SubWindow
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setFixedSize(self.avatar_size)

        self.idle_path = config.AVATAR_DIR / "idle.png"
        self.talking_path = config.AVATAR_DIR / "talking.png"

        self.movie = None
        if self.talking_path.exists():
            self.movie = QMovie(str(self.talking_path))
            self.movie.setScaledSize(self.avatar_size)

        self.set_idle_state()

        self.resize(self.avatar_size)
        self.move(50, 50)

    def set_idle_state(self):
        if self.movie:
            self.movie.stop()

        if self.idle_path.exists():
            pixmap = QPixmap(str(self.idle_path)).scaled(
                220, 220,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.label.setPixmap(pixmap)
            self.label.resize(pixmap.size())

    def set_talking_state(self):
        if self.movie and self.talking_path.exists():
            self.label.setMovie(self.movie)
            self.movie.start()
        else:
            self.set_idle_state()

    def play_commentary(self, audio_file_path: str):
        try:
            self.set_talking_state()

            pygame.mixer.music.load(audio_file_path)
            pygame.mixer.music.play()

            self.check_if_finished()

        except Exception as e:
            print(f"[Erro de Reprodução na UI]: {e}")
            self.set_idle_state()

    def check_if_finished(self):
        if pygame.mixer.music.get_busy():
            QTimer.singleShot(100, self.check_if_finished)
        else:
            pygame.mixer.music.unload()
            self.set_idle_state()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()