from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QWidget
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont

from config.settings import COLORS


class BaseDialog(QDialog):
    def __init__(self, parent=None, title: str = ""):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setMaximumWidth(800)
        
        self._init_ui(title)
        self._apply_style()
    
    def _init_ui(self, title: str):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(0)
        
        self._container = QFrame()
        self._container.setObjectName("DialogContainer")
        container_layout = QVBoxLayout(self._container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        
        header = QFrame()
        header.setObjectName("DialogHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 20, 24, 16)
        
        title_label = QLabel(title)
        title_label.setObjectName("DialogTitle")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        container_layout.addWidget(header)
        
        self._content_area = QFrame()
        self._content_layout = QVBoxLayout(self._content_area)
        self._content_layout.setContentsMargins(24, 0, 24, 0)
        self._content_layout.setSpacing(16)
        container_layout.addWidget(self._content_area, 1)
        
        self._button_bar = QFrame()
        self._button_bar.setObjectName("DialogButtonBar")
        button_layout = QHBoxLayout(self._button_bar)
        button_layout.setContentsMargins(24, 16, 24, 20)
        button_layout.setSpacing(12)
        button_layout.addStretch()
        
        self._btn_negative = QPushButton("取消")
        self._btn_negative.setObjectName("SecondaryBtn")
        self._btn_negative.setCursor(Qt.PointingHandCursor)
        self._btn_negative.clicked.connect(self.reject)
        button_layout.addWidget(self._btn_negative)
        
        self._btn_positive = QPushButton("确定")
        self._btn_positive.setObjectName("PrimaryBtn")
        self._btn_positive.setCursor(Qt.PointingHandCursor)
        self._btn_positive.clicked.connect(self.accept)
        button_layout.addWidget(self._btn_positive)
        
        container_layout.addWidget(self._button_bar)
        main_layout.addWidget(self._container)
    
    def _apply_style(self):
        self.setStyleSheet(f"""
            #DialogContainer {{
                background-color: {COLORS["bg_primary"]};
                border-radius: 12px;
                border: 1px solid {COLORS["border_color"]};
            }}
            #DialogHeader {{
                border-bottom: 1px solid {COLORS["border_color"]};
            }}
            #DialogTitle {{
                font-size: 18px;
                font-weight: bold;
                color: {COLORS["text_primary"]};
            }}
            #DialogButtonBar {{
                border-top: 1px solid {COLORS["border_color"]};
            }}
            QPushButton {{
                min-width: 90px;
                min-height: 36px;
            }}
        """)
    
    def get_content_layout(self) -> QVBoxLayout:
        return self._content_layout
    
    def set_positive_button(self, text: str, enabled: bool = True):
        self._btn_positive.setText(text)
        self._btn_positive.setEnabled(enabled)
    
    def set_negative_button(self, text: str):
        self._btn_negative.setText(text)
    
    def hide_negative_button(self):
        self._btn_negative.hide()
    
    def show_negative_button(self):
        self._btn_negative.show()


class ConfirmDialog(BaseDialog):
    def __init__(self, parent=None, title: str = "确认", 
                 message: str = "", detail: str = "",
                 confirm_text: str = "确认", cancel_text: str = "取消",
                 danger: bool = False):
        super().__init__(parent, title)
        self.setMinimumWidth(450)
        
        layout = self.get_content_layout()
        
        msg_label = QLabel(message)
        msg_label.setStyleSheet(f"""
            font-size: 15px;
            color: {COLORS["text_primary"]};
            font-weight: 500;
        """)
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label)
        
        if detail:
            detail_label = QLabel(detail)
            detail_label.setStyleSheet(f"""
                font-size: 13px;
                color: {COLORS["text_secondary"]};
            """)
            detail_label.setWordWrap(True)
            detail_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            layout.addWidget(detail_label)
        
        self.set_positive_button(confirm_text)
        self.set_negative_button(cancel_text)
        
        if danger:
            self._btn_positive.setObjectName("DangerBtn")
            self._btn_positive.setStyleSheet(f"""
                #DangerBtn {{
                    background-color: {COLORS["danger"]};
                    color: white;
                    min-width: 90px;
                    min-height: 36px;
                }}
                #DangerBtn:hover {{
                    background-color: {COLORS["danger_hover"]};
                }}
            """)


class MessageDialog(BaseDialog):
    def __init__(self, parent=None, title: str = "提示", 
                 message: str = "", detail: str = "",
                 msg_type: str = "info"):
        super().__init__(parent, title)
        self.setMinimumWidth(420)
        self.hide_negative_button()
        self.set_positive_button("我知道了")
        
        layout = self.get_content_layout()
        
        icon_map = {
            "info": "ℹ",
            "success": "✓",
            "warning": "⚠",
            "error": "✕",
        }
        icon_color_map = {
            "info": COLORS["info"],
            "success": COLORS["success"],
            "warning": COLORS["warning"],
            "error": COLORS["danger"],
        }
        
        icon = icon_map.get(msg_type, "info")
        icon_color = icon_color_map.get(msg_type, COLORS["info"])
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"""
            font-size: 32px;
            color: {icon_color};
            font-weight: bold;
        """)
        icon_label.setAlignment(Qt.AlignCenter)
        
        msg_label = QLabel(message)
        msg_label.setStyleSheet(f"""
            font-size: 15px;
            color: {COLORS["text_primary"]};
            font-weight: 500;
        """)
        msg_label.setAlignment(Qt.AlignCenter)
        msg_label.setWordWrap(True)
        
        layout.addSpacing(10)
        layout.addWidget(icon_label)
        layout.addSpacing(8)
        layout.addWidget(msg_label)
        
        if detail:
            detail_label = QLabel(detail)
            detail_label.setStyleSheet(f"""
                font-size: 13px;
                color: {COLORS["text_secondary"]};
            """)
            detail_label.setAlignment(Qt.AlignCenter)
            detail_label.setWordWrap(True)
            layout.addWidget(detail_label)


def show_confirm(parent, title: str = "确认", message: str = "", 
                 detail: str = "", confirm_text: str = "确认",
                 cancel_text: str = "取消", danger: bool = False) -> bool:
    dialog = ConfirmDialog(parent, title, message, detail, 
                           confirm_text, cancel_text, danger)
    return dialog.exec() == QDialog.Accepted


def show_message(parent, title: str = "提示", message: str = "",
                 detail: str = "", msg_type: str = "info"):
    dialog = MessageDialog(parent, title, message, detail, msg_type)
    dialog.exec()
