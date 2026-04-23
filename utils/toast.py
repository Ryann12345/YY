from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QGraphicsOpacityEffect, QApplication
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QEasingCurve
from PySide6.QtGui import QFont

from config.settings import COLORS


class Toast(QWidget):
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    
    _instance = None
    _current_toast = None
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        
        self._init_ui()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._fade_out)
        self._animation = None
    
    def _init_ui(self):
        self.setMinimumWidth(300)
        self.setMaximumWidth(500)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        self._container = QWidget()
        self._container.setObjectName("ToastWidget")
        container_layout = QHBoxLayout(self._container)
        container_layout.setContentsMargins(20, 14, 20, 14)
        container_layout.setSpacing(10)
        
        self._icon_label = QLabel()
        self._icon_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        self._icon_label.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(self._icon_label)
        
        self._message_label = QLabel()
        self._message_label.setObjectName("ToastMessage")
        self._message_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self._message_label.setWordWrap(True)
        container_layout.addWidget(self._message_label, 1)
        
        main_layout.addWidget(self._container)
        
        self._opacity_effect = QGraphicsOpacityEffect()
        self._container.setGraphicsEffect(self._opacity_effect)
        self._opacity_effect.setOpacity(0)
    
    def _get_style(self, toast_type):
        styles = {
            self.INFO: {
                "bg": COLORS["info"],
                "icon": "ℹ",
                "text": "white"
            },
            self.SUCCESS: {
                "bg": COLORS["success"],
                "icon": "✓",
                "text": "white"
            },
            self.WARNING: {
                "bg": COLORS["warning"],
                "icon": "⚠",
                "text": "white"
            },
            self.ERROR: {
                "bg": COLORS["danger"],
                "icon": "✕",
                "text": "white"
            },
        }
        return styles.get(toast_type, styles[self.INFO])
    
    def show_toast(self, message: str, toast_type: str = INFO, duration: int = 2500):
        style = self._get_style(toast_type)
        
        self._container.setStyleSheet(f"""
            #ToastWidget {{
                background-color: {style["bg"]};
                color: {style["text"]};
                border-radius: 8px;
            }}
            QLabel {{
                color: {style["text"]};
                font-size: 14px;
            }}
        """)
        
        self._icon_label.setText(style["icon"])
        self._message_label.setText(message)
        
        self.adjustSize()
        self._position()
        
        self._fade_in()
        self._timer.start(duration)
    
    def _position(self):
        parent = self.parent()
        if parent:
            parent_geo = parent.geometry()
            x = parent_geo.center().x() - self.width() // 2
            y = parent_geo.top() + 60
            self.move(x, y)
    
    def _fade_in(self):
        if self._animation:
            self._animation.stop()
        
        self._animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._animation.setDuration(200)
        self._animation.setStartValue(0)
        self._animation.setEndValue(1)
        self._animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.show()
        self._animation.start()
    
    def _fade_out(self):
        self._timer.stop()
        
        if self._animation:
            self._animation.stop()
        
        self._animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._animation.setDuration(300)
        self._animation.setStartValue(1)
        self._animation.setEndValue(0)
        self._animation.setEasingCurve(QEasingCurve.InOutQuad)
        self._animation.finished.connect(self.hide)
        self._animation.start()
    
    @classmethod
    def _get_instance(cls, parent=None):
        if cls._instance is None or cls._instance.parent() != parent:
            cls._instance = cls(parent)
        return cls._instance
    
    @classmethod
    def info(cls, parent, message: str, duration: int = 2500):
        toast = cls._get_instance(parent)
        toast.show_toast(message, cls.INFO, duration)
    
    @classmethod
    def success(cls, parent, message: str, duration: int = 2500):
        toast = cls._get_instance(parent)
        toast.show_toast(message, cls.SUCCESS, duration)
    
    @classmethod
    def warning(cls, parent, message: str, duration: int = 2500):
        toast = cls._get_instance(parent)
        toast.show_toast(message, cls.WARNING, duration)
    
    @classmethod
    def error(cls, parent, message: str, duration: int = 2500):
        toast = cls._get_instance(parent)
        toast.show_toast(message, cls.ERROR, duration)
