from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QHBoxLayout, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS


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
        self.setMinimumHeight(100)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)
        
        top_layout = QHBoxLayout()
        top_layout.setSpacing(12)
        
        if self._icon:
            icon_label = QLabel(self._icon)
            icon_label.setStyleSheet(f"""
                font-size: 28px;
                color: {self._color};
            """)
            icon_label.setAlignment(Qt.AlignCenter)
            top_layout.addWidget(icon_label)
        
        right_layout = QVBoxLayout()
        right_layout.setSpacing(4)
        
        self._value_label = QLabel(str(self._value))
        self._value_label.setObjectName("StatValue")
        self._value_label.setStyleSheet(f"""
            font-size: 32px;
            font-weight: bold;
            color: {self._color};
        """)
        right_layout.addWidget(self._value_label)
        
        self._title_label = QLabel(self._title)
        self._title_label.setStyleSheet(f"""
            font-size: 14px;
            color: {COLORS["text_secondary"]};
        """)
        right_layout.addWidget(self._title_label)
        
        top_layout.addLayout(right_layout, 1)
        layout.addLayout(top_layout)
    
    def _apply_style(self):
        self.setStyleSheet(f"""
            #StatCard {{
                background-color: {COLORS["bg_primary"]};
                border-radius: 12px;
                border: 1px solid {COLORS["border_color"]};
            }}
        """)
    
    def set_value(self, value):
        self._value = str(value)
        self._value_label.setText(self._value)
    
    def set_title(self, title: str):
        self._title = title
        self._title_label.setText(self._title)
