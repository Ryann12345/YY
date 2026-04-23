from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QHBoxLayout, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QColor

from config.settings import STATES, COLORS
from config.theme import get_seat_card_style
from utils.helpers import StatusDisplay


class SeatCard(QFrame):
    clicked = Signal(dict)
    
    def __init__(self, seat_data: dict, parent=None):
        super().__init__(parent)
        self._seat_data = seat_data
        self._is_hovered = False
        self._init_ui()
        self._update_display()
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(110, 90)
    
    def _init_ui(self):
        self.setObjectName("SeatCard")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 25))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        self._number_label = QLabel()
        self._number_label.setObjectName("SeatNumber")
        self._number_label.setAlignment(Qt.AlignCenter)
        self._number_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        layout.addWidget(self._number_label)
        
        self._zone_label = QLabel()
        self._zone_label.setAlignment(Qt.AlignCenter)
        self._zone_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        layout.addWidget(self._zone_label)
        
        self._status_label = QLabel()
        self._status_label.setObjectName("SeatStatus")
        self._status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self._status_label)
        
        layout.addStretch()
    
    def _update_display(self):
        seat = self._seat_data
        seat_number = seat.get('seat_number', '?')
        zone = seat.get('zone', 'A区')
        row = seat.get('row_num', 1)
        col = seat.get('col_num', 1)
        status = seat.get('current_status', STATES["AVAILABLE"])
        
        self._number_label.setText(seat_number)
        self._zone_label.setText(f"{zone} {row}排{col}座")
        
        status_display = StatusDisplay.get_seat_state_display(status, short=True)
        self._status_label.setText(status_display)
        
        self.setStyleSheet(get_seat_card_style(status))
        self._seat_data = seat
    
    def update_data(self, seat_data: dict):
        self._seat_data = seat_data
        self._update_display()
    
    def get_seat_data(self) -> dict:
        return self._seat_data
    
    def get_seat_id(self) -> int:
        return self._seat_data.get('id', 0)
    
    def enterEvent(self, event):
        self._is_hovered = True
        status = self._seat_data.get('current_status', STATES["AVAILABLE"])
        if status in [STATES["AVAILABLE"], STATES["RESERVED"], STATES["IN_USE"]]:
            effect = self.graphicsEffect()
            if effect:
                effect.setOffset(0, 4)
                effect.setBlurRadius(12)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._is_hovered = False
        effect = self.graphicsEffect()
        if effect:
            effect.setOffset(0, 2)
            effect.setBlurRadius(8)
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._seat_data)
        super().mousePressEvent(event)


class SeatStatusLegend(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)
        
        legend_items = [
            (STATES["AVAILABLE"], "空闲"),
            (STATES["RESERVED"], "已预约"),
            (STATES["IN_USE"], "使用中"),
            (STATES["LOCKED"], "已锁定"),
            (STATES["TIMEOUT"], "超时"),
        ]
        
        for state, label_text in legend_items:
            item = self._create_legend_item(state, label_text)
            layout.addWidget(item)
        
        layout.addStretch()
    
    def _create_legend_item(self, state: str, label: str) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        color_box = QFrame()
        color_box.setFixedSize(16, 16)
        
        color_map = {
            STATES["AVAILABLE"]: COLORS["available_border"],
            STATES["RESERVED"]: COLORS["reserved_border"],
            STATES["IN_USE"]: COLORS["in_use_border"],
            STATES["LOCKED"]: COLORS["locked_border"],
            STATES["TIMEOUT"]: COLORS["timeout_border"],
        }
        
        bg_map = {
            STATES["AVAILABLE"]: COLORS["available_bg"],
            STATES["RESERVED"]: COLORS["reserved_bg"],
            STATES["IN_USE"]: COLORS["in_use_bg"],
            STATES["LOCKED"]: COLORS["locked_bg"],
            STATES["TIMEOUT"]: COLORS["timeout_bg"],
        }
        
        color = color_map.get(state, COLORS["text_tertiary"])
        bg_color = bg_map.get(state, COLORS["bg_tertiary"])
        
        color_box.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 2px solid {color};
                border-radius: 4px;
            }}
        """)
        layout.addWidget(color_box)
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet(f"""
            font-size: 13px;
            color: {COLORS["text_secondary"]};
        """)
        layout.addWidget(label_widget)
        
        return widget
