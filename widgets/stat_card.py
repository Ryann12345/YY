from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QHBoxLayout, QGraphicsDropShadowEffect, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS, CARD, TYPOGRAPHY


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0", 
                 icon: str = "", color: str = None, parent=None):
        super().__init__(parent)
        self._title = title
        self._value = value
        self._icon = icon
        self._color = color or COLORS["primary"]
        
        self._init_ui()
        self._apply_style()
    
    def _init_ui(self):
        self.setObjectName("StatCard")
        self.setMinimumHeight(88)
        self.setMinimumWidth(140)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 12))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        
        if self._icon:
            icon_frame = QFrame()
            icon_frame.setFixedSize(52, 52)
            icon_frame.setStyleSheet(f"""
                QFrame {{
                    background-color: {self._color}15;
                    border-radius: 10px;
                }}
            """)
            
            icon_layout = QVBoxLayout(icon_frame)
            icon_layout.setContentsMargins(0, 0, 0, 0)
            
            icon_label = QLabel(self._icon)
            icon_label.setStyleSheet(f"""
                font-size: 24px;
                color: {self._color};
            """)
            icon_label.setAlignment(Qt.AlignCenter)
            icon_layout.addWidget(icon_label)
            
            layout.addWidget(icon_frame)
        
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)
        
        self._value_label = QLabel(str(self._value))
        self._value_label.setObjectName("StatValue")
        self._value_label.setStyleSheet(f"""
            font-size: 32px;
            font-weight: 700;
            color: {self._color};
            letter-spacing: -0.5px;
        """)
        self._value_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        right_layout.addWidget(self._value_label)
        
        self._title_label = QLabel(self._title)
        self._title_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        self._title_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        right_layout.addWidget(self._title_label)
        
        right_layout.addStretch(1)
        
        layout.addLayout(right_layout, 1)
    
    def _apply_style(self):
        self.setStyleSheet(f"""
            #StatCard {{
                background-color: {COLORS["bg_primary"]};
                border-radius: {CARD["radius"]}px;
                border: 1px solid {COLORS["border_color"]};
            }}
        """)
    
    def set_value(self, value):
        self._value = str(value)
        self._value_label.setText(self._value)
    
    def set_title(self, title: str):
        self._title = title
        self._title_label.setText(self._title)
